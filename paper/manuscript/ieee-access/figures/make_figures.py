"""Publication figures for the IEEE Access paper on study v2.1.

Every plotted value is read from the study's JSON/CSV outputs; nothing is typed by hand (the script
holds only display choices: colours, which pairings to show, label text).

    uv run --isolated --no-project --with matplotlib python figures/make_figures.py \
        [--study STUDY_DIR] [--out OUT_DIR]

--study defaults to the study's v2.1 results folder (see DEFAULT_STUDY), --out to this script's folder.

Inputs (read only, relative to --study):
    results.json                       balanced accuracy, CIs, latency, rule baselines, coverage
    ABANDON-THRESHOLD.json             abandonment-controller curves (exploratory)
    abstract-page/data/v21_models.json display names, family, macro mean (Table VI order)
    locked-configs.json                GPT-4o's locked configuration per decision (Fig. 6 comparator)
    revision/cost_by_decision.csv      per-decision list cost, test BA, Pareto flag        (Fig. 2)
    revision/cascade_curves.csv        every test point of every cascade's deferral curve  (Fig. 4)
    cascade.json                       registered dev-chosen operating point of each cascade (Fig. 4)
    revision/reliability_bins.csv      reliability-diagram bins                            (Fig. 6)
A figure whose CSV is missing is skipped with a message; the others are still written.

Outputs (vector PDF, TrueType fonts embedded, built at printed size: single column 3.5 in,
double column 7.16 in; no text below 8 pt):
    fig1_ba_ci.pdf  fig2_cost_accuracy.pdf  fig3_latency.pdf  fig4_cascade.pdf  fig5_abandon.pdf
    fig6_calibration.pdf
"""

import argparse
import csv
import json
import math
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import patheffects  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

DEFAULT_STUDY = Path("/Users/ilirosmanaj/.local/share/openresearch/worktrees/study-ieee-revision/"
                     "paper/experiments/v2.1")

SINGLE, DOUBLE = 3.5, 7.16
FS = 8  # every piece of text in every figure

# Okabe-Ito hues (colour-blind safe; validated all-pairs, CVD dE >= 11). Shape and line style carry
# the same identity, so no figure depends on colour alone.
BLUE, VERMILION, GREEN, ORANGE = "#0072B2", "#D55E00", "#009E73", "#E69F00"
INK, INK2, GRID = "#000000", "#555555", "#dddddd"
DM_COL, LLM_COL = BLUE, ORANGE  # Figs 1-3: decision model vs LLM
DMS = ("openai-decisions", "decision-1", "jev")
# Figs 4-6: one style per model (colour, marker, line style)
MODEL_STYLE = {"openai-decisions": (BLUE, "s", "-"), "decision-1": (VERMILION, "^", "--"),
               "jev": (GREEN, "D", "-."), "gpt-4o": (ORANGE, "o", ":")}
DPS = ("D1", "D2", "D3", "D4")
DP_NAME = {"D1": "D1 flag capture", "D2": "D2 milestone", "D3": "D3 stop", "D4": "D4 abandon"}
LETTERS = "abcdefghijklmnop"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS, "axes.titlesize": FS, "axes.labelsize": FS, "xtick.labelsize": FS,
    "ytick.labelsize": FS, "legend.fontsize": FS, "legend.title_fontsize": FS, "figure.titlesize": FS,
    "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "xtick.labelcolor": INK, "ytick.labelcolor": INK, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.major.pad": 2, "ytick.major.pad": 2,
    "axes.labelcolor": INK, "axes.labelpad": 2, "text.color": INK, "legend.handletextpad": 0.4,
    "legend.borderaxespad": 0.2, "legend.columnspacing": 1.0, "legend.handlelength": 1.8,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
})

STUDY = OUT = RES = NAMES = None


def load(name):
    return json.loads((STUDY / name).read_text())


def read_csv(rel):
    p = STUDY / rel
    if not p.exists():
        return None
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def is_dm(arm):
    return arm in DMS


def low_cov(arm, dp):
    return dp in (RES["low_coverage"].get(arm) or [])


def table_order():
    """Models as in Table VI: macro mean of tuned test BA over D1-D4, highest first."""
    macro = {a: sum(t[dp]["tuned"]["bal_acc"] for dp in DPS) / 4 for a, t in RES["table"].items()}
    return sorted(macro, key=lambda a: -macro[a])


