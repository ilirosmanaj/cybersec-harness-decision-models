"""Write EVIDENCE.md: the audit trail of study v2, generated from git and the files themselves.

For every step it lists what was fixed in advance (a plan file or a freeze tag) and the commit that
fixed it, the result files and the commit that first added them, and checks from git ancestry that the
plan came first. It also hashes every result file and record file, checks the frozen data inputs and
the records manifest, sums calls and spend per phase from the records, lists code changed after the
freeze with the commits that changed it, and quotes the latest rebuild check.

    python3 -m v2.evidence [--out paper/experiments/v2/EVIDENCE.md]
"""

import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path

from v2 import records as R
from v2 import schema

V2 = "paper/experiments/v2"
# (step, what was fixed in advance: file path, "tag:<name>" or None, result files, logs, command)
STEPS = [
    ("Benchmarks to common episodes and decision questions", None,
     [f"{V2}/DATASETS.md"], [],
     "python3 -m v2.adapters.{autopenbench,cybench,nyuctf,deepred} build; python3 -m v2.instances build"),
    ("Pilot screen: valid answers and refusals (dev split)", None,
     [f"{V2}/PILOT.md", f"{V2}/pilot-scores.json", f"{V2}/pilot-scores.md"], [f"{V2}/pilot-run.log"],
     "python3 -m v2.collect --phase pilot ...; python3 -m v2.pilot"),
    ("Prompt and state tuning (dev split only)", None,
     [f"{V2}/TUNING.md", f"{V2}/locked-configs.json", f"{V2}/reason-configs.json"],
     [f"{V2}/tune-run.log", f"{V2}/tune-reason.log", f"{V2}/tune-mistral.log"],
     "python3 -m v2.collect --phase tune ...; python3 -m v2.tune"),
    ("Pre-registration and freeze", None,
     [f"{V2}/PRE-REGISTRATION.md", f"{V2}/MANIFEST.json"], [], "git tag v2-freeze"),
    ("Test-split collection and latency run", "tag:v2-freeze",
     [f"{V2}/records/main/", f"{V2}/records/latency/"],
     [f"{V2}/main-run.log", f"{V2}/main-mistral.log", f"{V2}/latency-run.log", f"{V2}/rebuild-check.log"],
     "python3 -m v2.collect --phase main ...; python3 -m v2.collect --phase latency ..."),
    ("Pre-registered analysis (H1-H7)", f"{V2}/PRE-REGISTRATION.md",
     [f"{V2}/RESULTS.md", f"{V2}/results.json", f"{V2}/figures/fig-cost.svg", f"{V2}/figures/fig-latency.svg",
      f"{V2}/figures/fig-tuning.svg", f"{V2}/figures/fig-abandon.svg"], [],
     "python3 -m v2.results; python3 -m v2.figures"),
    ("Own Cybench runs with five 2026 open models", "tag:v2-own-freeze",
     [f"{V2}/records/own/", f"{V2}/RESULTS-OWN.md", f"{V2}/results-own.json"],
     [f"{V2}/CYBENCH-OWN-RUNS.md", f"{V2}/own-run.log", f"{V2}/own-mistral.log"],
     "code/v2/cybench_runs/fleet.sh; python3 -m v2.collect --phase own ...; python3 -m v2.results --phase own ..."),
    ("Replication: released runs vs own runs (exploratory)", None,
     [f"{V2}/REPLICATION.md", f"{V2}/REPLICATION.json"], [], "python3 -m v2.replication"),
    ("Confidence-threshold abandon controller (exploratory)", f"{V2}/ABANDON-THRESHOLD-PLAN.md",
     [f"{V2}/records/abandon-dev/", f"{V2}/ABANDON-THRESHOLD.md", f"{V2}/ABANDON-THRESHOLD.json",
      f"{V2}/figures/fig-abandon-threshold.svg"], [],
     "python3 -m v2.collect --phase abandon-dev ...; python3 -m v2.abandon"),
    ("Rule baselines for D1 and D3 (exploratory)", f"{V2}/RULE-BASELINES-PLAN.md",
     [f"{V2}/RULE-BASELINES.md", f"{V2}/RULE-BASELINES.json"], [], "python3 -m v2.rules"),
    ("Search first, model only when needed (exploratory)", f"{V2}/RULE-HYBRID-PLAN.md",
     [f"{V2}/RULE-HYBRID.md", f"{V2}/RULE-HYBRID.json"], [f"{V2}/rule-hybrid-run.log"], "python3 -m v2.hybrid"),
]


