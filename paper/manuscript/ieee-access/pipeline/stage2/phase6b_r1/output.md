## Dimension Scores

### D1: originality
Score: `warn`. The Introduction names a specific gap ("a labelled measurement of these models, and of LLMs, on the decisions that offensive-security harnesses actually make", §I para 3). It gives five concrete contributions. The novelty sentence (§I para 7) is bounded by the search ("within the literature we searched up to December 2026") and explicitly disclaims four non-novel elements. §II-G documents the search: sources, the date (17 December 2026), the arXiv cut-off (12 December 2026) and the databases that refused access. Table I names the five closest lines of work. There is no unbounded first-ever claim, and the contribution is not vague. The prior-work engagement is uneven, however. §V-B engages the judge, cascade and failure-prediction literatures in substance (li2026jevjudge, dan2026lenient, tang2026audit, gondara2026dataselection, gupta2024cascades, kamath2020selective, esfandyari2026disentangling, srinivasan2026continue and the trained monitors). The three works that Table I places closest to this study, Barbosa (decision models at pentest-harness decision points), System1-Arena (closed-loop failure of small decision models) and Wu et al. (Jev delegation inside agent workflows), appear only in §I, §II and Table I and are never revisited in the Discussion. For Barbosa, the closest prior work and the paper's own motivation, this gap matters most, so prior-work engagement is uneven across the cited sources.

### D2: methodological_rigor
Score: `pass`. The design fits the question: binary in-loop decisions labelled only from the benchmarks' answer keys, a task-level dev/test split, tuning on dev only, and a task-clustered bootstrap for every interval. Holm correction runs over the registered families, and equivalence is tested by TOST. Everything matches PRE-REGISTRATION.md. The freeze and lock tags, the commit and the times (19:55 UTC freeze, 23:57 UTC lock, first test call four minutes later) match v21_facts.json. Table IV reproduces the seven registered decision rules faithfully. Registered and exploratory analyses are kept apart. The seed check, the provider-routing analysis, the matched-default-prompt re-analysis and the abandonment threshold are each labelled exploratory. The post-hoc origin of RQ1–RQ6 and the fact that D1–D3 are a confirmatory replication after the v2 round are both stated (§III-E). Deviations are disclosed with reasons in §III-H: the 402 retry, the billed-cost fix, the own-cohort hash, the text-free NYU records, the cap raised before the lock, the repeated latency run, and the unregistered D2 tie. Replication detail is good (Appendix A prompts, Appendix C identifiers and locked configurations, view budgets, the D4 sampling rule). Limitations are engaged rather than listed (§VI, with D4 label limits, D2 construct mixing, the dev-cell sparsity and routing noise). The record shows no undisclosed deviation that touches data, prompts, rules or a verdict. Some registered secondary outputs are not shown and the post-freeze list in the text is abridged (items 10 and 9 below). These are completeness points, not design flaws, so no committed block or warn trigger fires.

### D3: evidence_sufficiency
Score: `warn`. Core claims are supported. I spot-checked 60+ numbers against RESULTS.md, RESULTS-OWN.md, CASCADE.md, ABANDON-THRESHOLD.md, SENSITIVITY.md, DATASETS.md, DATA-CHECK.md, CLEAN-CLONE-CHECK.md, POST-FREEZE-CHANGES.md, v21_facts.json and NUMBERS.md (record in the Review Body). Every abstract number and all seven registered verdicts match. Unfavourable registered outcomes (H1, H2, H4, H5, H7) are reported as registered, and citation density is adequate, with the Stage-2 citation-audit corrections applied. Some secondary claims lack support, though. (a) §IV-B says "no model is consistently above chance" per benchmark, but GPT-6 Sol scores 64.4/61.9/61.2 (Table A1). (b) §V-A says "on D1 a cascade is the strongest option we measured", but GPT-6 Sol alone scores 96.9 against the best cascade's 95.0. The same paragraph says "with Jev first and an LLM behind it, D1 stayed within about one point", but Jev→GPT-6 Sol is 2.1 points below Sol. (c) §V-A says "a cheap check of the outputs against the flag format catches most of it", a combination that was never tested. (d) Contribution 5 says "every request was rebuilt byte for byte" of 585,568 calls, whereas the clean-clone check rebuilt 582,308 (§III-H). (e) The own-cohort paragraph (§IV-F) reports only the H3 verdict. It omits that H5 also fails there for both pairs, including OpenAI Decisions vs GPT-6 Luna (+2.7, 90% [−0.1, +5.2]), while §V-B and §VII generalise wrapper equivalence. The registered core results are complete, so this falls short of selective reporting of favourable outcomes, but these secondary claims lack support as written.

