"""Report single AI-reviewer agreement on the 20 frozen pilot cards."""

import csv
import hashlib
import io
from collections import Counter

from matched_evidence import ARMS, DATA, PILOT_HASH, load_journal, read_cards
from matched_review import ratings

OUT = DATA.parent / "documentary-ai-review"
FROZEN_RATINGS = "cca940860c3411c9120e9e022b895973f943951196247edc5b46525b75087c26"
NAMES = {
    "claude": "Claude Sonnet 5.5",
    "openai": "OpenAI Decisions",
    "decision-1": "Microsoft Decision-1",
    "jev": "TypeSafe Jev",
    "constant": "Always insufficient",
}


def report():
    cards = read_cards(DATA / "cards.jsonl", PILOT_HASH)
    path = OUT / "pilot-assessments.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != FROZEN_RATINGS:
        raise ValueError("AI assessments differ from the sheet sealed before comparison")
    reviewer, ref = ratings(path, cards)
    if reviewer != "codex ai reviewer":
        raise ValueError("Unexpected reviewer identity")
    if set(ref) != set(cards) or any(v is None for v in ref.values()):
        raise ValueError("AI review does not cover the frozen sample")
    history = load_journal(DATA / "calls.jsonl", cards)
    if set(history) != {(c, a) for c in cards for a in ARMS} or any(
        v[-1] is None for v in history.values()
    ):
        raise ValueError("Incomplete pilot journal")
    outcomes = {key: attempts[-1] for key, attempts in history.items()}
    labels = Counter(ref.values())
    lines = [
        "# One AI review of 20 documentary cards",
        "",
        (
            "One Codex AI reviewer assessed the frozen cards using their numbered observations and the study rubric. "
            f"The reviewer assigned supports to {labels['supports']} cards and insufficient to {labels['insufficient']}. "
            f"Contradicts and unresolved were each assigned zero times. The case-level decisions and reasons were "
            "saved and hashed before joining provider outputs on this review pass. The analyst had helped develop the study "
            "and had already seen historical aggregate results. This table measures agreement with that analyst. "
            "Human inter-reviewer agreement and adjudicated accuracy remain unavailable. "
            "[Assessments and reasons](pilot-assessments.csv) · [Frozen sheet fingerprint](PILOT-REVIEW.sha256)"
        ),
        "",
        "| Method | Exact matches / 20 attempted | Matches / valid labels | Predicted support on reviewer-insufficient cards | Predicted insufficient on reviewer-supported cards |",
        "|---|---:|---:|---:|---:|",
    ]
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["case_id", "reference_type", "reviewer_assessment", *ARMS])
    for cid in cards:
        row = [
            outcomes[cid, a]["prediction"]
            if outcomes[cid, a]["status"] == "ok"
            else outcomes[cid, a]["status"]
            for a in ARMS
        ]
        w.writerow([cid, "single AI assessment", ref[cid], *row])
    for a in ARMS:
        valid = {c for c in cards if outcomes[c, a]["status"] == "ok"}
        match = sum(outcomes[c, a]["prediction"] == ref[c] for c in valid)
        over = sum(
            ref[c] == "insufficient" and outcomes[c, a]["prediction"] == "supports" for c in valid
        )
        under = sum(
            ref[c] == "supports" and outcomes[c, a]["prediction"] == "insufficient" for c in valid
        )
        conditional = f"{match}/{len(valid)}" if valid else "unavailable"
        lines.append(
            f"| {NAMES[a]} | {match}/{len(cards)} | {conditional} | {over}/{labels['insufficient']} | {under}/{labels['supports']} |"
        )
    lines += [
        "",
        (
            "Each directional count requires an explicit prediction. Claude had 14 refusal/filter outcomes and six invalid labels. "
            "Its zero directional counts reflect zero usable predictions. No sensitivity to the contradiction class can be estimated here. "
            "[Per-case comparison](pilot-comparison.csv)"
        ),
        "",
        "## How the rubric affected the judgments",
        "",
        (
            "P03 and P06 both show a positive observation and two negative observations. Neither card identifies which condition produced each response. "
            "The reviewer marked both insufficient. P13 and P16 explicitly tie the responses to their conditions and were marked supports. "
            "A captured failure can document a comparison, provided the observations identify its conditions."
        ),
        "",
        (
            "P10 and P14 illustrate a judgment call. P10 asks whether returned records belong to different subjects, and its two displayed identifiers settle that comparison. "
            "P14 records a successful status and an update timestamp but does not identify the requested change in the returned record. "
            "The reviewer required a link to that change. P15 documents issuance and a later record, with no explicit link showing reuse. "
            "All three decision APIs assigned support on P15 and P20, where this reviewer found a missing requirement."
        ),
        "",
        (
            "The 20 cards come from four development runs with repeated tasks. Treat this as rubric development and publish the case-level reasons. "
            "The independent expert reference used for the 512-case PrivacyQA experiment is documented separately. "
            "[Expert-labeled comparison](../privacy-evidence/RESULTS.md)"
        ),
        "",
    ]
    return "\n".join(lines), out.getvalue()


if __name__ == "__main__":
    markdown, rows = report()
    (OUT / "PILOT-REVIEW.md").write_text(markdown)
    (OUT / "pilot-comparison.csv").write_text(rows)
