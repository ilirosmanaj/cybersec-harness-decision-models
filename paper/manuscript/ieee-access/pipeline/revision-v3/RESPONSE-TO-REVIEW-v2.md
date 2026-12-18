# Response to REVIEW-v2 (third version of the paper, 18 December 2026)

Thank you for the second review. Each item is answered below in the review's order. Section, table and figure
numbers refer to the third version (20 pages, including the biographies). "Supp." means the supplementary
material (26 pages). No registered verdict changed: H3 and H6 are still the two supported hypotheses.

## Must-fix points

- **F1 (data cannot be reached). Open; authors.** I cannot do this from here. The Zenodo DOI stays
  `[TBD]` in Data Availability until the archive and release tag exist, and the study repository still has to be
  shared with every co-author.
- **F2 (GPT-6 Sol).** Renamed "GPT-6.2 Sol" everywhere: text, every table, Figs. 2–5, Supp. tables and
  figures. The figure and table scripts map the display name, so regenerating keeps it. No number changed.
- **F3 (pre-registered).** The title keeps "Pre-Registered" (author decision). Contribution 1 now says "with a
  frozen analysis plan" and points to the "Scope of the registration" paragraph (§III-E). "Reproducible" was
  removed from it. "The first evaluation … with an analysis plan frozen before its model calls" replaces "the
  first pre-registered evaluation". No third-party timestamp exists, and the paper does not claim one.
- **F4 (all authors reviewed every section). Open; authors.** The sentence stays and has to be true of all
  four authors before submission.
- **F5 (funding, conflicts). Open; authors.** Left as it is, by decision.
- **F6.** Nothing to do.
- **F7 (four numbers).** §III-E now says: "Ranges, differences and ratios in the text are computed from
  unrounded values, so they can differ by 0.1 from those recomputed from rounded table entries."
- **F8 (per-run cost).** §IV-D now names one population for each figure. The mean of 113.6 questions is over
  the 1,899 test runs with a sampled case. The percentages are total decision cost over total agent spend on the
  923 NYU CTF Bench runs that release spend, which are longer than average (so 6.9% is no longer set against the
  $2.10 mean).
- **F9 (list price, several hosts).** §III-F states the rule: for every LLM, one listed price per model from
  the OpenRouter models API at the freeze, whatever host served the call; for the three decision models, the
  vendor's list price. Supp. Section S12 repeats it next to Table S24.
- **F10 (placeholders).** See N5.
- **F11 (repeat run).** §IV-G now gives the scores of both passes on the 200 re-asked cases. Macro balanced
  accuracy moved by a median of 1.0 point (maximum 2.5, Kimi K3), and one decision by up to 10.0 points
  (gpt-oss-120b on D4, about 50 cases). It also says the task-clustered intervals do not include this noise.
  Source: study repository `paper/experiments/v2.1/revision/RETEST-SCORES.md` (commit dedae20; no model calls).

## Major scientific points

- **M1 (coverage column).** Not added to Table VII, to stay at 20 pages. Coverage per model and decision is in
  Supp. Table S12, and the non-answer treatment is in Supp. Table S26 (moved from Table IX).
- **M2 (per-construct D2 in the main table).** Not added, for space. The per-construct scores stay in the text
  of §IV-C and in Table IX (the guidance table, formerly Table X).
- **M3 (exploratory layer).** The body was cut. These moved to the supplement, each leaving one sentence and a
  pointer: the H3 simultaneous bounds, roster and similar-price comparisons, the error-direction detail, the
  prevalence table, the calibration detail and its figure, cascade saturation and gap closure, self-judging,
  non-answers, resampling and routing, the abandonment figure, the sensitivity table, the prompts, the model
  table and the case counts (Supp. S10–S14, Tables S23–S26, Figs. S1–S2).
- **M4.** Nothing to do.
- **M5 (Tables V and VI).** Kept as registered. The single-cell swap and the all-default result stay in §IV-E.
- **M6 (117 runs that never show the flag). Not done in this round.** It needs a new scoring pass, which I
  did not want to run without a written plan. It is listed as open.
- **M7 (latency and route).** §III-F now says latency compares model-and-route pairs, measured in one
  single-stream window. §IV-D says "3.5 to 5.3 times faster on their routes in this window". Routes are in
  Supp. Table S24.