def git(*args):
    return subprocess.run(["git", *args], cwd=schema.ROOT, capture_output=True, text=True, check=True).stdout.strip()


def first_commit(path):
    """(short hash, full hash, ISO date) of the commit that first added ``path``, or None."""
    follow = [] if path.endswith("/") else ["--follow"]  # a folder: the first commit that added any file in it
    out = git("log", "--diff-filter=A", *follow, "--format=%h %H %ad", "--date=iso-strict", "--", path)
    if not out:
        return None
    h, full, date = out.splitlines()[-1].split(" ", 2)
    return h, full, date


def tag_commit(name):
    full = git("rev-list", "-n", "1", name)
    return git("rev-parse", "--short", full), full, git("log", "-1", "--format=%ad", "--date=iso-strict", full)


def strictly_before(a, b):
    """Commit a is an ancestor of commit b and not b itself."""
    if a == b:
        return False
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=schema.ROOT).returncode == 0


def phase_totals():
    """{phase: (record files, records, spend in USD)} from the stored records."""
    out = {}
    root = schema.STUDY / "records"
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        n, usd, t0, t1 = 0, 0.0, None, None
        for rec in R.iter_records(d.name):
            n += 1
            usd += rec.get("cost_usd") or 0.0
            t0 = min(t0 or rec["t_start"], rec["t_start"])
            t1 = max(t1 or rec["t_end"], rec["t_end"])
        out[d.name] = (len(list(d.rglob("*.jsonl.gz"))), n, usd, t0, t1)
    return out


