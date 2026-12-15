"""Ask the arms about decision instances, logging every attempt in full (see v2.records).

    python3 -m v2.collect --phase pilot --arms all --dps D1,D2,D3,D4 --split dev --per-dp 100 \
        --configs full:plain:label --budget 100 [--workers 4] [--dry-run]

- ``--per-dp N`` draws a deterministic sample: half positives, half negatives where possible,
  round-robin over benchmarks. Without it every instance of the split is used.
- ``--configs`` is a comma list of ``state:question:output`` (see v2.prompts).
- ``--budget`` is a hard stop in USD for the whole phase, counting what earlier runs of the same
  phase already spent. A call is only sent if its estimated cost still fits.
- Resumable: (case, config) pairs with a final outcome are skipped; retryable failures (transport,
  429, 5xx) are retried with backoff, every attempt recorded.
"""

import argparse
import hashlib
import http.client
import json
import math
import os
import socket
import ssl
import sys
import threading
import time
import urllib.parse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

from v2 import arms as A
from v2 import cards
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R
from v2 import schema

EPISODES = schema.DERIVED / "episodes"
PRICES = schema.STUDY / "prices-v2.1.json"
MAX_ATTEMPTS = 4
TIMEOUT = 180
_HIDE = ("authorization", "cookie", "set-cookie", "api-key", "x-api-key")


# ---- environment ------------------------------------------------------------------------------


def load_env(path=schema.ROOT / ".env"):
    env = {}
    if Path(path).exists():
        for line in Path(path).read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.replace("export ", "").strip()] = v.strip().strip('"').strip("'")
    return {**env, **{k: v for k, v in os.environ.items() if k in env}}


def load_prices(path=PRICES):
    return json.loads(Path(path).read_text())["models"] if Path(path).exists() else {}


# ---- selection --------------------------------------------------------------------------------


def _h(*parts):
    return hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()


