# Study v2.1 abstract page

The short results page of study v2.1, built from the v2.1 result files only. `index.html` is one
self-contained file: no script, no network, charts drawn as inline SVG at build time.

Rebuild (from the repo root, Python 3.13; the instance files in `data/derived/v2.1/` must be present):

```sh
python3.13 paper/experiments/v2.1/abstract-page/build_data.py   # data/v21_*.json (add --bench-readme to refresh bench/README.md)
python3.13 paper/experiments/v2.1/abstract-page/build_demo.py   # data/v21_demo.json, the stored calls of the demo box
python3.13 paper/experiments/v2.1/abstract-page/build_page.py   # index.html
python3.13 paper/experiments/v2.1/report-page/build_page.py     # the full report
```

- `build_data.py` reads results.json, results-own.json, cascade.json, ABANDON-THRESHOLD.json,
  RESEARCH-QUESTIONS.md, DATASETS.md, PRE-REGISTRATION.md, POST-FREEZE-CHANGES.md,
  audit/recompute/RECOMPUTE.md, the instance files (sha256 checked against DATASETS.md), the stored
  records (spend per phase, first test call, latency cases) and the git tags `v2.1-freeze` /
  `v2.1-locked`. Every number stated in RESEARCH-QUESTIONS.md that a page shows is recomputed and the
  build stops if it differs; the statements it checks, and the ones that differ from the JSON, are in
  `data/v21_checks.json`.
- `build_demo.py` picks one D1 case from the interleaved latency run (`records/latency-2`), not from
  NYU CTF, that OpenAI Decisions and GPT-6 Sol both answered, by a fixed rule (times closest to the
  two models' medians), and stores both exact requests and responses with cost and time.
- `render.py` (charts, tables, demo box) and `content.py` (section text) are shared with the report.
- `style.css` reuses the v2 page's tokens and styles.
