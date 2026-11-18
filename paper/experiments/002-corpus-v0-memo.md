# Experiment 002 — Corpus v0: First Live Trial → Instances → Replay (2026-11-14 night)

## Live trial (smoke-002)

- Target: OWASP Juice Shop (`bkimminich/juice-shop`) in Docker on 127.0.0.1:3000.
- Harness: `pentestgpt-agent` @ e8b1bb7, Claude backend (login auth; env `ANTHROPIC_API_KEY` had to be unset — first attempt smoke-001 failed auth, zero cost).
- Caps: `--max-decisions 2 --supervisor-max-turns 3 --executor-max-turns 8`.
- Result: 4 episodes (2 Supervisor, 2 Executor), tasks t1 (discover) + t2 (test SQLi on `/rest/products/search?q=`) both DONE, stopped by decision limit (by design). Wall 99 s, reported cost $0.92, 33,382 in / 6,506 out tokens (+156k cached).

## Extraction (code/extract_instances.py)

- From supervisor traces (`rendered_prompt` snapshot JSON + `output.json` SupervisorDecision), decontextualized (URLs → TARGET).
- Yield: **2 DP-2 (finish?) instances; 0 DP-1** — in short runs DP-1 is degenerate (single candidate task: the newly proposed one). Meaningful DP-1 choice instances require longer runs with multiple open tasks. (Extractor records only ≥2-option choices; single-candidate steps are generative, belonging to DP-3.)

## Replay (code/replay.py → corpus-v0-scored.jsonl)

All 3 decision arms scored both DP-2 instances; all agree with LLM control ("do not finish"):
OpenAI P(finish)=0.00/0.00 · Decision-1 0.047/0.012 · Jev 0.06/0.10. Latencies 0.3–1.3 s at ~5–7k-char states.

## Update — DP-5 added (same night)

DP-5 extractor built (`extract_dp5`): outcome classification (done/progress/blocked/failed) from objective + done_when + evidence_excerpt, executor summary deliberately excluded. Corpus v0 now 4 instances (2 DP-2 + 2 DP-5). Replay result worth flagging: **all 3 decision arms classify both DP-5 instances as "progress" where the LLM executor self-classified "done."** Hypotheses: (i) excerpt-only evidence is thinner than what the executor saw; (ii) executors over-claim completion — exactly the failure mode an independent decision layer could catch (RQ(b)/H2-relevant). Expert labels will adjudicate; LLM-control outputs are NOT gold.

## Pipeline status

LIVE: target → harness traces → decision instances → multi-arm scoring → (labels pending co-authors) → analysis (`code/analysis.py`). Next: longer corpus runs (corpus-001, 8 decisions) for DP-1 density; DP-5 extractor from executor traces still to build.
