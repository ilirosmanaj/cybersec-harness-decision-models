# Study v2 extended report

Source of the extended report page: problem, research questions, datasets, method, results, threats to
validity and the evidence trail. Live version: https://claude.ai/artifact/QFmyojnRx72VRj7QLPDRhi
(claude.ai dashboard artifact). Offline single file: `STUDY-V2-REPORT.html` (opens in any browser,
no network needed).

- `page.src.html`: the page's markup. A number from the data is written as `[[key|fmt]]` (a row of the
  `v2_study` facts) or `[[dataset:field:col=value|fmt]]`; `build_page.py` expands each into a marked
  drawing that reads its dataset, so no number is typed by hand.
- `style.css`, `app.js`: the page's styles and drawings (charts reused from the abstract page plus the
  report's own tables).
- `build_page.py`: `page.src.html` -> `index.html`; with `--offline OUT --data DIR --d3 PATH` it also
  writes the standalone file, with the datasets and d3 inlined.
- The datasets are made by `../abstract-page/build_data.py <repo>` from results.json, the episode and
  instance files, the records, the analysis JSON files and `EVIDENCE.json`.

To rebuild after results change: run `build_data.py`, then `build_page.py --offline`, then upload the
changed JSON files to the dashboard and update its datasets.