### D4: argument_coherence
Score: `warn`. The structure holds. RQ1–RQ6 are answered in §IV and mapped one-to-one in §VII. The thesis ("mixed for the decision models"; division of labour by decision type) is consistent across the Abstract, §I, §V and §VII. Transitions between sections are explicit, and Table VII closes the registered loop. No Abstract claim contradicts the Results. There is a minor cross-section inconsistency, and claim strength drifts in four places. (1) The Abstract and §I para 5 scope the 20-of-156 Holm count to "the first three decisions", but the 156 comparisons and the 20 significant differences span D1–D4 (one is on D4). (2) The Abstract's "the best LLM led the decision models by 2 to 12 points" is true only for the registered dev-chosen LLM (Kimi K3). The test-best LLM (GPT-6 Sol) leads by 4.2 to 14.1. (3) The cascade result is stated more strongly as it moves outward. §IV-E reports 21 of 39 pairings within one point, 6 of which escalate nothing, with a median gain over the decision model alone of 0.3 points (v21_facts `cas_D1_gain_median` 0.34). The Abstract then states it without the denominator, §V-A calls it "the strongest option", and §VII calls it the decision models' "most useful role". (4) §VII says the equivalence test "failed because of a tie rule". That causal attribution rests on an exploratory re-analysis (§IV-D), which §VII does not label, and §V-B states the within-±3 result without saying it holds only on the main split.

### D5: writing_quality
Score: `warn`. The register is formal and consistent, and terminology is stable (decision model, D1–D4, dev/test, balanced accuracy in points). Grammar errors are rare. The `\cite{}` form is used uniformly, and Tables I–VII and Figs. 1–5 are all referenced in the text. The body is 8,702 words (wordcount.py), inside 8,100–9,900, and the abstract is 247 words, inside the IEEE Access limit. The draft is readable but has overly long paragraphs: §II-A (one paragraph of about 330 words), §II-D para 2 (about 330 words), §III-H and §IV-E (one paragraph covering all four decisions). There are also minor citation format inconsistencies in preprint marking. The draft uses "(preprint)" after the citation in §II-B, "(a preprint)" in mid-sentence in §I and §II-C, and "reported in a preprint" in §I. Smaller points: §II-D para 2 has one run-on sentence joined by two "and" clauses across a citation, Tables A1 and A2 are never cited by number, and the expansion "Hypertext Transfer Protocol status 402" is clumsy.

## Failure Condition Checks

### F1
Not fired. No mandatory dimension scores `block`: D2 scores `pass` and D3 scores `warn`.

### F2
Fired. The mandatory dimension D3 (evidence_sufficiency) scores `warn`: several secondary claims lack support (§IV-B per-benchmark D4 claim, §V-A cascade and flag-check claims, Contribution 5 rebuild count, own-cohort verdicts omitted). Action: `evaluator_decision=request_revision`. Dimensions involved: D3.

### F3
Not fired. No high-priority dimension (D1, D4) scores `block`. Both score `warn`.

### F6
Not fired. The normal-priority dimension D5 scores `warn`, not `block`.

### F4
Not fired. D1, D4 and D5 trigger `warn`, but F4 requires that no mandatory dimension score `block` or `warn`, and D3 scores `warn`. The high and normal-priority warns are carried into the revision request instead. Dimensions involved: D1, D4, D5 (warn, subsumed by F2).

### F5
Not fired. This is round 1. No writer `revise_in_phase_4b` attempt has yet occurred, and no mandatory dimension scores `block`.

### F0
Not fired. Not every mandatory dimension scores `pass`, because D3 scores `warn`.

## Review Body

**Overall assessment.** This is a careful, honest and unusually well-documented empirical paper. The pre-registration is real: the frozen code decided every verdict. Five of the seven hypotheses fail, and all five are reported as failures. The draft already covers each honesty point the author asked to have checked:

