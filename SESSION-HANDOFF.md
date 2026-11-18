# Session Handoff — Decision Models for Offensive AI (pick up here)

Last updated: night of 2026-11-14 → 15. Everything below is written so a fresh
session (human or agent) can resume without the original conversation.

## 1. What this repo is

IEEE-bound evaluation study (ARS `ars-full` pipeline, Stage 1 complete):
**(a)** How much do decision models improve offensive-AI platform efficiency?
**(b)** What are their drawbacks and use cases? (+ scoping Q on fine-tuning headroom)

- Single controlled harness: **PentestGPT** (MIT), vendored at `code/pentestgpt`
  @ commit `e8b1bb77d1ac00329675cec3b060aba971ec1ac8` (gitignored — re-clone:
  `git clone https://github.com/GreyDGL/PentestGPT.git code/pentestgpt && cd code/pentestgpt && git checkout e8b1bb7`)
- Arms: LLM control (Claude via PentestGPT) · rules (`code/rules_backend.py`, frozen) ·
  OpenAI Decisions `gpt-6-luna` · Microsoft Decision-1 · TypeSafe Jev 1.14
- Ground truth: blind independent double labelling by co-authors
  **Shqiperim Krasniqi, Blerim Rexha, Enver Hamiti** (confirmed available immediately;
  Hamiti adjudicates). NOT yet collected — package ready (see §5).
- Hard deadline ≈ **2026-11-28**. Venue candidate: AdvML-Frontiers @ IEEE SaTML
  (submission **Dec 3, 2026 AoE**, ≤6 pp IEEEtran) — NOT yet author-confirmed.

## 2. Authoritative documents (read in this order)

1. `paper/decisions/ADR-000-grilling-record.md` — every settled decision + accepted scope contract (Final).
2. `paper/RESULTS-PACK-v0.md` — measured results + 6 open discussion decisions.
3. `paper/stage1-synthesis.md` — RQ brief / Stage 1 handoff inventory.
4. `paper/methodology-blueprint.md`, `paper/experiments/PREREGISTRATION-v0.1.md` (freeze → v1.0 after pilot κ).
5. `paper/lit-review/` — `decision-models-verified.md` (primary sources), `pentestgpt-decision-points.md`
   (code inventory @ e8b1bb7), `harness-shortlist.md`, `literature-scan.md` (read-vs-[discovery] labels).
6. `paper/experiments/` — numbered memos 000–006 + corpora + trial summaries.

## 3. Environment & access (no secret values stored in git)

- Repo-root `.env` (gitignored, chmod 600) holds: `OPENAI_API_KEY`,
  `OPENROUTER_API_KEY` (exhausted $50 budget — do not use),
  `OPENROUTER_API_KEY_FALLBACK` (~$201 credit at 2026-11-14 check — THE working key).
  Decision-1 + Jev are called via OpenRouter `POST /api/alpha/decisions` with the fallback key.
- Keys were copied from `../Albshkenca-2026/OS-LLM-eval/.env` (author instruction).
- PentestGPT Claude backend: run with `env -u ANTHROPIC_API_KEY` (a stray env key overrides
  the Claude login and fails auth). Setup inside `code/pentestgpt/pentestgpt_agent`:
  `uv sync --extra claude` (118 unit tests pass: `uv run python -m pytest -q -m "not live"`).
- Docker targets (may still be running; stop with `docker rm -f dm-juiceshop dm-dvwa`):
  - Juice Shop: `docker run -d --name dm-juiceshop -p 3000:3000 bkimminich/juice-shop`
  - DVWA: `docker run -d --name dm-dvwa -p 8081:80 citizenstig/dvwa`, then create DB via
    `/setup.php` (POST `create_db` + `user_token` from the page, cookie jar required).
    Login: admin/password.
- macOS TCC: `~/Documents` access flapped twice on 2026-11-14 (`Operation not permitted`).
  Durable fix pending: Full Disk Access for the host app, or move repo out of ~/Documents.