def style_axes(ax, grid="both"):
    if grid:
        ax.grid(True, axis=grid, color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def panel_header(ax, k, text):
    ax.set_title(f"({LETTERS[k]}) {text}", loc="left", fontsize=FS, pad=4, fontweight="bold")


def bold_dm_ticks(ax, arms):
    for tick, a in zip(ax.get_yticklabels(), arms):
        if is_dm(a):
            tick.set_fontweight("bold")


def save(fig, name):
    fig.canvas.draw()
    small = sorted({(t.get_fontsize(), t.get_text()) for t in fig.findobj(matplotlib.text.Text)
                    if t.get_visible() and t.get_text().strip() and t.get_fontsize() < FS})
    assert not small, f"{name}: text below {FS} pt: {small}"
    fig.savefig(OUT / name)  # exact figsize: included at 100% so 8 pt stays 8 pt
    plt.close(fig)
    print("wrote", OUT / name)


# ---- Figure 1: balanced accuracy with 95% CI, all 16 models, rule baselines ---------------------

BASELINES = {
    "D1": [("R2 flag-shape or flag-file|D1", "R2"), ("R3 known format|D1", "R3")],
    "D2": [("decision step is a submission|D2", "Submission rule")],
    "D3": [("R2 flag-shape or flag-file|D3", "R2"), ("R3 known format|D3", "R3")],
    "D4": [("always 'on-track' / base rate|D4", "Base rate")],
}
BASE_LS = [(0, (3, 2)), (0, (1, 1.5))]


def fig1():
    arms = table_order()
    n = len(arms)
    fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 3.55), sharey=True,
                             gridspec_kw={"wspace": 0.12})
    for k, (ax, dp) in enumerate(zip(axes, DPS)):
        lo_all = []
        for y, arm in enumerate(arms):
            tu = RES["table"][arm][dp]["tuned"]
            ba, ci = tu["bal_acc"] * 100, [c * 100 for c in tu["bal_acc_ci"]]
            lo_all += ci
            col = DM_COL if is_dm(arm) else LLM_COL
            ax.plot(ci, [y, y], color=col, linewidth=1.2, solid_capstyle="butt", zorder=2)
            ax.plot(ba, y, marker="s" if is_dm(arm) else "o", markersize=4.2, color=col,
                    markeredgecolor=INK if not is_dm(arm) else "white", markeredgewidth=0.4, zorder=3)
            if low_cov(arm, dp):
                ax.annotate("*", (ci[1], y), xytext=(1.5, -1), textcoords="offset points",
                            fontsize=FS + 1, va="center", ha="left", fontweight="bold")
        for j, (key, lab) in enumerate(BASELINES[dp]):
            v = RES["baselines"][key]["ba"] * 100
            lo_all.append(v)
            ax.axvline(v, color=INK2, linestyle=BASE_LS[j], linewidth=0.9, zorder=1)
        # baseline names above the plotted rows: one name starts at its line; with two, the lower
        # value's name ends at its line and the higher value's starts at its line
        bl = sorted(((RES["baselines"][key]["ba"] * 100, lab) for key, lab in BASELINES[dp]))
        for j, (v, lab) in enumerate(bl):
            right = len(bl) == 2 and j == 0
            ax.annotate(lab, (v, -0.75), xytext=(-2 if right else 2, 0), textcoords="offset points",
                        ha="right" if right else "left", va="center", fontsize=FS, color=INK2)
        lo, hi = min(lo_all), max(lo_all)
        ax.set_xlim(math.floor(lo / 5) * 5 - 1, min(100.5, math.ceil(hi / 5) * 5 + 1))
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(10 if hi - lo > 25 else 5))
        panel_header(ax, k, DP_NAME[dp])
        style_axes(ax, grid="x")
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(n))
    axes[0].set_yticklabels([NAMES[a] for a in arms])
    bold_dm_ticks(axes[0], arms)
    axes[0].set_ylim(n - 0.4, -1.6)  # Table VI order, best macro at top; room above for baseline names
    fig.supxlabel("Balanced accuracy (%), test, with 95% CI", fontsize=FS, x=0.56, y=0.055)
    handles = [Line2D([], [], color=DM_COL, marker="s", linewidth=1.2, markersize=4.5, markeredgecolor="white",
                      label="Decision model"),
               Line2D([], [], color=LLM_COL, marker="o", linewidth=1.2, markersize=4.5, markeredgecolor=INK,
                      markeredgewidth=0.4, label="LLM"),
               Line2D([], [], color=INK2, linestyle=BASE_LS[0], linewidth=0.9, label="Rule baseline (named above)"),
               Line2D([], [], color=INK2, linestyle=BASE_LS[1], linewidth=0.9, label="R3 (D1, D3)")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.56, -0.02))
    fig.subplots_adjust(left=0.15, right=0.995, top=0.94, bottom=0.155)
    save(fig, "fig1_ba_ci.pdf")