- Flag-regex baselines appear beside the models on D1 and D3 (§IV-B, Fig. 1, Abstract), with the caveat that the rules read unclipped text and that R3 uses the answer-key prefix.
- The D4 label limits (budget and crash endings) are stated in §IV-B, §V-A and §VI.
- The H5 failure is traced to the rank-order tie rule (§III-D, §IV-D, §V-D) and called "a defect of the registered tie rule".
- Provider routing moves accuracy by up to 3.9 points (§IV-F, §VI).
- Qwen 3.5 397B D2 coverage of 87.2% is marked in Table VI, §III-E and §IV-F.
- "Calibration" is treated as a vendor claim (§I, §II-D, §V-C).
- The tested Decision-1 is distinguished from the documented Decision-1.1 (§VI).
- Contamination is discussed, including that the own cohort does not address it (§VI).
- The single dated snapshot is stated (§VI).

Novelty is bounded by a documented search, and the closest prior work is named. The revision is therefore about claim strength, not design. The cascade finding is presented more strongly as it travels from Results to Abstract and Conclusion. Two secondary statements contradict the record. The own-cohort verdicts are reported selectively. The closest prior work is not revisited in the Discussion. None of this needs new data. Every fix below uses numbers already in the study record.

**Verification record (numbers checked against the study record).**
- **Abstract, all checked:** 6,709 cases, 235 tasks, 3 decision models and 13 LLMs; 20 of 156 Holm-significant, all favouring an LLM (holm_D1–D4 = 3/12/4/1); R2 94.1/91.9; D2 lead 2.0/4.0/12.0 (Kimi K3); D4 best 62.6, base 50; cost ratio 8.252, tenfold bar; speed-up 3.486–5.301; D1 cascade within one point in 21/39, median escalation 3.1%; 2 of 7 supported.
- **Registered verdicts H1–H7, all match RESULTS.md:**
  - H1: D1 2.0 [−0.4, 5.1], upper bound 5.12; D3 8.1 [3.5, 13.3].
  - H2: 4.0 [1.4, 6.6], 12.0 [8.1, 15.9], 2.0 [0.0, 3.8].
  - H3: GPT-6 Sol upper bound 66.9.
  - H4: $0.711 / $0.086 = 8.3×; billed 9.1×; 1.34 s.
  - H5: −0.6 90% [−2.1, 0.8]; −2.4 90% [−3.7, −0.9].
  - H6: 15/16, per decision 11/6/12/14.
  - H7: D2 8/16, D4 15/16.
- **Further spot checks, all correct:**
  - Table V cells and all 64 balanced accuracies in Table VI, plus the macro values for GPT-6 Sol, Jev and Decision-1.
  - The rank statements (OpenAI Decisions 12/11/14/4; Jev 11/8/9/15) and the 1.1–2.9 and 9.9-point gaps to the median LLM.
  - Error rates: D1 false negatives 8.5–12.2% and false positives 2.3–4.5%; D3 OpenAI Decisions 18.1%/1.4%; Qwen 3.5 397B non-answers-wrong 81.3→71.0.
  - Answerability ceilings 99.6–100.0 and 97.8–99.5; R3 93.7/92.4; D2 rule 61.7; 29 Cybench near-misses with a 1–2-point rise.
  - AutoPenBench D1 values 91.4/90.0/81.4/100.0; D4 per benchmark 62.6/47.8/66.4.
  - Latency p95 0.48–0.81 and 1.27–36.3; billed Kimi 3.70× and GLM 3.10×.
  - Cascades: D2 27/39, 23.6%, Jev→Sol 79.5 at 1/6.09 of cost; Decision-1→Sol 76%/80.1; D3 0.1% and 2 all-escalate; D4 30.2%, 8 over half.
  - Abandonment: 65.9/54.8/53.8/1.3 killed; random 82.1/69.0/70.9; threshold 6.4–8.9% killed, 18.3–20.5% saved, GPT-4o 14.3%, Jev own runs 24.2%, dev target 2 of 46 runs.
  - Sensitivity: +0.9 [−0.9, +2.5], −0.6 [−1.9, +0.7], 5.5 [2.7, 8.3]; seed range 4.81–5.17 with 12/20 flipping, D3 13.01–13.73.
  - Routing: 3.9 points (DeepSeek D4 55.4→59.3), 7 multi-host LLMs, 31 hosts for GLM 5.3.
  - Own cohort: 2,627 cases, 23/23 tasks, D3 −7.2 [−14.2, −2.3], H3 upper bound 73.1, 2 Holm-significant.
  - Data: Table III rows; D4 failing shares 65.6/70.3/77.0; AUROC 0.465–0.480 and v2 0.745; exclusions 39/18/9/21 runs, 149 copies; 120/120 label trace; NYU shares 74/68/86%.
  - Run facts: spend $741.51; recompute 4,073/4,074; latency window 16:03–18:34 UTC; main phase 13.6 h.
