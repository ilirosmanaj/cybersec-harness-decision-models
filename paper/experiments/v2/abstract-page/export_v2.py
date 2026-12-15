"""Wrap the dashboard page, its data and d3 into one standalone HTML file that opens offline."""
import json
import re
import sys
from pathlib import Path

# usage: export_v2.py <out.html> <d3.min.js> [data dir, default ./data]
P = Path(__file__).parent
OUT = Path(sys.argv[1])
D3 = Path(sys.argv[2])
DATA = Path(sys.argv[3]) if len(sys.argv) > 3 else P / "data"
page = (P / "index.html").read_text()
d3 = D3.read_text()
assert "</script" not in d3.lower()
data = {n: json.loads((DATA / f"{n}.json").read_text())
        for n in ("v2_dp", "v2_models", "v2_hyp", "v2_pairs", "v2_bench", "v2_phases", "v2_study", "v2_own", "v2_own_agents",
                  "v2_abandon_th", "v2_rules", "cohorts", "v2_demo", "v2_demo_sum")}
data_js = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")

# split the page into its <style>, body markup and scripts; drop the dashboard-only meta lines
style = re.search(r"<style>(.*?)</style>", page, re.S).group(1)
scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
markup = re.sub(r"<script>.*?</script>|<style>.*?</style>|<meta[^>]*>", "", page, flags=re.S).strip()

TOKENS = """
:root{color-scheme:light dark;
--color-bg:#f9f9f9;--color-panel:#ffffff;--color-fg:#191919;--color-fg-muted:#666666;--color-border-line:#e4e4e4;
--color-ok:#0aac23;--color-warn:#fbb315;--color-bad:#dc3c3d;
--font-anthropic-sans:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
--font-anthropic-serif:"Iowan Old Style","Palatino Linotype",Georgia,serif;
--cds-font-size-caption:13px;--cds-font-size-body:15px;--cds-font-size-heading:21px;--cds-font-size-title:36px;--cds-font-weight-medium:600;
--cds-gap-xs:4px;--cds-gap-sm:8px;--cds-gap-md:16px;--cds-gap-lg:24px;--cds-gap-xl:40px;
--cds-pad-sm:8px;--cds-pad-md:12px;--cds-pad-lg:18px;--cds-radius:10px;
--cds-chart-muted:#a3a3a3;--cds-chart-grid:#e7e7e7;--cds-chart-axis:#c2c2c2;--cds-chart-reference:#7a7a7a;--cds-text-secondary:#666666;
--cds-surface-popover:#ffffff;--cds-border:#dcdcdc;--cds-shadow-popover:0 6px 20px rgba(0,0,0,.12);
--series-1:#257de0;--series-2:#f47230;--series-3:#00b894;--series-4:#f2a600;--series-5:#ee7fac;--series-6:#008a17;--series-7:#6a4ce2;--series-8:#ec4647}
@media (prefers-color-scheme:dark){:root{
--color-bg:#0b0b0b;--color-panel:#191919;--color-fg:#efefef;--color-fg-muted:#9c9c9c;--color-border-line:#303030;
--cds-chart-muted:#6b6b6b;--cds-chart-grid:#303030;--cds-chart-axis:#474747;--cds-chart-reference:#8a8a8a;--cds-text-secondary:#9c9c9c;
--cds-surface-popover:#232323;--cds-border:#3a3a3a;--cds-shadow-popover:0 6px 20px rgba(0,0,0,.5);
--series-1:#338ced;--series-2:#e76624;--series-3:#00a888;--series-4:#d28e05;--series-5:#e24d8b;--series-6:#0aac23;--series-7:#9887ef;--series-8:#eb6263}}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--color-bg);color:var(--color-fg);font:15px/1.5 var(--font-anthropic-sans);overflow-x:clip}
#dash-root{max-width:1240px;margin:0 auto;padding:clamp(20px,4vw,48px) max(4vw,16px)}
.foot{margin-top:40px;font-size:13px;color:var(--color-fg-muted)}
.foot a{color:inherit}
"""

RUNTIME = """
window.dash = (() => {
  const DATA = %s;
  const calcs = {}, draws = {};
  const run = (name) => { for (const el of document.querySelectorAll('[data-draw="' + name + '"]')) { try { draws[name](el); } catch (e) { console.error(name, e); } } };
  return {
    colors: [1, 2, 3, 4, 5, 6, 7, 8].map((i) => 'var(--series-' + i + ')'),
    data(id) {
      if (DATA[id]) return {status: 'ok', data: DATA[id]};
      if (calcs[id]) { const c = calcs[id]; return {status: 'ok', data: c.fn(...c.inputs.map((i) => DATA[i]))}; }
      return {status: 'missing', data: []};
    },
    calc(id, spec) { calcs[id] = spec; },
    onData(fn) { fn(); },
    draw(name, fn) { if (typeof fn === 'function') draws[name] = fn; else run(name); },
    runAll() { for (const n of Object.keys(draws)) run(n); },
  };
})();
""" % data_js

BOOT = """
{
  const root = document.getElementById('dash-root');
  dash.runAll();
  let w = root.clientWidth;
  new ResizeObserver(() => { if (root.clientWidth !== w) { w = root.clientWidth; dash.runAll(); } }).observe(root);
}
"""

checked = "7 December 2026"
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Can a cheap decision model make the calls inside a hacking agent?</title>
<style>{TOKENS}
{style}</style>
<script>{d3}</script>
<script>{RUNTIME}</script>
</head>
<body>
<div id="dash-root">
{markup}
<p class="foot">Offline snapshot of the results as of {checked}. Live version: <a href="https://claude.ai/artifact/8AeEoVdTbEcoEVj33daWK9">claude.ai dashboard</a>.</p>
</div>
{''.join(f'<script>{s}</script>' for s in scripts)}
<script>{BOOT}</script>
</body>
</html>
"""
OUT.write_text(html)
print(OUT, len(html.encode()), "bytes")
