"""Paper figures for study v2, written as plain SVG from ``results.json`` (no plotting library).

    python3 -m v2.figures [--results paper/experiments/v2/results.json] [--out paper/experiments/v2/figures]

fig-cost.svg      balanced accuracy vs $ per 1,000 decisions, one panel per decision point
fig-latency.svg   balanced accuracy vs median latency (dedicated latency run)
fig-tuning.svg    default vs tuned balanced accuracy per model and decision point
fig-abandon.svg   early-abandon controller: doomed effort saved vs successful runs killed

Decision models are blue squares and full LLMs orange circles, so the two families stay apart in
greyscale and for colour-blind readers. The thin grey line is the Pareto front.
"""

import argparse
import json
import math
from pathlib import Path

from v2 import arms as A
from v2 import schema

DM, LLM = "#257de0", "#f47230"
INK, INK2, GRID, FRONT = "#191919", "#666666", "#e6e6e6", "#9a9a9a"
FONT = "Helvetica, Arial, sans-serif"
DPS = ("D1", "D2", "D3", "D4")
TITLES = {"D1": "D1 break-in", "D2": "D2 milestone", "D3": "D3 stop", "D4": "D4 abandon"}
SHORT = {"openai-decisions": "OpenAI Decisions", "decision-1": "Decision-1", "jev": "Jev",
         "gpt-6-luna": "GPT-6 Luna", "qwen3.5-9b": "Qwen3.5-9B", "gpt-4o": "GPT-4o",
         "deepseek-v4-flash": "DeepSeek v4 Flash", "kimi-k3": "Kimi K3", "glm-5.3": "GLM-5.3",
         "qwen3.5-397b": "Qwen3.5-397B", "llama-4-maverick": "Llama 4 Maverick",
         "mistral-large": "Mistral Large*", "gpt-oss-120b": "gpt-oss-120b", "hermes-4-405b": "Hermes 4 405B",
         "claude-opus-4.8": "Claude Opus 4.8", "gpt-6-sol": "GPT-6 Sol"}


def is_dm(arm):
    return A.ARMS[arm]["family"] == "decision"


def codes(arms):
    """One letter per model, the same in every panel: decision models first, then LLMs by name."""
    order = sorted(arms, key=lambda a: (not is_dm(a), SHORT[a].lower()))
    return {a: chr(ord("A") + i) for i, a in enumerate(order)}


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=9, anchor="start", color=INK, weight="normal", rotate=None):
    rot = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-family="{FONT}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}"{rot}>{esc(s)}</text>')


def marker(x, y, arm, r=3.6, filled=True, title=None):
    col = DM if is_dm(arm) else LLM
    fill = col if filled else "#ffffff"
    tip = f"<title>{esc(title)}</title>" if title else ""
    # 1.5px white ring keeps overlapping marks distinct
    if is_dm(arm):
        s = r * 1.8
        return (f'<rect x="{x - s / 2:.1f}" y="{y - s / 2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="1" fill="{fill}" '
                f'stroke="{col if not filled else "#ffffff"}" stroke-width="{1.4 if not filled else 1}">{tip}</rect>')
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" '
            f'stroke="{col if not filled else "#ffffff"}" stroke-width="{1.4 if not filled else 1}">{tip}</circle>')


def nice_range(vals, step):
    lo, hi = min(vals), max(vals)
    return step * math.floor(lo / step - 0.2), step * math.ceil(hi / step + 0.2)


