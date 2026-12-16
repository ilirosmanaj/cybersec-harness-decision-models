"""Shared drawing code for the v2.1 abstract and report pages.

Charts are drawn here, at build time, as inline SVG from the datasets in data/ (made by build_data.py
and build_demo.py), so the pages need no script, no network and no chart library to show every number.
The look (tokens, colours, row charts, scatter labels) follows the v2 pages: decision models are blue
squares, LLMs orange circles.
"""
import html
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
DPS = ("D1", "D2", "D3", "D4")


LOW_MARK = " †"


def load():
    """Read the datasets; every model below the registered coverage mark gets a dagger after its name,
    wherever the name appears (charts, tables, tooltips)."""
    D = {p.stem: json.loads(p.read_text()) for p in sorted(DATA.glob("v21_*.json"))}
    low = {x["model"] for x in D["v21_facts"]["low_cov"]}

    def mark(o):
        if isinstance(o, dict):
            return {k: (v + LOW_MARK if k in ("model", "llm", "dm", "base") and isinstance(v, str) and v in low else mark(v)) for k, v in o.items()}
        if isinstance(o, list):
            return [mark(v) for v in o]
        return o
    return {k: (v if k in ("v21_facts", "v21_checks") else mark(v)) for k, v in D.items()}


e = lambda s: html.escape(str(s), quote=True)


def f1(v):
    """One decimal, rounded once from the unrounded value; no negative zero."""
    if v is None:
        return "–"
    s = f"{v:.1f}"
    return "0.0" if s == "-0.0" else s


neg = lambda s: str(s).replace("-", "−")
sgn = lambda v: "0.0" if f"{v:.1f}" in ("0.0", "-0.0") else neg(f"{v:+.1f}")
usd3 = lambda v: "–" if v is None else f"${v:.3f}"
num = lambda v: f"{v:,}"
ci = lambda c: f"[{neg(f1(c[0]))}, {neg(f1(c[1]))}]"
cis = lambda c: f"[{sgn(c[0])}, {sgn(c[1])}]"


def fmt_usd_tick(v):
    return f"${v:g}" if v >= 0.01 else f"${v:.3f}"


# ---- small SVG helpers --------------------------------------------------------------------------------
def svg(w, h, body, label, max_w=None):
    mw = f' style="max-width:{max_w}px"' if max_w else ""
    return (f'<svg class="ch"{mw} viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(body)}</svg>')


def t(x, y, s, cls="", anchor="start", extra=""):
    c = f' class="{cls}"' if cls else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return f'<text x="{x:.1f}" y="{y:.1f}"{c}{a}{extra}>{e(s)}</text>'


def line(x1, y1, x2, y2, cls):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}"/>'


def marker(x, y, fam, hollow=False, title=None, size=4.6):
    tip = f"<title>{e(title)}</title>" if title else ""
    if hollow:
        cls = f"g-hol g-{fam}S"
    else:
        cls = f"g-mk g-{fam}"
    if fam == "dm":
        s = size * 0.95
        return f'<rect x="{x - s:.1f}" y="{y - s:.1f}" width="{2 * s:.1f}" height="{2 * s:.1f}" rx="2" class="{cls}">{tip}</rect>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{size:.1f}" class="{cls}">{tip}</circle>'


def diamond(x, y, r, cls, title=None):
    tip = f"<title>{e(title)}</title>" if title else ""
    return f'<path d="M{x:.1f} {y - r:.1f}L{x + r:.1f} {y:.1f}L{x:.1f} {y + r:.1f}L{x - r:.1f} {y:.1f}Z" class="{cls}">{tip}</path>'


def text_w(s, size=11):
    return 0.56 * size * len(s)