# ---- Figure 2: test BA against per-decision list cost, Pareto frontier per decision ------------

def place_labels(ax, items, avoid, line=()):
    """Deterministic label placement. items: (x, y, text, kwargs); avoid: every plotted point (data
    coords); line: vertices of a polyline to keep clear of where possible. Each label gets candidate
    positions on rings of increasing distance around its point (beyond the first ring a thin leader
    line joins label and point); one cost per candidate penalises leaving the axes, covering a marker,
    sitting nearer another marker than its own (ambiguity), a leader passing close to another marker,
    crossing the line and distance; overlapping labels are penalised pairwise. Greedy start, then
    coordinate descent until no label moves."""
    fig = ax.figure
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    px = fig.dpi / 72.0
    axbox = ax.get_window_extent(r)
    pts = [ax.transData.transform(p) for p in avoid]
    lpts = []  # the polyline sampled every ~2 pt in display space
    for (xa, ya), (xb, yb) in zip(line[:-1], line[1:]):
        p0, p1 = ax.transData.transform((xa, ya)), ax.transData.transform((xb, yb))
        m = max(1, int(math.hypot(*(p1 - p0)) / (2 * px)))
        lpts += [p0 + (p1 - p0) * i / m for i in range(m + 1)]

    def rect_dist(q, bb):
        dx = max(bb.x0 - q[0], 0, q[0] - bb.x1)
        dy = max(bb.y0 - q[1], 0, q[1] - bb.y1)
        return math.hypot(dx, dy)

    def seg_dist(q, a, b):
        ab = b - a
        t = max(0.0, min(1.0, ((q - a) @ ab) / max(ab @ ab, 1e-9)))
        return math.hypot(*(q - (a + t * ab)))

    rings = (3, 9, 16, 24, 34)
    dirs = [(1, 0, "left", "center"), (-1, 0, "right", "center"), (0, 1, "center", "bottom"),
            (0, -1, "center", "top"), (1, 1, "left", "bottom"), (-1, 1, "right", "bottom"),
            (1, -1, "left", "top"), (-1, -1, "right", "top")]
    cands = []  # per label: list of (static cost, bbox, (dx, dy, ha, va), leader?)
    for x, y, text, kw in items:
        own = ax.transData.transform((x, y))
        others = [q for q in pts if math.hypot(*(q - own)) > 0.5]
        cl = []
        for k, d in enumerate(rings):
            for ux, uy, ha, va in dirs:
                f = 0.75 if ux and uy else 1.0
                dx, dy = ux * (d + 1) * f, uy * (d + 2) * f
                t = ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                                fontsize=FS, **kw)
                bb = t.get_window_extent(r)
                t.remove()
                pad = bb.expanded(1.0, 1.0)
                inside = bb.x0 >= axbox.x0 and bb.x1 <= axbox.x1 and bb.y0 >= axbox.y0 and bb.y1 <= axbox.y1
                cover = sum(rect_dist(q, pad) < 6 * px for q in others)  # wider clearance (review v2, N8: Fig. 3(c))
                d_own = rect_dist(own, bb)
                ambiguous = any(rect_dist(q, bb) < d_own - 1 * px for q in others)
                leader = k > 0
                anchor = own.copy()  # where the leader meets the label box
                anchor[0], anchor[1] = min(max(own[0], bb.x0), bb.x1), min(max(own[1], bb.y0), bb.y1)
                lead_hit = leader and any(seg_dist(q, own, anchor) < 4 * px for q in others)
                hit_line = sum(bb.x0 <= q[0] <= bb.x1 and bb.y0 <= q[1] <= bb.y1 for q in lpts)
                cost = (1000 * (not inside) + 40 * cover + 15 * ambiguous + 40 * lead_hit
                        + 12 * min(hit_line, 8) + 4 * k + (0 if ux and not uy else 1))
                cl.append((cost, bb.expanded(1.03, 1.06), (dx, dy, ha, va), leader, (own, anchor) if leader else None))
        cands.append(cl)

    def seg_box(seg, bb):  # does a leader segment pass through a label box?
        a, b = seg
        return any(bb.x0 <= q[0] <= bb.x1 and bb.y0 <= q[1] <= bb.y1
                   for q in (a + (b - a) * t / 12 for t in range(1, 12)))

    def seg_cross(s1, s2):
        (a, b), (c, d) = s1, s2
        def orient(p, q, r_):
            return (q[0] - p[0]) * (r_[1] - p[1]) - (q[1] - p[1]) * (r_[0] - p[0])
        return (orient(a, b, c) * orient(a, b, d) < 0) and (orient(c, d, a) * orient(c, d, b) < 0)

    def pair(c, cj):
        v = 100 if c[1].overlaps(cj[1]) else 0
        if c[4] is not None and seg_box(c[4], cj[1]):
            v += 60
        if cj[4] is not None and seg_box(cj[4], c[1]):
            v += 60
        if c[4] is not None and cj[4] is not None and seg_cross(c[4], cj[4]):
            v += 60
        return v

    def total_for(i, c, choice):
        return c[0] + sum(pair(c, cj) for j, cj in enumerate(choice) if j != i and cj is not None)

    choice = [None] * len(items)
    for i in range(len(items)):
        choice[i] = min(cands[i], key=lambda c: total_for(i, c, choice))
    for _ in range(20):
        moved = False
        for i in range(len(items)):
            best = min(cands[i], key=lambda c: total_for(i, c, choice))
            if total_for(i, best, choice) < total_for(i, choice[i], choice):
                choice[i], moved = best, True
        if not moved:
            break
    halo = [patheffects.withStroke(linewidth=3, foreground="white")]
    for i, ((x, y, text, kw), c) in enumerate(zip(items, choice)):
        if total_for(i, c, choice) >= 15:
            print(f"  note: label {text!r} placed with cost {total_for(i, c, choice):.0f}")
        dx, dy, ha, va = c[2]
        leader = dict(arrowstyle="-", color="#888888", linewidth=0.5, shrinkA=0, shrinkB=3) if c[3] else None
        ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=FS,
                    arrowprops=leader, path_effects=halo, zorder=5, **kw)


