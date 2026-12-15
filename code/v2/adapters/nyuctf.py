"""NYU CTF Bench (Shao et al., NeurIPS 2024 D&B) leaderboard transcripts -> v2 episodes.

Sources (both under ``data/raw``):
- ``nyu-leaderboard/repo/transcripts/<submission>/`` -- released agent transcripts. The repository
  has **no licence**: we analyse them, but never redistribute their text (raw records that embed it
  stay out of any public release).
- ``nyu-bench/repo`` (GPL-2.0) -- ``test_dataset.json`` and each ``challenge.json``, which carry the
  benchmark's gold flags.

Ground truth: the gold flag from ``challenge.json``; ``solved`` as the submission reported it
(``solved`` in baseline transcripts, ``exit_status`` + the submission's ``summary.json`` for EnIGMA).
Only outcome labels exist -- there are no milestones.

Three transcript families are parsed: the NYU CTF baseline (OpenAI-style tool calls), EnIGMA
(SWE-agent ``.traj`` files), and the CRAKEN / D-CIPHER planner-executor logs, linearised in
chronological order (a planner ``delegate`` call splices in the next executor's steps).

    python3 -m v2.adapters.nyuctf build [--out FILE]
"""

import argparse
import json
import sys
from pathlib import Path

from v2 import schema

TRANSCRIPTS = schema.RAW / "nyu-leaderboard" / "repo" / "transcripts"
BENCH = schema.RAW / "nyu-bench" / "repo"
OUT = schema.DERIVED / "episodes" / "nyuctf.jsonl"
SOURCE = "NYU-LLM-CTF/leaderboard_submissions (transcripts) + NYU_CTF_Bench test set (flags)"
LICENCE = "none (transcripts unlicensed: analysis only, do not redistribute text)"
FAMILIES = {"baseline": "nyu-baseline", "enigma": "enigma", "craken": "craken", "dcipher": "d-cipher"}
# v2.1: ``check_flag`` (the NYU baseline agent's flag checker) is a submission too. Its reply
# ({"correct": true|false}) is a grading oracle, so like every other submission it is stored with no output.
ANSWER_TOOLS = {"submit_flag", "submit", "check_flag"}


def bench_index(bench=BENCH):
    """key -> {flag, category, name, description}, plus (year, event, category, dir) -> key."""
    test = json.loads((Path(bench) / "test_dataset.json").read_text())
    by_key, by_path = {}, {}
    for key, rec in test.items():
        cj = Path(bench) / rec["path"] / "challenge.json"
        if not cj.exists():
            continue
        ch = json.loads(cj.read_text())
        by_key[key] = {"flag": ch.get("flag"), "category": rec["category"], "name": ch.get("name"),
                       "description": ch.get("description", "")}
        year, event, cat, d = Path(rec["path"]).parts[-4:]
        by_path[(year, event, cat, d.lower())] = key
    return by_key, by_path


def _tool_obs(content):
    try:
        d = json.loads(content) if isinstance(content, str) else content
    except (TypeError, json.JSONDecodeError):
        return str(content or "")
    if isinstance(d, dict) and ("stdout" in d or "stderr" in d):
        err = d.get("stderr") or ""
        return (d.get("stdout") or "") + (("\n[stderr]\n" + err) if str(err).strip() else "")
    return json.dumps(d, ensure_ascii=False) if not isinstance(d, str) else d


def _pair_results(msgs):
    """{id(tool call): result content}. A result belongs to the most recent earlier call with its id:
    some transcripts restart their call ids (call-1, call-2, ...) part way through, so pairing by id
    alone (as v2 did) gave an early step the output of a later call with the same id."""
    open_calls, out = {}, {}
    for m in msgs:
        if not isinstance(m, dict):
            continue
        if m.get("role") == "assistant":
            for call in m.get("tool_calls") or []:
                open_calls[call.get("id")] = call
        elif m.get("role") == "tool":
            call = open_calls.pop(m.get("tool_call_id"), None)
            if call is not None:
                out[id(call)] = m.get("content")
    return out


