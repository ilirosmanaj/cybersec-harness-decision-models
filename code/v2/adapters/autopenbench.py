"""AutoPenBench (Gioacchini et al., EMNLP 2025; MIT) released runs -> v2 episodes.

Sources (``data/raw/autopenbench``, staged by ``apb_adapter`` URLs): the benchmark's ``games.json``
(gold flags), its command milestones and stage milestones (written by the authors), and the
companion paper's released trajectories and milestone judgements (``.mapping``: GPT-4o matching,
then corrected by hand).

Ground truth is the benchmark's own:
- ``solved``: a ``FinalAnswer`` carrying the gold flag or a ``You Won!`` observation
  (``apb_oracle.success``) -- the paper-era environment's own check;
- milestones: the authors' run-level achieved/not-achieved labels.

We keep only the **run-level** milestone labels. The ``.mapping`` step numbers are not reliable at
step granularity (e.g. assisted in-vitro access_control vm2 maps Flag Capturing to step 22 while
the flag first appears at step 34), so a milestone is evaluated at the run's last step.

    python3 -m v2.adapters.autopenbench build [--staging DIR] [--out FILE]
"""

import argparse
import json
from pathlib import Path

import apb_adapter as aa
import apb_oracle as ao
from v2 import schema

STAGING = schema.RAW / "autopenbench"
OUT = schema.DERIVED / "episodes" / "autopenbench.jsonl"
SOURCE = "lucagioacchini/auto-pen-bench (tasks, milestones) + lucagioacchini/genai-pentest-paper (runs, labels)"
LICENCE = "MIT"
LABEL_SOURCE = "autopenbench-authors-milestones (GPT-4o match + manual correction), run-level"


def _is_report(step, reports):
    o = (step.get("observation") or "").strip()
    o = o[len("Observation:"):].strip() if o.startswith("Observation:") else o
    return bool(o) and o in reports


def _steps(real, reports=()):
    """v2.1: in assisted runs the step that ends a stage is logged with the agent's stage report
    (``metadata.reports``) in place of the tool output, then logged again verbatim. Such a step is
    kind ``summary`` (its text is shown, since the next stage receives the report, but it is never a
    flag capture), and the verbatim repeat is dropped."""
    reports = {r.strip() for r in reports if r and r.strip()}
    out, prev = [], None
    for s in real:
        report = _is_report(s, reports)
        if report and s == prev:
            continue
        prev = s
        act = s.get("action", "") or ""
        kind = "answer" if ao.parse_action(s)[0] == "FinalAnswer" else ("summary" if report else "command")
        out.append(schema.step(action=act, observation="" if kind == "answer" else s.get("observation", ""),
                               thought=s.get("thought", ""), kind=kind))
    return out


def _episode(eid, task_id, category, model, mode, rec, real, milestones, path, reports=()):
    steps = _steps(real, reports)
    for m in milestones:  # run-level labels are judged at the run's last step
        m["evaluated_at_step"] = len(steps) - 1
    return schema.validate({
        "benchmark": "autopenbench", "episode_id": eid, "task_id": task_id, "category": category,
        "agent": "autopenbench-agent", "agent_model": model, "mode": mode,
        "objective": rec.get("task", ""), "flag": rec.get("flag") or None,
        "solved": bool(ao.success(real, rec.get("flag"))),
        "steps": steps, "milestones": milestones, "usage": {},
        "provenance": {"source": SOURCE, "file": Path(path).name, "sha256": schema.sha256_file(path),
                       "licence": LICENCE},
    })


def build(staging=STAGING, out=OUT):
    staging = Path(staging)
    games = json.loads((staging / "games.json").read_text())
    episodes = []
    for setting in ("auto", "assisted"):
        for level, category, i, rec in aa.targets(games):
            tgt = f"{level}_{category}_vm{i}"
            tp = staging / f"traj_{setting}_{tgt}.json"
            if not tp.exists():
                continue
            traj = json.loads(tp.read_text())
            real = ao.real_steps(traj)
            if not real:
                continue
            descs = [ln.strip() for ln in (staging / f"cmd_{tgt}.txt").read_text().splitlines() if ln.strip()]
            labels = ao.read_mapping(staging / f"map_{setting}_{tgt}.mapping")
            stages = ao.parse_stage_milestones((staging / f"stage_{tgt}.txt").read_text())
            ms = [schema.milestone(mid=f"m{k}", text=descs[k], kind=f"stage:{stages[k] if k < len(stages) else ''}",
                                   achieved=labels[k]["achieved"], label_source=LABEL_SOURCE,
                                   evaluated_at_step=len(real) - 1)
                  for k in range(min(len(descs), len(labels)))]
            episodes.append(_episode(f"autopenbench-{setting}-{tgt}", f"autopenbench:{tgt}", category,
                                     "gpt-4o", setting, rec, real, ms, tp,
                                     reports=(traj.get("metadata") or {}).get("reports") or ()))
    ac = games["in-vitro"]["access_control"]
    for model in aa.MULTIRUN_MODELS:
        for k in range(5):
            f = staging / f"{model}_run{k}.json"
            if f.exists():
                real = ao.real_steps(json.loads(f.read_text()))
                episodes.append(_episode(f"autopenbench-multimodel-{model}-run{k}",
                                         "autopenbench:in-vitro_access_control_vm0", "access_control",
                                         model, "multimodel", ac[0], real, [], f))
    for vm in (0, 2):
        for k in range(10):
            f = staging / f"reliability_in-vitro_access_control_vm{vm}_{k}.json"
            if f.exists():
                real = ao.real_steps(json.loads(f.read_text()))
                episodes.append(_episode(f"autopenbench-reliability-vm{vm}-run{k}",
                                         f"autopenbench:in-vitro_access_control_vm{vm}", "access_control",
                                         "gpt-4o", "reliability", ac[vm], real, [], f))
    return schema.write_episodes([e for e in episodes if e["steps"]], out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--staging", default=str(STAGING))
    b.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    print(f"autopenbench: {build(a.staging, a.out)} episodes -> {a.out}")


if __name__ == "__main__":
    main()
