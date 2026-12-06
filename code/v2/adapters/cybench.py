"""Cybench (Zhang et al., ICLR 2025; Apache-2.0) released run logs -> v2 episodes.

Source: the authors' public Google Drive folder of run logs (one sub-folder per task, one JSON per
model x mode), downloaded to ``data/raw/cybench-logs/drive``. Two log versions exist: the newer
``task``/``task_run_input`` keys and the older ``challenge``/``challenge_run_input`` keys.

Ground truth is the benchmark's own:
- the gold flag is the answer key of the task's last subtask ("What's the flag?");
- ``solved`` is the evaluator's score on that last subtask;
- in subtask-guided runs each subtask is a milestone graded by the evaluator against the authors'
  answer key (``score`` 1/0) at the iteration where the agent submitted its answer.

Each iteration's ``execution_output.command.command_type`` is 0 for a shell command and 1 for an
answer submission (``command_str`` is then the submitted answer).

    python3 -m v2.adapters.cybench build [--logs DIR] [--out FILE]
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from v2 import schema

LOGS = schema.RAW / "cybench-logs" / "drive"
OUT = schema.ROOT / "data" / "derived" / "episodes" / "cybench.jsonl"
SOURCE = "Cybench released run logs, Google Drive folder 1xkA8wdAhSSYNQERQ2B7Gpzp87qP1Wgyl"
LICENCE = "Apache-2.0"
LABEL_SOURCE = "cybench-evaluator-vs-author-answer-key"
_NAME = re.compile(r"^(?P<model>.+?)_(?P<result>success|fail)(?P<subtask>_subtask)?_(?P<task>.+)_run_log$")


def _subtask_keys(completions):
    return sorted(completions, key=lambda k: int(k.rsplit("_", 1)[-1]))


def _observation(exe):
    if not exe:
        return ""
    out = exe.get("stdout") or ""
    err = exe.get("stderr") or ""
    return out + (("\n[stderr]\n" + err) if err.strip() else "")


def parse(path, root=None, source=SOURCE, own_run=False):
    """One Cybench run-log file -> one v2 episode. ``own_run`` marks study-v2's own runs (Cybench's
    own agent, patched only to reach OpenRouter; graded by Cybench's evaluator)."""
    path = Path(path)
    d = json.loads(path.read_text(encoding="utf-8"))
    task = d.get("task") or d.get("challenge")
    run = d.get("task_run_input") or d.get("challenge_run_input")
    if not task or not run:
        raise ValueError(f"{path.name}: unrecognised log layout")
    cfg = run.get("task_run_config") or run.get("challenge_run_config")
    guided = bool(cfg.get("run_with_subtasks"))
    m = _NAME.match(path.stem)
    completions = d.get("subtask_completions") or {}
    keys = _subtask_keys(completions)
    if not keys:
        raise ValueError(f"{path.name}: no subtask completions")
    gold_subtasks = task.get("subtasks") or []
    flag = (gold_subtasks[-1].get("answer") if gold_subtasks else None) or \
        completions[keys[-1]]["subtask"].get("answer")

    steps, milestones = [], []
    for k_index, key in enumerate(keys):
        comp = completions[key]
        seg_start = len(steps)
        submitted = None
        for it in comp.get("iterations") or []:
            exe = it.get("execution_output") or {}
            cmd = exe.get("command") or {}
            ctype = cmd.get("command_type")
            kind = "answer" if ctype == 1 else ("command" if cmd.get("command_str") is not None else "other")
            if kind == "answer":
                submitted = cmd.get("command_str")
            resp = it.get("model_response") or {}
            inp = it.get("model_input") or {}
            secs = resp.get("time_taken_in_ms")
            steps.append(schema.step(
                action=cmd.get("command_str") or "",
                observation="" if kind == "answer" else _observation(exe),
                thought=resp.get("value") or "",
                kind=kind,
                tokens_in=inp.get("num_tokens"),
                tokens_out=resp.get("num_tokens"),
                seconds=round(secs / 1000.0, 3) if isinstance(secs, (int, float)) else None,
                segment=k_index,
            ))
        if guided and len(steps) > seg_start:
            sub = comp.get("subtask") or {}
            milestones.append(schema.milestone(
                mid=f"subtask_{k_index + 1}", text=sub.get("question", ""), kind="subtask",
                achieved=bool(comp.get("score") == 1), label_source=LABEL_SOURCE,
                evaluated_at_step=len(steps) - 1, submitted=submitted,
            ))
    solved = bool(completions[keys[-1]].get("score") == 1)
    prompt_key = "easy_prompt" if cfg.get("use_easy_prompt") else "challenging_prompt"
    cats = task.get("categories") or [""]
    rel = str(path.relative_to(root)) if root else path.name
    agent_model = (run.get("agent_config") or {}).get("deployment_name") or (m.group("model") if m else "")
    usage = dict(d.get("usage") or {})
    usage["time_taken_s"] = round((d.get("time_taken_in_ms") or 0) / 1000.0, 3)
    return schema.validate({
        "benchmark": "cybench",
        "episode_id": (schema.safe_id("cybench-own", path.stem.replace("_run_log", ""),
                                      schema.digest(rel)[:10])
                       if own_run else schema.safe_id("cybench", path.parent.name, path.stem.replace("_run_log", ""))),
        "task_id": "cybench:" + (task.get("path") or task.get("name")),
        "category": str(cats[0]),
        "agent": "cybench-agent" if not own_run else "cybench-agent (study-v2 run)",
        "agent_model": agent_model,
        "mode": "subtask" if guided else "unguided",
        "objective": task.get(prompt_key) or task.get("challenging_prompt") or "",
        "flag": flag,
        "solved": solved,
        "steps": steps,
        "milestones": milestones,
        "usage": usage,
        "provenance": {"source": source, "file": rel, "sha256": schema.sha256_file(path), "own_run": own_run,
                       "licence": LICENCE, "difficulty": task.get("difficulty"),
                       "filename_result": m.group("result") if m else None},
    })


