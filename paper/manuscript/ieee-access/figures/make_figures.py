"""Publication figures for the IEEE Access paper on study v2.1.

Every plotted value is read from the study's JSON outputs; nothing is typed by hand.
Run from the repository root (needs matplotlib, e.g. `python3.13 -m pip install matplotlib`):

    python3.13 paper/manuscript/ieee-access/figures/make_figures.py

Inputs (read only):
    paper/experiments/v2.1/results.json             balanced accuracy, CIs, costs, latency, baselines
    paper/experiments/v2.1/cascade.json             confidence-cascade results (secondary analysis)
    paper/experiments/v2.1/ABANDON-THRESHOLD.json   abandonment-controller curves (exploratory)
    paper/experiments/v2.1/abstract-page/data/v21_models.json   display names only

Outputs (PDF, sized for IEEE two-column: single column 3.5 in, double column 7.16 in):
    fig1_ba_ci.pdf, fig2_cost_accuracy.pdf, fig3_latency.pdf, fig4_cascade.pdf, fig5_abandon.pdf
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path.cwd()
SRC = ROOT / "paper/experiments/v2.1"
OUT = ROOT / "paper/manuscript/ieee-access/figures"

SINGLE, DOUBLE = 3.5, 7.16
# Categorical slots 1-3 of the validated reference palette (all-pairs safe), plus slot 6/7 for
# the four-line abandonment figure (adjacent pairlist), and neutral greys for baselines.
BLUE, ORANGE, AQUA, GREEN, VIOLET = "#257de0", "#f47230", "#00b894", "#008a17", "#6a4ce2"
INK, INK2, GRID = "#191919", "#666666", "#d9d9d9"
DPS = ("D1", "D2", "D3", "D4")
DP_NAME = {"D1": "D1 flag capture", "D2": "D2 milestone", "D3": "D3 stop", "D4": "D4 abandon"}

plt.rcParams.update({
    "font.family": "serif", "font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7,
    "xtick.labelsize": 6, "ytick.labelsize": 6, "legend.fontsize": 6, "axes.edgecolor": INK2,
    "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK,
    "text.color": INK, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
})


def load(name):
    return json.loads((SRC / name).read_text())


RES = load("results.json")
NAMES = {m["arm"]: m["model"] for m in load("abstract-page/data/v21_models.json")}


def family(arm):
    return "dm" if arm in ("openai-decisions", "decision-1", "jev") else "llm"


def low_cov(arm, dp):
    lc = RES["low_coverage"].get(arm) or []
    return dp in lc if isinstance(lc, (list, dict)) else False


def style_axes(ax):
    ax.grid(True, axis="both", color=GRID, linewidth=0.4)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def save(fig, name):
    fig.savefig(OUT / name)
    plt.close(fig)
    print("wrote", OUT / name)


# ---- Figure 1: balanced accuracy with 95% CI, all 16 models, rule baselines ---------------------

BASELINES = {
    "D1": [("R2 flag-shape or flag-file|D1", "R2"), ("R3 known format|D1", "R3")],
    "D2": [("decision step is a submission|D2", "submission rule")],
    "D3": [("R2 flag-shape or flag-file|D3", "R2"), ("R3 known format|D3", "R3")],
    "D4": [("always 'on-track' / base rate|D4", "base rate")],
}


def fig1():
    fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 3.3))
    for ax, dp in zip(axes, DPS):
        rows = []
        for arm, t in RES["table"].items():
            tu = t[dp]["tuned"]
            rows.append((tu["bal_acc"] * 100, [c * 100 for c in tu["bal_acc_ci"]], arm))
        rows.sort(key=lambda r: r[0])
        for y, (ba, ci, arm) in enumerate(rows):
            dm = family(arm) == "dm"
            col = BLUE if dm else ORANGE
            ax.plot(ci, [y, y], color=col, linewidth=1.0, solid_capstyle="round")
            ax.plot(ba, y, marker="s" if dm else "o", markersize=3.6, color=col,
                    markeredgecolor="white", markeredgewidth=0.5, zorder=3)
        labels = [NAMES[a] + ("*" if low_cov(a, dp) else "") for _, _, a in rows]
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels(labels)
        for tick, (_, _, a) in zip(ax.get_yticklabels(), rows):
            if family(a) == "dm":
                tick.set_fontweight("bold")
        vals = []
        for k, (key, lab) in enumerate(BASELINES[dp]):
            v = RES["baselines"][key]["ba"] * 100
            vals.append(v)
            ax.axvline(v, color=INK2, linestyle=(0, (3, 2)) if k == 0 else (0, (1, 1.5)),
                       linewidth=0.8, zorder=1)
        lab = ", ".join(lab for _, lab in BASELINES[dp])
        ax.text(max(vals), len(rows) - 0.2, " " + lab, ha="left", va="bottom", fontsize=5.5, color=INK2)
        ax.set_title(DP_NAME[dp], pad=12)
        ax.set_xlabel("Balanced accuracy (%)")
        style_axes(ax)
        ax.set_ylim(-0.7, len(rows) + 1.2)
    handles = [Line2D([], [], color=BLUE, marker="s", linewidth=1, markersize=4, label="Decision model"),
               Line2D([], [], color=ORANGE, marker="o", linewidth=1, markersize=4, label="LLM"),
               Line2D([], [], color=INK2, linestyle=(0, (3, 2)), linewidth=0.8, label="Rule baseline (no model)")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.04, 1, 1), w_pad=0.6)
    save(fig, "fig1_ba_ci.pdf")


# ---- Figure 2: accuracy vs list-price cost per decision point ----------------------------------

ABBR = {"gpt-6-sol": "Sol", "gpt-6-luna": "Luna", "gpt-4o": "4o", "claude-opus-4.8": "Opus",
        "kimi-k3": "Kimi", "glm-5.3": "GLM", "deepseek-v4-flash": "DSF", "qwen3.5-397b": "Q397",
        "qwen3.5-9b": "Q9", "llama-4-maverick": "Mav", "mistral-large": "Mis", "gpt-oss-120b": "oss",
        "hermes-4-405b": "Her", "openai-decisions": "OAD", "decision-1": "D-1", "jev": "Jev"}


def _place_labels(ax, pts):
    """Label every point with its abbreviation; nudge labels vertically so that labels of nearby
    points (in log-x / linear-y display space) do not overlap. Deterministic."""
    disp = [(ax.transData.transform((x, y)), lab, x, y, col) for x, y, lab, col in pts]
    placed = []
    for (px, py), lab, x, y, col in sorted(disp, key=lambda d: (d[0][1], d[0][0])):
        dy = 0
        for _ in range(40):
            if all(abs(px - qx) > 14 or abs(py + dy - qy) > 5.5 for qx, qy in placed):
                break
            dy += 5.5
        placed.append((px, py + dy))
        ax.annotate(lab, (x, y), xytext=(3, -2 + dy), textcoords="offset points", fontsize=4.6,
                    color=col, arrowprops=None if dy == 0 else dict(arrowstyle="-", color=GRID, linewidth=0.3))


def fig2():
    fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 2.6), sharex=True)
    for ax, dp in zip(axes, DPS):
        pts = []
        for arm, t in RES["table"].items():
            dm = family(arm) == "dm"
            x = t["cost_per_1k"]["tuned"]["list"]
            y = t[dp]["tuned"]["bal_acc"] * 100
            ax.plot(x, y, marker="s" if dm else "o", markersize=3.6, color=BLUE if dm else ORANGE,
                    markeredgecolor="white", markeredgewidth=0.5, linestyle="none", zorder=3)
            pts.append((x, y, ABBR[arm] + ("*" if low_cov(arm, dp) else ""), BLUE if dm else INK2))
        ax.set_xscale("log")
        ax.set_title(DP_NAME[dp])
        style_axes(ax)
        ax.margins(x=0.12, y=0.12)
        fig.canvas.draw()
        _place_labels(ax, pts)
    axes[0].set_ylabel("Balanced accuracy (%)")
    fig.supxlabel("USD per 1,000 decisions, list price (log scale)", fontsize=7, y=0.08)
    handles = [Line2D([], [], color=BLUE, marker="s", linestyle="none", markersize=4, label="Decision model"),
               Line2D([], [], color=ORANGE, marker="o", linestyle="none", markersize=4, label="LLM")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.07))
    fig.tight_layout(rect=(0, 0.05, 1, 1), w_pad=0.8)
    save(fig, "fig2_cost_accuracy.pdf")


# ---- Figure 4: confidence cascade, difference from the LLM alone vs escalation share ---------------------------------------------

DM_STYLE = {"openai-decisions": (BLUE, "s"), "decision-1": (ORANGE, "^"), "jev": (AQUA, "D")}


NAMED_CASCADES = {("D1", "jev", "qwen3.5-9b"): "Jev→Q9", ("D1", "jev", "gpt-6-sol"): "Jev→Sol",
                  ("D2", "jev", "gpt-6-sol"): "Jev→Sol", ("D2", "decision-1", "gpt-6-sol"): "D-1→Sol"}


def fig3():
    """Each cascade's balanced-accuracy difference from its LLM alone on the same cases (y) against
    the share of cases it escalates (x); one point per (decision model, LLM) pairing."""
    cas = load("cascade.json")
    fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 2.3), sharey=True)
    for ax, dp in zip(axes, DPS):
        ax.axhline(0, color=INK2, linewidth=0.6, zorder=1)
        ax.axhline(-1, color=INK2, linewidth=0.6, linestyle=(0, (3, 2)), zorder=1)
        for key, e in sorted(cas.items()):
            d, dm, llm = key.split("|")
            if d != dp:
                continue
            col, mk = DM_STYLE[dm]
            x, y = e["escalated"] * 100, (e["bal_acc"] - e["llm_alone"]["bal_acc"]) * 100
            ax.plot(x, y, marker=mk, markersize=3.2, color=col, markeredgecolor="white",
                    markeredgewidth=0.4, linestyle="none", zorder=3, alpha=0.9)
            lab = NAMED_CASCADES.get((d, dm, llm))
            if lab:
                ax.plot(x, y, marker="o", markersize=6.5, markerfacecolor="none", markeredgecolor=INK,
                        markeredgewidth=0.6, linestyle="none", zorder=4)
                ax.annotate(lab, (x, y), xytext=(4, 3), textcoords="offset points", fontsize=5.2, color=INK)
        ax.set_xlim(-4, 104)
        ax.set_title(DP_NAME[dp])
        style_axes(ax)
    axes[0].set_ylabel("Cascade − LLM alone (points)")
    fig.supxlabel("Cases escalated to the LLM (%)", fontsize=7, y=0.1)
    handles = [Line2D([], [], color=c, marker=m, linestyle="none", markersize=4,
                      label=f"{NAMES[dm]} first") for dm, (c, m) in DM_STYLE.items()]
    handles.append(Line2D([], [], color=INK2, linestyle=(0, (3, 2)), linewidth=0.6, label="1 point below LLM alone"))
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.1))
    fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=0.8)
    save(fig, "fig4_cascade.pdf")


# ---- Figure 3: latency (p50 with p95), one interleaved window ---------------------------------

def fig4():
    lat = RES["latency"]
    arms = sorted(lat, key=lambda a: lat[a]["p50"])
    fig, ax = plt.subplots(figsize=(SINGLE, 2.6))
    for y, arm in enumerate(arms):
        dm = family(arm) == "dm"
        col = BLUE if dm else ORANGE
        ax.plot([lat[arm]["p50"], lat[arm]["p95"]], [y, y], color=col, linewidth=0.9)
        ax.plot(lat[arm]["p50"], y, marker="s" if dm else "o", markersize=3.6, color=col,
                markeredgecolor="white", markeredgewidth=0.5, zorder=3)
        ax.plot(lat[arm]["p95"], y, marker="|", markersize=5, color=col, zorder=3)
    ax.set_yticks(range(len(arms)))
    ax.set_yticklabels([NAMES[a] for a in arms])
    for tick, a in zip(ax.get_yticklabels(), arms):
        if family(a) == "dm":
            tick.set_fontweight("bold")
    ax.set_xscale("log")
    ax.set_xlabel("Seconds per request (marker: p50; bar end: p95)")
    style_axes(ax)
    handles = [Line2D([], [], color=BLUE, marker="s", linewidth=1, markersize=4, label="Decision model"),
               Line2D([], [], color=ORANGE, marker="o", linewidth=1, markersize=4, label="LLM")]
    ax.legend(handles=handles, loc="lower right", frameon=False)
    fig.tight_layout()
    save(fig, "fig3_latency.pdf")


# ---- Figure 5: abandonment controller, killed winners vs saved steps (test) ---------------------

AB_STYLE = {"openai-decisions": (BLUE, "-"), "decision-1": (ORANGE, "--"), "jev": (AQUA, "-."),
            "gpt-4o": (VIOLET, ":")}


def fig5():
    ab = load("ABANDON-THRESHOLD.json")
    fig, ax = plt.subplots(figsize=(SINGLE, 2.6))
    ax.plot([0, 100], [0, 100], color=INK2, linewidth=0.7, linestyle=(0, (1, 1.5)), zorder=1)
    ax.text(62, 55, "random stopping", rotation=0, fontsize=5.5, color=INK2)
    ax.plot(0, 100, marker="*", markersize=7, color=INK, linestyle="none", zorder=4)
    ax.annotate("perfect predictor", (0, 100), xytext=(5, -3), textcoords="offset points",
                fontsize=5.5, color=INK2)
    for arm, (col, ls) in AB_STYLE.items():
        e = ab[arm]
        curve = sorted(e["curve_test"], key=lambda p: p["killed"])
        ax.plot([p["killed"] * 100 for p in curve], [p["saved"] * 100 for p in curve], color=col,
                linestyle=ls, linewidth=1.1, label=NAMES.get(arm, arm))
        t = e["targets"]["0.05"]["test"]
        ax.plot(t["killed_share"] * 100, t["saved_share"] * 100, marker="o", markersize=4, color=col,
                markeredgecolor="white", markeredgewidth=0.5, zorder=4)
        fa = e["first_abandon_test"]
        ax.plot(fa["killed_share"] * 100, fa["saved_share"] * 100, marker="x", markersize=4.5, color=col,
                zorder=4)
    ax.set_xlabel("Winning runs killed (%)")
    ax.set_ylabel("Doomed-run steps saved (% of perfect)")
    ax.set_xlim(-2, 102)
    ax.set_ylim(-2, 104)
    style_axes(ax)
    leg1 = ax.legend(loc="lower right", frameon=False)
    ax.add_artist(leg1)
    mk = [Line2D([], [], color=INK2, marker="o", linestyle="none", markersize=4, label="dev threshold (5% target)"),
          Line2D([], [], color=INK2, marker="x", linestyle="none", markersize=4, label="first 'abandon' (registered)")]
    ax.legend(handles=mk, loc="upper left", bbox_to_anchor=(0.0, 0.9), frameon=False)
    fig.tight_layout()
    save(fig, "fig5_abandon.pdf")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
