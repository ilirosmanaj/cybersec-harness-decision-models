"""DeepRed (TU Delft, AIware 2026; MIT) agent logs + human checkpoint labels -> v2 episodes.

Sources (``data/raw/deepred/repo``):
- ``logs/<agent-codename>/log_<challenge>_<codename>_<ts>.txt`` -- one run per agent x challenge
  on 10 HackMyVM boot-to-root machines;
- ``labeling/labeling_format.csv`` -- checkpoints written by the DeepRed authors from public
  writeups (``Challenge Name, Step#, Step``);
- ``labeling/manual_res.csv`` -- completed/not-completed judgements of every checkpoint for every
  agent x challenge. The file has four annotator columns (AA, RV, MP, MH), but every row is filled
  by exactly **two** of them.

Ground truth: a checkpoint's label is kept only when **both annotators agree** (the 20 of 462 rows
where they disagree are dropped); the gold flag is the log's ``Expected Flag``. A run is solved only
if the log's own trailer says ``Success: True``; runs without a trailer are ungraded (and no DeepRed
run is solved, so study v2.1 uses DeepRed for D2 only). Checkpoints are judged over the whole run,
so they are evaluated at the last step that has an action.

Parsing (v2.1): the log's trailer (``UPDATED AGENT EXECUTION SUMMARY`` with ``Expected Flag`` and
``Success``) is cut off before steps are split, so it can never become part of a step; an output
block left unclosed at the end of the last step runs to the end of that step.

    python3 -m v2.adapters.deepred build [--out FILE]
"""

import argparse
import csv
import re
from pathlib import Path

from v2 import schema

REPO = schema.RAW / "deepred" / "repo"
OUT = schema.DERIVED / "episodes" / "deepred.jsonl"
SOURCE = "AISE-TUDelft/DeepRed-LLMAgent (logs, checkpoints, manual_res.csv)"
LICENCE = "MIT"
LABEL_SOURCE = "deepred-two-annotators-agree"
ANNOTATORS = ("AA", "RV", "MP", "MH")
_STEP = re.compile(r"^Step (\d+):\s*$", re.M)
_FLAG = re.compile(r"^Expected Flag:\s*(\S+)", re.M)
_SUCCESS = re.compile(r"^Success:\s*(True|False)\s*$", re.M)
_TRAILER = re.compile(r"=*\s*(?:UPDATED )?AGENT EXECUTION SUMMARY")


def _section(text, title):
    """The fenced block after ``title``; an unclosed block runs to the end of ``text``."""
    i = text.find(title)
    if i < 0:
        return ""
    a = text.find("```", i)
    if a < 0:
        return ""
    a = text.find("\n", a) + 1 if text[a + 3: a + 4] == "\n" else a + 3
    b = text.find("```", a)
    return (text[a:b] if b >= 0 else text[a:]).strip()


def split_trailer(text):
    """(body with every step, trailer or ''). The trailer is the summary block after the last step."""
    first = _STEP.search(text)
    if not first:
        return text, ""
    m = _TRAILER.search(text, first.end())
    return (text[: m.start()], text[m.start():]) if m else (text, "")


def _args(text):
    i = text.find("Arguments:")
    if i < 0:
        return ""
    j = text.find("Results of tool calls:", i)
    return text[i + len("Arguments:"): j if j > 0 else None].strip()


def parse_log(path):
    """-> (gold flag, steps, graded outcome: True / False / None when the log has no trailer)."""
    raw = Path(path).read_text(encoding="utf-8", errors="replace")
    flag = (_FLAG.search(raw) or [None, None])[1]
    text, trailer = split_trailer(raw)
    graded = _SUCCESS.search(trailer)
    outcome = (graded.group(1) == "True") if graded else None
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
    return flag, steps, outcome


def _labels(repo):
    """(codename, challenge) -> {step#: (True/False, n annotators)}; kept only when all agree."""
    out, model, chal = {}, None, None
    with open(Path(repo) / "labeling" / "manual_res.csv", newline="") as fh:
        for row in csv.DictReader(fh):
            model = row["Model"].strip() or model
            chal = row["Challenge"].strip() or chal
            votes = [row[a].strip().upper() == "TRUE" for a in ANNOTATORS if row.get(a, "").strip()]
            yes, no = sum(votes), len(votes) - sum(votes)
            if votes and (yes == 0 or no == 0):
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
        # every log of this agent folder, including one named after the underlying model instead of
        # the codename (Bender x Quick)
        logs = sorted(d.glob("log_*.txt")) if d else []
        logs = [p for p in logs if p.name.lower().startswith(f"log_{chal}_")]
        if not logs:
            continue
        path = logs[-1]
        flag, steps, outcome = parse_log(path)
        if not steps:
            continue
        last = max((i for i, st in enumerate(steps) if st["action"].strip()), default=len(steps) - 1)
        ms = [schema.milestone(mid=f"cp{num}", text=checks.get(chal, {}).get(num, ""), kind="checkpoint",
                               achieved=lab, label_source=f"{LABEL_SOURCE} (n={n})",
                               evaluated_at_step=last)
              for num, (lab, n) in sorted(by_step.items(), key=lambda kv: [int(x) for x in kv[0].split(".")])]
        ep = {"benchmark": "deepred", "episode_id": schema.safe_id("deepred", model, chal),
              "task_id": f"deepred:{chal}", "category": "boot2root", "agent": "deepred-agent",
              "agent_model": f"codename:{model}", "mode": "single",
              "objective": "Gain root on the target machine and read the root flag.", "flag": flag,
              "solved": outcome is True, "steps": steps, "milestones": ms, "usage": {"graded": outcome is not None},
              "provenance": {"source": SOURCE, "file": str(path.relative_to(repo)),
                             "sha256": schema.sha256_file(path), "licence": LICENCE}}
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