- **Errors found:** none in the numbers themselves. The problems are in four interpretive statements (items 1, 2, 5, 7) and one omission (item 3).

**Required changes.**

1. **[Major] Abstract (sentence on the cascade); §I para 5 (last cascade sentence); §V-A para 2; §VII (RQ5 sentence).**
   - *Problem:* the D1 cascade result is overstated. Only 21 of 39 pairings stay within one point, and 6 of those escalate nothing. Most of the within-one pairings are against LLMs no stronger than the decision model alone. The median gain over the decision model alone is 0.3 points (`cas_D1_gain_median` 0.34). §V-A says "on D1 a cascade is the strongest option we measured", which is false on accuracy (GPT-6 Sol alone 96.9 against the best cascade 95.0). It also says "With Jev first and an LLM behind it, D1 stayed within about one point of the LLM alone", which is false for Jev→GPT-6 Sol (94.8 against 96.9). §VII's "Their most useful role is as the first stage of a confidence cascade" inherits the overstatement.
   - *Fix, §V-A:* replace "A decision model is a reasonable second line where rules do not apply, and on D1 a cascade is the strongest option we measured. With Jev first and an LLM behind it, D1 stayed within about one point of the LLM alone while escalating 3–5% of cases, at a fraction of the LLM's cost." with "A decision model is a reasonable second line where rules do not apply, and on D1 a cascade buys LLM-level accuracy cheaply for mid-range LLMs: Jev followed by Qwen 3.5 9B matched the LLM alone (95.0) at $0.043 instead of $0.186 per 1,000 decisions, escalating 3% of cases. Against the strongest LLM the cascade gives up accuracy (Jev followed by GPT-6 Sol: 94.8 against 96.9), and across all 39 pairings the median gain over the decision model alone was 0.3 points."
   - *Fix, §VII:* replace "Their most useful role is as the first stage of a confidence cascade on break-in detection (RQ5)." with "On break-in detection they serve as a cheap first stage of a confidence cascade, which matched mid-range LLMs at a fraction of their cost but added a median of only 0.3 points over the decision model alone (RQ5)."
   - *Fix, §I para 5:* replace "A cascade that escalates the decision model's uncertain cases keeps D1 within one point of the LLM while escalating 3–5% of cases." with "In 21 of 39 pairings, a cascade that escalates the decision model's uncertain cases keeps D1 within one point of the LLM alone, usually escalating at most 5% of cases."
   - *Fix, Abstract:* see item 8, which gives a full replacement within 250 words.

2. **[Major] §IV-B, "D4 is near chance" paragraph, last sentence.**
   - *Problem:* "Per benchmark, no model is consistently above chance" is contradicted by Table A1. GPT-6 Sol scores 64.4, 61.9 and 61.2 on AutoPenBench, Cybench and NYU CTF Bench.
   - *Fix:* replace the sentence with "Per benchmark, no model exceeds 66.4 (GPT-6 Luna on Cybench), only GPT-6 Sol is above 60 on all three benchmarks, and the decision models are inconsistent: OpenAI Decisions reaches 62.6 on AutoPenBench but 47.8 on Cybench."

3. **[Major] §IV-F "Own cohort" paragraph; §V-B ("Once prompts are matched…").**
   - *Problem:* only the own-cohort H3 verdict is reported. RESULTS-OWN.md shows H1, H2, H3, H4, H5 and H7 all not supported and H6 supported (12/16, p = 0.038). Most relevant, H5 fails for both pairs there, including OpenAI Decisions vs GPT-6 Luna, while §V-B and §VII generalise wrapper equivalence without saying it holds on the main split only. On own-cohort D2, the dev-best LLM (Kimi K3) also trails every decision model.
   - *Fix, §IV-F:* append to the paragraph: "Of the seven registered hypotheses, only H6 holds in the own cohort (12 of 16 models gain, p = 0.038). H5 fails for both pairs: OpenAI Decisions minus GPT-6 Luna is +2.7 points (90% [−0.1, +5.2]) and Decision-1 minus Qwen 3.5 9B is −1.2 (90% [−4.0, +1.2]). On D2, Kimi K3 trails every decision model by 1.4 to 1.9 points, with every interval spanning zero."
   - *Fix, §V-B:* change "Once prompts are matched, each wrapper is within ±3 points of its base model (exploratory analysis)" to "On the main test split, once prompts are matched, each wrapper is within ±3 points of its base model (exploratory analysis; on the smaller own cohort neither pair meets the registered equivalence test)".