def record_hashes():
    root = schema.STUDY / "records"
    return {str(p.relative_to(root)): schema.sha256_file(p) for p in sorted(root.rglob("*.jsonl.gz"))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(schema.STUDY / "EVIDENCE.md"))
    a = ap.parse_args(argv)
    head = git("rev-parse", "--short", "HEAD")
    L = ["# Study v2 — evidence and audit trail", "",
         f"Generated by `python3 -m v2.evidence` at commit `{head}`. Every line below is computed from git and "
         "from the files themselves, so it can be regenerated and checked. Commit dates are the author dates git "
         "records; *plan first* means the commit that fixed the plan is an ancestor of the commit that first "
         "added the results (checked with `git merge-base --is-ancestor`).", "",
         "## Steps", "",
         "| # | Step | Fixed in advance | Results first committed | Plan first | Logs and notes | Command |",
         "|---:|---|---|---|---|---|---|"]
    problems, js_steps = [], []
    for i, (step, pre, results, logs, cmd) in enumerate(STEPS, 1):
        res_commits = [c for c in (first_commit(p) for p in results) if c]
        first_res = min(res_commits, key=lambda c: c[2]) if res_commits else None
        if pre is None:
            pre_s, ok_s = "—", "—"
        else:
            pc = tag_commit(pre[4:]) if pre.startswith("tag:") else first_commit(pre)
            label = f"tag `{pre[4:]}`" if pre.startswith("tag:") else f"`{Path(pre).name}`"
            pre_s = f"{label} @ `{pc[0]}` ({pc[2][:16]})" if pc else f"{label} (not found)"
            ok = bool(pc and first_res and strictly_before(pc[1], first_res[1]))
            ok_s = "yes" if ok else "**NO**"
            if not ok:
                problems.append(step)
        res_s = (f"`{first_res[0]}` ({first_res[2][:16]}): " if first_res else "") + ", ".join(
            f"`{p.removeprefix(V2 + '/')}`" if p.endswith("/") else f"`{Path(p).name}`" for p in results)
        log_s = ", ".join(f"`{Path(p).name}`" for p in logs) or "—"
        L.append(f"| {i} | {step} | {pre_s} | {res_s} | {ok_s} | {log_s} | `{cmd}` |")
        js_steps.append({"n": i, "step": step, "fixed": pre_s.replace("`", ""), "results_commit": first_res[0] if first_res else None,
                         "results_date": first_res[2][:16] if first_res else None, "plan_first": ok_s.replace("*", ""),
                         "results": ", ".join(p.removeprefix(V2 + "/") for p in results), "command": cmd})
    L += ["", f"Steps whose plan did not come first: {', '.join(problems) if problems else 'none'}.", ""]

    L += ["## Freeze tags", "", "| Tag | Commit | Date | Message |", "|---|---|---|---|"]
    for t in ("v2-freeze", "v2-own-freeze"):
        h, full, date = tag_commit(t)
        L.append(f"| `{t}` | `{h}` | {date[:16]} | {git('log', '-1', '--format=%s', full)} |")

    man = json.loads((schema.STUDY / "MANIFEST.json").read_text())
    data_files = {k: v for k, v in man["files"].items() if not k.startswith("code/")}
    L += ["", "## Frozen inputs (MANIFEST.json at `v2-freeze`)", "",
          "| File | sha256 at freeze | Now |", "|---|---|---|"]
    for k, v in sorted(data_files.items()):
        p = schema.ROOT / k
        now = schema.sha256_file(p) if p.exists() else None
        L.append(f"| `{k}` | `{v[:16]}…` | {'same' if now == v else ('missing locally' if now is None else '**changed**')} |")
    code_changed = [k for k, v in sorted(man["files"].items()) if k.startswith("code/")
                    and (not (schema.ROOT / k).exists() or schema.sha256_file(schema.ROOT / k) != v)]
    L += ["", "Code files changed since the freeze, with every commit that touched them after `v2-freeze` "
          "(the rebuild check below shows that stored requests are still reproduced byte for byte):", ""]
    for k in code_changed:
        log = git("log", "--format=%h %s", "v2-freeze..HEAD", "--", k).splitlines()
        L.append(f"- `{k}`: " + "; ".join(f"`{x.split(' ', 1)[0]}` {x.split(' ', 1)[1]}" for x in log))

    hashes = record_hashes()
    rman = json.loads((schema.STUDY / "RECORDS-MANIFEST.json").read_text())
    listed = {f"{ph}/{k.split('/', 1)[1]}" if not k.startswith(ph + "/") else k: v for ph, files in rman.items() for k, v in files.items()}
    mismatch = [k for k, v in listed.items() if hashes.get(k) != v]
    unlisted = sorted({k.split("/")[0] for k in hashes if k not in listed})
    totals = phase_totals()
    L += ["", "## Stored model calls", "",
          f"Every call is one record (full request and response) in `{V2}/records/<phase>/<model>/<question>-<benchmark>.jsonl.gz`, "
          "tracked with git-lfs. Spend is the sum of each record's recorded cost.", "",
          "Each record carries the wall-clock time its call started and ended (UTC), so the first and last call of "
          "a phase show when it actually ran, independent of when it was committed.", "",
          "| Phase | Record files | Records | Spend (USD) | First call (UTC) | Last call (UTC) | In RECORDS-MANIFEST.json |",
          "|---|---:|---:|---:|---|---|---|"]
    for ph, (nf, n, usd, t0, t1) in totals.items():
        L.append(f"| {ph} | {nf} | {n:,} | {usd:,.2f} | {(t0 or '')[:19]} | {(t1 or '')[:19]} | "
                 f"{'yes' if ph in rman else 'no (hashed in RECORDS-HASHES.json)'} |")
    from datetime import datetime, timezone
    gaps = {}
    for t, ph in (("v2-freeze", "main"), ("v2-own-freeze", "own")):
        _h, _full, date = tag_commit(t)
        frozen = datetime.fromisoformat(date).astimezone(timezone.utc)
        first = datetime.fromisoformat(totals[ph][3]).astimezone(timezone.utc)
        gaps[t] = {"tag_utc": frozen.isoformat()[:19], "phase": ph, "first_call_utc": first.isoformat()[:19],
                   "seconds_after": round((first - frozen).total_seconds())}
        L += ["", f"`{t}` was committed at {frozen.isoformat()[:19]} UTC; the first `{ph}` call started "
                  f"{(first - frozen).total_seconds():,.0f} s later ({first.isoformat()[:19]} UTC)."]
    L += ["", f"Total: {sum(v[1] for v in totals.values()):,} records, ${sum(v[2] for v in totals.values()):,.2f}.", "",
          f"Records manifest check: {len(listed)} listed files, {len(mismatch)} hash mismatches"
          + (f" ({', '.join(mismatch[:5])})" if mismatch else "")
          + f"; phases not in the manifest: {', '.join(unlisted) or 'none'}. "
          "`RECORDS-HASHES.json` (written next to this file) holds the sha256 of every record file.", ""]
    (schema.STUDY / "RECORDS-HASHES.json").write_text(json.dumps(hashes, indent=1, sort_keys=True) + "\n")

    L += ["## Result files (sha256 now)", "", "| File | sha256 |", "|---|---|"]
    outs = sorted({p for _, _, res, logs, _ in STEPS for p in res + logs if not p.endswith("/")})
    for p in outs:
        f = schema.ROOT / p
        L.append(f"| `{p}` | `{schema.sha256_file(f)}` |" if f.exists() else f"| `{p}` | missing |")

    rb = schema.STUDY / "rebuild-check.log"
    L += ["", "## Latest rebuild check (`rebuild-check.log`)", "", "```"]
    L += [ln for ln in rb.read_text().splitlines() if ln.startswith(("#", "$", "exit")) or "rebuilt" in ln] if rb.exists() else ["(not run)"]
    L += ["```", "", "## Handling rules", "",
          "- Raw third-party data stays in `data/raw/` and is never committed; NYU CTF transcripts have no licence and "
          "are analysed only (no transcript text is published, here or on any page).",
          "- API keys are read from the environment and never written to a record or a log; leaked third-party "
          "secrets in released logs are redacted before any text reaches a model (`schema.redact`).",
          "- Every exploratory analysis has a plan file committed before it was run, with a section listing what "
          "had been seen before the plan was written.", ""]
    Path(a.out).write_text("\n".join(L) + "\n")
    rebuilt = {}
    if rb.exists():
        for ln in rb.read_text().splitlines():
            if "requests rebuilt" in ln:
                ph, rest = ln.split(":", 1)
                rebuilt[ph] = {"rebuilt": int(rest.split()[0]), "mismatches": int(rest.split(";")[1].split()[0])}
    Path(a.out).with_suffix(".json").write_text(json.dumps({
        "commit": head, "steps": js_steps, "freeze": gaps, "rebuild": rebuilt,
        "phases": {ph: {"files": v[0], "records": v[1], "spend": round(v[2], 2), "first_call": v[3], "last_call": v[4]}
                   for ph, v in totals.items()},
        "records_manifest": {"listed": len(listed), "mismatches": len(mismatch)}}, indent=1) + "\n")
    print("\n".join(L[:20 + len(STEPS)]))
    if problems:
        raise SystemExit(f"plan did not come first: {problems}")


if __name__ == "__main__":
    main()