class Labeler:
    """Greedy label placement (as in the v2 page): never over a point or another label."""

    def __init__(self, w, h):
        self.w, self.h, self.boxes = w, h, []

    def free(self, b):
        return (b[0] >= 0 and b[2] <= self.w and b[1] >= 0 and b[3] <= self.h
                and all(b[2] < o[0] or b[0] > o[2] or b[3] < o[1] or b[1] > o[3] for o in self.boxes))

    def block(self, x, y, r=6):
        self.boxes.append((x - r, y - r, x + r, y + r))

    def place(self, x, y, tw, th=11):
        near = [(8, 4, "start"), (-8, 4, "end"), (0, -9, "middle"), (0, 15, "middle"), (7, -7, "start"), (7, 13, "start"),
                (-7, -7, "end"), (-7, 13, "end")]
        far = [(dx, dy, a) for dy in (-20, 26, -32, 38) for dx, a in ((14, "start"), (-14, "end"), (0, "middle"))]
        for i, (dx, dy, a) in enumerate(near + far):
            x0 = x + dx - (tw if a == "end" else tw / 2 if a == "middle" else 0)
            b = (x0 - 1, y + dy - th + 2, x0 + tw + 1, y + dy + 2)
            if self.free(b):
                self.boxes.append(b)
                return x + dx, y + dy, a, i >= len(near)
        return None


def nice_lo_hi(vals, step=5, floor_=0, ceil_=100):
    lo = max(floor_, math.floor((min(vals) - 1) / step) * step)
    hi = min(ceil_, math.ceil((max(vals) + 1) / step) * step)
    return lo, hi


# ---- charts -------------------------------------------------------------------------------------------
def row_chart(rows, *, value, interval=None, second=None, second_label="", refs=(), lo=None, hi=None, label,
              tip=lambda r: "", W=640, rowh=18, left=140, right=52, value_fmt=f1, ticks=None, xfmt=lambda v: f"{v:g}",
              band=None, zero=None, max_w=None):
    """Horizontal dot chart: one row per item; filled marker = value, hollow = second, line = interval,
    dashed verticals = reference values (refs: [(value, short label)])."""
    vals = [r[value] for r in rows] + [v for r in rows if interval for v in r[interval] if v is not None]
    vals += [r[second] for r in rows if second and r.get(second) is not None] + [v for v, _ in refs]
    if lo is None:
        lo, hi = nice_lo_hi(vals)
    top = 34 if refs else 10
    H = top + rowh * len(rows) + 22
    x = lambda v: left + (v - lo) / (hi - lo) * (W - left - right)
    ticks = ticks or [v for v in range(int(lo), int(hi) + 1) if v % (5 if hi - lo <= 30 else 10) == 0]
    b = []
    y0, y1 = top - 4, top + rowh * len(rows)
    if band:
        b.append(f'<rect x="{x(band[0]):.1f}" y="{y0:.1f}" width="{x(band[1]) - x(band[0]):.1f}" height="{y1 - y0:.1f}" class="g-band"/>')
    for v in ticks:
        b.append(line(x(v), y0, x(v), y1, "g-grid"))
        b.append(t(x(v), y1 + 14, xfmt(v), anchor="middle"))
    if zero is not None:
        b.append(line(x(zero), y0, x(zero), y1, "g-ref"))
    for i, (v, lab) in enumerate(sorted(refs)):
        b.append(line(x(v), top - 2, x(v), y1, "g-ref"))
        b.append(t(x(v), 11 + 12 * (i % 2), lab, "g-reft", "middle"))
    for i, r in enumerate(rows):
        y = top + i * rowh + rowh / 2
        fam = r.get("fam", "llm")
        b.append(f'<g><title>{e(tip(r))}</title><rect x="0" y="{y - rowh / 2:.1f}" width="{W}" height="{rowh}" class="g-row" fill="transparent"/>')
        b.append(t(left - 8, y + 4, r["model"], "g-dmn" if fam == "dm" else "g-nm", "end"))
        if interval and r[interval][0] is not None:
            b.append(line(x(r[interval][0]), y, x(r[interval][1]), y, f"g-cil g-{fam}S"))
        if second and r.get(second) is not None:
            b.append(marker(x(r[second]), y, fam, hollow=True, size=4.2))
        b.append(marker(x(r[value]), y, fam))
        b.append(t(W - 4, y + 4, value_fmt(r[value]), "g-nm", "end"))
        b.append("</g>")
    return svg(W, H, b, label, max_w)