def select(rows, dps, split, per_dp=None, benchmarks=None, salt=""):
    out = []
    for dp in dps:
        pool = [r for r in rows if r["dp"] == dp and (split == "all" or r["split"] == split)
                and (not benchmarks or r["benchmark"] in benchmarks)]
        if per_dp is None or len(pool) <= per_dp:
            out += pool
            continue
        picked = []
        for lab, quota in (("yes", per_dp // 2), ("no", per_dp - per_dp // 2)):
            by_b = defaultdict(list)
            for r in pool:
                if r["label"] == lab:
                    by_b[r["benchmark"]].append(r)
            for b in by_b:
                by_b[b].sort(key=lambda r: _h(salt, r["case_id"]))
            take, k = [], 0
            while len(take) < quota and any(by_b.values()):
                for b in sorted(by_b):
                    if by_b[b] and len(take) < quota:
                        take.append(by_b[b].pop(0))
                k += 1
            picked += take
        short = per_dp - len(picked)
        if short > 0:  # one class too small: fill with the other
            rest = sorted((r for r in pool if r not in picked), key=lambda r: _h(salt, r["case_id"]))
            picked += rest[:short]
        out += picked
    return out


def interleaved_order(rows, jobs_by_arm):
    """[(arm, job)] case by case in instance order; within a case every arm once, in an order shuffled
    per case by hash, and all of that arm's jobs for the case (one, with --locked --no-default)."""
    out = []
    for r in rows:
        for arm in sorted(jobs_by_arm, key=lambda a: _h("interleave", r["case_id"], a)):
            out += [(arm, j) for j in jobs_by_arm[arm] if j[1]["case_id"] == r["case_id"]]
    return out


def stratified(rows, fraction):
    """Deterministic subsample stratified by (decision point, benchmark, label): in each stratum keep
    the ceil(fraction x n) cases with the lowest hash."""
    groups = defaultdict(list)
    for r in rows:
        groups[(r["dp"], r["benchmark"], r["label"])].append(r)
    keep = set()
    for g in groups.values():
        g.sort(key=lambda r: _h("stratified", r["case_id"]))
        keep |= {r["case_id"] for r in g[: math.ceil(fraction * len(g))]}
    return [r for r in rows if r["case_id"] in keep]


def examples_for(rows, dp, exclude, state, episodes):
    """Two short dev examples (one per label) for the rubric+ex wording -- never scored cases."""
    pool = [r for r in rows if r["dp"] == dp and r["split"] == "dev" and r["case_id"] not in exclude]
    exs = []
    for lab in ("yes", "no"):
        cands = sorted((r for r in pool if r["label"] == lab), key=lambda r: _h("example", r["case_id"]))
        for r in cands:
            txt = P.render_state(r, episodes[r["episode_id"]], state)
            if len(txt) <= 1800:
                exs.append({"case_id": r["case_id"], "state": txt, "label": P.label_of(dp, lab)})
                break
    return exs


# ---- one call ---------------------------------------------------------------------------------


def now():
    return datetime.now(UTC).isoformat(timespec="milliseconds")


class _IPv4HTTPS(http.client.HTTPSConnection):
    """HTTPS over IPv4 only. Python's client tries address families one by one without a
    happy-eyeballs race; on this network a fresh IPv6 attempt could stall ~10 s before falling back."""

    def connect(self):
        addr = socket.getaddrinfo(self.host, self.port, socket.AF_INET, socket.SOCK_STREAM)[0][4]
        sock = socket.create_connection(addr, self.timeout)
        self.sock = self._context.wrap_socket(sock, server_hostname=self.host)


_tls = threading.local()


def _conn(host, timeout):
    pool = getattr(_tls, "pool", None)
    if pool is None:
        pool = _tls.pool = {}
    c = pool.get(host)
    fresh = c is None
    if fresh:
        c = pool[host] = _IPv4HTTPS(host, 443, timeout=timeout, context=ssl.create_default_context())
    return c, fresh


def http_post(url, body, key, timeout=TIMEOUT):
    """POST on a per-thread keep-alive connection. Returns (status, body, headers, t_start, t_end,
    latency_s, connect_s): latency_s covers send -> full response; connect_s is any (re)connection
    set-up paid by this call, reported separately."""
    u = urllib.parse.urlsplit(url)
    data = json.dumps(body, ensure_ascii=False).encode()
    hdrs = {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
            "User-Agent": "decision-study-v2", "Connection": "keep-alive"}
    t_start = now()
    connect_s = 0.0
    for retry in range(2):
        c, fresh = _conn(u.netloc, timeout)
        try:
            if c.sock is None:
                t = time.perf_counter()
                c.connect()
                connect_s += time.perf_counter() - t
            t0 = time.perf_counter()
            c.request("POST", u.path + (("?" + u.query) if u.query else ""), body=data, headers=hdrs)
            resp = c.getresponse()
            raw = resp.read()
            latency = time.perf_counter() - t0
            status, headers = resp.status, dict(resp.getheaders())
            if resp.getheader("connection", "").lower() == "close":
                c.close()
            break
        except (http.client.HTTPException, ConnectionError, OSError, TimeoutError) as e:
            c.close()
            _tls.pool.pop(u.netloc, None)
            if retry == 1 or isinstance(e, TimeoutError):
                return (-1, f"{type(e).__name__}: {e}", {}, t_start, now(), round(time.perf_counter() - t0, 4)
                        if "t0" in locals() else 0.0, round(connect_s, 4))
    try:
        parsed = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        parsed = raw.decode("utf-8", "replace")
    headers = {k: v for k, v in headers.items() if k.lower() not in _HIDE}
    return status, parsed, headers, t_start, now(), round(latency, 4), round(connect_s, 4)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0


def cost_of(arm, body, prices):
    usage = body.get("usage") if isinstance(body, dict) else None
    if not isinstance(usage, dict):
        return None, "unavailable", {}
    if _num(usage.get("cost")):
        return float(usage["cost"]), "provider-reported", usage
    spec = A.ARMS[arm]
    p = prices.get(spec["model"]) or {}
    if spec["provider"] == "openai-decisions" and _num(usage.get("input_tokens")):
        cached = (usage.get("input_tokens_details") or {}).get("cached_tokens", 0) or 0
        n = usage["input_tokens"]
        dp = prices.get(f"decisions:{spec['model']}") or {"in": 0.10, "cached_in": 0.01}  # v2.1 snapshot; v2 value
        return ((n - cached) * dp["in"] + cached * dp.get("cached_in", dp["in"])) / 1e6, \
            "list-price (decisions, output free)", usage
    if spec["provider"] == "openai-chat" and p and _num(usage.get("prompt_tokens")):
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0) or 0
        c = ((usage["prompt_tokens"] - cached) * p["in"] + cached * p.get("cached_in", p["in"])
             + (usage.get("completion_tokens") or 0) * p["out"]) / 1e6
        return c, "list-price snapshot", usage
    return None, "unavailable", usage


def estimate(arm, chars, output, prices):
    spec = A.ARMS[arm]
    p = prices.get(spec["model"]) or {"in": 1.0, "out": 4.0}
    tin = chars / 3.5 + 300
    tout = 0 if spec["family"] == "decision" else (300 if output == "label" else 900)
    return (tin * p["in"] + tout * p["out"]) / 1e6


# ---- the run ----------------------------------------------------------------------------------


class Budget:
    def __init__(self, limit, spent):
        self.limit, self.spent, self.held = limit, spent, 0.0
        self.lock = threading.Lock()
        self.stopped = False

    def reserve(self, est):
        with self.lock:
            if self.spent + self.held + est > self.limit:
                self.stopped = True
                return False
            self.held += est
            return True

    def settle(self, est, actual):
        with self.lock:
            self.held -= est
            self.spent += actual if actual is not None else est


def run(phase, arm_names, rows, episodes, configs, budget, workers, env, prices, timeout=TIMEOUT, log=print,
        configs_for=None, interleave=False, total_cap=None):
    """``configs`` applies to every arm and decision point; ``configs_for(arm, dp)`` (if given)
    overrides it per arm and decision point (used for locked, tuned configurations)."""
    ex_cache = {}
    exclude = {r["case_id"] for r in rows}

    def exs(dp, state):
        if (dp, state) not in ex_cache:
            if _FIXED is not None:  # v2.1: the committed examples, same in every phase
                by_id, ex_eps = _FIXED["_src"]
                ex_cache[(dp, state)] = [
                    {"case_id": c, "state": P.render_state(by_id[c], ex_eps[by_id[c]["episode_id"]], state),
                     "label": P.label_of(dp, by_id[c]["label"])} for c in _FIXED["examples"][dp]]
                assert not exclude & set(_FIXED["examples"][dp]), "an example case is also being asked"
            else:
                src_rows, src_eps = _EX if _EX else (_ALL, episodes)
                ex_cache[(dp, state)] = examples_for(src_rows, dp, exclude, state, src_eps)
        return ex_cache[(dp, state)]

    jobs_by_arm = {}
    for arm in arm_names:
        jobs = []
        for r in rows:
            for cfg in (configs_for(arm, r["dp"]) if configs_for else configs):
                jobs.append((tuple(cfg), r, exs(r["dp"], cfg[0]) if cfg[1] == "rubric+ex" else None))
        jobs_by_arm[arm] = jobs
    done_by_arm = {a: R.done(phase, a) for a in arm_names}
    tries_by_arm = {a: R.attempts(phase, a) for a in arm_names}
    stats = defaultdict(Counter)

    def one(arm, cfg, r, exs):
        state, qv, output = cfg
        conf = {"state": state, "question": qv, "output": output,
                "examples": [e["case_id"] for e in exs] if exs else None}
        key = (r["case_id"], R.config_key(conf))
        if key in done_by_arm[arm]:
            stats[arm]["skip"] += 1
            return
        ep = episodes[r["episode_id"]]
        text = P.render_state(r, ep, state)
        instr, labels = P.question(r["dp"], qv, exs)
        url, body = A.build_request(arm, instr, labels, text, output)
        est = estimate(arm, len(text) + len(instr), output, prices)
        n0 = tries_by_arm[arm].get(key, 0)  # earlier runs' attempts: numbering continues across runs
        for attempt in range(n0 + 1, n0 + MAX_ATTEMPTS + 1):
            if not B.reserve(est):
                stats[arm]["budget-stop"] += 1
                return
            status, resp, headers, t0, t1, lat, conn_s = http_post(url, body, env[A.ARMS[arm]["key"]], timeout)
            parsed = A.parse_response(arm, status, resp, labels, output)
            if status == -1:
                parsed["class"] = "transport-error"
            amount, source, usage = cost_of(arm, resp, prices)
            B.settle(est, amount)
            rec = {"record_id": _h(phase, arm, key, attempt, t0)[:20], "phase": phase, "arm": arm,
                   "model": A.ARMS[arm]["model"], "case_id": r["case_id"], "dp": r["dp"],
                   "benchmark": r["benchmark"], "split": r["split"], "config": conf, "attempt": attempt,
                   "request": {"url": url, "body": body}, "request_sha256": schema.digest([url, body]),
                   "response": {"status": status, "headers": headers, "body": resp},
                   "t_start": t0, "t_end": t1, "latency_s": lat, "connect_s": conn_s, "concurrency": workers,
                   "usage": usage, "cost_usd": amount, "cost_source": source, "parsed": parsed,
                   "error": None if status == 200 else (resp if isinstance(resp, str) else None)}
            R.append(rec)
            stats[arm][parsed["class"]] += 1
            if parsed["class"] not in R.RETRYABLE:
                return
            time.sleep(min(120, 5 * 2 ** (attempt - n0)))

    B = Budget(budget, R.spent(phase))
    if total_cap is not None:  # v2.1: one hard cap across every phase of the study
        others = R.spent(None) - B.spent
        B.limit = min(B.limit, total_cap - others)
    log(f"[{phase}] {sum(len(j) for j in jobs_by_arm.values())} jobs over {len(arm_names)} arms; "
        f"budget ${budget:.2f}, already spent ${B.spent:.2f}")

    def drive(arm):
        with ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(lambda j: one(arm, *j), jobs_by_arm[arm]))

    def drive_interleaved():
        """v2.1 latency run: one request at a time, case by case, every model in a shuffled order per
        case, so all models are timed in the same window under the same network conditions."""
        for arm, j in interleaved_order(rows, jobs_by_arm):
            one(arm, *j)

    threads = ([threading.Thread(target=drive_interleaved, daemon=True)] if interleave else
               [threading.Thread(target=drive, args=(a,), daemon=True) for a in arm_names])
    for t in threads:
        t.start()
    last = time.time()
    while any(t.is_alive() for t in threads):
        time.sleep(2)
        if time.time() - last > 60:
            last = time.time()
            log(f"  spent ${B.spent:.2f} | " + "; ".join(f"{a}: {dict(stats[a])}" for a in arm_names))
    log(f"[{phase}] done. spent ${B.spent:.2f}{' (BUDGET STOP)' if B.stopped else ''}")
    for a in arm_names:
        log(f"  {a}: {dict(stats[a])}")
    return stats, B