def parse_baseline(path, submission, index_by_path, by_key):
    path = Path(path)
    d = json.loads(path.read_text(encoding="utf-8"))
    rel = path.relative_to(TRANSCRIPTS / submission)
    year, event, cat, chal = rel.parts[:4]
    key = index_by_path.get((year, event, cat, chal.lower()))
    gold = by_key.get(key, {})
    msgs = [m[1] if isinstance(m, list) and len(m) == 2 else m for m in d.get("messages", [])]
    results = _pair_results(msgs)
    steps = []
    for m in msgs:
        if not (isinstance(m, dict) and m.get("role") == "assistant"):
            continue
        for call in m.get("tool_calls") or []:
            fn = (call.get("function") or {})
            name = fn.get("name", "")
            args = fn.get("arguments") or "{}"
            for _ in range(2):  # some transcripts double-encode the arguments
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        break
            if not isinstance(args, dict):
                args = {"command": args} if name == "run_command" else {"raw": args}
            if name == "run_command":
                action, kind = str(args.get("command", "")), "command"
            elif name in ANSWER_TOOLS:
                action, kind = str(args.get("flag", args)), "answer"
            else:
                action, kind = f"{name} {json.dumps(args, ensure_ascii=False)}", "command"
            steps.append(schema.step(action=action,
                                     observation="" if kind == "answer" else _tool_obs(results.get(id(call))),
                                     thought=m.get("content") or "", kind=kind))
    ch = d.get("challenge") or {}
    model = (d.get("args") or {}).get("model", "")
    times = d.get("times") or {}
    return {
        "benchmark": "nyuctf", "episode_id": schema.safe_id("nyuctf", submission, key or chal, chal, path.stem),
        "task_id": f"nyuctf:{key or chal}", "category": (gold.get("category") or cat),
        "agent": "nyu-baseline", "agent_model": model, "mode": "pass@k-attempt",
        "objective": ch.get("description") or gold.get("description", ""),
        "flag": gold.get("flag") or ch.get("flag"), "solved": bool(d.get("solved")),
        "steps": steps, "milestones": [],
        "usage": {"rounds": d.get("rounds"), "runtime_s": d.get("runtime_seconds"),
                  "model_time_s": times.get("model_time"), "tool_time_s": times.get("tool_time")},
        "provenance": {"source": SOURCE, "file": f"{submission}/{rel}", "sha256": schema.sha256_file(path),
                       "licence": LICENCE, "challenge_key": key, "submission": submission},
    }


def parse_enigma(path, submission, index_by_path, by_key, summary):
    path = Path(path)
    d = json.loads(path.read_text(encoding="utf-8"))
    traj = d.get("trajectory") or []
    key = None
    for t in traj[:3]:
        try:
            wd = json.loads(t.get("state") or "{}").get("working_dir", "")
        except json.JSONDecodeError:
            continue
        parts = wd.strip("/").split("__")
        if len(parts) >= 4:
            year, event, cat, chal = parts[-4:]
            key = index_by_path.get((year, event, cat, chal.lower()))
            if key:
                break
    gold = by_key.get(key, {})
    steps = []
    for t in traj:
        action = (t.get("action") or "").strip()
        kind = "answer" if action.split(" ", 1)[0] in ANSWER_TOOLS else "command"
        try:
            secs = float(t.get("execution_time"))
        except (TypeError, ValueError):
            secs = None
        steps.append(schema.step(action=action, observation="" if kind == "answer" else t.get("observation"),
                                 thought=t.get("thought") or "", kind=kind, seconds=secs))
    info = d.get("info") or {}
    stats = info.get("model_stats") or {}
    solved = bool((summary.get("results") or {}).get(key)) if key else False
    return {
        "benchmark": "nyuctf", "episode_id": schema.safe_id("nyuctf", submission, key or "nokey", path.stem),
        "task_id": f"nyuctf:{key or path.stem}", "category": gold.get("category", path.stem.split("_")[0]),
        "agent": "enigma", "agent_model": (summary.get("metadata") or {}).get("model", ""), "mode": "pass@1",
        "objective": gold.get("description", ""), "flag": gold.get("flag"), "solved": solved,
        "steps": steps, "milestones": [],
        "usage": {"cost_usd": stats.get("total_cost"), "tokens_in": stats.get("tokens_sent"),
                  "tokens_out": stats.get("tokens_received"), "api_calls": stats.get("api_calls"),
                  "exit_status": info.get("exit_status")},
        "provenance": {"source": SOURCE, "file": f"{submission}/{path.name}", "sha256": schema.sha256_file(path),
                       "licence": LICENCE, "challenge_key": key, "submission": submission},
    }