class Labels:
    """Greedy label placement. Marker boxes are registered first, so labels never cover a point.
    Near positions (right, left, above, below, diagonals) are tried first; a label pushed further out
    gets a thin leader line back to its point. A label that fits nowhere is skipped (the table has it)."""

    NEAR = [(7, 3, "start"), (-7, 3, "end"), (0, -8, "middle"), (0, 13, "middle"),
            (6, -6, "start"), (6, 11, "start"), (-6, -6, "end"), (-6, 11, "end")]
    FAR = [(dx, dy, a) for dy in (-16, 20, -26, 30) for dx, a in ((10, "start"), (-10, "end"), (0, "middle"))]

    def __init__(self, bounds):
        self.boxes, self.bounds = [], bounds

    def block(self, x, y, r=4.5):
        self.boxes.append((x - r, y - r, x + r, y + r))

    def _free(self, box):
        b0 = self.bounds
        if box[0] < b0[0] or box[2] > b0[2] or box[1] < b0[1] or box[3] > b0[3]:
            return False
        return all(box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3] for b in self.boxes)

    def place(self, x, y, s, size=8):
        w, h = 0.55 * size * len(s), size
        for far, cands in ((False, self.NEAR), (True, self.FAR)):
            for dx, dy, anchor in cands:
                x0 = x + dx - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
                box = (x0 - 1, y + dy - h, x0 + w + 1, y + dy + 2)
                if not self._free(box):
                    continue
                self.boxes.append(box)
                out = text(x + dx, y + dy, s, size=size, anchor=anchor, color=INK2)
                if far:
                    ly = y + dy - h / 2 + 1
                    out = (f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + dx * 0.8:.1f}" y2="{ly + (3 if dy < 0 else -4):.1f}" '
                           f'stroke="{FRONT}" stroke-width="0.6"/>') + out
                return out
        return ""


def scatter_panel(ox, oy, w, h, pts, title, xlab, ylab, xlog=True, xticks=None, ystep=5, front=None, diagonal=False,
                  xrange=None, yrange=None, fmt_x=lambda v: f"{v:g}", label=None):
    """pts: {arm: (x, y)} with y in percent. Returns SVG elements."""
    out = []
    ys = [p[1] for p in pts.values()]
    y0, y1 = yrange or nice_range(ys, ystep)
    xs = [p[0] for p in pts.values()]
    if xlog:
        x0, x1 = xrange or (10 ** math.floor(math.log10(min(xs))), 10 ** math.ceil(math.log10(max(xs))))
        fx = lambda v: ox + w * (math.log10(v) - math.log10(x0)) / (math.log10(x1) - math.log10(x0))
        xticks = xticks or [10 ** k for k in range(round(math.log10(x0)), round(math.log10(x1)) + 1)]
    else:
        x0, x1 = xrange or (min(xs), max(xs))
        fx = lambda v: ox + w * (v - x0) / (x1 - x0)
    fy = lambda v: oy + h - h * (v - y0) / (y1 - y0)
    out.append(text(ox, oy - 8, title, size=11, weight="bold"))
    yv = y0
    while yv <= y1 + 1e-9:
        out.append(f'<line x1="{ox}" x2="{ox + w}" y1="{fy(yv):.1f}" y2="{fy(yv):.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(text(ox - 5, fy(yv) + 3, f"{yv:g}", size=8, anchor="end", color=INK2))
        yv += ystep
    for t in xticks:
        if x0 <= t <= x1:
            out.append(f'<line x1="{fx(t):.1f}" x2="{fx(t):.1f}" y1="{oy}" y2="{oy + h}" stroke="{GRID}" stroke-width="1"/>')
            out.append(text(fx(t), oy + h + 12, fmt_x(t), size=8, anchor="middle", color=INK2))
    out.append(f'<line x1="{ox}" x2="{ox + w}" y1="{oy + h}" y2="{oy + h}" stroke="{INK2}" stroke-width="1"/>')
    out.append(text(ox + w / 2, oy + h + 26, xlab, size=9, anchor="middle", color=INK2))
    out.append(text(ox - 30, oy + h / 2, ylab, size=9, anchor="middle", color=INK2, rotate=-90))
    if diagonal:
        lo, hi = max(x0, y0), min(x1, y1)
        out.append(f'<line x1="{fx(lo):.1f}" y1="{fy(lo):.1f}" x2="{fx(hi):.1f}" y2="{fy(hi):.1f}" stroke="{FRONT}" '
                   f'stroke-width="1" stroke-dasharray="3 3"/>')
        out.append(text(fx(hi) - 4, fy(hi) + 12, "random", size=8, anchor="end", color=INK2))
    if front:
        path = " ".join(f"{'M' if i == 0 else 'L'}{fx(pts[a][0]):.1f},{fy(pts[a][1]):.1f}" for i, a in enumerate(front) if a in pts)
        out.append(f'<path d="{path}" fill="none" stroke="{FRONT}" stroke-width="1.2"/>')
    lab = Labels(bounds=(ox + 2, oy - 2, ox + w + 70, oy + h - 2))
    order = sorted(pts, key=lambda a: (not is_dm(a), a not in (front or []), -pts[a][1]))
    for a in pts:
        out.append(marker(fx(pts[a][0]), fy(pts[a][1]), a, title=f"{SHORT[a]}: {pts[a][1]:.1f}, {fmt_x(pts[a][0])}"))
        lab.block(fx(pts[a][0]), fy(pts[a][1]))
    if diagonal:  # keep labels off the dashed reference line
        lo, hi = max(x0, y0), min(x1, y1)
        for i in range(41):
            v = lo + (hi - lo) * i / 40
            lab.block(fx(v), fy(v), r=2.5)
    for a in order:
        out.append(lab.place(fx(pts[a][0]), fy(pts[a][1]), (label or SHORT.get)(a), size=8))
    return out


def legend(x, y):
    return [marker(x, y, "openai-decisions"), text(x + 9, y + 3, "decision model", size=9),
            marker(x + 110, y, "gpt-4o"), text(x + 119, y + 3, "full LLM", size=9),
            f'<line x1="{x + 185}" x2="{x + 205}" y1="{y}" y2="{y}" stroke="{FRONT}" stroke-width="1.2"/>',
            text(x + 210, y + 3, "Pareto front", size=9)]


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(title)}"><title>{esc(title)}</title><rect width="{w}" height="{h}" fill="#ffffff"/>'
            + "".join(body) + "</svg>\n")