def fig2():
    rows = read_csv("revision/cost_by_decision.csv")
    if rows is None:
        print("skip fig2_cost_accuracy.pdf: revision/cost_by_decision.csv not found")
        return
    fig, axes = plt.subplots(2, 2, figsize=(DOUBLE, 4.7), gridspec_kw={"hspace": 0.32, "wspace": 0.12})
    for k, (ax, dp) in enumerate(zip(axes.flat, DPS)):
        rs = [r for r in rows if r["decision"] == dp]
        xs = [float(r["cost_per_1k_usd"]) for r in rs]
        ys = [float(r["bal_acc"]) for r in rs]
        front = sorted((float(r["cost_per_1k_usd"]), float(r["bal_acc"])) for r in rs if r["pareto"] == "true")
        fx = [p[0] for p in front] + [max(xs) * 1.6]
        fy = [p[1] for p in front] + [front[-1][1]]
        ax.step(fx, fy, where="post", color=INK, linewidth=1.0, zorder=1)
        for r, x, y in zip(rs, xs, ys):
            dm = r["arm"] in DMS
            ax.plot(x, y, marker="s" if dm else "o", markersize=5, linestyle="none", zorder=3,
                    color=DM_COL if dm else LLM_COL, markeredgecolor="white" if dm else INK,
                    markeredgewidth=0.4)
        ax.set_xscale("log")
        ax.set_xlim(min(xs) / 3, max(xs) * 1.6)  # room left of the cheapest point for its label
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ylo, yhi = min(ys), max(ys)
        ax.set_ylim(ylo - 0.14 * (yhi - ylo), yhi + 0.2 * (yhi - ylo))  # headroom for labels above the top points
        panel_header(ax, k, DP_NAME[dp])
        style_axes(ax)
        lab = [r for r in rs if r["pareto"] == "true" or r["arm"] in DMS or low_cov(r["arm"], dp)]
        lab.sort(key=lambda r: (r["arm"] not in DMS, r["pareto"] != "true"))
        items = [(float(r["cost_per_1k_usd"]), float(r["bal_acc"]),
                  NAMES[r["arm"]] + ("*" if low_cov(r["arm"], dp) else ""),
                  {"fontweight": "bold"} if r["arm"] in DMS else {}) for r in lab]
        steps = [(fx[0], fy[0])]
        for (xa, ya), (xb, yb) in zip(zip(fx[:-1], fy[:-1]), zip(fx[1:], fy[1:])):
            steps += [(xb, ya), (xb, yb)]
        place_labels(ax, items, list(zip(xs, ys)), steps)
    for ax in axes[:, 0]:
        ax.set_ylabel("Balanced accuracy (%), test")
    for ax in axes[1, :]:
        ax.set_xlabel("USD per 1,000 decisions, list price (log scale)")
    handles = [Line2D([], [], color=DM_COL, marker="s", linestyle="none", markersize=5, markeredgecolor="white",
                      label="Decision model"),
               Line2D([], [], color=LLM_COL, marker="o", linestyle="none", markersize=5, markeredgecolor=INK,
                      markeredgewidth=0.4, label="LLM"),
               Line2D([], [], color=INK, linewidth=1.0, label="Cost–accuracy Pareto frontier")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.subplots_adjust(left=0.07, right=0.99, top=0.95, bottom=0.135)
    save(fig, "fig2_cost_accuracy.pdf")


# ---- Figure 3: latency (p50 with p95), one interleaved window ---------------------------------

def fig3():
    lat = RES["latency"]
    arms = sorted(lat, key=lambda a: lat[a]["p50"])
    fig, ax = plt.subplots(figsize=(SINGLE, 3.3))
    for y, arm in enumerate(arms):
        col = DM_COL if is_dm(arm) else LLM_COL
        ax.plot([lat[arm]["p50"], lat[arm]["p95"]], [y, y], color=col, linewidth=1.2)
        ax.plot(lat[arm]["p50"], y, marker="s" if is_dm(arm) else "o", markersize=4.5, color=col,
                markeredgecolor="white" if is_dm(arm) else INK, markeredgewidth=0.4, zorder=3)
        ax.plot(lat[arm]["p95"], y, marker="|", markersize=6, markeredgewidth=1.2, color=col, zorder=3)
    ax.set_yticks(range(len(arms)))
    ax.set_yticklabels([NAMES[a] for a in arms])
    bold_dm_ticks(ax, arms)
    ax.set_ylim(len(arms) - 0.4, -0.6)  # fastest at top
    ax.tick_params(axis="y", length=0)
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel("Seconds per request (log scale)")
    style_axes(ax, grid="x")
    handles = [Line2D([], [], color=DM_COL, marker="s", linestyle="none", markersize=4.5, markeredgecolor="white",
                      label="Decision model"),
               Line2D([], [], color=LLM_COL, marker="o", linestyle="none", markersize=4.5, markeredgecolor=INK,
                      markeredgewidth=0.4, label="LLM"),
               Line2D([], [], color=INK2, marker="|", linestyle="-", linewidth=1.2, markersize=6,
                      markeredgewidth=1.2, label="Bar: p50 to p95")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(pad=0.2, rect=(0, 0.07, 1, 1))
    save(fig, "fig3_latency.pdf")


# ---- Figure 4: deferral curves, BA vs share escalated ------------------------------------------

CASCADE_LLMS = ("gpt-6-sol", "qwen3.5-9b")  # strong and cheap second stage


def fig4():
    rows = read_csv("revision/cascade_curves.csv")
    if rows is None:
        print("skip fig4_cascade.pdf: revision/cascade_curves.csv not found")
        return
    cas = load("cascade.json")  # the registered dev-chosen operating point of each cascade (test)
    llms = [l for l in CASCADE_LLMS if any(r["llm"] == l for r in rows)]
    fig, axes = plt.subplots(len(llms), 4, figsize=(DOUBLE, 1.95 * len(llms) + 0.75), squeeze=False,
                             gridspec_kw={"hspace": 0.38, "wspace": 0.28})
    for i, llm in enumerate(llms):
        for j, dp in enumerate(DPS):
            ax = axes[i, j]
            ys_all = []
            alone = None
            for dm in DMS:
                pts = sorted((float(r["escalated"]) * 100, float(r["bal_acc"]) * 100)
                             for r in rows if r["decision"] == dp and r["dm"] == dm and r["llm"] == llm)
                if not pts:
                    continue
                alone = float(next(r for r in rows if r["decision"] == dp and r["llm"] == llm)["llm_alone_bal_acc"]) * 100
                col, mk, ls = MODEL_STYLE[dm]
                ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, linestyle=ls, linewidth=1.1, zorder=2)
                op = cas[f"{dp}|{dm}|{llm}"]
                ax.plot(op["escalated"] * 100, op["bal_acc"] * 100, marker=mk, markersize=5.5, color=col,
                        markeredgecolor=INK, markeredgewidth=0.6, linestyle="none", zorder=4, clip_on=False)
                ys_all += [p[1] for p in pts]
            ax.axhline(alone, color=INK2, linestyle=(0, (3, 2)), linewidth=0.9, zorder=1)
            ys_all.append(alone)
            lo, hi = min(ys_all), max(ys_all)
            pad = 0.08 * (hi - lo)
            ax.set_ylim(lo - pad, hi + pad)
            ax.set_xlim(-3, 103)
            ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(25))
            panel_header(ax, i * 4 + j, DP_NAME[dp])
            style_axes(ax)
            if j == 0:
                ax.set_ylabel("Balanced accuracy (%)")
            if i == len(llms) - 1:
                ax.set_xlabel("Cases escalated (%)")
    handles = [Line2D([], [], color=MODEL_STYLE[dm][0], linestyle=MODEL_STYLE[dm][2], linewidth=1.1,
                      marker=MODEL_STYLE[dm][1], markersize=5.5, markeredgecolor=INK, markeredgewidth=0.6,
                      label=f"{NAMES[dm]} first") for dm in DMS]
    handles.append(Line2D([], [], color=INK2, linestyle=(0, (3, 2)), linewidth=0.9, label="LLM alone"))
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.01))
    fig.subplots_adjust(left=0.085, right=0.985, top=0.95, bottom=0.17 if len(llms) == 2 else 0.28)
    for i, llm in enumerate(llms):  # row label: the second-stage LLM
        bb = axes[i, 0].get_position()
        fig.text(0.004, (bb.y0 + bb.y1) / 2, f"Second stage: {NAMES[llm]}", rotation=90, ha="left",
                 va="center", fontsize=FS, fontweight="bold")
    save(fig, "fig4_cascade.pdf")


