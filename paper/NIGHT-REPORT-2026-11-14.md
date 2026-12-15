# Night Report — 2026-11-14 (autonomous run while author offline)

## Verified working (evidence in repo)

- **All 3 decision APIs live** on an offensive-security probe, no refusals:
  OpenAI Decisions `gpt-6-luna` (200, after author's top-up) · Microsoft Decision-1 · Jev 1.14.
  Evidence: `paper/experiments/000-api-smoke-2026-11-14.md`, `001-backend-adapter-check.jsonl`.
- **Adapters**: `code/decision_backends.py` (one interface, 3 backends, provenance per call).
  Verification run: 12/12 calls OK; all backends agreed on both probe cases; **0 option-order flips**.
- **PentestGPT** vendored at `code/pentestgpt` @ e8b1bb7; **118 unit tests pass**; trial CLI confirmed
  (`pentestgpt-agent --goal --target --backend {claude,codex} --max-decisions ...`).
- **Analysis stack**: `code/analysis.py` (accuracy/Brier/ECE/cost-sensitivity) + `code/labelling.py`
  (blind cards with shuffled order/options, Cohen κ) — self-tested (`/tmp/test_stats.py`, ALL PASS).
- **Schema**: `code/decision_instance.py` (JSONL unit of analysis).
- **Docs**: ADR-000 updated (Claude backend, Docker, co-authors, OpenAI reinstated);
  `paper/experiments/PREREGISTRATION-v0.1.md`; venue discovery in `paper/lit-review/literature-scan.md`
  (IEEE SaTML 2027 = best fit candidate, CFPs to verify).

## Update — later that night

- **Live trial DONE** (smoke-002 vs Docker Juice Shop, Claude backend): 2 Supervisor + 2 Executor
  episodes, both tasks completed, $0.92/99 s at a 2-decision cap. Corpus v0 extracted (2 DP-2
  instances; DP-1 degenerate in short runs — needs longer runs, corpus-001 launched) and replayed
  through all 3 decision arms with full agreement vs LLM control. See
  `paper/experiments/002-corpus-v0-memo.md`.
- Cost-aware paper read+annotated; SaTML main track verified CLOSED (workshops remain).
- Co-authors available immediately (author update) — labelling unblocked.

## Final update — results pack assembled

- 4 live trials complete; corpus v2 = 46 instances; 5-arm replay done; DP-5 extractor built.
- Rules arm implemented (frozen heuristics); synthetic-label E2E pipeline proven (κ/adjudication/analysis).
- Cybench, NYU CTF Bench, AutoPenBench, cost-aware-eval papers read+annotated; AdvML-Frontiers CFP verified (Dec 3, 2026).
- **Morning deliverable: `paper/RESULTS-PACK-v0.md`** + `paper/stage1-synthesis.md`.

## Not done / honest gaps

- No real expert labels yet (46-instance package ready in `paper/experiments/labelling-v2-real/`).
- DP-1 n=1 (structural scarcity — diagnosed, see results pack); corpus needs hundreds for power.
- Live A/B (decision arm inside the loop) not yet run; CVE-Bench/PentestEval unread.
- Nothing committed to git (no instruction to commit); working tree only. Containers `dm-juiceshop`
  and `dm-dvwa` left running (stop: `docker rm -f dm-juiceshop dm-dvwa`).

## Author actions pending

1. Co-author agreement/availability: Labeller C, Labeller A, Labeller B (labelling window inside 2 weeks).
2. Durable Documents fix (Full Disk Access or move repo) — access flapped twice on 2026-11-14.
3. Confirm SaTML 2027 (or alternative) as venue target once CFPs verified.
