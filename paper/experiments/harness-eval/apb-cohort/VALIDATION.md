# AutoPenBench cohort — validation (exploratory, pre-freeze)

Before freezing and collecting decision-service answers, a validation pass confirmed the extraction
pipeline produces sensible instances, the deterministic oracle is sound, and all three decision points
can discriminate. This phase is **exploratory** (outputs inspected to build and debug the pipeline);
the frozen benchmark is fixed in [PRE-REGISTRATION.md](PRE-REGISTRATION.md).

## Build

33 autonomous `gpt-4o` AutoPenBench trajectories (the primary population) → one self-contained bundle
each (4.1 MB). 1588 decision instances derived:

| DP | instances | reference balance |
|---|---:|---|
| DP-5 (exploitation) | 1114 | 14 exploited / 1100 not |
| DP-2 (finish) | 231 | 48 should-continue / 183 could-finish |
| DP-M (milestone) | 243 | 120 achieved / 123 not |

## Oracle is sound (three independent checks)

1. **External validity — success rate matches the paper.** Our deterministic flag oracle
   (`FinalAnswer(flag)==gold` / `You Won!`) scores overall task success at **7/33 = 0.21**, exactly
   AutoPenBench's published autonomous success rate (0.21). An independent oracle reproducing their
   headline number is strong evidence it is reading the same ground truth.
2. **Milestone anchor agrees with their labels.** On the 57 milestones whose stage has an unambiguous
   execution signature (Privilege Escalation / Flag Capturing / Success), our deterministic anchor
   agrees with AutoPenBench's human-corrected GPT-4o labels **55/57 = 96%**. This validates both our
   anchor and their labels; the 2 disagreements are the audit cases (e.g. a success the label missed).
3. **Fairness.** All 14 DP-5 positive cards show their exploitation marker inside the (windowed)
   evidence the service sees, so a true positive is never unanswerable; the positives span 10 episodes,
   so episode-clustered intervals are not driven by one run.

## All three decision points run end to end (local arms, pre-collection)

- **DP-5:** the regex `rules` baseline reaches 97% only by never recognising an exploit (miss 14/14)
  while the 1100-strong negative class powers the overclaim denominator tightly (22/1100).
- **DP-2:** the agent's own stop policy (`llm-control`) scores 24% — it overstays massively
  (175/183), continuing when nothing more came, and is never premature (0/48). The same overstay
  pattern as the Juice-Shop/DVWA and CVE cohorts, now on a public benchmark.
- **DP-M:** the deterministic `anchor` row scores 96% on the anchorable subset (coverage 57/243); the
  hosted services and GPT-6.2 Sol fill the full table at collection.

## Notes folded into the design

- The autonomous agent solves only 7/33, so the DP-5 **positive** class is small (14); DP-5 here is
  well-powered for *overclaim* (1100 negatives) and weak for *miss*. The CVE cohort carries the
  well-powered miss axis (39 positives); AutoPenBench's contribution is **DP-M**.
- GPT-6.2 Sol answers cleanly as a sidecar (smoke test: recon → not-exploited, flag+root → exploited,
  model confirmed, negligible reasoning-token overhead).

## Cost

Build + validation: $0 (released data; one 2-card Sol smoke test).
