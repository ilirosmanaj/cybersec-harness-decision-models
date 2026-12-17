# Argument Blueprint (Stage 2, Phase 3: argument_builder)

## Argument Blueprint

### Central Thesis
On the in-loop decisions of offensive-security agents, labelled by the source benchmarks' own
answer keys, today's commercial decision models are a cheaper and faster stand-in for an LLM only
where the answer is visible in the step (D1, D3), and there a model-free flag rule does about as
well; where the decision needs task judgement (D2) the best LLMs stay ahead, and no model can
predict run failure from a transcript prefix (D4). The practical role of a decision model is a
first stage that escalates its uncertain cases.

### Sub-Arguments (CER chains)

**SA1 (RQ1, H1/H2). Decision models trail the LLMs, decision by decision.**
- Claim: the three DMs sit at or below the median LLM on D1–D3, and every Holm-significant
  difference favours an LLM.
- Evidence: Table RQ1 (DM 92.5–93.5 vs median 94.7 on D1; D2 67.6–77.5 vs 77.5; D3 90.3–92.0 vs
  93.2); 20 of 156 Holm-significant, all favouring the LLM; registered gaps −2.0 [−5.1, +0.4],
  −4.0 [−6.6, −1.4], −8.1 [−13.3, −3.5]; ranks 12/11/14/4. H1, H2 not supported (H1's D1 bound
  5.12 seed-sensitive, D3 bound robust).
- Reasoning: an equivalence claim for D1/D3 fails on D3; H2's 5-point superiority claim also fails
  (gaps smaller than registered), so the honest summary is "behind, by less than predicted on D2".

**SA2 (RQ2, H3). The kind of decision explains the gap.**
- Claim: D1/D3 are largely pattern matching; D2 needs judgement; D4 is near chance and partly
  unanswerable from the label.
- Evidence: R2 94.1 (D1) / 91.9 (D3); answerability 97.8–100; D2 rule 61.7 vs models 67.6–81.7;
  D4 best 62.6, upper bound 66.9 < 70 (H3 supported); D4 labels include budget/crash endings;
  state-length AUC 0.47–0.48.
- Reasoning: parity on D1/D3 is not evidence of "agent control" ability (rules read unclipped text,
  R3 uses answer-key prefix: optimistic reference). Ties to naagarajan2026structural,
  li2026jevjudge read-off/derive boundary, esfandyari2026disentangling / srinivasan2026continue.
- Counter-argument: "D1/D3 are trivial, so the benchmark is useless." Rebuttal: AutoPenBench bare
  flags, the D3 LLM lead (98.3), and D2 show the benchmark separates models; the paper reports
  rules next to every result.

**SA3 (RQ3, H4). Cheaper and faster, but not by an order of magnitude.**
- Evidence: $0.086 vs $0.711 per 1k → 8.3× (bar 10×, H4 not supported); billed 9.1× over 12
  models; p50 0.25–0.38 s vs 1.34 s, 3.5–5.3×; p95 0.48–0.81 vs 1.27–36.3 s; routed Kimi 3.7×,
  GLM 3.1× list.
- Reasoning: strong cheap open LLMs narrow the price gap; vendor claims of 10–35× speed-ups are
  not what we measured (vendor claims cited as claims).

**SA4 (RQ4, H5). The wrapper costs little accuracy once prompts are matched.**
- Evidence: OpenAI Decisions − GPT-6 Luna −0.6 (90% [−2.1, 0.8]) equivalent; Decision-1 − Qwen
  3.5 9B −2.4 (90% [−3.7, −0.9]) not equivalent → H5 not supported. Tie rule chose a D2 config 0.8
  below default on dev, 74.0 → 67.6 on test; same-prompt sensitivity +0.9 (90% [−0.9, +2.5])
  (exploratory).
- Reasoning: registered verdict stands; the failure is a registration defect (rank-order "cheaper"
  rule), consistent with tang2026audit / gondara2026dataselection.

**SA5 (RQ5). A confidence cascade helps where escalation is cheap and the DM knows when it is
unsure.**
- Evidence: D1 21/39 within 1 point, most escalating 3–5% (6 escalate nothing); Jev+Qwen 9B 95.0 at
  $0.043 vs $0.186; Jev+Sol 94.8 at $0.072 vs $1.267; D2 Jev+Sol 79.5 (20% escalated, ~1/6 cost);
  D3 median escalation 0.1%, median gain 0.0; D4 median escalation 30.2%, gain 0.0.
- Reasoning: matches the confidence-deferral regime (gupta2024cascades, jitkrittum2023confidence)
  on D1; D3 threshold transfer issue (kamath2020selective); not novel as a technique
  (li2026jevjudge, subramanian2026tojev).

**SA6 (RQ6, H6/H7). The picture holds with caveats.**
- Evidence: own cohort (2,627 cases; same tasks; DMs level or ahead except D3; 2/156 significant;
  H3 fails there, upper 73.1); tuning helps 15/16 (H6 supported); D4 15/16 cautious, D2 8/16 (H7
  not supported); routing up to 3.9 points (exploratory); Qwen 397B D2 coverage 87.2%; abandonment:
  registered controller kills 53.8–65.9% of winners (Jev 1.3%); dev threshold kills 6–9%, saves
  18–21% (exploratory).
- Reasoning: the main-set ordering is not stable on newer agents' transcripts of the same tasks;
  intervals are wide; D4 is not a deployable stop signal.

### Logical Flow
Gap (I, II) → design that fills it with answer-key labels and registration (III) → SA1 → SA2 (why)
→ SA3 (what you gain) → SA4 (is the wrapper the problem?) → SA5 (combine) → SA6 (robustness) →
registered table → guidance (V) → bounds (VI) → answers (VII).

### Argument Strength Assessment
- SA1, SA3, SA5 (D1): strong (registered, large n, intervals reported).
- SA2: strong on rules/answerability; D4 interpretation moderate (label composition not quantified).
- SA4: moderate; registered result plus an exploratory explanation.
- SA6: moderate; own cohort uses same tasks; routing analysis is descriptive.

### Notes for Draft Writer
- Never call DM probabilities "calibrated" except as a vendor claim.
- Say "post hoc" for RQs and "exploratory" for SENSITIVITY.md and the abandon threshold.
- Do not claim novelty for DM-vs-LLM comparison, cascades, DMs in agents, DMs in pentest harnesses,
  weak mid-run failure prediction, or wrapper ≈ base.
- Mark 2026 arXiv sources as preprints where they carry an argument.
- Decision-1 → Qwen3.5-9B pairing rests on the vendor page (microsoft2026decision1).
- Cascade "DM alone" figures differ slightly from the main table because they are on the cases
  both models answered.
