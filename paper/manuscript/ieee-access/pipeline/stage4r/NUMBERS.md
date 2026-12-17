# NUMBERS.md (Stage 4'): provenance of the numbers in the re-revised `draft.md`

This file extends `../stage4/NUMBERS.md`, which in turn extends `../stage2/NUMBERS.md`. A number that this
round did not touch keeps its earlier provenance, and the abbreviations there still apply (`facts`, `R`,
`DS`, `PFC`, `SENS`, `OWN`, `TUN`, `A4/<name>`, `HR`, `SWAP`, ...). The tables below list only the numbers
in the 24 blocks that were rewritten in round 2.

**Machine trace.** `check_numbers.py` in this folder is the Stage 4 checker, with two changes. Its default
draft is `stage4r/draft.md`, and it also loads `stage4r/analyses/*.json`. It adds a "STAGE 4'" registry
section with one entry per new or changed sentence. Each entry reads the unrounded source value, rounds it
once to the printed precision and matches it in the draft. Exploratory values are asserted where a sentence
names a set (for example the three comparisons that turn under non-answers as wrong, or the three models
whose stratified bounds pass 70). Its output on the final `draft.md` is in `check_numbers.out.txt`:

- 1,150 numeric tokens: 1,150 MATCH, 0 MISMATCH, 0 UNTRACED (exit 0).
- 122 spelled-out number words: 47 match a source value, 0 mismatch, 75 descriptive counts.

**New source abbreviation**

- `A4r/d4_endings_weighted`: `stage4r/analyses/d4_endings_weighted.json`, written by
  `d4_endings_weighted.py` in the same folder (exploratory, post hoc, 2026-12-17, REV-NEW-3). It keeps the
  1,039 D4 cases whose run did not end at a limit or by a crash, reproduces the stratified values of
  `A4/d4_endings` (asserted), and adds the case-weighted mean with its 95% interval. No model call; it reads
  only the stored v2.1 answers.

## Abstract (B0005) and Conclusion (B0145)

| Number(s) | Sentence | Source |
|---|---|---|
| 156; 20; 19 | Of 156 comparisons, 20 were Holm-significant (19 at finer resolution) | `R` `families.dm_vs_llm`; `HR` `summary_exploratory.dm_vs_llm.significant` |
| 3 of 13 | favour a decision model if non-answers count as wrong | `A4/nonanswer_family` `favour_decision_model`, `significant` |
| 2024–2025; 2026 | Results are offline (2024–2025 transcripts, …, December 2026 snapshot) | `PR` (transcript years); `EV` (snapshot) |
| Two of seven | registered hypotheses held | `R` `verdicts` |
| 20 of 156; 19; 3 of 13 (B0145) | as above | as above |

## III. Study design (B0049, B0055, B0069)

| Number(s) | Block | Source |
|---|---|---|
| 21 runs (stage reports) | B0049 | `DS` "AutoPenBench stage reports" (DATASETS.md lines 116–121) |
| 8,000 characters; 99% | B0049 | `DS` (unchanged values, new sentence) |
| 13 models (latency run) | B0069 | `PFC` |

B0055 (authorisation wording) has no number. The wording claim was checked against `code/v2/prompts.py`:
the D1, D3 and D4 plain and rubric wordings say "authorized"; the D2 wordings do not.

## IV. Results