## 4. Evidence trail (what ran, where outputs live)

| Step | Command / script | Output |
|---|---|---|
| API smokes | `code/smoke_decisions.py`, `code/smoke_openrouter_decisions.py` | `paper/experiments/000-api-smoke-2026-11-14.md` |
| Adapter check | `python3 code/test_backends.py` | `paper/experiments/001-backend-adapter-check.jsonl` (12/12 OK, 0 order flips) |
| Live trials | `uv run pentestgpt-agent --target <url> --backend claude --run-id <id> --runs-root /tmp/dm-runs --workspace-root /tmp/dm-workspace --max-decisions N` (prefix `env -u ANTHROPIC_API_KEY`) | traces archived in `code/runs/{smoke-002,corpus-001,corpus-js-002,corpus-dvwa-001}/`; summaries in `paper/experiments/summary-*.json` |
| Extraction | `python3 code/extract_instances.py <runs> --out paper/experiments/corpus-v2.jsonl` | 46 instances (DP-2 ×25, DP-5 ×20, DP-1 ×1) |
| Replay (5 arms) | `python3 code/replay.py paper/experiments/corpus-v2.jsonl` | `corpus-v2-scored.jsonl` |
| SYNTHETIC labels | `python3 code/make_synthetic_labels.py …` → `code/ingest_labels.py` → `code/run_analysis.py --synthetic` | `006-SYNTHETIC-v2-analysis.md` — **pipeline test only, never cite** |
| Real labelling pkg | `python3 code/labelling.py paper/experiments/corpus-v2.jsonl --out paper/experiments/labelling-v2-real --labelers krasniqi rexha` | ready to send |

Trial results: smoke-002 Juice Shop cap-2 ($0.92) · corpus-001 Juice Shop completed,
SQLi auth-bypass → admin JWT ($2.82) · corpus-js-002 Juice Shop 5-area, 8 tasks ($4.01) ·
corpus-dvwa-001 DVWA completed, command injection uid=33 ($1.49).

Key measured findings (gold-independent): DP-2 agreement Decision-1 **25/25**, OpenAI/Jev 21/25,
rules 8/25, at ~$0.00008 + 0.35–0.51 s/decision · DP-5 arms dissent "progress" vs executor "done"
in 11–14/20 · DP-1 structurally rare (Supervisor serializes; ≤1 ready task per snapshot).

## 5. Next actions (in order)

1. **Author:** confirm venue; send `paper/experiments/labelling-v2-real/` to Krasniqi + Rexha
   (Hamiti adjudicates disagreements listed by `ingest_labels.py`).
2. On real labels: `python3 code/ingest_labels.py paper/experiments/corpus-v2-scored.jsonl
   <answers-krasniqi.csv> <answers-rexha.csv> --adjudicator <hamiti.csv> --out …-gold.jsonl`
   then `python3 code/run_analysis.py <gold.jsonl>` (no `--synthetic`). Delete/quarantine
   all `SYNTHETIC-*` files at that point.
3. Pilot κ → freeze `PREREGISTRATION` v1.0 → corpus v3 scale-up (more trials; AutoPenBench
   Docker tasks candidate) toward hundreds of instances per DP.
4. Live A/B: decision arm inside the Supervisor loop (end-to-end cost/time per solve).
5. ARS Stage 2 (WRITE) from `paper/RESULTS-PACK-v0.md` + Stage 1 synthesis; integrity gates
   2.5/4.5 are mandatory in the pipeline. OpenReview account needed for AdvML-Frontiers
   (activation can take up to 14 days — register early if chosen).

## 6. Integrity fences (do not cross)

- Anything named `SYNTHETIC-*` is fake stand-in data for plumbing tests. Never cite it.
- LLM-control outputs are an arm, never gold. Accuracy claims exist only vs adjudicated expert labels.
- Live runs only against local Docker lab targets (accepted ethics boundary, ADR-000).
- `.env` never enters git; keys never printed in logs/docs.
