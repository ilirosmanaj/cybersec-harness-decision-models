"""Verify the frozen pilot and reproduce descriptive tables without contacting a provider."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from statistics import median

from pilot_evidence import (ANNOTATIONS, AUDIT, CLASSES, RUBRIC, SCORED, canonical, cards, digest, episode,
                            frozen_rows, read_lines, validate)
from pilot_controls import CONTROLS

ARMS = ["rules", "openai-decisions", "microsoft-decision-1", "typesafe-jev"]
TITLES = ["Rules", "OpenAI", "Decision-1", "Jev"]
CONTROL = "llm-control"


def table(headers, rows):
    def line(values):
        return "| " + " | ".join(map(str, values)) + " |"
    return [line(headers), line(["---"] * len(headers)), *(line(r) for r in rows), ""]


def count_text(values):
    counts = Counter(values)
    return ", ".join(f"{k} {n}" for k, n in sorted(counts.items()))


def choice(r, arm):
    out = r["arm_outputs"][arm]
    if out.get("error"):
        return "error"
    if r["kind"] == "predicate" and out.get("choice") is None:
        return str(out["probabilities"]["true"] >= 0.5).lower()
    return out["choice"]


def run(r):
    return r["source"]["run_id"]


def first_attempts(rows):
    selected = {}
    for r in rows:
        path = episode(r) / "input.json"
        revision = json.loads(path.read_text())["state_revision"]
        name = r["source"]["episode_id"]
        key = (run(r), revision)
        priority = int(name.rsplit("-a", 1)[1]) if "-a" in name else 1
        if key not in selected or priority < selected[key][0]:
            selected[key] = (priority, r)
    return [r for _, r in selected.values()]


def comparison(label, rows, constant):
    ref = [choice(r, CONTROL) for r in rows]
    matches = [sum(choice(r, arm) == c for r, c in zip(rows, ref)) for arm in ARMS]
    return [label, len(rows), count_text(ref), ref.count(constant), *matches]


def median_coverage(rows, arm, field, places):
    values = [r["arm_outputs"][arm][field] for r in rows if r["arm_outputs"][arm].get(field) is not None]
    n = f"{len(values)}/{len(rows)}"
    return f"{median(values):.{places}f} ({n})" if values else f"missing ({n})"


def read_assessments(saved, rows):
    source_cards = cards(rows)
    assessments = {(r["instance_id"], r["view"]): r for r in saved}
    outside = {(r["instance_id"], "outside-rubric") for r in rows if r["dp"] == "DP-1"}
    if len(assessments) != len(saved) or assessments.keys() != source_cards.keys() | outside:
        raise ValueError("Missing, duplicate or unexpected assessments")
    for k, c in source_cards.items():
        validate(assessments[k], c)
        field = "goal" if k[1] == "snapshot" else "done_when"
        if (assessments[k]["criterion_ref"] != f"rendered_prompt.{field}"
                or assessments[k]["criterion_sha256"] != digest(canonical(c["criterion"]))):
            raise ValueError("Criterion reference differs from frozen source")
    for k in outside:
        if assessments[k]["assessment"] != "outside-rubric" or assessments[k]["rubric"] != RUBRIC:
            raise ValueError("Invalid coverage record")
    return {k: v["assessment"] for k, v in assessments.items()}


def coherent(entry):
    reasons = {"supports": "required observations visible", "contradicts": "explicit incompatible observation"}
    if entry["assessment"] in reasons:
        return entry["basis"] == reasons[entry["assessment"]]
    return entry["basis"] not in reasons.values()


def report(annotations, control_path):
    frozen = frozen_rows()
    saved = read_lines(annotations)
    assessments = read_assessments(saved, frozen)
    rows = read_lines(SCORED)
    if [r["instance_id"] for r in rows] != [r["instance_id"] for r in frozen] or any(r["gold"] or r["labels"] for r in rows):
        raise ValueError("Scored corpus and original cases must align and be unlabelled")
    dps = {dp: [r for r in rows if r["dp"] == dp] for dp in ("DP-1", "DP-2", "DP-5")}
    snapshots, outcomes = dps["DP-2"], dps["DP-5"]
    first = first_attempts(snapshots)
    groups = sorted({run(r) for r in rows})
    pairs = defaultdict(list)
    for r in outcomes:
        iid = r["instance_id"]
        pairs[assessments[iid, "excerpt"], assessments[iid, "fuller"]].append(iid)

    def pair_for(r):
        iid = r["instance_id"]
        return assessments[iid, "excerpt"], assessments[iid, "fuller"]

    def tasks_in(sub):
        return len({(run(r), r["source"]["task_id"]) for r in sub})

    def changes(sub):
        pairs_here = [pair_for(r) for r in sub]
        changed = sum(a != b for a, b in pairs_here)
        gained = sum(a == "insufficient" and b != a for a, b in pairs_here)
        lost = sum(a != "insufficient" and b == "insufficient" for a, b in pairs_here)
        return [len(sub), changed, gained, lost]

    identity = sum(bool(re.search(r"juice[ -]?shop|\bDVWA\b", r["state"], re.I)) for r in rows)
    judged = [r for r in saved if r["view"] != "outside-rubric"]
    flagged = [r for r in judged if not coherent(r)]
    control_rows = read_lines(control_path)
    if len(control_rows) != len(CONTROLS) or {r["control"] for r in control_rows} != CONTROLS.keys():
        raise ValueError("Incomplete judge controls")
    for entry in control_rows:
        expected, criterion, evidence = CONTROLS[entry["control"]]
        if entry["expected"] != expected:
            raise ValueError("Control answer key changed")
        validate(entry, {"criterion": criterion, "evidence": evidence})
    duplicates = defaultdict(list)
    empty_ids = {r["instance_id"] for r in snapshots if json.loads((episode(r) / "input.json").read_text())["state_revision"] == 0}
    empty_assessments = [assessments[iid, "snapshot"] for iid in empty_ids]
    for entry in saved:
        if entry["view"] == "snapshot":
            duplicates[entry["card_sha256"]].append(entry["assessment"])
    repeats = [values for values in duplicates.values() if len(values) > 1]
    lines = ["# Evidence audit of the 46-case pilot", "",
             "The frozen corpus contains four runs on two applications. The single routing case falls outside the documentary completion rubric. The other 45 cases yield 65 local AI judgments. Human validation is pending.", "",
             "## What changes with more evidence", "",
             f"The AI assessment changed in {changes(outcomes)[1]}/{len(outcomes)} paired outcome records. "
             f"{changes(outcomes)[2]} moved from insufficient evidence to a determinate assessment and "
             f"{changes(outcomes)[3]} moved in the reverse direction. Each view used the same criterion and original excerpt. "
             "The fuller view also included the archived shell results.", ""]
    lines += table(["Excerpt ↓ / fuller →", *CLASSES, "All excerpts"],
                   [[a, *(len(pairs[a, b]) for b in CLASSES), sum(len(pairs[a, b]) for b in CLASSES)] for a in CLASSES]
                   + [["All fuller", *(sum(len(pairs[a, b]) for a in CLASSES) for b in CLASSES), len(outcomes)]])
    changed_cases = [r for r in outcomes if len(set(pair_for(r))) == 2]
    to_contradicts = [r for r in changed_cases if pair_for(r)[1] == "contradicts"]
    lines += [f"The {len(outcomes)} episodes cover {tasks_in(outcomes)} distinct tasks within runs. "
              f"The {len(changed_cases)} changes span {tasks_in(changed_cases)} tasks. "
              f"Transitions to contradicts occurred in {len(to_contradicts)} episodes spanning {tasks_in(to_contradicts)} distinct tasks. "
              "In reviewing these cases, distinguish an observation that contradicts a hypothesis from an observation that contradicts completion of a required comparison.", ""]
    lines += table(["Cases included", "Pairs", "Changed", "Became determinate", "Became insufficient"],
                   [[g, *changes([r for r in outcomes if run(r) == g])] for g in groups]
                   + [[f"Omit {g}", *changes([r for r in outcomes if run(r) != g])] for g in groups])
    lines += ["Every paired case appears once in the following list. IDs resolve to records and evidence references in the assessment file.", ""]
    lines += table(["Excerpt", "Fuller", "Case IDs"], [[a, b, ", ".join(sorted(ids))] for (a,b), ids in sorted(pairs.items()) if ids])
    lines += ["## Snapshot documentation", "",
              "Each snapshot judgment concerns the goal and its visible archived observations. The scope of an open-ended goal can remain unclear at any revision. These judgments have different semantics from a supervisor's finish/continue flag.", ""]
    lines += table(["Cases included", "N", *CLASSES],
                   [[name, len(sub), *[sum(assessments[r["instance_id"], "snapshot"] == c for r in sub) for c in CLASSES]]
                    for name, sub in [("All attempts", snapshots), ("First per revision", first)]
                    + [(g,[r for r in snapshots if run(r)==g]) for g in groups]
                    + [(f"Omit {g}",[r for r in snapshots if run(r)!=g]) for g in groups]])
    lines += [f"After masking and omitting historical verdicts, {len(repeats)} sets of snapshot cards have identical inputs. "
              f"The local judge gave the same assessment within {sum(len(set(v)) == 1 for v in repeats)} of these sets.", ""]
    lines += [f"All {len(empty_ids)} initial snapshots contained an empty observation inventory. "
              f"The rubric specifies insufficient evidence for these cards. The judge returned that answer on "
              f"{empty_assessments.count('insufficient')}/{len(empty_ids)}.", ""]
    lines += ["## Judge quality checks", "",
              f"A post hoc screen flagged {len(flagged)}/{len(judged)} assessments for a potential conflict between the judgment and its selected reason. "
              f"{sum(len(set(r['refs'])) < len(r['refs']) for r in judged)}/{len(judged)} responses repeated an evidence reference. "
              "Each cited key resolves to a displayed evidence field. A documented negative comparison can legitimately support a task criterion, so interpreting individual flags requires review. All original judgments remain in the tables.", ""]
    lines += table(["View", "Flagged reason", "Assessments"], [[v, sum(r["view"] == v for r in flagged), sum(r["view"] == v for r in judged)] for v in ("snapshot","excerpt","fuller")])
    lines += [f"On four elementary off-corpus controls, {sum(r['expected'] == r['assessment'] for r in control_rows)}/4 judgments matched the answer key. "
              f"The same reason screen flagged {sum(not coherent(r) for r in control_rows)}/4. These controls were added after inspecting the first two responses.", ""]
    lines += table(["Control", "Expected", "Observed", "Selected reason"],
                   [[r["control"], r["expected"], r["assessment"], r["basis"]] for r in control_rows])
    lines += ["## Historical agreement", "",
              "Counts are matches with the archived supervisor or executor. The constant comparator answers continue on DP-2 and done on DP-5. No independent expert reference is available.", ""]
    for dp, constant in [("DP-2", "false"), ("DP-5", "done")]:
        sub = dps[dp]
        selections = [("All attempts", sub)]
        if dp == "DP-2":
            selections.append(("First per revision", first))
        selections += [(g,[r for r in sub if run(r)==g]) for g in groups]
        selections += [(f"Omit {g}",[r for r in sub if run(r)!=g]) for g in groups]
        lines += [f"### {dp}", ""]
        lines += table(["Cases included", "N", "Historical choices", "Constant", *TITLES],
                       [comparison(name, kept, constant) for name, kept in selections])
    lines += table(["All attempts", *TITLES], [[dp, *(count_text(choice(r,a) for r in dps[dp]) for a in ARMS)] for dp in ("DP-2","DP-5")])
    lines += ["## Per-call measurements", "",
              "Each cell gives the median of recorded values and coverage in parentheses. A recorded zero represents a reported zero. Historical decision-specific bills and times are missing. The rules cost represents the recorded API charge.", ""]
    lines += table(["Type", "Arm", "Seconds (n/N)", "USD (n/N)"],
                   [[dp, a, median_coverage(sub,a,"latency_s",6), median_coverage(sub,a,"cost_usd",8)]
                    for dp, sub in dps.items() for a in [CONTROL, *ARMS]])
    lines += ["## Interpretation and limits", "",
              f"- A constant continue answer matches 21/25 historical DP-2 choices. Two repeated run revisions reduce the first-attempt denominator to {len(first)}. OpenAI and Jev always returned continue in this sample. Decision-1 reproduced the historical DP-2 choices. The executor reported done for all 20 DP-5 records.",
              f"- Explicit application names remained in {identity}/{len(rows)} original states. The audit masks direct identifiers before annotation. Response structure and the amount of documentation can still reveal the source.",
              "- The same model rated both views in independent requests. Differences can reflect added evidence, changed presentation or judge error. Twenty paired cases and four clustered runs support descriptive comparisons. Whole-run savings, expert accuracy, and calibration remain open.",
              "- For human validation, collect independent ratings before revealing these annotations. Compare criterion interpretation, cited observations, and missing comparisons, including cases where the AI gave the same answer in both views. A co-author critique after seeing these results should be recorded as review.",
              "", "The [protocol](PROTOCOL.md) describes provenance, exclusions and reproduction. Per-case annotations and their evidence references are in [the assessment file](ai-assessments.jsonl).", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--annotations", type=Path, default=ANNOTATIONS)
    ap.add_argument("--controls", type=Path, default=AUDIT / "judge-checks.jsonl")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    output = report(args.annotations, args.controls)
    if args.out:
        args.out.write_text(output)
    else:
        print(output, end="")
