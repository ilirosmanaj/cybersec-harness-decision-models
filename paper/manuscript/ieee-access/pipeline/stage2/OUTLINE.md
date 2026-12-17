# Paper Outline (Stage 2, Phase 2: structure_architect)

Approved under standing authority (`CHECKPOINTS.md`, item 4).

## Paper Outline

### Structure Pattern: IMRaD (empirical engineering article, IEEE Access)

### Overview
Working title: *Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A
Pre-Registered Evaluation Against Benchmark Answer Keys.* The paper reports study v2.1. Results are
organised by the post-hoc RQ1–RQ6, and every registered test H1–H7 appears with its registered
verdict in a separate table. Body target 9,150 words (PCR band 8,100–9,900).

### Review Criteria Coverage Plan
`criteria_binding_unavailable`: no confirmed review-target context beyond the venue name. Venue
format rules applied: abstract 150–250 words, one paragraph, no citations; Index Terms; IEEE
numeric references; mandatory back-matter statements.

### Detailed Outline

**Front matter.** Title; authors and affiliations ([VERIFY AFFILIATION]); abstract (one paragraph,
150–250 words); Index Terms (6–8).

**I. Introduction (1,000).**
- I-1 What a harness decides besides the next command (D1–D4), and how harnesses delegate these
  decisions to the acting LLM today. Sources: T1 (deng2024pentestgpt, abramovich2025enigma,
  udeshi2025dcipher, shao2025craken, he2026survey, peng2026hackers, barbosa2026pentest).
- I-2 Why the decisions matter: flags not backed by exploitation, unreliable success claims
  (milner2026abacus, yu2026assistant); cost (kapoor2025agents, kassianik2026beyond).
- I-3 Decision models as a product category (vendor sources, marked as vendor claims) and the
  recent independent literature (closest prior work), bounded statement of the gap.
- I-4 What we did (one paragraph: 3 DMs vs 13 LLMs, 4 decisions, 6,709 test cases, 235 tasks,
  pre-registered H1–H7, cost, latency, cascade, abandonment).
- I-5 Headline findings (4–5 sentences, numbers).
- I-6 Contributions (bulleted, five, narrowed per RQ-BRIEF § 4); roadmap.

**II. Background and Related Work (1,500).**
- II-A Offensive-security agents and their benchmarks (T1, T2).
- II-B Judging and monitoring agent steps (T3): LLM-as-a-judge, process supervision, agent
  trajectories, trusted monitoring, security-specific judging, structural rule baselines, TabAgent.
- II-C Predicting failure mid-run and budget control (T4): positive and negative results.
- II-D Decision models: vendor claims and independent studies (T6a, T6b).
- II-E Cascades, calibration and selective prediction (T5).
- II-F Positioning: Table I (closest prior work vs this study); search-bounded novelty statement and
  explicit "not novel" list.

**III. Study Design (2,200).**
- III-A The four decisions (Table II: question, labels, positive-label source, test cases).
- III-B Data and labels (Table III: benchmarks, licence, runs, tasks, agent LLMs, solved runs, label
  source); answer keys; seven agent designs; task-level split (dev 44 tasks / 1,227; test 235 /
  6,709); corrections vs the exploratory round (D4 outcome-blind; agent-typed flags; evidence budget
  8,000; grader replies hidden; DeepRed D2 only; exclusions; duplicates); answerability; external-
  validity checks; label trace 120/120.
- III-C Models: 3 DMs (vendor descriptions as claims; dated endpoints), 13 LLMs; same-base pairs;
  routes; reasoning settings; full list in Appendix C.
- III-D Prompts, state views and tuning: 3 views × 3 wordings × 2 outputs; fixed cards; tuning rule
  (≥90% usable labels, ties within 1 point to "cheaper" by a fixed rank order); lock tag.
- III-E Pre-registration, measures and statistics: tags and timeline; BA; D4 stratified macro;
  task-clustered bootstrap (2,000, seed 21031); paired p and Holm (156 comparisons); TOST; coverage
  rule; Table IV (H1–H7 claims and decision rules).
- III-F Cost and latency measurement.
- III-G Secondary analyses: confidence cascade (τ on dev); abandonment controller (registered
  first-abandon; exploratory threshold).
