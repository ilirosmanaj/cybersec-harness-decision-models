"""Build the extended report page.

    python3 build_page.py                          # page.src.html -> index.html (the dashboard's page)
    python3 build_page.py --offline OUT --data DIR --d3 PATH
                                                    # also one standalone HTML file that opens offline

In page.src.html a number from the data is written as a placeholder, so every figure stays a marked
drawing that reads its dataset:

    [[key|fmt]]                  a value of the v2_study facts (field "value", row key=<key>)
    [[source:field:col=val|fmt]] a value of any other dataset

fmt is one of the page's formats (int, pct, s, sec, usd, usd3, pts, abs, x) or empty.
"""

import argparse
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
DATASETS = ("v2_dp", "v2_models", "v2_hyp", "v2_pairs", "v2_bench", "v2_phases", "v2_study", "v2_own", "v2_own_agents",
            "v2_abandon_th", "v2_rules", "v2_hybrid", "v2_roster", "v2_dq", "v2_evidence", "cohorts")
PH = re.compile(r"\[\[(.+?)\]\]")
FMTS = {"int", "pct", "s", "sec", "usd", "usd3", "pts", "abs", "x"}


def span(m):
    inner = m.group(1)
    head, _, tail = inner.rpartition("|")
    ref, fmt = (head, tail) if head and tail in FMTS else (inner, "")
    if ":" in ref:
        source, field, where = ref.split(":", 2)
    else:
        source, field, where = "v2_study", "value", "key=" + ref
    f = f' data-fmt="{fmt}"' if fmt else ""
    return (f'<span data-draw="v" class="dash-skeleton" data-source="{source}" data-field="{field}" '
            f'data-where="{where}"{f}>—</span>')


def page():
    src = (HERE / "page.src.html").read_text()
    out = PH.sub(span, src)
    left = re.findall(r"\[\[|\]\]", out)
    if left:
        raise SystemExit(f"unexpanded placeholder markers: {len(left)}")
    return out


def offline(html, data_dir, d3_path):
    """One file: the page's own markup, its stylesheet and script inlined, the datasets and a small
    stand-in for the dashboard's `dash` API (data, draw, colors), and d3."""
    css = (HERE / "style.css").read_text()
    js = (HERE / "app.js").read_text()
    d3 = Path(d3_path).read_text()
    for t in (css, js, d3):
        assert "</script" not in t.lower() and "</style" not in t.lower()
    data = {n: json.loads((Path(data_dir) / f"{n}.json").read_text()) for n in DATASETS}
    data_js = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    body = re.sub(r"<meta[^>]*>|<link[^>]*>|<script[^>]*></script>", "", html).strip()
    tokens = (HERE / "offline-tokens.css").read_text()
    runtime = """
window.dash = (() => {
  const DATA = %s;
  const draws = {};
  const run = (name) => { for (const el of document.querySelectorAll('[data-draw="' + name + '"]')) { try { draws[name](el); } catch (e) { console.error(name, e); } } };
  return {
    colors: [1, 2, 3, 4, 5, 6, 7, 8].map((i) => 'var(--series-' + i + ')'),
    data(id) { return DATA[id] ? {status: 'ok', data: DATA[id]} : {status: 'missing', data: []}; },
    onData(fn) { fn(); },
    draw(name, fn) { if (typeof fn === 'function') draws[name] = fn; else run(name); },
    runAll() { for (const n of Object.keys(draws)) run(n); },
  };
})();
""" % data_js
    boot = """
{
  const root = document.getElementById('dash-root');
  dash.runAll();
  let w = root.clientWidth;
  new ResizeObserver(() => { if (root.clientWidth !== w) { w = root.clientWidth; dash.runAll(); } }).observe(root);
}
"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Can a cheap decision model make the calls inside a hacking agent? Extended report (study v2)</title>
<style>{tokens}
{css}</style>
<script>{d3}</script>
<script>{runtime}</script>
</head>
<body>
<div id="dash-root">
{body}
<p class="foot">Offline copy of the extended report, built from the study's data files. Every number on this page is computed by the
scripts in <code>paper/experiments/v2/</code> of the study repository from the stored model calls.</p>
</div>
<script>{js}</script>
<script>{boot}</script>
</body>
</html>
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--offline")
    ap.add_argument("--data")
    ap.add_argument("--d3")
    a = ap.parse_args(argv)
    html = page()
    (HERE / "index.html").write_text(html)
    print(f"index.html {len(html.encode()):,} bytes")
    if a.offline:
        Path(a.offline).write_text(offline(html, a.data, a.d3))
        print(f"{a.offline} {Path(a.offline).stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