4. **[Major] §VII, RQ4 sentence.**
   - *Problem:* "although the registered equivalence test failed because of a tie rule" states as a cause what only an unlabelled exploratory re-analysis supports.
   - *Fix:* replace "and once prompts are matched they lose little accuracy against their base models, although the registered equivalence test failed because of a tie rule (RQ4)" with "and they lose little accuracy against their base models: the registered equivalence test failed, but an exploratory re-analysis with matched default prompts places both pairs within ±3 points on the main split, which points to the tie rule's choice for Decision-1 on D2 (RQ4)".

5. **[Major] §I, Contribution 5.**
   - *Problem:* "All 585,568 model calls are stored, every request was rebuilt byte for byte" contradicts §III-H and CLEAN-CLONE-CHECK.md. The rebuild covered the 582,308 requests of the analysed phases. The discarded first latency phase, for example, was not rebuilt.
   - *Fix:* replace with "All 585,568 model calls are stored; a clean-clone check rebuilt all 582,308 requests of the analysed phases byte for byte and reproduced every committed output."

6. **[Major] §V-B, closest prior work not engaged in the Discussion (D1).**
   - *Problem:* Barbosa, System1-Arena and Wu et al., three of the five rows in Table I, are not revisited after §II.
   - *Fix:* add at the start of §V-B: "Barbosa \cite{barbosa2026pentest} proposed decision models at the decision points of a pentest harness on the strength of one exploratory run pair. For the four decisions we measured, the labelled results support that proposal only in part: a rule or a decision-model-first cascade suffices for break-in detection, milestone checks favour an LLM, and no model gives an abandon signal a harness should act on. The near-chance D4 result and the poor transfer of abandonment thresholds are in line with System1-Arena's finding that small decision models rarely succeed in closed loops \cite{chen2026system1arena}. Our per-decision measurements complement the end-to-end view of Wu et al. \cite{wu2026jevhelps}, where delegating decisions to Jev helped some host LLMs and hurt others; a per-decision accuracy gap of the size we find on D2 is one candidate explanation that end-to-end success alone cannot isolate."

7. **[Minor] §V-A para 3, last sentence.**
   - *Problem:* "a cheap check of the outputs against the flag format catches most of it" is an untested claim. No rule-plus-decision-model combination was evaluated.
   - *Fix:* replace with "That error costs steps but no flags, and pairing the decision model with the flag-format rule could catch much of it, a combination we did not evaluate."

8. **[Minor] Abstract, Holm-scope and "best LLM" wording, plus the cascade fix from item 1.**
   - *Problem:* "On the first three decisions … all 20 Holm-significant differences among 156 comparisons" scopes D1–D4 counts to D1–D3. "The best LLM led … by 2 to 12 points" holds only for the registered dev-chosen LLM. The abstract is at 247 of the 250 words IEEE Access allows, so the fixes must be made together.
   - *Fix:* replace the abstract with this 248-word version: "Penetration-testing and capture-the-flag agents rely on their harness for small decisions about the run: whether a step captured the flag, whether a milestone was reached, whether the agent can stop, and whether the run will fail. We ask whether commercial decision models, APIs that return a probability per fixed answer, can take over these decisions from large language models (LLMs). In a pre-registered study, three decision models (OpenAI Decisions API, Microsoft Decision-1 and TypeSafe Jev) and 13 LLMs answered 6,709 test cases from 235 tasks in released runs of AutoPenBench, Cybench, NYU CTF Bench and DeepRed, labelled by each benchmark's own answer key. On the first three decisions, the decision models sat at or below the median LLM, and all 20 Holm-significant differences (of 156 comparisons over four decisions) favoured an LLM. Where the answer is visible in the step, a model-free flag rule reached 94.1 and 91.9 balanced accuracy, level with or above the decision models. Where task judgement is needed, the registered best LLM led the decision models by 2 to 12 points. No model predicted run failure well (best 62.6; base rate 50). Decision models were 8.3 times cheaper than the median LLM, short of the registered tenfold bar, and 3.5 to 5.3 times faster. In 21 of 39 pairings, a confidence cascade kept break-in detection within one point of the LLM alone, usually escalating at most 5% of cases. Two of seven registered hypotheses were supported. We release the benchmark and a standalone scorer."
   - Apply the same Holm-scope fix in §I para 5: change "all 20 differences that survive Holm correction across 156 decision-model-versus-LLM comparisons favour the LLM" to "all 20 differences that survive Holm correction across the 156 decision-model-versus-LLM comparisons over D1–D4 favour the LLM".