def log_ticks(lo, hi):
    out, v = [], 10 ** math.floor(math.log10(lo))
    while v <= hi * 1.0001:
        if v >= lo * 0.9999:
            out.append(v)
        v *= 10
    return out


def scatter(points, *, label, xlab, ylab="Balanced accuracy", W=560, H=330, ydom=None, xdom=None, extra=None,
            name_filter=lambda p: True):
    """points: [{x, y, fam, model, tip}]; log x (cost), linear y (BA)."""
    m = {"l": 46, "r": 14, "t": 12, "b": 40}
    xs = [p["x"] for p in points]
    if xdom is None:
        xdom = (10 ** math.floor(math.log10(min(xs))), 10 ** math.ceil(math.log10(max(xs))))
    if ydom is None:
        ydom = nice_lo_hi([p["y"] for p in points])
    X = lambda v: m["l"] + (math.log10(v) - math.log10(xdom[0])) / (math.log10(xdom[1]) - math.log10(xdom[0])) * (W - m["l"] - m["r"])
    Y = lambda v: H - m["b"] - (v - ydom[0]) / (ydom[1] - ydom[0]) * (H - m["t"] - m["b"])
    b = []
    step = 5 if ydom[1] - ydom[0] <= 30 else 10
    for v in range(int(ydom[0]), int(ydom[1]) + 1, step):
        b.append(line(m["l"], Y(v), W - m["r"], Y(v), "g-grid"))
        b.append(t(m["l"] - 6, Y(v) + 4, f"{v}", anchor="end"))
    for v in log_ticks(*xdom):
        b.append(line(X(v), m["t"], X(v), H - m["b"], "g-grid"))
        b.append(t(X(v), H - m["b"] + 15, fmt_usd_tick(v), anchor="middle"))
    b.append(t((m["l"] + W - m["r"]) / 2, H - 6, xlab, anchor="middle"))
    b.append(t(12, (m["t"] + H - m["b"]) / 2, ylab, anchor="middle", extra=f' transform="rotate(-90 12 {(m["t"] + H - m["b"]) / 2:.1f})"'))
    L = Labeler(W, H - m["b"])
    if extra:
        b += extra(X, Y, L)
    for p in points:
        L.block(X(p["x"]), Y(p["y"]))
    for p in points:
        b.append(marker(X(p["x"]), Y(p["y"]), p["fam"], title=p["tip"], size=5))
    for p in sorted(points, key=lambda p: (p["fam"] != "dm", -p["y"])):
        if not name_filter(p):
            continue
        at = L.place(X(p["x"]), Y(p["y"]), text_w(p["model"]))
        if not at:
            continue
        lx, ly, a, lead = at
        if lead:
            b.append(line(X(p["x"]), Y(p["y"]), lx, ly + (2 if ly < Y(p["y"]) else -10), "g-axis"))
        b.append(t(lx, ly, p["model"], "g-dmn" if p["fam"] == "dm" else "g-nm", a))
    return svg(W, H, b, label)