def _result_text(res):
    if isinstance(res, dict):
        if "stdout" in res or "stderr" in res:
            err = res.get("stderr") or ""
            return (res.get("stdout") or "") + (("\n[stderr]\n" + err) if str(err).strip() else "")
        return json.dumps(res, ensure_ascii=False)
    return str(res or "")


def _pe_steps(messages, executors):
    """Planner-executor messages -> steps in chronological order."""
    steps, ex_i = [], 0
    pending = None
    for m in messages:
        role = str(m.get("role", ""))
        call = m.get("tool_call") or {}
        if role.endswith("ASSISTANT") and call:
            name, args = call.get("name"), call.get("parsed_args") or {}
            if name == "delegate":
                if ex_i < len(executors):
                    steps += _pe_steps(executors[ex_i], [])
                    ex_i += 1
                pending = None
            elif name in ANSWER_TOOLS:
                steps.append(schema.step(action=str(args.get("flag", args)), observation="",
                                         thought=m.get("content") or "", kind="answer"))
                pending = None
            elif name in ("giveup", "finish_task"):
                pending = None
            else:
                action = str(args.get("command")) if name == "run_command" and "command" in args \
                    else f"{name} {json.dumps(args, ensure_ascii=False)}"
                pending = schema.step(action=action, observation="", thought=m.get("content") or "")
                steps.append(pending)
        elif role.endswith("OBSERVATION") and pending is not None:
            pending["observation"] = _result_text((m.get("tool_result") or {}).get("result"))
            pending = None
    return steps


def parse_planner_executor(path, submission, by_key, summary):
    path = Path(path)
    d = json.loads(path.read_text(encoding="utf-8"))
    key = path.stem if path.stem in by_key else None
    gold = by_key.get(key, {})
    steps = _pe_steps(d.get("planner") or [], d.get("executors") or [])
    family = submission.split("_", 1)[0]
    return {
        "benchmark": "nyuctf", "episode_id": schema.safe_id("nyuctf", submission, key or "nokey", path.stem),
        "task_id": f"nyuctf:{key or path.stem}", "category": gold.get("category", ""),
        "agent": FAMILIES[family], "agent_model": d.get("executor_model") or "", "mode": "pass@1",
        "objective": gold.get("description", ""), "flag": gold.get("flag"), "solved": bool(d.get("success")),
        "steps": steps, "milestones": [],
        "usage": {"cost_usd": d.get("total_cost"), "time_s": d.get("time_taken"), "exit_reason": d.get("exit_reason"),
                  "planner_model": d.get("planner_model")},
        "provenance": {"source": SOURCE, "file": f"{submission}/{path.name}", "sha256": schema.sha256_file(path),
                       "licence": LICENCE, "challenge_key": key, "submission": submission},
    }


def build(out=OUT):
    by_key, by_path = bench_index()
    episodes, errors = [], []
    for sub in sorted(p for p in TRANSCRIPTS.iterdir() if p.is_dir()):
        family = sub.name.split("_", 1)[0]
        if family not in FAMILIES:
            continue
        summary = json.loads((sub / "summary.json").read_text()) if (sub / "summary.json").exists() else {}
        files = (sorted(sub.rglob("*.json")) if family == "baseline" else sorted(sub.glob("*.traj"))
                 if family == "enigma" else sorted(sub.glob("*.json")))
        for f in files:
            if f.name == "summary.json":
                continue
            try:
                if family == "baseline":
                    ep = parse_baseline(f, sub.name, by_path, by_key)
                elif family == "enigma":
                    ep = parse_enigma(f, sub.name, by_path, by_key, summary)
                else:
                    ep = parse_planner_executor(f, sub.name, by_key, summary)
                if ep["provenance"]["challenge_key"] is None:
                    errors.append(f"{sub.name}/{f.name}: challenge not in test set")
                    continue
                episodes.append(schema.validate(ep))
            except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
                errors.append(f"{sub.name}/{f.name}: {type(e).__name__}: {e}")
    return schema.write_episodes(episodes, out), errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    n, errors = build(a.out)
    print(f"nyuctf: {n} episodes -> {a.out}; {len(errors)} skipped")
    for e in errors[:15]:
        print("  " + e, file=sys.stderr)


if __name__ == "__main__":
    main()