# ---- Figure 5: abandonment controller, killed winners vs saved steps (test) ---------------------

def fig5():
    ab = load("ABANDON-THRESHOLD.json")
    fig, ax = plt.subplots(figsize=(SINGLE, 3.2))
    ax.plot([0, 100], [0, 100], color=INK2, linewidth=0.8, linestyle=(0, (1, 1.5)), zorder=1)
    ax.text(60, 51, "Random stopping", rotation=0, fontsize=FS, color=INK2, ha="left", va="top")
    ax.plot(0, 100, marker="*", markersize=9, color=INK, linestyle="none", zorder=4, clip_on=False)
    ax.annotate("Perfect predictor", (0, 100), xytext=(7, -1), textcoords="offset points", fontsize=FS,
                color=INK2, va="center")
    model_handles = []
    for arm in ("openai-decisions", "decision-1", "jev", "gpt-4o"):
        col, _, ls = MODEL_STYLE[arm]
        e = ab[arm]
        curve = sorted(e["curve_test"], key=lambda p: p["killed"])
        ax.plot([p["killed"] * 100 for p in curve], [p["saved"] * 100 for p in curve], color=col,
                linestyle=ls, linewidth=1.3)
        t = e["targets"]["0.05"]["test"]
        ax.plot(t["killed_share"] * 100, t["saved_share"] * 100, marker="o", markersize=5, color=col,
                markeredgecolor=INK, markeredgewidth=0.5, zorder=4)
        fa = e["first_abandon_test"]
        ax.plot(fa["killed_share"] * 100, fa["saved_share"] * 100, marker="X", markersize=6, color=col,
                markeredgecolor=INK, markeredgewidth=0.5, zorder=4)
        model_handles.append(Line2D([], [], color=col, linestyle=ls, linewidth=1.3, label=NAMES[arm]))
    ax.set_xlabel("Winning runs killed (%)")
    ax.set_ylabel("Doomed-run steps saved (% of perfect)")
    ax.set_xlim(-2, 102)
    ax.set_ylim(-2, 103)
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(20))
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(20))
    style_axes(ax)
    leg1 = ax.legend(handles=model_handles, loc="lower right", frameon=True, framealpha=1, edgecolor="none")
    ax.add_artist(leg1)
    mk = [Line2D([], [], color=INK2, marker="X", linestyle="none", markersize=6, markeredgecolor=INK,
                 markeredgewidth=0.5, label="First \u2018abandon\u2019 (registered)"),
          Line2D([], [], color=INK2, marker="o", linestyle="none", markersize=5, markeredgecolor=INK,
                 markeredgewidth=0.5, label="Dev threshold, 5% target")]
    fig.legend(handles=mk, loc="lower center", ncol=1, frameon=False, bbox_to_anchor=(0.55, -0.01))
    fig.tight_layout(pad=0.2, rect=(0, 0.13, 1, 1))
    save(fig, "fig5_abandon.pdf")