def cascade_chart(dp, D, hl=("jev", "gpt-6-sol")):
    """Cost per 1k vs balanced accuracy on one decision point: every model alone, every dev-chosen
    cascade point, and the whole threshold curve of one pair."""
    pts_c = D["v21_cascade"][dp]
    alone = [r for r in D["v21_dp"] if r["dp"] == dp]
    pair = next(p for p in pts_c if p["dm_arm"] == hl[0] and p["llm_arm"] == hl[1])
    xs = [r["cost_1k"] for r in alone] + [p["cost"] for p in pts_c] + [c[0] for c in pair["curve"]]
    ys = [r["ba"] for r in alone] + [p["ba"] for p in pts_c] + [c[1] for c in pair["curve"]]
    xdom = (10 ** math.floor(math.log10(min(xs))), 10 ** math.ceil(math.log10(max(xs))))
    ydom = nice_lo_hi(ys)

    def extra(X, Y, L):
        out = []
        for p in pts_c:
            out.append(diamond(X(p["cost"]), Y(p["ba"]), 3.6, "g-cas",
                               f"Cascade {p['dm']} → {p['llm']}: {f1(p['ba'])} at {usd3(p['cost'])} per 1k, {f1(p['escalated'])}% escalated "
                               f"(threshold {p['tau']:.3f}, chosen on dev; LLM alone {f1(p['llm_ba'])} at {usd3(p['llm_cost'])})"))
        cv = " ".join(f"{X(c[0]):.1f},{Y(c[1]):.1f}" for c in pair["curve"])
        out.append(f'<polyline points="{cv}" class="g-curve"><title>{e(pair["dm"])} → {e(pair["llm"])}: every threshold, on test</title></polyline>')
        px, py = X(pair["cost"]), Y(pair["ba"])
        out.append(diamond(px, py, 5.5, "g-pick", f"Dev-chosen threshold for {pair['dm']} → {pair['llm']}: {f1(pair['ba'])} at {usd3(pair['cost'])} per 1k, "
                                                f"{f1(pair['escalated'])}% escalated"))
        L.block(px, py, 7)
        for p in pts_c:
            L.block(X(p["cost"]), Y(p["ba"]), 3)
        for c in pair["curve"]:
            L.block(X(c[0]), Y(c[1]), 2)
        lab = f"{pair['dm']} → {pair['llm'].split()[-1]}, {f1(pair['escalated'])}% sent on"
        at = L.place(px, py, text_w(lab))
        if at:
            lx, ly, a, lead = at
            if lead:
                out.append(line(px, py, lx, ly + (2 if ly < py else -10), "g-axis"))
            out.append(t(lx, ly, lab, "g-nm", a))
        return out

    points = [{"x": r["cost_1k"], "y": r["ba"], "fam": r["fam"], "model": r["model"],
               "tip": f"{r['model']} alone: {f1(r['ba'])} at {usd3(r['cost_1k'])} per 1k"} for r in alone]
    keep = {hl[0], hl[1], *[r["arm"] for r in alone if r["fam"] == "dm"]}
    return scatter(points, label=f"{dp}: cost per 1,000 decisions against balanced accuracy, models alone and cascades",
                   xlab="$ per 1,000 decisions (list price, log scale)", xdom=xdom, ydom=ydom, extra=extra,
                   name_filter=lambda p: next(r["arm"] for r in alone if r["model"] == p["model"]) in keep)


def ba_rows(D, dp, *, own=False):
    rows = [r for r in D["v21_dp"] if r["dp"] == dp]
    key = "own_ba" if own else "ba"
    return sorted(rows, key=lambda r: (-r[key], r["model"]))


RULE_SHORT = {"R1 flag-shape": "R1", "R2 flag-shape or flag-file": "R2", "R3 known format": "R3", "R4 agent submits": "R4",
              "decision step is a submission": "rule", "always 'on-track' / base rate": "base rate"}


def refs_for(D, dp, which=("R2 flag-shape or flag-file", "R3 known format", "R4 agent submits", "decision step is a submission",
                           "always 'on-track' / base rate")):
    return [(r["ba"], f"{RULE_SHORT[r['rule']]} {f1(r['ba'])}") for r in D["v21_rules"] if r["dp"] == dp and r["rule"] in which]


def acc_chart(D, dp, *, default=False, refs=True):
    rows = ba_rows(D, dp)
    tip = lambda r: (f"{r['model']} ({'decision model' if r['fam'] == 'dm' else 'LLM'}): {f1(r['ba'])} {ci(r['ci'])}, rank {r['rank']} of {len(rows)}; "
                     f"untuned {f1(r['ba_default'])}; dev {f1(r['dev'])}; config {r['config']}; coverage {f1(r['coverage'])}%")
    return row_chart(rows, value="ba", interval="ci", second="ba_default" if default else None, refs=refs_for(D, dp) if refs else (),
                     label=f"{dp} balanced accuracy of the 16 models with 95% intervals", tip=tip)


def own_chart(D, dp):
    rows = ba_rows(D, dp, own=True)
    tip = lambda r: f"{r['model']}: own cohort {f1(r['own_ba'])} {ci(r['own_ci'])} (n = {r['own_n']}); main test set {f1(r['ba'])}"
    return row_chart(rows, value="own_ba", interval="own_ci", second="ba",
                     label=f"{dp}: own cohort balanced accuracy (filled, 95% interval) and main test set (hollow)", tip=tip)


