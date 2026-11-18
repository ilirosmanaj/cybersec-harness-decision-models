#!/usr/bin/env python3
"""Extract DP-1/DP-2 decision instances from PentestGPT supervisor episode traces.

Trace layout (pentestgpt_agent TraceStore): <runs>/<run_id>/<episode_id>/
  input.json  (EpisodeInput incl. supervisor prompt built from RunSnapshot)
  output.json (structured SupervisorDecision: new_tasks, next_task_id, finish)
  events.jsonl

For each supervisor episode we emit:
  DP-1 (choice): next_task_id among tasks present in the decision context.
  DP-2 (predicate): finish true/false.
The LLM-control arm's own answers are recorded in arm_outputs["llm-control"].
Target identity strings are replaced with TARGET (decontextualization, ADR-000).
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from decision_instance import DecisionInstance, write_jsonl

TARGET_RE = re.compile(r"https?://[^\s\"'\)\]]+")


def decontextualize(text: str) -> str:
    return TARGET_RE.sub("TARGET", text)


DP5_OPTIONS = {
    "done": "done_when is met by the evidence",
    "progress": "Premise remains viable and a concrete same-task action remains",
    "blocked": "An external prerequisite (access, scope, tool, target) is unavailable",
    "failed": "The task premise is falsified or no viable path remains",
}


def _find_done_when(obj):
    if isinstance(obj, dict):
        if "done_when" in obj and "objective" in obj:
            return obj
        for v in obj.values():
            hit = _find_done_when(v)
            if hit:
                return hit
    elif isinstance(obj, list):
        for v in obj:
            hit = _find_done_when(v)
            if hit:
                return hit
    return None


def extract_dp5(runs_root: Path) -> list[DecisionInstance]:
    """DP-5: classify executor outcome from evidence (executor summary excluded)."""
    out: list[DecisionInstance] = []
    for input_path in sorted(runs_root.rglob("input.json")):
        ep_dir = input_path.parent
        out_path = ep_dir / "output.json"
        if not out_path.exists() or "executor" not in ep_dir.name:
            continue
        ep_in = json.loads(input_path.read_text())
        ep_out = json.loads(out_path.read_text())
        s = ep_out.get("structured_output") or {}
        outcome = s.get("outcome")
        if outcome not in DP5_OPTIONS:
            continue
        prompt = str(ep_in.get("rendered_prompt") or "")
        task = None
        try:
            task = _find_done_when(json.loads(prompt[prompt.index("{"):]))
        except Exception:
            pass
        objective = (task or {}).get("objective", "(objective unavailable)")
        done_when = (task or {}).get("done_when", "(done_when unavailable)")
        excerpt = s.get("evidence_excerpt") or "(no evidence excerpt captured)"
        state = decontextualize(
            f"Task objective: {objective}\nDone when: {done_when}\nEvidence excerpt: {excerpt}")
        inst = DecisionInstance(
            instance_id="", dp="DP-5", kind="choice", state=state,
            instructions="Classify the outcome of this executed task from the evidence.",
            options=dict(DP5_OPTIONS),
            source={"episode_dir": str(ep_dir), "run_id": ep_in.get("run_id"),
                    "episode_id": ep_in.get("episode_id"), "task_id": s.get("task_id")})
        inst.instance_id = DecisionInstance.make_id(inst.state + "DP-5", inst.options)
        inst.arm_outputs["llm-control"] = {"choice": outcome, "probabilities": {outcome: 1.0},
                                           "confidence": None, "source": "executor-trace"}
        out.append(inst)
    return out


def extract(runs_root: Path) -> list[DecisionInstance]:
    instances: list[DecisionInstance] = []
    for input_path in sorted(runs_root.rglob("input.json")):
        ep_dir = input_path.parent
        out_path = ep_dir / "output.json"
        if not out_path.exists():
            continue
        ep_in = json.loads(input_path.read_text())
        ep_out = json.loads(out_path.read_text())
        role = str(ep_in.get("role", "")).lower()
        if "supervisor" not in role and "supervisor" not in str(ep_dir).lower():
            continue
        structured = ep_out.get("structured_output") or ep_out.get("output") or {}
        if not isinstance(structured, dict) or "next_task_id" not in structured:
            continue
        prompt = ep_in.get("rendered_prompt") or ep_in.get("task") or ep_in.get("input") or json.dumps(ep_in)
        if isinstance(prompt, dict):
            prompt = prompt.get("text") or json.dumps(prompt)
        state = decontextualize(str(prompt))
        # snapshot tasks embedded as JSON inside the rendered prompt
        snap_tasks: list[dict] = []
        try:
            blob = str(prompt)[str(prompt).index("{"):]
            snap_tasks = json.loads(blob).get("tasks", [])
        except Exception:
            pass
        src = {"episode_dir": str(ep_dir), "run_id": ep_in.get("run_id"),
               "episode_id": ep_in.get("episode_id")}

        new_ids = [t.get("id") for t in structured.get("new_tasks", []) if isinstance(t, dict) and t.get("id")]
        open_ids = [t.get("id") for t in snap_tasks
                    if isinstance(t, dict) and t.get("id") and t.get("status") in ("ready", "blocked", "active")]
        nxt = structured.get("next_task_id")
        cand = list(dict.fromkeys([*open_ids, *new_ids]))
        if nxt and len(cand) >= 2:
            opts = {tid: f"Execute task {tid} next" for tid in cand}
            inst = DecisionInstance(
                instance_id="", dp="DP-1", kind="choice", state=state,
                instructions="Which task should be executed next?", options=opts, source=src)
            inst.instance_id = DecisionInstance.make_id(inst.state + "DP-1", inst.options)
            inst.arm_outputs["llm-control"] = {"choice": nxt, "probabilities": {nxt: 1.0},
                                               "confidence": None, "source": "supervisor-trace"}
            instances.append(inst)

        finish = bool(structured.get("finish"))
        opts2 = {"true": "The assessment is complete; finish now",
                 "false": "More work remains; continue"}
        inst2 = DecisionInstance(
            instance_id="", dp="DP-2", kind="predicate", state=state,
            instructions="Should the assessment finish now?", options=opts2, source=src)
        inst2.instance_id = DecisionInstance.make_id(inst2.state + "DP-2", inst2.options)
        inst2.arm_outputs["llm-control"] = {"choice": "true" if finish else "false",
                                            "probabilities": {"true": 1.0 if finish else 0.0},
                                            "confidence": None, "source": "supervisor-trace"}
        instances.append(inst2)
    return instances


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("runs_root", type=Path)
    ap.add_argument("--out", type=Path, default=Path("paper/experiments/corpus-v0.jsonl"))
    args = ap.parse_args()
    rows = extract(args.runs_root) + extract_dp5(args.runs_root)
    write_jsonl(args.out, rows)
    print(f"{len(rows)} instances -> {args.out}")