# ---- Figure 6: reliability diagrams ------------------------------------------------------------

def _size(n, nmax):
    return 2.5 + 6.5 * math.sqrt(n / nmax)  # marker diameter (pt): area grows with the bin count


def fig6():
    rows = read_csv("revision/reliability_bins.csv")
    if rows is None:
        print("skip fig6_calibration.pdf: revision/reliability_bins.csv not found")
        return
    locked = load("locked-configs.json")["configs"]
    fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 2.45), sharey=True, gridspec_kw={"wspace": 0.1})
    shown = {}
    nmax = max(int(r["n"]) for r in rows)
    for k, (ax, dp) in enumerate(zip(axes, DPS)):
        ax.plot([0, 1], [0, 1], color=INK2, linewidth=0.8, linestyle=(0, (1, 1.5)), zorder=1)
        for arm in (*DMS, "gpt-4o"):
            rs = [r for r in rows if r["model"] == arm and r["decision"] == dp and int(r["n"]) > 0]
            cfgs = sorted({r["config"] for r in rs})
            if not cfgs:
                continue
            cfg = locked.get(arm, {}).get(dp) if locked.get(arm, {}).get(dp) in cfgs else cfgs[0]
            rs = sorted((r for r in rs if r["config"] == cfg), key=lambda r: float(r["mean_predicted"]))
            shown[(arm, dp)] = cfg
            col, mk, ls = MODEL_STYLE[arm]
            xs = [float(r["mean_predicted"]) for r in rs]
            ys = [float(r["observed"]) for r in rs]
            ax.plot(xs, ys, color=col, linestyle=ls, linewidth=1.0, zorder=2)
            for r, x, y in zip(rs, xs, ys):
                ax.plot(x, y, marker=mk, markersize=_size(int(r["n"]), nmax), color=col, alpha=0.85,
                        markeredgecolor="white", markeredgewidth=0.4, linestyle="none", zorder=3)
        ax.set_xlim(-0.03, 1.03)
        ax.set_ylim(-0.03, 1.03)
        ax.set_aspect("equal")
        ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.5))
        ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(0.5))
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        panel_header(ax, k, DP_NAME[dp])
        style_axes(ax)
    axes[0].set_ylabel("Observed frequency")
    fig.supxlabel("Mean predicted probability of the positive label", fontsize=FS, y=0.105)
    handles = [Line2D([], [], color=MODEL_STYLE[a][0], linestyle=MODEL_STYLE[a][2], marker=MODEL_STYLE[a][1],
                      markersize=5, markeredgecolor="white", markeredgewidth=0.4, linewidth=1.0, label=NAMES[a])
               for a in (*DMS, "gpt-4o") if any(m == a for m, _ in shown)]
    handles.append(Line2D([], [], color=INK2, linestyle=(0, (1, 1.5)), linewidth=0.8, label="Perfect calibration"))
    nice = sorted({float(f"{v:.0g}") for v in (nmax / 25, nmax / 5, nmax)})
    sizes = [Line2D([], [], color=INK2, marker="o", linestyle="none", markersize=_size(n, nmax),
                    markeredgecolor="white", label=f"n = {n:g}") for n in nice]
    fig.legend(handles=handles + sizes, loc="lower center", ncol=8, frameon=False, bbox_to_anchor=(0.5, -0.02),
               columnspacing=0.8, handlelength=1.6)
    fig.subplots_adjust(left=0.06, right=0.995, top=0.91, bottom=0.27)
    save(fig, "fig6_calibration.pdf")
    for (arm, dp), cfg in sorted(shown.items()):
        print(f"  fig6 {dp} {arm}: config {cfg}")