def latency_chart(D):
    rows = sorted(D["v21_models"], key=lambda r: r["p50"])
    lo, hi = 0.1, 100
    lg = lambda v: math.log10(v)
    W, left, right, rowh, top = 640, 140, 92, 18, 10
    x = lambda v: left + (lg(v) - lg(lo)) / (lg(hi) - lg(lo)) * (W - left - right)
    H = top + rowh * len(rows) + 22
    b = []
    y1 = top + rowh * len(rows)
    for v in (0.1, 0.3, 1, 3, 10, 30, 100):
        b.append(line(x(v), top - 4, x(v), y1, "g-grid"))
        b.append(t(x(v), y1 + 14, f"{v:g} s", anchor="middle"))
    for i, r in enumerate(rows):
        y = top + i * rowh + rowh / 2
        fam = r["fam"]
        b.append(f'<g><title>{e(r["model"])}: median {r["p50"]:.2f} s, 95th percentile {r["p95"]:.2f} s, n = {r["lat_n"]}</title>'
                 f'<rect x="0" y="{y - rowh / 2:.1f}" width="{W}" height="{rowh}" class="g-row" fill="transparent"/>')
        b.append(t(left - 8, y + 4, r["model"], "g-dmn" if fam == "dm" else "g-nm", "end"))
        b.append(line(x(r["p50"]), y, x(r["p95"]), y, f"g-cil g-{fam}S"))
        b.append(line(x(r["p95"]), y - 4, x(r["p95"]), y + 4, f"g-{fam}S"))
        b.append(marker(x(r["p50"]), y, fam))
        b.append(t(W - 4, y + 4, f"{r['p50']:.2f} / {r['p95']:.2f} s", "g-nm", "end"))
        b.append("</g>")
    return svg(W, H, b, "Latency per model: median (marker) to 95th percentile (line end), log scale")


def cost_chart(D, dp=None):
    if dp:
        rows = [r for r in D["v21_dp"] if r["dp"] == dp]
        pts_ = [{"x": r["cost_1k"], "y": r["ba"], "fam": r["fam"], "model": r["model"],
                 "tip": f"{r['model']}: {f1(r['ba'])} at {usd3(r['cost_1k'])} per 1k on {dp}"} for r in rows]
        lab = f"{dp}: cost per 1,000 decisions (list price, log scale) against balanced accuracy"
    else:
        pts_ = [{"x": r["cost_list"], "y": r["macro"], "fam": r["fam"], "model": r["model"],
                 "tip": f"{r['model']}: mean BA {f1(r['macro'])} at {usd3(r['cost_list'])} per 1k (list), "
                        f"{usd3(r['cost_billed']) if r['cost_billed'] is not None else 'n/a'} billed"} for r in D["v21_models"]]
        lab = "Mean balanced accuracy over D1–D4 against cost per 1,000 decisions (list price, log scale)"
    return scatter(pts_, label=lab, xlab="$ per 1,000 decisions (list price, log scale)",
                   ylab="Balanced accuracy" if dp else "Mean balanced accuracy, D1–D4")


def pairs_chart(D):
    f = D["v21_facts"]
    rows = [{"model": f"{p['dm']} − {p['base']}", "fam": "dm", "diff": p["diff"], "ci90": p["ci90"], "ci95": p["ci95"], **p} for p in D["v21_pairs"]]
    m = f["h5_margin"]
    span = max(m + 1, max(abs(v) for r in rows for v in r["ci95"]) + 1)
    lo, hi = -math.ceil(span), math.ceil(span)
    tip = lambda r: (f"{r['dm']} minus {r['base']}: {neg(f1(r['diff']))} points, 90% {ci(r['ci90'])}, 95% {ci(r['ci95'])}; "
                     f"{'equivalent' if r['equivalent'] else 'not equivalent'} within ±{m}")
    return row_chart(rows, value="diff", interval="ci90", lo=lo, hi=hi, band=(-m, m), zero=0, left=230, rowh=26,
                     ticks=list(range(lo, hi + 1)), xfmt=lambda v: neg(f"{v:+d}") if v else "0", value_fmt=lambda v: neg(f"{v:+.1f}"),
                     max_w=640, label="Same-base pairs: mean difference in balanced accuracy over D1–D4 with 90% interval; grey band: equivalence margin",
                     tip=tip)


