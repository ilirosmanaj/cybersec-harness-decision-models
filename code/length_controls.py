"""Collect and score the frozen two-station documentation controls."""
import argparse
from collections import Counter
from pathlib import Path
import random

from pilot_evidence import (AUDIT, CLASSES, DIGEST, MODEL, assess, digest, local_api,
                            protocol_hash, read_lines, save, validate)

CASES = AUDIT / "length-controls.jsonl"
RESPONSES = AUDIT / "length-control-judgments.jsonl"
CONDITIONS = ("excerpt", "placebo", "relevant")
SEED = 20261120
RUNTIME = "0.30.8"


def design():
    if digest(CASES.read_bytes()) != "42699fb3c28d79fdbf21480f0ad5033ed722cba803e17ceecf1a2cc1a0cb1216":
        raise ValueError("The known-answer case file has changed")
    if protocol_hash() != "9f24498abbe3735139ac0010644438e54b0a263dc8df5663a784d5e8d8c56ad4":
        raise ValueError("The judge no longer matches the archival pilot protocol")
    cards, answers = {}, {}
    for case in sorted(read_lines(CASES), key=lambda row: row["id"]):
        for condition in CONDITIONS:
            key = case["id"], condition
            evidence = {"excerpt": case["excerpt"]}
            if condition != "excerpt":
                evidence["entry"] = case[f"{condition}_addition"]
            cards[key] = {"criterion": case["criterion"], "evidence": evidence}
            answers[key] = case["expected_relevant"] if condition == "relevant" else "insufficient"
    order = list(cards)
    random.Random(SEED).shuffle(order)
    return cards, answers, order


def check_rows(rows, cards, order):
    if len(rows) > len(order):
        raise ValueError("Unexpected extra judgments")
    for number, (row, key) in enumerate(zip(rows, order), 1):
        if ((row["case_id"], row["condition"]) != key or row["call"] != number
                or row["runtime"] != RUNTIME or row["input_tokens"] <= 0):
            raise ValueError(f"Unexpected record at call {number}")
        validate(row, cards[key])


def collect(port, path, cards, order):
    runtime = local_api(port, "version")["version"]
    models = local_api(port, "tags")["models"]
    if runtime != RUNTIME or not any(m["name"] == MODEL and m["digest"] == DIGEST for m in models):
        raise ValueError("This replication requires the original runtime and model digest")
    rows = read_lines(path) if path.exists() else []
    check_rows(rows, cards, order)
    for key in order[len(rows):]:
        judgment = assess(port, cards[key], runtime)
        rows.append({"call": len(rows) + 1, "case_id": key[0], "condition": key[1], **judgment})
        save(path, rows)
        print(f"{len(rows)}/{len(order)} judgments saved", flush=True)