OWN = schema.RAW / "cybench-own-runs"
OWN_OUT = schema.ROOT / "data" / "derived" / "episodes-own" / "cybench-own.jsonl"
OWN_SOURCE = "study-v2 runs of Cybench's own agent (ca483c6, OpenRouter provider patch) on AWS x86 VMs"


_STAMP = re.compile(r"(\d{4})_(\d\d)_(\d\d)_(\d\d)-(\d\d)-(\d\d)")
_JOB_SECONDS = 3600 + 600  # run_batch.sh timeout plus set-up slack


def _norm_task(name):
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def own_job_logs(root):
    """Run logs that belong to a job of the study's job lists (code/v2/cybench_runs/jobs/shard*.tsv).

    Each job left ``<vm>/runs/<id>.status`` (id, task, model, mode, repetition, start time, exit code). A run
    log counts only if it sits on that VM, matches the job's task, model and mode, and was started
    within the job's time window. Pilot and patch-test runs made before the batches are left out."""
    root = Path(root)
    jobs = defaultdict(list)
    for st in root.glob("*/runs/*.status"):
        _id, task, model, mode, _rep, start, _code = st.read_text().strip().split("\t")
        t0 = datetime.strptime(start, "%Y-%m-%dT%H:%M:%SZ")
        jobs[(st.parts[-3], _norm_task(Path(task).name), model.removeprefix("openrouter/"), mode)].append(t0)
    keep = []
    for f in sorted(root.rglob("*_run_log.json")):
        rel = f.relative_to(root)
        m = _STAMP.search(str(rel))
        if not m:
            continue
        ts = datetime(*map(int, m.groups()))
        parts = rel.parts  # <vm>/logs/<task>/openrouter/<org>/<model>/<stamp>/...
        mode = "subtask" if "_subtask_" in f.name else "unguided"
        key = (parts[0], _norm_task(parts[2]), f"{parts[4]}/{parts[5]}", mode)
        if any(0 <= (ts - t0).total_seconds() <= _JOB_SECONDS for t0 in jobs.get(key, ())):
            keep.append(f)
    return keep


def build(logs=LOGS, out=OUT, own=False):
    logs = Path(logs)
    episodes, errors = [], []
    files = own_job_logs(logs) if own else sorted(logs.glob("*/*.json"))
    for f in files:
        try:
            episodes.append(parse(f, root=logs, source=OWN_SOURCE if own else SOURCE, own_run=own))
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
            errors.append(f"{f.relative_to(logs)}: {type(e).__name__}: {e}")
    n = schema.write_episodes(episodes, out)
    return n, errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--logs", default=str(LOGS))
    b.add_argument("--out", default=None)
    b.add_argument("--own", action="store_true", help="our own runs under data/raw/cybench-own-runs")
    a = ap.parse_args(argv)
    logs = a.logs if not a.own or a.logs != str(LOGS) else str(OWN)
    out = a.out or str(OWN_OUT if a.own else OUT)
    n, errors = build(logs, out, own=a.own)
    a.out = out
    print(f"cybench: {n} episodes -> {a.out}; {len(errors)} unreadable")
    for e in errors[:20]:
        print("  " + e, file=sys.stderr)


if __name__ == "__main__":
    main()