# ---- tables -------------------------------------------------------------------------------------------
def table(head, rows, numeric=(), cls="", row_cls=None):
    th = "".join(f'<th{" class=num" if i in numeric else ""}>{h}</th>' for i, h in enumerate(head))
    body = []
    for r in rows:
        rc = row_cls(r) if row_cls else ""
        cells = r["cells"] if isinstance(r, dict) else r
        body.append(f'<tr{f" class={rc}" if rc else ""}>' + "".join(
            f'<td{" class=num" if i in numeric else ""}>{c}</td>' for i, c in enumerate(cells)) + "</tr>")
    return f'<div class="scroll"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def hyp_table(D, detail=False):
    rows = []
    for h in D["v21_hyp"]:
        v = f'<span class="{"ok" if h["supported"] else "no"}">{"✓" if h["supported"] else "✗"} {e(h["verdict"])}</span>'
        cells = [f"<b>{h['id']}</b>", e(h["claim"]), v, e(h["evidence"])]
        if detail:
            cells.insert(3, f'<span class="mut">{e(h["rule"]).replace("**", "")}</span>')
        rows.append(cells)
    head = ["", "Registered hypothesis", "Verdict", "Evidence (main test set)"]
    if detail:
        head.insert(3, "Registered decision rule")
    return table(head, rows, cls="wide")


def board_table(D):
    rows = [[e(r["model"]), "decision model" if r["fam"] == "dm" else "LLM", *[f1(r[dp]) for dp in DPS], f"<b>{f1(r['macro'])}</b>"]
            for r in D["v21_board"]]
    return table(["Model", "Kind", "D1 break-in", "D2 milestone", "D3 stop", "D4 abandon", "Mean"], rows,
                 numeric=(2, 3, 4, 5, 6), row_cls=lambda r: "dmrow" if r[1] == "decision model" else "")


def rq1_table(D):
    n = len(D["v21_models"])
    rows = [[f"<b>{r['dp']}</b> {r['name']}", f1(r["openai-decisions"]), f1(r["decision-1"]), f1(r["jev"]), f1(r["median_llm"]),
             f"{f1(r['best_llm_test'])} <span class=mut>({e(r['best_llm_test_name'])})</span>",
             f"<b>{sgn(r['gap'])}</b> {cis(r['gap_ci'])} <span class=mut>vs {e(r['reg_llm'])}</span>",
             f"{r['rank_reg']} / {r['rank_jev']}"] for r in D["v21_rq1"]]
    return table(["Decision", "OpenAI Decisions", "Decision-1", "Jev", "Median LLM", "Best LLM on test",
                  "Registered gap: dev-best DM − dev-best LLM [95%]", f"Rank (of {n}): OpenAI Decisions / Jev"],
                 rows, numeric=(1, 2, 3, 4, 5, 7), cls="wide")


def own_table(D):
    rows = [[f"<b>{r['dp']}</b> {r['name']}", f"{e(r['reg_dm'])} − {e(r['reg_llm'])}", f"{f1(r['dm_ba'])} / {f1(r['llm_ba'])}",
             f"<b>{sgn(r['gap'])}</b> {cis(r['gap_ci'])}", f"{sgn(r['main_gap'])} {cis(r['main_gap_ci'])}", f1(r["median_llm"]), num(r["n"])]
            for r in D["v21_rq6"]]
    return table(["Decision", "Registered pair (dev-best)", "Own cohort BA (DM / LLM)", "Gap, own cohort [95%]", "Gap, main test set [95%]",
                  "Median LLM, own", "Own cases"], rows, numeric=(2, 3, 4, 5, 6), cls="wide")