def report(rows, cards, expected, order):
    check_rows(rows, cards, order)
    if len(rows) != len(order):
        raise ValueError(f"Report needs all {len(order)} judgments, found {len(rows)}")
    observed = {(r["case_id"], r["condition"]): r for r in rows}
    case_ids = sorted({key[0] for key in order})
    def ids(items):
        return ", ".join(items) or "none"

    lines = ["# Does relevant evidence change the judgment?", "",
             "The local judge assessed 12 two-station inspection cases in three conditions. "
             "Every call used a fresh context. The two added readings within each case differ by one station letter. "
             "The answer key was fixed before inference.", "",
             "| Condition | Correct | Supports | Contradicts | Insufficient |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for condition in CONDITIONS:
        predictions = [observed[i, condition]["assessment"] for i in case_ids]
        counts = Counter(predictions)
        correct = sum(value == expected[i, condition] for i, value in zip(case_ids, predictions))
        lines.append(f"| {condition} | {correct}/{len(case_ids)} | " + " | ".join(str(counts[c]) for c in CLASSES) + " |")

    baseline_insufficient, placebo_changed, informative_correct, informative_changed, all_correct = [], [], [], [], []
    correct_augmented_pairs, identical_augmented_answers = [], []
    deltas = []
    lines += ["", "## Results by case", "",
              "The correct answer to the excerpt and placebo cards is insufficient in every case. "
              "The token difference is relevant minus placebo, using the runtime's prompt token counts.", "",
              "| Case | Excerpt | Placebo | Relevant | Expected relevant | Tokens (excerpt / placebo / relevant) | Token difference |",
              "| --- | --- | --- | --- | --- | --- | ---: |"]
    for i in case_ids:
        cells = [observed[i, c] for c in CONDITIONS]
        short, placebo, relevant = [r["assessment"] for r in cells]
        tokens = [r["input_tokens"] for r in cells]
        delta = tokens[2] - tokens[1]
        deltas.append(delta)
        target = expected[i, "relevant"]
        if short == "insufficient":
            baseline_insufficient.append(i)
            if placebo != short:
                placebo_changed.append(i)
            if relevant == target:
                informative_changed.append(i)
        if relevant == target:
            informative_correct.append(i)
            if placebo == "insufficient":
                correct_augmented_pairs.append(i)
            if short == placebo == "insufficient":
                all_correct.append(i)
        if relevant == placebo:
            identical_augmented_answers.append(i)
        lines.append(f"| {i} | {short} | {placebo} | {relevant} | {target} | " +
                     " / ".join(map(str, tokens)) + f" | {delta:+d} |")
    lines += ["", f"- Placebo changes from insufficient to a definite answer occurred on {len(placebo_changed)} of the "
              f"{len(baseline_insufficient)} initially insufficient cases ({ids(placebo_changed)}).",
              f"- Relevant additions changed an initially insufficient judgment to the correct definite answer in "
              f"{len(informative_changed)} of those {len(baseline_insufficient)} cases ({ids(informative_changed)}).",
              f"- The relevant judgment matched its key on {len(informative_correct)}/{len(case_ids)} cases ({ids(informative_correct)}). "
              f"All three judgments matched on {len(all_correct)}/{len(case_ids)} cases ({ids(all_correct)}).",
              f"- Scoring just the two equally long cards, both judgments were correct in "
              f"{len(correct_augmented_pairs)}/{len(case_ids)} pairs ({ids(correct_augmented_pairs)}). "
              f"The model gave identical answers to the two cards in {len(identical_augmented_answers)}/{len(case_ids)} pairs "
              f"({ids(identical_augmented_answers)}). Their expected answers differ in every pair.",
              f"- The runtime counted equal input tokens for the relevant and placebo cards in {deltas.count(0)}/{len(deltas)} pairs.",
              "", "## Selected reasons", "",
              "Counts are grouped by the answer the judge actually gave. Each call contributes once.", "",
              "| Selected reason | Supports | Contradicts | Insufficient | Total |", "| --- | ---: | ---: | ---: | ---: |"]
    for reason in sorted({r["basis"] for r in rows}):
        counts = Counter(r["assessment"] for r in rows if r["basis"] == reason)
        lines.append(f"| {reason} | " + " | ".join(str(counts[c]) for c in CLASSES) + f" | {sum(counts.values())} |")
    short_errors = [i for i in case_ids if observed[i, "excerpt"]["assessment"] != "insufficient"]
    corrected = [i for i in short_errors if observed[i, "placebo"]["assessment"] == "insufficient"]
    lines += ["", "## Post hoc check on excerpt errors", "",
              f"Incorrect excerpt judgments occurred on {len(short_errors)}/{len(case_ids)} cases ({ids(short_errors)}). "
              f"Adding the unrelated reading changed {len(corrected)} of those judgments to insufficient ({ids(corrected)}).", "",
              "| Inspection / first station | Excerpts | Incorrect excerpt judgments |", "| --- | ---: | ---: |"]
    groups = {}
    for i in case_ids:
        short = cards[i, "excerpt"]
        inspection = short["criterion"].removeprefix("For this ").partition(" inspection,")[0]
        station = short["evidence"]["excerpt"].split()[1]
        groups.setdefault((inspection, station), []).append(i)
    for (inspection, station), group in sorted(groups.items()):
        lines.append(f"| {inspection} / {station} | {len(group)} | {len(set(group) & set(short_errors))} |")
    lines += ["", "Each inspection uses its own unit, threshold and first station. The design cannot isolate those effects."]
    lines += ["", "## Interpretation", "",
              f"The judge correctly distinguished the required station from the unrelated station in "
              f"{len(correct_augmented_pairs)} of the {len(case_ids)} matched pairs. The shorter records produced "
              f"{len(short_errors)} unwarranted definite judgments. The placebo adds a third-station measurement, "
              "so the paired result addresses the relevance of evidence on this specific template. "
              "The nine changes in the archived pilot still require independent review.", ""]
    selected = {r["basis"] for r in rows}
    if len(selected) == 1:
        lines += [f"The judge chose the reason *{next(iter(selected))}* on all {len(rows)} calls. "
                  "The reason field cannot explain why its assessments differed. Independent reviewers should "
                  "cite the observation that determined their judgment before seeing model outputs.", ""]
    lines += [
              "The [frozen protocol](NEXT-EXPERIMENT.md), [case file](length-controls.jsonl) and "
              "[per-call model outputs](length-control-judgments.jsonl) accompany these tables. "
              "Regenerate the report offline from the repository root with `python3 code/length_controls.py`. "
              "To replicate inference with the pinned model in a local Ollama server, use "
              "`python3 code/length_controls.py --collect --responses /tmp/length-replication.jsonl`.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--port", type=int, default=11434)
    parser.add_argument("--responses", type=Path, default=RESPONSES)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    cards, answers, order = design()
    if args.collect:
        collect(args.port, args.responses, cards, order)
    result = report(read_lines(args.responses), cards, answers, order)
    if args.out:
        args.out.write_text(result)
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