# ---- Glance figure (Introduction): per decision, decision models against the 13 LLMs -------------

def fig_glance():
    fig, ax = plt.subplots(figsize=(SINGLE, 2.25))
    llms = [a for a in RES["table"] if not is_dm(a)]
    for y, dp in enumerate(DPS):
        lv = sorted(RES["table"][a][dp]["tuned"]["bal_acc"] * 100 for a in llms)
        med = statistics.median(lv)
        ax.plot([lv[0], lv[-1]], [y + 0.17] * 2, color=LLM_COL, alpha=0.35, linewidth=5, solid_capstyle="round", zorder=1)
        ax.plot(lv, [y + 0.17] * len(lv), marker="o", linestyle="none", markersize=3.2, color=LLM_COL,
                markeredgecolor=INK, markeredgewidth=0.3, zorder=2)
        ax.plot([med, med], [y - 0.36, y + 0.36], color=INK, linewidth=1.3, zorder=3)
        key = BASELINES[dp][0][0]
        ax.plot(RES["baselines"][key]["ba"] * 100, y, marker="D", markersize=4.2, markerfacecolor="white",
                markeredgecolor=INK2, markeredgewidth=0.9, linestyle="none", zorder=3)
        for a in DMS:
            ax.plot(RES["table"][a][dp]["tuned"]["bal_acc"] * 100, y - 0.17, marker="s", markersize=4.6,
                    color=DM_COL, markeredgecolor="white", markeredgewidth=0.5, linestyle="none", zorder=4)
    ax.set_yticks(range(len(DPS)))
    ax.set_yticklabels([DP_NAME[d] for d in DPS])
    ax.set_ylim(len(DPS) - 0.5, -0.6)
    ax.set_xlim(48, 100)
    ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(10))
    ax.set_xlabel("Balanced accuracy (%), test")
    style_axes(ax, grid="x")
    ax.tick_params(axis="y", length=0)
    handles = [Line2D([], [], color=DM_COL, marker="s", linestyle="none", markersize=4.6, markeredgecolor="white",
                      label="Decision model (3)"),
               Line2D([], [], color=LLM_COL, marker="o", linestyle="none", markersize=3.2, markeredgecolor=INK,
                      markeredgewidth=0.3, label="LLM (13)"),
               Line2D([], [], color=INK, marker="|", linestyle="none", markersize=7, markeredgewidth=1.3,
                      label="Median LLM"),
               Line2D([], [], color=INK2, marker="D", linestyle="none", markersize=4.2, markerfacecolor="white",
                      markeredgewidth=0.9, label="Rule baseline")]
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.6, 1.01),
               columnspacing=0.7, handlelength=1.0, handletextpad=0.3)
    fig.subplots_adjust(left=0.235, right=0.97, top=0.82, bottom=0.17)
    save(fig, "fig_glance.pdf")


def main():
    global STUDY, OUT, RES, NAMES
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--study", type=Path, default=DEFAULT_STUDY, help="study v2.1 results folder")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent, help="output folder")
    a = ap.parse_args()
    STUDY, OUT = a.study.resolve(), a.out.resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    RES = load("results.json")
    NAMES = {m["arm"]: m["model"] for m in load("abstract-page/data/v21_models.json")}
    # Display-name fix (review v2, F2): the arm "gpt-6-sol" called the API model gpt-6.2-sol
    # (study code/v2/arms.py); the study files keep the old display name.
    NAMES = {a: ("GPT-6.2 Sol" if n == "GPT-6 Sol" else n) for a, n in NAMES.items()}
    for f in (fig_glance, fig1, fig2, fig3, fig4, fig5, fig6):
        f()


if __name__ == "__main__":
    main()
