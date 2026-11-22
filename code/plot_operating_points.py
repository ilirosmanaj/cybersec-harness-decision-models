"""Draw expected decision cost against the error-cost ratio for both cohorts."""

import argparse
from pathlib import Path

import evidence_operating_points as ops
import matplotlib.pyplot as plt

PAPER = Path(__file__).resolve().parents[1] / "paper"
SERIES = (
    ("openai", "OpenAI", "#9c482a"),
    ("decision-1", "Decision-1", "#40546e"),
    ("jev", "Jev", "#4f7a4a"),
    ("claude", "Claude", "#8a6d3b"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    cohorts = ops.cohorts_from_archive(args.archive)

    plt.rcParams.update({"font.size": 8, "pdf.fonttype": 42})
    fig, axes = plt.subplots(1, 2, figsize=(3.45, 1.9), layout="constrained", sharey=True)
    for ax, c in zip(axes, cohorts.values(), strict=True):
        grid = ops.default_grid(c, ops.DEFAULT_ARMS + ops.REFERENCE_ARMS, ops.GRID)
        for arm, label, color in SERIES:
            ax.plot(
                ops.GRID,
                [grid[arm, r] for r in ops.GRID],
                color=color,
                linewidth=1.1,
                label=label if c.name == "PrivacyQA" else None,
            )
        ax.plot(
            ops.GRID,
            [grid["constant", r] for r in ops.GRID],
            color="#777777",
            linestyle="--",
            linewidth=0.9,
            label="Always negative" if c.name == "PrivacyQA" else None,
        )
        ax.set(
            xscale="log",
            yscale="log",
            xlabel="Cost of a false selection",
            title=c.name,
            xlim=(min(ops.GRID), max(ops.GRID)),
            ylim=(0.02, 3),
        )
        ax.set_axisbelow(True)
        ax.grid(color="#dddddd", linewidth=0.5)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Expected cost per case")
    fig.legend(loc="outside lower center", frameon=False, ncol=5, fontsize=6.5, handlelength=1.4,
               columnspacing=1.1, handletextpad=0.5)
    fig.savefig(PAPER / "manuscript" / "operating-points.pdf", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
