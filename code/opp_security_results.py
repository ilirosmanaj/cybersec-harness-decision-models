"""Report paired evidence selection against the OPP-115 majority practice labels."""

from matched_evidence import ARMS
from matched_report import counts, measured, paired_interval
from privacy_results import NAMES as PRIVACY_NAMES
from privacy_results import interval, pct

NAMES = {**PRIVACY_NAMES, "constant": "Always no"}
METHODS = ("decision-1", "jev", "openai", "claude", "constant")
DECISIONS = ("openai", "decision-1", "jev")


def render(refs, history):
    records = measured(history, {}, labels=("yes", "no"))
    reference = {r["case_id"]: r["reference"] for r in refs}
    if len(reference) != len(refs) or set(records) != {(c, a) for c in reference for a in ARMS}:
        raise ValueError("The case-by-method results differ from the frozen roster")
    clusters = {r["case_id"]: r["policy"] for r in refs}
    cases = set(reference)
    yes = {c for c in cases if reference[c] == "yes"}
    no = cases - yes
    unanimous = {r["case_id"] for r in refs if r["security_votes"] in (0, 3)}
    valid = {a: {c for c in cases if records[c, a]["status"] == "ok"} for a in METHODS}
    selections = {a: {c for c in valid[a] if records[c, a]["choice"] == "yes"} for a in METHODS}
    correct = {a: {c for c in valid[a] if records[c, a]["choice"] == reference[c]} for a in METHODS}
    lines = [
        "# Transfer of data-security evidence selection across policies",
        "",
        (
            f"All four hosted services received the same {len(cases)} policy passages from {len(set(clusters.values()))} "
            "policies. Each passage had a majority label derived from three annotators' practice tags. "
            "The sample contains equal numbers of positive and negative passages within each policy. "
            "[Frozen selection and analysis plan](DESIGN.md) · [Case predictions and dispositions](predictions.jsonl)"
        ),
        "",
        "## Prespecified transfer comparison",
        "",
        "OpenAI Decisions minus Microsoft Decision-1. A selection is an explicit yes. Every case in the reference class counts in the denominator, including failures. Intervals are marginal 95% percentile intervals from 10,000 paired resamples of whole policies, weighted by passage count.",
        "",
        "| Reference class | OpenAI selections | Decision-1 selections | OpenAI alone selected | Decision-1 alone selected | Policies with differing selections | Difference (pp) | 95% policy interval (pp) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label, group in (("Data security", yes), ("Other practices", no)):
        oa = selections["openai"] & group
        ms = selections["decision-1"] & group
        delta = {c: int(c in oa) - int(c in ms) for c in group}
        estimate, ci, _ = paired_interval(delta, clusters)
        lines.append(
            f"| {label} | {len(oa)}/{len(group)} | {len(ms)}/{len(group)} | {len(oa - ms)} | "
            f"{len(ms - oa)} | {len({clusters[c] for c in oa ^ ms})} | {estimate * 100:+.1f} | {interval(ci)} |"
        )
    extra = selections["openai"] - selections["decision-1"]
    lines.extend(
        [
            "",
            (
                f"Among the {len(extra & yes)} majority-positive passages selected only by OpenAI in this pair, "
                f"{len((extra & yes) - unanimous)} had divided annotator votes. Among its {len(extra & no)} "
                f"additional majority-negative selections, {len(extra & no & unanimous)} had unanimous votes "
                "for other practices."
            ),
            "",
            "The earlier exploratory differences on PrivacyQA were +7.0 points for relevant sentences and +18.4 points for irrelevant sentences. The two datasets differ in their questions, passage lengths, policies and reference annotations. [PrivacyQA results](../privacy-evidence/RESULTS.md)",
            "",
            "## Accuracy and response coverage",
            "",
            "| Method | Correct / assigned | Accuracy | Valid / assigned | Accuracy on valid responses | True selections | False selections |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for a in METHODS:
        lines.append(
            f"| {NAMES[a]} | {len(correct[a])}/{len(cases)} | {pct(len(correct[a]), len(cases))} | "
            f"{len(valid[a])}/{len(cases)} | {pct(len(correct[a]), len(valid[a]))} | "
            f"{len(selections[a] & yes)}/{len(yes)} | {len(selections[a] & no)}/{len(no)} |"
        )
    lines.extend(
        [
            "",
            "## Agreement with the annotator majority",
            "",
            "Cells give correct predictions divided by all assigned passages in that group. The reference is positive with two or three Data Security votes and negative with zero or one vote. A negative vote means that annotator assigned only other practices. The divided group has a different class mix.",
            "",
            "| Method | Unanimous positive | Unanimous negative | Divided positive | Divided negative |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for a in METHODS:
        cells = [
            f"{len(correct[a] & group)}/{len(group)}"
            for group in (yes & unanimous, no & unanimous, yes - unanimous, no - unanimous)
        ]
        lines.append(f"| {NAMES[a]} | " + " | ".join(cells) + " |")
    jointly = set.intersection(*(valid[a] for a in DECISIONS))
    dissent = {c for c in jointly if len({records[c, a]["choice"] for a in DECISIONS}) > 1}
    lines.extend(
        [
            "",
            (
                f"The three decision APIs disagreed on {len(dissent)}/{len(jointly)} jointly valid passages "
                f"({pct(len(dissent), len(jointly))}). Dissent occurred on {len(dissent & unanimous)}/{len(jointly & unanimous)} "
                f"jointly valid unanimous passages and {len(dissent - unanimous)}/{len(jointly - unanimous)} jointly valid divided passages."
            ),
            "",
            "### Two traceable disagreements",
            "",
            "Within each reference class, take the first valid OpenAI / Decision-1 disagreement in frozen manifest order. The segment number is the publisher's zero-based index. These examples illustrate the decision boundary.",
            "",
            "| Policy and segment | Security votes / 3 | OpenAI | Decision-1 | Jev | Claude |",
            "|---|---:|---|---|---|---|",
        ]
    )
    for label in ("yes", "no"):
        different = (
            (selections["openai"] ^ selections["decision-1"]) & valid["openai"] & valid["decision-1"]
        )
        row = next((r for r in refs if r["reference"] == label and r["case_id"] in different), None)
        if row:
            answers = [
                records[row["case_id"], a]["choice"] or records[row["case_id"], a]["status"]
                for a in (*DECISIONS, "claude")
            ]
            lines.append(
                f"| {row['policy']} · {row['segment']} | {row['security_votes']}/3 | "
                + " | ".join(answers)
                + " |"
            )
    lines.extend(
        [
            "",
            "## Collection audit",
            "",
            "| Method | Requested model | Returned model IDs on successful HTTP responses | Provider field on successful HTTP responses | Attempts including retries | Final dispositions |",
            "|---|---|---|---|---:|---|",
        ]
    )
    for a in METHODS:
        attempts = [e for c in cases for e in history[c, a]]
        successful = [e for e in attempts if e.get("http") == 200]
        models = ", ".join(sorted({e.get("returned_model") or "unreported" for e in successful})) or "—"
        providers = ", ".join(sorted({e.get("provider") or "unreported" for e in successful})) or "—"
        requested = ARMS[a] if a != "constant" else "always-no"
        status = counts(records[c, a]["status"] for c in cases)
        lines.append(
            f"| {NAMES[a]} | {requested} | {models} | {providers} | {len(attempts)} | {status} |"
        )
    primary_overlap = valid["openai"] & valid["decision-1"]
    lines.extend(
        [
            "",
            (
                f"Both primary services returned valid labels on {len(primary_overlap)}/{len(cases)} passages. "
                "Claude used the text interface with the exact-label requirement. The three decision APIs used constrained choices. "
                "The collector used the same requested model IDs, routes, 12-way sharding and retry policy as PrivacyQA. "
                "Request fingerprints include the rendered passage, wording, options and model-specific wrapper. "
                "No provider received annotation votes, the majority label, source locator or sampling stratum."
            ),
            "",
            (
                "Exact-text screening does not resolve near duplicates, common ownership or exposure during model training. "
                "This sample measures identifying a practice in a passage. Its balanced class frequencies do not estimate deployment prevalence. "
                "[Source corpus](https://aclanthology.org/P16-1126/)"
            ),
            "",
            "To verify the displayed passages and regenerate these tables offline, download the publisher's OPP-115 v1.0 archive and run `python3 code/opp_security.py report /path/to/OPP-115_v1_0.zip` from the repository root. Each journal entry is checked against the reconstructed request fingerprint. [Publisher archive](https://usableprivacy.org/data)",
            "",
        ]
    )
    rows = []
    for r in refs:
        c = r["case_id"]
        outcomes = {
            a: {"prediction": records[c, a]["choice"], "status": records[c, a]["status"]}
            for a in METHODS
        }
        rows.append(dict(r, outcomes=outcomes))
    return "\n".join(lines), rows
