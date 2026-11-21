"""Draw paired selection differences from both case-level prediction files."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matched_report import paired_interval

PAPER = Path(__file__).resolve().parents[1] / "paper"


def main():
    plt.rcParams.update({"font.size": 8, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(3.45, 1.56), layout="constrained")
    for name, directory, positive, offset, color, marker in (
        ("PrivacyQA", "privacy-evidence", "relevant", 0.12, "#40546e", "o"),
        ("OPP-115", "opp-security", "yes", -0.12, "#9c482a", "s"),
    ):
        path = PAPER / "experiments" / directory / "predictions.jsonl"
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        clusters = {r["case_id"]: r["policy"] for r in rows}
        for y, reference_positive in ((1, True), (0, False)):
            delta = {
                r["case_id"]: int(r["outcomes"]["openai"]["prediction"] == positive)
                - int(r["outcomes"]["decision-1"]["prediction"] == positive)
                for r in rows
                if (r["reference"] == positive) == reference_positive
            }
            point, (lower, upper), _ = paired_interval(delta, clusters)
            ax.errorbar(
                100 * point,
                y + offset,
                xerr=[[100 * (point - lower)], [100 * (upper - point)]],
                color=color,
                fmt=marker,
                markersize=4,
                capsize=2,
                linewidth=1.1,
                label=name if reference_positive else None,
            )
    ax.axvline(0, color="#555555", linewidth=0.8)
    ax.set(
        yticks=[0, 1],
        yticklabels=["Reference negative", "Reference positive"],
        xticks=[0, 5, 10, 15, 20, 25],
        xlim=(-1.5, 26),
        ylim=(-0.42, 1.36),
        xlabel="Difference (percentage points)",
    )
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#dddddd", linewidth=0.5)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower center", bbox_to_anchor=(0.49, 1.0), frameon=False, ncol=2)
    fig.savefig(PAPER / "manuscript" / "selection-differences.pdf", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
