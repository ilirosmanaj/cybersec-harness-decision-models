# NUMBERS.md (Stage 4): provenance of the numbers in the revised `draft.md`

This file extends `../stage2/NUMBERS.md`. A number that the revision did not touch keeps its Stage 2
provenance; the abbreviations there (`facts`, `R`, `RES.md`, `PR`, `DS`, `DC`, `CAS`, `AB`, `SENS`, `PFC`,
`EV`, `CCC`, `OWN`, `TUN`) still apply. The new or changed numbers are listed below.

**Machine trace.** `check_numbers.py` in this folder holds the trace that is actually run. It is the Stage 2.5
checker plus a "STAGE 4" registry section with one entry per new sentence. Each entry reads the unrounded
source value, rounds it once to the printed precision and matches it in the draft. Its output on the final
`draft.md` is in `check_numbers.out.txt`: 1,098 numeric tokens, 1,098 MATCH, 0 MISMATCH, 0 UNTRACED. Of the
119 spelled-out number words, 42 match a source value and 77 are descriptive counts (e.g. "three decision
models", "four decisions"). The tables below say which file and key each number group comes from.

**New source abbreviations**

- `A4/<name>`: `stage4/analyses/<name>.json`. These are exploratory analyses computed offline from the
  frozen v2.1 records. No new model call was made. Each JSON has a matching `.md`, and each is produced by
  the `.py` script of the same name.
- `HR`: `paper/experiments/v2.1/HOLM-RESOLUTION.json`, written by `code/v2/holm_resolution21.py`. This is an
  exploratory re-run of the three registered Holm families with 100,000 resamples. Its first 2,000 resamples
  are the registered ones, and it reproduces the registered 20 / 7 / 1 at B = 2,000 (`reproduction_B2000.pass`).
- `SWAP`: `A4/single_cell_swap.json`. Here only Decision-1's D2 cell is set to its default configuration and
  every other cell stays locked.

## Abstract (B0005), Introduction (B0012, B0014), Conclusion (B0145)

| Number(s) | Sentence | Source |
|---|---|---|
| 13; 6,709; 235 | 13 language models … 6,709 test cases from 235 tasks | `facts` `n_llm`, `test_cases`, `test_tasks` |
| 20 of 156 | Holm-significant comparisons (registered) | `R` `families.dm_vs_llm` (`p_holm` < 0.05; all `diff` < 0; asserted in the checker) |
| 19 | exploratory re-run with finer p-values | `HR` `summary_exploratory.dm_vs_llm.significant` (`favour_decision_model` = 0) |
| 94.1; 91.9 | model-free rule | `facts` `r2_D1`, `r2_D3` |
| 2 to 12 | best language model led by 2 to 12 points | `R` `evidence.H2` (jev 2.0, decision-1 12.0) |
| 62.6; 50 | D4 best; chance | `facts` `D4_best_llm_test`; D4 base-rate baseline |
| 8.3; ten | cost ratio; registered bar | `facts` `cost_ratio`; `PR` H4 |
| 3.5 to 5.3 | speed-up | `facts` `lat_speedup_lo/hi` |
| 2024–2025; December 2026 | transcript years; snapshot | `PR` (source benchmarks), `EV` (call dates) |
| 7,936; 585,568; 582,308 | contribution 1 | `bench/README.md`; `EV` "Total"; `CCC` |

## III. Study design

| Number(s) | Block | Source |
|---|---|---|
| 25.4%; 25.3%; 0.17% | B0050 test prevalence D1/D3; per-step prevalence | `A4/sampling` `test_prevalence.<D>.prevalence`, `sampling_rate.D1.all.per_step_prevalence` |
| 38.8–41.9% | B0051 Cybench D2 answer key visible | `A4/d2_constructs` `answerability.cybench.{window,full}.share` |
| 100%; 95.6 / 99.2 / 97.1% | B0051 flag visibility | `DC` `flag_visibility` |
| 90% | B0053 roster criterion | `PR` ("≥ 90% usable") |
| 46 of 2,000 (AutoPenBench, step 20) | B0059 strata dropped | `A4/d4_strata` `max_drops_per_stratum` |
| 0.001; 0.00032; 100,000; 2,000; 2(b+1)/(B+1) | B0060 p-value resolution and re-run | registered p = 2·min(#≤0, #≥0)/B with B = 2,000; `HR` `holm_step1_threshold.dm_vs_llm`, `draws`; formula as implemented in `holm_resolution21.py` |
| 39; 18; 9; 149; 8,000; 99% | B0049 exclusions, collapse, clipping | `DS` |
| 13 models; $1,000 → $1,500; $741.51; 582,308; 4,073 of 4,074 | B0069 deviations (condensed) | `PFC`; `EV`; `CCC`; Stage 2.5 trace |

## IV. Results

| Number(s) | Block | Source |
|---|---|---|
| Table V gap column, sign LLM − DM: +2.0 [−0.4, +5.1] etc. | B0074–B0076 | `R` `evidence.H1/H2`, sign as registered |
| ranks 12th/11th/14th/4th of 16; D2 dev tie | B0082 | `R` `table` (test ranks); `A4/near_best` `ties.D2|dm` = [jev, openai-decisions], both 82.5 on dev |
| 20 (3/12/4/1); 10 Decision-1 D2; 9 GPT-6 Sol; one overlap | B0082 | `R` `families.dm_vs_llm` (counted in the checker) |
| 19; two drop out; Decision-1 vs GPT-4o enters; two p = 0.001 stay non-significant | B0082 | `HR` `families.dm_vs_llm.<key>.p_holm_exploratory` (left: D1 OAD–Sol, D2 Jev–Sol; entered: D2 Decision-1–GPT-4o) |
| six near-best LLMs; −0.2 [−2.7, +1.8] to +3.6 [+1.4, +6.0] | B0082 | `A4/near_best` `near_best.D1.llm`, `gaps.D1|*` |
| 8.5–12.2% / 2.3–4.5% / 4.4%; 18.1% / 1.4% | B0083 | `R` `table.<arm>.<D>.tuned` FNR/FPR |
| 1 of 1,005; 0.3 points | B0083 | `A4/d1_fp_audit` `base_rate_all_negatives`, `models.<arm>.excl_*` |
| 91.0–92.6%, 94.6%, 81.7%; 0–2 errors; 414; 0.37; 0.08; 26.2–46.4%; 15.9–19.6% | B0083 | `A4/sampling` `per_model.<D>.<arm>` (`precision`, `robust.easy_fp`, `fp_per_run_upper95`, `tp_per_run`, `p_premature_stop`) |
| 0.95 crossover | B0083 | `A4/cost_ratio` `dp.D1.by_pi.test_no_standalone_llm.ranges[0].crossover_to_next` |
| R2 − decision model intervals; R2 − GPT-6 Sol on D3 | B0086 | `A4/rule_paired` `comparisons.<D>|R2|<arm>` |
| D1 AutoPenBench: 22 positives, 17 tasks, intervals | B0086, Table A1 (B0171) | `A4/apb_d1` |
| 566 / 396 / 315 cases; construct BAs | B0087 | `A4/d2_constructs` `constructs.<bench>` |
| 29 near-miss | B0087 | `R` `near_miss_cybench_d2` |
| 569 failing runs; 71.7%; 1.6% | B0088 | `A4/d4_endings` `endings.all` |
| 63.2 [57.9, 68.8]; three bounds pass 70; 71.2 | B0088 | `A4/d4_endings` `best_without`, `models.<arm>.without_limit_crash.ci`, `max_upper_without` |
| 64.7 | B0088 | `A4/d4_strata` `case_weighted_max_upper.upper` |
| 9.1 (12 models) | B0090 | `R` `evidence.H4.billed` |
| 3.7×, 3.1× billed vs list | B0090 | `R` billed and list cost per arm |
| 113.6 questions; $0.005–0.007; $0.008–0.010; $0.084; $0.203; 923 runs; $2.10; 0.4–0.6%, 0.7–0.8%, 6.9%, 16.5% | B0090 | `A4/run_cost` `all.*`, `by_benchmark.nyuctf.*` |
| 0.8 below default; 67.6 vs 74.0 | B0098 | `TUN`; `R` tuned and default D2 for decision-1 |
| −2.4 → −0.8 [−1.9, +0.7]; 12.0 → 5.5 [2.7, 8.3] | B0098 | `SWAP` `registered_h5_decision1`, `swap_h5_decision1`, `registered_h2_kimi_minus_decision1`, `swap_h2_kimi_minus_decision1` |
| +0.9 / −0.6 (default prompt everywhere) | B0098 | `SENS` (`H5 … vs …` rows) |
| gaps 12/19/15/5; closed 0/3/2/0 (5/12/5/2 at 3 points); 29–85% escalated; 95.0; $0.043 vs $0.186; +0.3 [−3.2, +3.1]; 2.0 [0.4, 3.9] | B0103 | `A4/cascade_paired` `per_dp.<D>`, `cascades.<key>` |
| 2,627 cases; 23 tasks | B0108 | `OWN` |
| 1,034 non-answers; 211 refusals; 823 unparseable; 81.3 → 71.0; ≤ 0.1 | B0113 | `A4/nonanswers` |
| 13 instead of 20; 3 favour a DM; 8 Sol + 1 DeepSeek V4 Flash + Decision-1–Qwen 3.5 397B drop out | B0113 | `A4/nonanswer_family` `left`, `entered`, `significant` |
| 65.9 / 54.8 / 53.8 / 1.3%; 82.1 / 69.0 / 70.9%; $852.76 … $985.95; 254–258 (Jev 1,241); 72.7 steps; 6–9%; 18–21%; 24.2% | B0114 | `AB`; `A4/controller` (`break_even_steps`, `mean_steps_per_test_run`, dollar savings) |

## V–VII and back matter

The numbers in B0124–B0139 and B0145 repeat values traced above. The checker matches each occurrence
separately. B0147 (Data and Code Availability) and B0149 (dual use) add no new study numbers.