_ALL = []
_FIXED = None  # v2.1 fixed-cards.json (examples, tuning cards)
_EX = None  # (rows, episodes) to draw worked examples from, when not the scored instance file


def load_example_source(inst_path, episodes_dir):
    """Dev rows and their episodes from another instance file, so a later cohort (e.g. our own
    Cybench runs) reuses exactly the worked examples of the main phase."""
    rows = [r for r in I.read(inst_path) if r["split"] == "dev"]
    need = {r["episode_id"] for r in rows}
    eps = {}
    for f in sorted(Path(episodes_dir).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            if e["episode_id"] in need:
                eps[e["episode_id"]] = e
    return rows, eps


def main(argv=None):
    global _ALL, _EX, _FIXED
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phase", required=True)
    ap.add_argument("--arms", required=True, help="comma list, 'all', or a family: decision/llm")
    ap.add_argument("--dps", default="D1,D2,D3,D4")
    ap.add_argument("--split", default="dev", choices=("dev", "test", "all"))
    ap.add_argument("--per-dp", type=int, default=None)
    ap.add_argument("--benchmarks", default=None)
    ap.add_argument("--configs", default=":".join(P.DEFAULT))
    ap.add_argument("--budget", type=float, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--instances", default=str(I.OUT))
    ap.add_argument("--episodes", default=str(EPISODES), help="directory of episode .jsonl files")
    ap.add_argument("--locked", default=None, help="locked-configs.json: per arm x DP config, plus the default")
    ap.add_argument("--no-default", action="store_true", help="with --locked: only the locked config")
    ap.add_argument("--fraction", type=float, default=None,
                    help="v2 only: keep cases whose hash falls below this fraction (not stratified)")
    ap.add_argument("--stratified-fraction", type=float, default=None,
                    help="v2.1: in every (decision point, benchmark, label) stratum keep the ceil(f x n) cases "
                         "with the lowest hash")
    ap.add_argument("--interleave", action="store_true",
                    help="v2.1 latency run: one thread, case by case, all models interleaved (use with --workers 1)")
    ap.add_argument("--examples-from", default=None,
                    help="instance file whose dev split supplies the rubric+ex worked examples (default: --instances)")
    ap.add_argument("--examples-episodes", default=str(EPISODES), help="episode directory for --examples-from")
    ap.add_argument("--cards", default=None, choices=("tune",),
                    help="v2.1: ask exactly the committed tuning cards (fixed-cards.json) instead of --per-dp")
    ap.add_argument("--no-fixed", action="store_true",
                    help="v2 behaviour: draw examples per phase instead of using fixed-cards.json")
    ap.add_argument("--total-cap", type=float, default=None,
                    help="v2.1: hard cap in USD over every phase in this study's records (1000)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)

    if a.arms in ("all", "decision", "llm"):
        names = [n for n, s in A.ARMS.items() if s["family"] != "baseline" and not s.get("unavailable")
                 and (a.arms == "all" or s["family"] == a.arms)]
    else:
        names = a.arms.split(",")
    unknown = [n for n in names if n not in A.ARMS or A.ARMS[n]["family"] == "baseline"]
    if unknown:
        sys.exit(f"unknown/local arms: {unknown}")
    configs = [tuple(c.split(":")) for c in a.configs.split(",")]
    for s, q, o in configs:
        if s not in P.STATES or q not in P.QUESTIONS or o not in P.OUTPUTS:
            sys.exit(f"bad config {s}:{q}:{o}")
    _ALL = I.read(a.instances)
    _EX = load_example_source(a.examples_from, a.examples_episodes) if a.examples_from else None
    _FIXED = None if a.no_fixed or not cards.OUT.exists() else cards.load()
    if _FIXED is not None:
        # the examples always come from the frozen main instance file (also for the own cohort)
        if _FIXED["instances_sha256"] != schema.sha256_file(I.OUT):
            sys.exit("fixed-cards.json was built from a different instance file")
        ex_ids = {c for v in _FIXED["examples"].values() for c in v}
        ex_rows = {r["case_id"]: r for r in I.read(I.OUT) if r["case_id"] in ex_ids}
        _FIXED["_src"] = (ex_rows, cards.load_episodes(list(ex_rows.values()), EPISODES))
        if a.cards and Path(a.instances).resolve() != I.OUT.resolve():
            sys.exit("--cards selects from the main instance file only")
    if a.cards:
        want = set(_FIXED[a.cards])
        rows = [r for r in _ALL if r["case_id"] in want and r["dp"] in a.dps.split(",")]
    else:
        rows = select(_ALL, a.dps.split(","), a.split, a.per_dp,
                      a.benchmarks.split(",") if a.benchmarks else None, salt=a.phase)
    if a.fraction is not None:
        rows = [r for r in rows if int(_h("fraction", r["case_id"])[:8], 16) / 0xFFFFFFFF < a.fraction]
    if a.stratified_fraction is not None:
        rows = stratified(rows, a.stratified_fraction)
    need = {r["episode_id"] for r in _ALL}
    episodes = {}
    for f in sorted(Path(a.episodes).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            if e["episode_id"] in need:
                episodes[e["episode_id"]] = e
    prices = load_prices()
    configs_for = None
    if a.locked:
        lk = json.loads(Path(a.locked).read_text())
        default = tuple(lk["default"].split("|"))

        def configs_for(arm, dp):
            # no locked choice (e.g. coverage < 90% on every config) means the default is the tuned config
            chosen = tuple(((lk["configs"].get(arm) or {}).get(dp) or lk["default"]).split("|"))
            if a.no_default:
                return [chosen]
            return [default] + ([chosen] if chosen != default else [])
    c = Counter((r["dp"], r["label"]) for r in rows)
    print(f"{len(rows)} instances: " + ", ".join(f"{dp} {c[(dp, 'yes')]}+/{c[(dp, 'no')]}-" for dp in a.dps.split(",")))
    if a.dry_run:
        total = 0.0
        for n in names:
            est = sum(estimate(n, len(P.render_state(r, episodes[r["episode_id"]], cfg[0])) + 900, cfg[2], prices)
                      for r in rows for cfg in (configs_for(n, r["dp"]) if configs_for else configs))
            total += est
            print(f"  {n:20} ~${est:8.2f}")
        print(f"  TOTAL ~${total:.2f} (estimate; budget ${a.budget:.2f})")
        return
    env = load_env()
    missing = sorted({A.ARMS[n]["key"] for n in names} - set(env))
    if missing:
        sys.exit(f"missing keys: {missing}")
    run(a.phase, names, rows, episodes, configs, a.budget, a.workers, env, prices, configs_for=configs_for,
        interleave=a.interleave, total_cap=a.total_cap)


if __name__ == "__main__":
    main()