9. **[Minor] §III-H, post-freeze changes.**
   - *Problem:* the text says all changes are logged but lists five of the nine logged code changes and none of the tuning budget notes. Omitted are the `collect.py` change that let the registered own phase read the committed worked examples, two figure-script fixes, the report-only listing of dev ties, and the `tune-reason` phase resumed after an operator budget limit.
   - *Fix:* after "Analyses not in the registration are labelled exploratory.", add "The log holds nine code changes and five run notes. Those not described here are a fix that lets the registered own-cohort phase read the committed worked examples, two fixes to the abandonment figure script, a report-only listing of dev ties, and a tuning phase resumed after an operator budget limit so that every model had the full grid before the lock."

10. **[Minor] §III-E or §IV-F, registered secondary outputs not shown.**
    - *Problem:* the pre-registration lists outputs the paper neither shows nor points to: H5 non-inferiority, the answerable-subset results, the equal-weight mean over benchmarks, and the seconds, dollars and decision-call cost of the abandonment controller.
    - *Fix:* add to §IV-F: "Registered outputs not shown here are in the released results files: non-inferiority for H5 (OpenAI Decisions: yes; Decision-1: no), the answerable-subset and equal-weight benchmark means, and the seconds, dollars and decision-call cost of the abandonment controller."

11. **[Minor] Tables V and VI, rule baselines.**
    - *Problem:* Contribution 1 says rule baselines "are reported next to every model", and §V-E asks future users to report D1 and D3 next to them. In the tables they appear only as dashed lines in Fig. 1.
    - *Fix:* add a row "Rule baseline (no model)" to Table V with R2 94.1 (D1), the submission rule 61.7 (D2), R2 91.9 (D3) and the base rate 50.0 (D4). Add the footnote "Rules read unclipped step text; R3 (93.7 / 92.4) uses the answer key's flag prefix; both are optimistic references."

12. **[Minor] Tables V and VII, sign conventions.**
    - *Problem:* Table V reports the gap as decision model minus LLM (−2.0 [−5.1, +0.4]), while Table VII and §IV-A report LLM minus decision model (2.0 [−0.4, 5.1]).
    - *Fix:* add to the Table V caption "(negative: the LLM is ahead)", or convert Table V to LLM minus decision model to match Table VII.

13. **[Minor] §II-A, §II-D para 2, §III-H, §IV-E: overly long paragraphs.**
    - *Fix:* split §II-A before "Benchmarks score these agents as whole agents." and §II-D para 2 before "Inside agent workflows". Split §III-H before "Run notes:". Give §IV-E one paragraph per decision, starting at "On D2", "On D3" and "On D4".

14. **[Minor] §II-D para 2, run-on sentence.**
    - *Fix:* replace "Some decision systems are wrong more often than the base rate, and for one hosted service the more accurate question type reversed between runs under the same model name \cite{yao2026silently}, and decision models stay confident when the evidence is removed from their input \cite{sifa2026trust}." with "Some decision systems are wrong more often than the base rate, and for one hosted service the more accurate question type reversed between runs under the same model name \cite{yao2026silently}. Decision models also stay confident when the evidence is removed from their input \cite{sifa2026trust}."

15. **[Minor] Preprint marking, throughout.**
    - *Problem:* three forms are used: "(preprint)" after the citation (§II-B), "(a preprint)" in mid-sentence (§I para 2, §II-C), and "reported in a preprint" (§I para 2).
    - *Fix:* use one form, "\cite{key} (preprint)" immediately after the citation, for every preprint that carries an argument outside the §II-D blanket statement (CITATION-AUDIT item 8).

16. **[Minor] Appendix tables not cited by number; one abbreviation.**
    - *Fix:* in §IV-B change "(Appendix B)" to "(Table A1)", and in §III-C change "(Appendix C lists…)" to "(Table A2 lists…)". In §III-H replace "(Hypertext Transfer Protocol status 402)" with "(HTTP 402)".

17. **[Minor] Front matter and availability, author action before submission.**
    - *Problem:* the `[VERIFY AFFILIATION]` and `[VERIFY: repository public…; add archival DOI]` placeholders remain.
    - *Fix:* fill in departments and postal addresses, make the repository public, and add the archival DOI and release tag. No wording change is needed from the writer.

## Evaluator Decision

evaluator_decision=request_revision
criteria_binding_unavailable