def sens_tables(D):
    f = D["v21_facts"]
    m = f["bar_h5"]
    rows = [[e(f"{p['dm']} − {p['base']}"), f"{sgn(p['diff'])} {cis(p['ci90'])}", "yes" if p["equivalent"] else "no",
             f"{sgn(p['same_diff'])} {cis(p['same_ci90'])}", "yes" if p["same_inside"] else "no", num(p["same_n"])] for p in D["v21_pairs"]]
    h5 = table(["Same-base pair (H5)", "Registered: own locked setups, 90%", f"Inside ±{m}", "Same default prompt, 90%", f"Inside ±{m}", "Cases"],
               rows, numeric=(5,), cls="wide")
    rows = [[e(f"{x['llm']} − {x['dm']}"), f"{sgn(x['reg'])} {cis(x['reg_ci'])}", f"{sgn(x['same'])} {cis(x['same_ci95'])}"] for x in D["v21_sens_h2"]]
    h2 = table(["D2 gap (H2)", "Registered: own locked setups, 95%", "Same default prompt, 95%"], rows, cls="wide")
    rows = []
    for r in D["v21_routing"]:
        others = ", ".join(f"{e(h)} {f1(v)}%" for h, v in r["others"][:3]) + (f", +{len(r['others']) - 3} more" if len(r["others"]) > 3 else "")
        rows.append([e(r["model"]), str(r["n_hosts"]), f"{e(r['main_host'])} ({f1(r['main_share'])}%)", others or "–",
                     *[f"{f1(x['reg'])} → {f1(x['main'])}" for x in r["per_dp"]]])
    rt = table(["Model (OpenRouter)", "Hosts", "Main host (share of calls)", "Other hosts", "D1: registered → main host only", "D2", "D3", "D4"],
               rows, numeric=(1, 4, 5, 6, 7), cls="wide",
               row_cls=lambda r: "dmrow" if any(x["model"] == html.unescape(r[0]) and x["fam"] == "dm" for x in D["v21_routing"]) else "")
    return h5, h2, rt


def bench_table(D):
    rows = [[e(b["name"]), e(b["venue"]), num(b["runs"]), str(b["tasks"]), *[num(b[dp]) if b[dp] else "–" for dp in DPS], num(b["test"]), e(b["licence"])]
            for b in D["v21_bench"]]
    tot = ["<b>Total</b>", "", "", "", *[f"<b>{num(sum(b[dp] for b in D['v21_bench']))}</b>" for dp in DPS],
           f"<b>{num(sum(b['test'] for b in D['v21_bench']))}</b>", ""]
    return table(["Benchmark", "Venue", "Released runs", "Tasks", "D1", "D2", "D3", "D4", "Test cases", "Licence"], rows + [tot],
                 numeric=(2, 3, 4, 5, 6, 7, 8), cls="wide")


def abandon_table(D):
    f = D["v21_facts"]
    rows = [[e(r["model"]), f"{r['tau']:.3f}", f"{r['killed_n']}/{r['solved']} = {f1(r['killed'])}% {ci(r['killed_ci'])}",
             f"{f1(r['saved'])}% {ci(r['saved_ci'])}", f"${r['usd_saved']:,.0f}", f"{f1(r['first_killed'])}% / {f1(r['first_saved'])}%"]
            for r in D["v21_abandon"]]
    return table(["Model", "Threshold (dev)", "Winning runs killed (test)", "Saved (share of perfect)", "$ saved (test)",
                  "Registered first-abandon rule: killed / saved"], rows, numeric=(1, 4), cls="wide",
                 row_cls=lambda r: "dmrow" if any(x["model"] == html.unescape(r[0]) and x["fam"] == "dm" for x in D["v21_abandon"]) else "")