| Number(s) | Block | Source |
|---|---|---|
| 91.0–92.6%; 94.6%; 88.4%; 81.7%; 9.1% (D1 precision) | B0175 | `A4/sampling` `per_model.D1.<arm>.precision` |
| 0.80; 0.13; 0.08 | B0175 | `A4/sampling` `per_model.D1.jev.fp_per_run`, `.robust.fp_per_run_unweighted`; median `tp_per_run` |
| 0 to 2 of about 414; 95%; 0.37 | B0175 | `A4/sampling` `robust.easy_fp`, `test_prevalence.D1.easy_negatives`, minimum `robust.fp_per_run_upper95` over error-free arms |
| 76.9%; 5.03; 26.2–46.4%; 15.9–19.6% | B0175 | `A4/sampling` `per_model.D3.<arm>.p_premature_stop`, `rule R2.fp_per_run` |
| r = 0.95 at 25.4%; r = 32.12 at 1% | B0175 | `A4/cost_ratio` `dp.D1.by_pi.{test,per_step_1pct}_no_standalone_llm.ranges[0].crossover_to_next`; `pi_test` |
| r = 0.14 (test); 4.85 (1%) | B0175 | `A4/cost_ratio` `dp.D3.by_pi.{test,per_step_1pct}.ranges[0].crossover_to_next` (the rule is never best; asserted) |
| 569; 71.7%; 88.3%; 70.9%; 53.1%; 46.9%; 1.6% | B0088 | `A4/d4_endings` `endings.<bench>.share_*` |
| 1,039; 63.2 [57.9, 68.8] | B0088 | `A4r/d4_endings_weighted` `kept_cases`; `A4/d4_endings` `best_without` |
| 70; 71.2; 70.3; 70.2 (stratified uppers) | B0088 | `A4r/d4_endings_weighted` `models.<arm>.stratified_ci[1]`, `stratified_uppers_above_70` |
| 69.0 (subset, case-weighted); 64.7 (full set) | B0088 | `A4r/d4_endings_weighted` `case_weighted_max_upper`; `A4/d4_strata` `case_weighted_max_upper` (both GPT-6 Sol; asserted) |
| 4.7–7.2%; 25.1%; 1,389 runs | B0176 | `A4/run_cost` `all.decision_latency_share_of_agent_time`, `median_llm_latency_share_of_agent_time`, `runs_with_agent_time` |
| 0.8; 67.6 vs 74.0 | B0098 | `TUN`; `R` tuned and default D2 for decision-1 (unchanged values) |
| +0.9 (90% [−0.9, +2.5]); −0.6 (90% [−1.9, +0.7]) | B0098 | `SENS` `A["H5 decision-1 vs qwen3.5-9b"]`, `A["H5 openai-decisions vs gpt-6-luna"]` |
| 23.6%; 12 of 39; 1-point | B0104 | `A4/cascade_paired` `per_dp.D2.median_escalated`, `noninferior_1`, `cascades` |
| 20%; 79.5; 81.7; 2.1 [0.2, 4.3] | B0104 | `A4/cascade_paired` `cascades["D2|jev|gpt-6-sol"]`; `R` GPT-6 Sol D2 |
| 76%; 80.1; 1.6 [0.6, 2.5] | B0104 | `A4/cascade_paired` `cascades["D2|decision-1|gpt-6-sol"]` |
| +7.2 [+2.3, +14.2]; +4.6 [−0.5, +14.2]; −1.9 [−7.4, +3.9]; −10.3 [−17.1, −3.6] | B0108 | `OWN` `evidence.H1.D3/D1`, `evidence.H2.openai-decisions`, `families.dm_vs_llm["D4|openai-decisions|claude-opus-4.8"]` (sign flipped to LLM − DM) |
| 57; 7; 2,000; 100,000; 6; one | B0109 | `HR` `summary_registered_formula_B(2000).tuning`; the 7 are the same set at both B (asserted) |
| 90.0 / 79.5 (Kimi K3 D2 dev/test) | B0109 | `A4/near_best` `dev.D2.kimi-k3`; `R` |
| 93.4 / 90.3 (OpenAI Decisions D3 default/tuned) | B0109 | `R` `table.openai-decisions.D3.{default,tuned}` |
| 1,034; 211; 175 (83 on D3); 36; 823 | B0113 | `A4/nonanswers` `totals`, `models.<arm>.<D>.refusal` |
| 13 of 156; Three; ten; eight | B0113 | `A4/nonanswer_family` `significant`, `family` (the three favouring a DM asserted by name), `left` |
| +1.9 [−0.5, +5.0]; +4.5 [−1.3, +10.4]; 0.1 | B0113 | `A4/nonanswer_family` `H1.D1`, `H1.D3`; max change of the H2 gaps against `R` |
| 254–258 (Jev 1,241); 263–482 | B0116 (Fig. 5 caption) | `A4/controller` `net_benefit.<arm>|first_abandon.break_even_V_steps`, `…|threshold_5pct…` |

## V–VII

| Number(s) | Block | Source |
|---|---|---|
| 94.1; 91.9; three quarters; a quarter to almost half; 98.3 | B0124 | `R` baselines R2; `A4/sampling` `per_model.D3.rule R2.p_premature_stop` and decision-model values; `R` GPT-6 Sol D3 |
| 88.4 vs 88.1; 69.2–76.3 vs 75.1; 74.2; 67.4; 64.4–65.9 | B0126 | `A4/d2_constructs` `constructs.<bench>` |
| 77.5; 81.7; half; sixth | B0126 | `R` median LLM and GPT-6 Sol D2; `A4/cascade_paired` and `CAS` (Jev → GPT-6 Sol) |
| 18 against 9 | B0138 | `PR` configuration grid (3 × 3 × 2 and 3 × 3) |
| +3.0 [+1.2, +5.1] instead of +8.1 | B0138 | `A4/near_best` `gaps["D3|deepseek-v4-flash|openai-decisions"]`; `R` `evidence.H1.D3` |
| 12-point; 3.9 | B0138 | `R` `evidence.H2.decision-1`; `SENS` B (largest host move) |

B0128, B0129, B0131 and B0110 add no number that is not traced above. B0015, B0036 and B0041 are wording
changes only.
