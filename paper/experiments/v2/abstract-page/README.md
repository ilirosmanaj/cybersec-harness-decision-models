# Study v2 abstract page

Source of the plain-language results page (claude.ai dashboard artifact, and the offline copy
`paper/experiments/harness-eval/STATUS-DASHBOARD.html`).

- `build_data.py <repo>` derives the page's datasets (`v2_*.json`) from `results.json`, the episode and
  instance files and the records. Every number on the page comes from these files.
- `index.html` is the page (dashboard one-writer format: drawings read the datasets).
- `build_demo.py <repo>` picks the stored speed-test calls (OpenAI Decisions vs GPT-6 Sol) shown in the
  "same question, two models" box at the top, with their exact requests and responses (`v2_demo*.json`).
- `export_v2.py <out.html> <d3.min.js> [data dir]` wraps the page, its data and d3 into one offline file.
  The data dir defaults to `data/` next to this README.