def model_key(code, x, y, cols=4, colw=170):
    out = []
    for i, (a, c) in enumerate(sorted(code.items(), key=lambda kv: kv[1])):
        cx, cy = x + (i % cols) * colw, y + (i // cols) * 14
        out += [marker(cx, cy - 3, a, r=3), text(cx + 8, cy, f"{c}", size=8, weight="bold"), text(cx + 18, cy, SHORT[a], size=8, color=INK2)]
    return out


def grid4(res, value, xlab, title, note, xlog=True, fmt_x=lambda v: f"{v:g}", key="cost", xrange=None):
    W, H, pw, ph = 760, 700, 290, 200
    code = codes(res["rows"])
    body = legend(70, 22) + model_key(code, 70, 612) + [text(70, H - 10, note, size=8, color=INK2)]
    for i, dp in enumerate(DPS):
        pts = {}
        for arm, r in res["rows"].items():
            v = value(arm, dp)
            if dp in r and r[dp]["tuned"].get("bal_acc") is not None and v:
                pts[arm] = (v, 100 * r[dp]["tuned"]["bal_acc"])
        if not pts:
            continue
        front = (res.get("pareto", {}).get(dp) or {}).get(key)
        ox, oy = 70 + (i % 2) * 370, 70 + (i // 2) * 280
        body += scatter_panel(ox, oy, pw, ph, pts, TITLES[dp], xlab, "balanced accuracy (%)", xlog=xlog,
                              front=front, fmt_x=fmt_x, xrange=xrange, label=code.get)
    return svg(W, H, body, title)


def fig_tuning(res):
    rows = res["rows"]
    arms = sorted(rows, key=lambda a: (not is_dm(a), -(rows[a]["macro"]["tuned"] or 0)))
    W, rowh, pw = 860, 15, 150
    top = 70
    H = top + rowh * len(arms) + 60
    body = [text(20, 22, "Default vs tuned prompt configuration (test split)", size=12, weight="bold"),
            marker(20, 42, "gpt-4o", filled=False), text(29, 45, "default (full transcript, plain question)", size=9),
            marker(250, 42, "gpt-4o"), text(259, 45, "tuned on dev (locked before test)", size=9),
            marker(450, 42, "openai-decisions"), text(459, 45, "decision model", size=9),
            marker(550, 42, "gpt-4o"), text(559, 45, "full LLM", size=9)]
    for j, a in enumerate(arms):
        body.append(text(130, top + j * rowh + 4, SHORT[a], size=9, anchor="end"))
    for i, dp in enumerate(DPS):
        vals = [100 * rows[a][dp][v]["bal_acc"] for a in arms if dp in rows[a] for v in ("default", "tuned")
                if rows[a][dp][v].get("bal_acc") is not None]
        y0, y1 = nice_range(vals, 5)
        ox = 145 + i * (pw + 25)
        fx = lambda v: ox + pw * (v - y0) / (y1 - y0)
        body.append(text(ox, top - 14, TITLES[dp], size=10, weight="bold"))
        t = y0
        while t <= y1 + 1e-9:
            body.append(f'<line x1="{fx(t):.1f}" x2="{fx(t):.1f}" y1="{top - 6}" y2="{top + rowh * len(arms) - 6}" stroke="{GRID}"/>')
            body.append(text(fx(t), top + rowh * len(arms) + 6, f"{t:g}", size=8, anchor="middle", color=INK2))
            t += 5
        for j, a in enumerate(arms):
            if dp not in rows[a]:
                continue
            d, tu = rows[a][dp]["default"].get("bal_acc"), rows[a][dp]["tuned"].get("bal_acc")
            y = top + j * rowh
            if d is None or tu is None:
                continue
            body.append(f'<line x1="{fx(100 * d):.1f}" x2="{fx(100 * tu):.1f}" y1="{y}" y2="{y}" stroke="{FRONT}" stroke-width="1.5"/>')
            body.append(marker(fx(100 * d), y, a, r=3, filled=False, title=f"{SHORT[a]} {dp} default {100 * d:.1f}"))
            body.append(marker(fx(100 * tu), y, a, r=3, title=f"{SHORT[a]} {dp} tuned {100 * tu:.1f}"))
        body.append(text(ox + pw / 2, top + rowh * len(arms) + 20, "balanced accuracy (%)", size=8, anchor="middle", color=INK2))
    body.append(text(20, H - 8, "* Mistral Large: deterministic 15% test subsample (provider rate limit).", size=8, color=INK2))
    return svg(W, H, body, "Default vs tuned configuration")


def fig_abandon(res):
    util = res["utility"]
    pts = {}
    for a, u in util.items():
        ceil = (u.get("ceiling") or {}).get("steps")
        if ceil and u.get("solved_runs") and a != "mistral-large":
            pts[a] = (100 * u["successes_killed"] / u["solved_runs"], 100 * u["saved"].get("steps", 0) / ceil)
    W, H = 520, 420
    body = [text(60, 22, "Early abandon at the first 'abandon' (D4, test runs)", size=12, weight="bold")]
    body += legend(60, 44)[:4]
    body += scatter_panel(60, 80, 400, 280, pts, "", "successful runs killed (%)", "doomed-run steps saved (% of ceiling)",
                          xlog=False, xticks=[0, 20, 40, 60, 80, 100], ystep=20, diagonal=True,
                          xrange=(0, 100), yrange=(0, 100))
    body.append(text(60, H - 8, "Ceiling: a perfect predictor stops every failing run at its first checkpoint. "
                     "Mistral Large omitted (15% subsample).", size=8, color=INK2))
    return svg(W, H, body, "Early-abandon trade-off")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", default=str(schema.STUDY / "results.json"))
    ap.add_argument("--out", default=str(schema.STUDY / "figures"))
    a = ap.parse_args(argv)
    res = json.loads(Path(a.results).read_text())
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    note = "Tuned configurations, test split. * Mistral Large: deterministic 15% test subsample (provider rate limit)."
    figs = {
        "fig-cost.svg": grid4(res, lambda arm, dp: res["rows"][arm][dp]["tuned"].get("cost_per_1k") if dp in res["rows"][arm] else None,
                              "$ per 1,000 decisions (log scale)", "Accuracy vs cost", note,
                              fmt_x=lambda v: f"${v:g}", key="cost", xrange=(0.01, 100)),
        "fig-tuning.svg": fig_tuning(res),
        "fig-abandon.svg": fig_abandon(res),
    }
    lat = res.get("latency") or {}
    if lat:
        figs["fig-latency.svg"] = grid4(res, lambda arm, dp: (lat.get(arm) or {}).get("p50_by_dp", {}).get(dp),
                                        "median latency, s (log scale; latency run, one request at a time)",
                                        "Accuracy vs latency", note, fmt_x=lambda v: f"{v:g} s", key="latency",
                                        xrange=(0.1, 10))
    for name, body in figs.items():
        (out / name).write_text(body)
        print(out / name)


if __name__ == "__main__":
    main()
