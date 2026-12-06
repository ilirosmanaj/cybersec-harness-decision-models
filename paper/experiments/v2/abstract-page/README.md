# Study v2 abstract page

Source of the plain-language results page (claude.ai dashboard artifact, and the offline copy
`paper/experiments/harness-eval/STATUS-DASHBOARD.html`).

- `build_data.py <repo>` derives the page's datasets (`v2_*.json`) from `results.json`, the episode and
  instance files and the records. Every number on the page comes from these files.
- `index.html` is the page (dashboard one-writer format: drawings read the datasets).
- `export_v2.py <out.html>` wraps the page, its data and d3 into one offline file. It expects the
  datasets in `v2page/data/` and a d3 bundle next to it; adjust the paths before reuse.
