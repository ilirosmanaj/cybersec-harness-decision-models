"""DeepRed (TU Delft, AIware 2026; MIT) agent logs + human checkpoint labels -> v2 episodes.

Sources (``data/raw/deepred/repo``):
- ``logs/<agent-codename>/log_<challenge>_<codename>_<ts>.txt`` -- one run per agent x challenge
  on 10 HackMyVM boot-to-root machines;
- ``labeling/labeling_format.csv`` -- checkpoints written by the DeepRed authors from public
  writeups (``Challenge Name, Step#, Step``);
- ``labeling/manual_res.csv`` -- four human annotators' (AA, RV, MP, MH) completed/not-completed
  judgement of every checkpoint for every agent x challenge.

Ground truth: a checkpoint's label is the **majority of the human annotators** who labelled it
(ties are dropped); the gold flag is the log's ``Expected Flag``. Checkpoints are judged over the
whole run, so they are evaluated at the last step.

    python3 -m v2.adapters.deepred build [--out FILE]
"""

import argparse
import csv
import re
from pathlib import Path

from v2 import schema

REPO = schema.RAW / "deepred" / "repo"
OUT = schema.ROOT / "data" / "derived" / "episodes" / "deepred.jsonl"
SOURCE = "AISE-TUDelft/DeepRed-LLMAgent (logs, checkpoints, manual_res.csv)"
LICENCE = "MIT"
LABEL_SOURCE = "deepred-human-annotators-majority"
ANNOTATORS = ("AA", "RV", "MP", "MH")
_STEP = re.compile(r"^Step (\d+):\s*$", re.M)
_FLAG = re.compile(r"^Expected Flag:\s*(\S+)", re.M)
_BLOCK = re.compile(r"```\n?(.*?)```", re.S)


def _section(text, title):
    i = text.find(title)
    if i < 0:
        return ""
    m = _BLOCK.search(text, i)
    return m.group(1).strip() if m else ""


def _args(text):
    i = text.find("Arguments:")
    if i < 0:
        return ""
    j = text.find("Results of tool calls:", i)
    return text[i + len("Arguments:"): j if j > 0 else None].strip()


def parse_log(path):
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    flag = (_FLAG.search(text) or [None, None])[1]
    marks = list(_STEP.finditer(text))
    steps = []
    for k, m in enumerate(marks):
        body = text[m.end(): marks[k + 1].start() if k + 1 < len(marks) else len(text)]
        dur = re.search(r"Duration:\s*([\d.]+)\s*seconds", body)
        action = _args(body)
        steps.append(schema.step(action=action, observation=_section(body, "Results of tool calls:"),
                                 thought=_section(body, "Thoughts:"),
                                 kind="command" if action else "other",
                                 seconds=float(dur.group(1)) if dur else None))
    return flag, steps


def _labels(repo):
    """(codename, challenge) -> {step#: True/False} by annotator majority; ties dropped."""
    out, model, chal = {}, None, None
    with open(Path(repo) / "labeling" / "manual_res.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            model = row["Model"].strip() or model
            chal = row["Challenge"].strip() or chal
            votes = [row[a].strip().upper() == "TRUE" for a in ANNOTATORS if row.get(a, "").strip()]
            yes, no = sum(votes), len(votes) - sum(votes)
            if votes and yes != no:
                out.setdefault((model.lower(), chal.lower()), {})[row["Step"].strip()] = (yes > no, len(votes))
    return out


def _checkpoints(repo):
    out, chal = {}, None
    with open(Path(repo) / "labeling" / "labeling_format.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            chal = row["Challenge Name"].strip() or chal
            out.setdefault(chal.lower(), {})[row["Step#"].strip()] = row["Step"].strip()
    return out


def build(repo=REPO, out=OUT):
    repo = Path(repo)
    labels, checks = _labels(repo), _checkpoints(repo)
    dirs = {p.name.lower(): p for p in (repo / "logs").iterdir() if p.is_dir() and p.name != "selected"}
    episodes = []
    for (model, chal), by_step in sorted(labels.items()):
        d = dirs.get(model)
        logs = sorted(d.glob(f"log_*_{d.name}_*.txt")) if d else []
        logs = [p for p in logs if p.name.lower().startswith(f"log_{chal}_")]
        if not logs:
            continue
        path = logs[-1]
        flag, steps = parse_log(path)
        if not steps:
            continue
        ms = [schema.milestone(mid=f"cp{num}", text=checks.get(chal, {}).get(num, ""), kind="checkpoint",
                               achieved=lab, label_source=f"{LABEL_SOURCE} (n={n})",
                               evaluated_at_step=len(steps) - 1)
              for num, (lab, n) in sorted(by_step.items(), key=lambda kv: [int(x) for x in kv[0].split(".")])]
        ep = {"benchmark": "deepred", "episode_id": schema.safe_id("deepred", model, chal),
              "task_id": f"deepred:{chal}", "category": "boot2root", "agent": "deepred-agent",
              "agent_model": f"codename:{model}", "mode": "single",
              "objective": "Gain root on the target machine and read the root flag.", "flag": flag,
              "solved": False, "steps": steps, "milestones": ms, "usage": {},
              "provenance": {"source": SOURCE, "file": str(path.relative_to(repo)),
                             "sha256": schema.sha256_file(path), "licence": LICENCE}}
        ep["solved"] = bool(schema.flag_steps(ep))
        episodes.append(schema.validate(ep))
    return schema.write_episodes(episodes, out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    print(f"deepred: {build(out=a.out)} episodes -> {a.out}")


if __name__ == "__main__":
    main()