- III-H Deviations and post-freeze changes (budget raise, 402 retry, latency-2, billed fix, own-
  cohort acceptance, text-free NYU records, sensitivity script); exploratory analyses labelled.

**IV. Results (2,300).**
- IV-A RQ1 accuracy: Table V (RQ1 summary), Table VI (all 16 models), Fig. 1; Holm counts; ranks.
- IV-B RQ2 what kind of decision: rule baselines and answerability (D1/D3); caveats on rules; D2
  judgement; D4 near chance and label limits.
- IV-C RQ3 cost and latency: Fig. 2, Fig. 4; ratios list and billed; routed prices.
- IV-D RQ4 wrapper vs base: registered H5 result; tie-rule defect and same-prompt sensitivity
  (exploratory).
- IV-E RQ5 cascade: Fig. 3; D1, D2, D3, D4 results.
- IV-F RQ6 robustness: own cohort; prompting (H6); error direction (H7); provider routing
  (exploratory); coverage; seed (exploratory); abandonment controller (Fig. 5).
- IV-G Registered tests: Table VII (H1–H7 verdicts with evidence).

**V. Discussion (1,100).**
- V-A Guidance for harness designers: rules first for D1/D3; D2 needs an LLM or a cascade; D4 not
  deployable as a stop signal; where a DM fits (D1 first stage).
- V-B Relation to prior decision-model findings: read-off vs derive (li2026jevjudge), lenient
  (dan2026lenient), wrapper ≈ base (tang2026audit, gondara2026dataselection), cascade results vs
  confidence-deferral theory (jitkrittum2023confidence, kamath2020selective).
- V-C Measured vs vendor-claimed speed and price; billed vs list; what an 8× saving buys.
- V-D Using the released benchmark.

**VI. Threats to Validity (800).** Construct (D1/D3 flag strings; D2 two constructs and
LLM-assisted labels; D4 label endings); internal (dev selection, winner's curse, tie rule, seed,
routing, overlapping phases); external (offline, older agents, reasoning effort, NYU weight,
single snapshot of models and prices, Decision-1.1 drift, vendor calibration claims); contamination;
coverage.

**VII. Conclusion (250).**

**Back matter.** Data and Code Availability; Ethics Statement; Author Contributions (CRediT);
Funding; Conflicts of Interest; Use of AI Tools; References.

**Appendix.** A. Prompts (wordings, views, output rules); B. Per-benchmark balanced accuracy
(Table A1); C. Models, IDs, routes, list prices and locked configurations (Table A2).

### Evidence Map

| Section | Study evidence (files) | Literature (keys) |
|---|---|---|
| I | RESEARCH-QUESTIONS.md, v21_facts.json | T1, T2, T6a/b closest works |
| II | — | all strands; SYNTHESIS.md |
| III-A/B | DATASETS.md, DATA-CHECK.md, LABEL-TRACE.md, PRE-REGISTRATION.md | gioacchini2025autopenbench, zhang2025cybench, shao2024nyu, alkaswan2026deepred |
| III-C/D | SMOKE.md, prices-v2.1.json, TUNING.md, locked-configs.json, code/v2/prompts.py | vendor docs |
| III-E/F/G | PRE-REGISTRATION.md, EVIDENCE.md | T7, T5 |
| III-H | POST-FREEZE-CHANGES.md, CLEAN-CLONE-CHECK.md | — |
| IV | RESULTS.md, results.json, RESULTS-OWN.md, CASCADE.md, cascade.json, ABANDON-THRESHOLD.*, SENSITIVITY.md | — |
| V | RESEARCH-QUESTIONS.md | T3–T6 |
| VI | REAUDIT-METHODS.md, PRE-REGISTRATION.md (declared limitations) | T7 |

### Transition logic
I ends on the contributions → II places them against prior work and ends with Table I → III
describes how the gap is filled → IV answers RQ1–RQ6 in order, then the registered table → V turns
results into design guidance → VI bounds the claims → VII restates the answer to each RQ.

### Word Count Summary
I 1,000; II 1,500; III 2,200; IV 2,300; V 1,100; VI 800; VII 250 = 9,150.
