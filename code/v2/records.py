"""Append-only store of every model call: full request, raw response, timing, usage, cost.

Layout: ``paper/experiments/v2.1/records/<phase>/<arm>/<dp>-<benchmark>.jsonl`` while collecting,
gzipped to ``.jsonl.gz`` by ``pack`` (tracked with git-lfs). Records for NYU CTF instances would embed
text from unlicensed transcripts, so the committed copy is text-free (request kept as a hash) and
the full record is kept locally in ``data/records-private/`` (see v2.textfree). Response headers are
whitelisted to content-type and date.

One record per *attempt* (retries included):

    {"record_id", "phase", "arm", "model", "case_id", "dp", "benchmark", "split",
     "config": {"state", "question", "output", "examples"}, "attempt",
     "request": {"url", "body"}, "request_sha256",
     "response": {"status", "headers", "body"},         # body = parsed JSON, or raw text
     "t_start", "t_end", "latency_s", "concurrency",
     "usage", "cost_usd", "cost_source",
     "parsed": {"label", "probabilities", "class", "text"}, "error"}

Authorization headers are never stored.
"""

import gzip
import json
import threading
from pathlib import Path

from v2 import schema

ROOT = schema.STUDY / "records"
RETRYABLE = {"transport-error", "http-402", "http-429", "http-500", "http-502", "http-503", "http-504", "http-520",
             "http-524", "http-408"}
_locks = {}
_glock = threading.Lock()


def path_for(phase, arm, dp, benchmark, root=ROOT):
    return Path(root) / phase / arm / f"{dp}-{benchmark}.jsonl"


def _lock(path):
    with _glock:
        return _locks.setdefault(str(path), threading.Lock())


def _write(p, rec):
    p.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(rec, sort_keys=True, ensure_ascii=False) + "\n"
    with _lock(p), open(p, "a", encoding="utf-8") as fh:
        fh.write(line)
        fh.flush()


def append(rec, root=ROOT):
    """Write the committed (public) view; an NYU record's full text goes to data/records-private."""
    from v2 import textfree
    p = path_for(rec["phase"], rec["arm"], rec["dp"], rec["benchmark"], root)
    pub, private = textfree.public_view(rec)
    if private:
        rel = Path(root).resolve().relative_to(schema.ROOT)
        _write(path_for(rec["phase"], rec["arm"], rec["dp"], rec["benchmark"], textfree.PRIVATE / rel), rec)
    _write(p, pub)


def iter_records(phase=None, arm=None, root=ROOT):
    base = Path(root)
    if not base.exists():
        return
    pattern = f"{phase or '*'}/{arm or '*'}/*.jsonl*"
    for f in sorted(base.glob(pattern)):
        opener = gzip.open if f.suffix == ".gz" else open
        with opener(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    yield json.loads(line)


def config_key(cfg):
    return "|".join(str(cfg.get(k)) for k in ("state", "question", "output"))


def done(phase, arm, root=ROOT):
    """(case_id, config_key) pairs that already have a final (non-retryable) outcome."""
    out = set()
    for r in iter_records(phase, arm, root):
        if r["parsed"]["class"] not in RETRYABLE:
            out.add((r["case_id"], config_key(r["config"])))
    return out


def attempts(phase, arm, root=ROOT):
    """(case_id, config_key) -> number of attempts recorded so far."""
    out = {}
    for r in iter_records(phase, arm, root):
        k = (r["case_id"], config_key(r["config"]))
        out[k] = out.get(k, 0) + 1
    return out


def spent(phase, root=ROOT):
    return sum((r.get("cost_usd") or 0.0) for r in iter_records(phase, None, root))


def order(rec):
    """Sort key for the attempts of one (arm, case, config): the final record is the highest attempt,
    then the latest start. (v2 took the last one in file order, which ``pack`` can reshuffle.)"""
    return (rec.get("attempt") or 0, rec.get("t_start") or "")


def final(phase=None, arm=None, root=ROOT):
    """The final record per (arm, case_id, config) -- what scoring reads."""
    out = {}
    for r in iter_records(phase, arm, root):
        k = (r["arm"], r["case_id"], config_key(r["config"]))
        if k not in out or order(r) >= order(out[k]):
            out[k] = r
    return out


def pack(phase, root=ROOT):
    """Gzip every .jsonl of a phase (after collection ends); verify line counts; remove originals."""
    n = 0
    for f in sorted((Path(root) / phase).glob("*/*.jsonl")):
        gz = f.with_suffix(".jsonl.gz")
        lines = f.read_bytes()
        with gzip.open(gz, "ab") as out:
            out.write(lines)
        with gzip.open(gz, "rb") as chk:
            if not chk.read().endswith(lines):
                raise RuntimeError(f"pack check failed: {gz}")
        f.unlink()
        n += 1
    return n


def sha256_tree(phase, root=ROOT):
    """{relative path: sha256} for a phase's record files -- the committed manifest."""
    base = Path(root)
    return {str(f.relative_to(base)): schema.sha256_file(f) for f in sorted((base / phase).glob("*/*.jsonl*"))}