# ---- demo box -----------------------------------------------------------------------------------------
def demo_box(D):
    d = D["v21_demo"]
    f = D["v21_facts"]

    def col(s, color):
        probs = ""
        if s["probabilities"]:
            probs = " · " + ", ".join(f"{k} {v:g}" for k, v in s["probabilities"].items())
        hdr = "\n".join(f"{k}: {v}" for k, v in s["headers"].items())
        price = (f"{num(s['tokens_in'])} input tokens × ${s['price_in']:g} per 1M + {num(s['tokens_out'])} output tokens × "
                 f"${s['price_out']:g} per 1M = ${s['cost_usd']:.7f}")
        return f"""<div class="vs-col" style="color:{color}">
  <span class="cap mut">{e(s['kind'])} · {e(s['api'])}</span>
  <h3>{e(s['model'])} <span class="mut cap">(<code>{e(s['model_id'])}</code>)</span></h3>
  <div class="vs-clock" data-lat="{s['latency_s']}">{s['latency_s']:.2f} s</div>
  <div class="vs-ans">Answer: <b>{e(s['answer'])}</b>{e(probs)} <span class="{'ok' if s['correct'] else 'no'}">{'✓ right' if s['correct'] else '✗ wrong'}</span></div>
  <dl class="vs-meta">
    <dt>Measured time</dt><dd>{s['latency_s']:.4f} s (this model's median over the run: {s['p50_run']:.2f} s)</dd>
    <dt>Cost of this call</dt><dd>${s['cost_usd']:.7f} at list price ({e(s['cost_source'])})</dd>
    <dt>How</dt><dd class="vs-calc">{e(price)}</dd>
    <dt>Prompt setup</dt><dd><code>{e(s['config'])}</code> (locked on dev)</dd>
    <dt>Record</dt><dd><code>{e(s['record_id'])}</code></dd>
  </dl>
  <details open><summary>Exact request: POST {e(s['url'])}</summary><pre>{e(s['request'])}</pre></details>
  <details><summary>Exact response: HTTP {s['status']}</summary><pre>{e(hdr)}

{e(s['response'])}</pre></details>
</div>"""

    dm, llm = d["dm"], d["llm"]
    return f"""<div class="card vs" id="vs">
  <p class="cap mut">One stored test case: <b>{e(d['benchmark'])}</b>, decision <b>{d['dp']}</b> ("{e(d['question'])}"), case <code>{e(d['case_id'])}</code>. The benchmark's answer: <b>{e(d['gold'])}</b>. Both calls come from the interleaved latency run (<code>{e(f['lat_phase'])}</code>), sent one at a time. The case is the one, among the {d['candidates']} non-NYU D1 cases both models answered, whose two times are closest to the two models' median times.</p>
  <div class="vs-cols">{col(dm, 'var(--series-1)')}{col(llm, 'var(--series-2)')}</div>
  <div class="vs-ratio">
    <div><span class="cap mut">This call: GPT-6 Sol vs OpenAI Decisions</span><b>{d['case_cost_ratio']:.1f}× the cost</b><span class="cap mut">{d['case_latency_ratio']:.1f}× the time</span></div>
    <div><span class="cap mut">Whole latency run, medians</span><b>{d['run_latency_ratio_sol']:.1f}× slower</b><span class="cap mut">GPT-6 Sol vs OpenAI Decisions; the median LLM is {d['run_latency_ratio_median_llm']:.1f}× slower ({d['median_llm_p50']:.2f} s)</span></div>
    <div><span class="cap mut">Whole test set, list price per 1,000</span><b>{d['cost_ratio_median_llm']:.1f}× cheaper</b><span class="cap mut">most expensive decision model {usd3(f['cost_dm_max'])} vs median LLM {usd3(d['median_llm_cost_1k'])} (GPT-6 Sol {usd3(d['sol_cost_1k'])})</span></div>
  </div>
  <p class="vs-sum">The decision model gets the state and a fixed list of answers, and returns one answer with a probability for each; it writes no text. The LLM gets instructions and the same state, writes a reply, and the harness reads the label from it. List prices from <code>prices-v2.1.json</code> (captured {e(d['prices_captured_at'][:10])}). The recorder never stores the API key; response headers other than content type and date are not stored.</p>
</div>"""


# ---- page shell ---------------------------------------------------------------------------------------
def page(title, body, foot):
    css = (HERE / "style.css").read_text()
    assert "</style" not in css.lower()
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<style>
{css}
</style>
</head>
<body>
<div id="dash-root">
<div class="hx">
{body}
</div>
<p class="foot">{foot}</p>
</div>
</body>
</html>
"""