- **M8 (contamination on Cybench D2). Done:** the probe without the transcript was run on all 566 Cybench D2
  test cases for all 16 models (exploratory, post-freeze, design committed before any call as
  `PROBE-NOTRANSCRIPT.md`, commit c1d978b). Each question kept the objective, subtask question and submitted answer and dropped the steps; 9,136 calls, $14.44 of a $40 cap (study total now $755.95). Without the transcript the decision models fall to 50.1–58.5 (they rarely say "achieved"), while the 12 LLMs that answered nearly every question still reach 54.5–65.2 (median 61.9; Qwen 3.5 397B answered only 260 and is set apart). Removing the transcript lowers 8 of 16 models by a margin whose 95% interval excludes zero (GPT-6.2 Sol by 11.5 points); for Qwen 3.5 9B and Hermes 4 405B the probe is slightly higher. So part of the LLMs' Cybench D2 score needs no transcript: recalled answers, hints in the task text or the answer's plausibility, which the probe cannot separate. The three "needs new model calls" mentions are replaced by this result in §IV-C, §VI (Contamination) and the Conclusion; full table in Supp. Table S27 (Section S15). Study commit 298c558.
- **M9 (IEEE search). Done, partly by another route.** IEEE Xplore's own search refused automated access
  (HTTP 418). The search therefore ran 22 queries on Crossref restricted to IEEE's DOI prefix (10.1109,
  2023 onward), screened 440 records and read the shortlisted abstracts via OpenAlex. Three IEEE papers were
  added to §II-A and §II-B: an IEEE Access 2026 paper on judge leniency in cybersecurity tasks, an IEEE TIFS 2026
  paper on judge robustness, and a MILCOM 2026 benchmark of LLMs on industrial-control CTFs. §II-G now describes
  this route truthfully. The response does not claim a manual IEEE Xplore search. The closest IEEE match for
  D4 (CyberSciTech 2026, early failure prediction for agent chains) was not added, because its abstract could
  not be read; please check it through the university's IEEE access. Details:
  `pipeline/revision-v3/IEEE-SEARCH.md`.
- **M10 (benchmark-name rule 61.1). Not added.** I could not find this number in the study outputs, so it is
  not in the paper. If you have its source, send it and it goes into §IV-C.
- **M11.** §IV-C now says Decision-1's locked window view "plausibly hides milestones reached earlier in the
  run".
- **M12.** §IV-B now says the lean "describes the API's operating point rather than a fixed property"; the
  14-of-15 detail is in Supp. S10.
- **M13.** Nothing to do.
- **M14 (agent-loop diagram). Done.** The new Fig. 1 (page 4) shows the agent loop and the transcript the
  harness sees, with the four decision points and when each is asked. It also shows the three state views and
  the model families. It replaces the text-box study overview, so it costs no page.

## Minor points

- m3: Supp. Table S24 lists display names and identifiers.
- m4: "independent recomputation" is now "a separate recomputation from the stored records", in both places.
- m5: not done. IEEEtran.bst does not print the `doi` field. 45 of 129 entries carry a DOI in `references.bib`.
- m10: "GPT-6.2 Sol reaches 98.3 there".
- m12: the 1% sweep moved to the supplement with the prevalence table (Table S23).
- m1, m2, m6–m9, m11: nothing to do.

## New problems

- **N1 (26 pages).** The paper is now **20 pages**, including the references and four biographies with photos.
  pdfLaTeX gives 0 errors and 0 undefined references.
- **N2 (second test set).** New Table VIII gives H1–H7 on the main set and on the own cohort side by side.
  Contribution 3 now limits the D4 claim to the released runs and says that on newer agents' runs one decision
  model did better. The abstract says: "On newer agents' runs of the same tasks, one hypothesis held and
  language models led clearly only on stopping." §IV-G says only H6 holds on the second set.
- **N3.** See F3.
- **N4.** See F11. The paper now says the differences at a bar (5.12 against 5; +0.008) lie within the re-ask
  noise.
- **N5 (placeholders).** Page 1: the FIEK address, "Faculty of Electrical and Computer Engineering, University
  of Prishtina, 10000 Prishtina", is filled in and marked to confirm. The Kosova Cyber Team publishes no street
  address, so that line stays `[CONFIRM: street address]`. Biographies with photos are drafted for all four
  authors from public sources, and every unverified fact is marked `[CONFIRM: …]`. Krasniqi's has no public
  source, so it is a skeleton. Only the Zenodo DOI is still `[TBD]`.
- **N6 (supplement).** The supplement source and PDF are committed to the paper repository
  (`supplementary/`). Sending them to co-authors is for the authors.
- **N7.** §III-H says "a latency run that lost all calls of 12 models to them was repeated (an early log
  entry said 13; a later entry corrects it)". POST-FREEZE-CHANGES has the correcting entry.
- **N8.**
  - "among the 16 judges (13 of them LLMs)".
  - Table IX, D3 row: "yet asked at every step it would stop 19.6% of runs too early".
  - Fig. 3(c): the labels were re-placed with wider clearance from other points and the frontier.
  - Cemri: "about a fifth to a quarter of the observed failures, depending on the version".
  - "Reproducible" was removed from contribution 1.
