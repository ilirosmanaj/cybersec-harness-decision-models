contract_role: domain
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: block
trigger: "At least one substantive misstatement of prior work or of a benchmark's construction or grading"
block_class: repairable

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: not_assessed

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

criteria_binding_unavailable

### Reviewer Identity
Offensive-security researcher who builds and evaluates LLM-based penetration-testing and CTF agents. I know how CTF benchmarks are built and graded (task-level answer keys, subtasks, milestones) and how LLM judges of agent trajectories are used (Reviewer Configuration Card #3). I scored D2 (domain_accuracy) only.

### Overall Recommendation
Major Revision

### Confidence Score
4. I know the benchmarks used (AutoPenBench, Cybench, NYU CTF Bench, InterCode-CTF) and the agent line (PentestGPT, EnIGMA, D-CIPHER, CRAKEN) well, and I checked the manuscript's claims about benchmark handling against `paper/experiments/v2.1/DATASETS.md`, the derived instance file and the Stage 1 literature base. Several cited products and preprints (September to December 2026) postdate my background knowledge. I judged those only against the Stage 1 records, not against the sources themselves.

Confidence is an uncertainty/scope disclosure only; it never changes consensus counts, severity, decision bearing, or arbitration.

### Calibration Status
`NOT_CALIBRATED`

Seat reports always emit `NOT_CALIBRATED`.

### Criterion-Bound Judgements
| Dimension / criterion | Criterion source | Judgement | Evidence anchors | Rationale | Uncertainty or scope limit | Decision bearing? |
|---|---|---|---|---|---|---|
| D2 domain_accuracy: prior work correctly represented | Sprint contract D2; Card #3 focus 3 | MEETS | text: §II-A "We reuse the released runs and answer keys of four of these benchmarks" | The descriptions of benchmarks and agents I could check are accurate | Late-2026 preprints were checked only against the Stage 1 records | no; no misrepresentation of prior work found |
| D2 domain_accuracy: labels and terms match what the benchmarks encode | Sprint contract D2; Card #3 focus 1–2 | PARTLY_MEETS | W1–W4 | D1 is named as exploitation, D2 as in-loop milestone judgement, and D4 as answer-key grading, but the labels encode less than these names say | Size of the effect on the scores is unknown until the audits in W1–W3 are done | yes; drives the block (repairable) |
| D2 domain_accuracy: conclusions within benchmark evidence | Sprint contract D2; Card #4 focus 4 | PARTLY_MEETS | W2, W3, W5, W6 | The harness guidance carries the sampled offline numbers over to deployment without converting them | none identified | yes |

Do not total, weight, average, or mechanically map these judgements to the recommendation.

### Summary Assessment
The study asks a question that matters to people who build pentest and CTF harnesses: whether the new commercial decision APIs can take over the small control decisions a harness makes (flag captured, milestone reached, stop, abandon). It answers with a careful, answer-key-labelled, pre-registered comparison on released runs of four public benchmarks. The benchmark handling is unusually conscientious. It excludes flags the agent typed itself, hides the replies of the flag checker, separates DeepRed's human-rater labels from its LLM pipeline, and reports where its re-derived success rates differ from the benchmark papers. All of this matches the supplementary `DATASETS.md`. The related work describes the agents and benchmarks I could check accurately, and the novelty claim is scoped carefully.

My concerns are about what the labels mean as security decisions, which is where the domain claims overreach. First, D1 is named "break-in" with the positive label "exploited", yet its label is only the gold-flag string appearing in a tool output. The paper itself cites evidence (CTF-ABACUS) that flag appearance is not the same as exploitation, and the D1 prompts ask about "concrete exploitation", which the label does not encode. Second, the D1 and D3 negatives were sampled so that positives make up about a quarter of cases. The paper does not disclose this, and it does not translate the error rates to the per-step rates a live harness would see. Third, D2 pools three different constructs: Cybench quiz-answer checking, AutoPenBench end-of-run grading of run-level milestones, and DeepRed end-of-run checkpoints. It reports no answerability check for D2, yet the abstract and conclusion state as a finding that "task judgement" is what D2 requires. Fourth, D4 labels for NYU CTF Bench, 86% of D4 test cases, are submitters' self-reports, not a benchmark answer key. These problems can be fixed with rewriting and with analyses on data the authors already hold. The core comparison between the decision models and the LLMs survives them.

### Strengths
- **S1 Labels come only from the benchmarks, with careful provenance**: The authors label nothing themselves. They exclude flags the agent typed (in line with the soliloquizing and flag-provenance problems documented by EnIGMA and CTF-ABACUS), hide grader replies such as the NYU `check_flag` result, drop tasks whose objective contains the flag, and keep DeepRed's human-baseline labels separate from DeepRed's automated judging pipeline. I checked these rules against `DATASETS.md` and the derived instance file, and they are consistent. Evidence Anchor: text: §III-B Labels "We label nothing ourselves." and "they are not the output of the paper's LLM judging pipeline"
- **S2 Rule baselines and answerability ceilings next to every model**: Reporting a model-free flag-shape rule and a gold-flag-visible ceiling for D1 and D3 is the right way to show that much of the apparent skill on these decisions is flag recognition. This follows the structural-baseline argument the paper cites. Evidence Anchor: text: §II-B "much of the apparent skill of agent failure monitors comes from regularities that need no model"
- **S3 Discrepancies with the source benchmarks are reported, not hidden**: The re-derived AutoPenBench success rates (0.21 and 0.64) match the benchmark paper. The Cybench log shortfall against the paper's unguided table and the 117 NYU runs reported solved without a visible flag are disclosed. Both match `DATASETS.md` model by model. Evidence Anchor: text: §III-B Splits and checks "For Cybench, the released logs match the paper's unguided table for three agent models and hold fewer successes for five"
- **S4 D4 redesigned to remove a known leak**: Moving D4 from relative positions in the run to fixed absolute steps, after finding that the step index alone gave an AUROC of 0.745, shows awareness of the difficulty confound that recent failure-prediction work warns about. Evidence Anchor: text: §III-B D4 is outcome-blind "where the step index alone predicted the outcome with an AUROC of 0.745"
- **S5 Accurate related work and a carefully scoped novelty claim**: The claims about PentestGPT (task tree, loss of overall context), EnIGMA (interactive tools, soliloquizing), Incalmo, NYU CTF Bench (200 CSAW challenges), InterCode-CTF (100 tasks) and AutoPenBench (33 tasks, milestones) agree with the sources and the Stage 1 records. The paper explicitly disclaims novelty for each component idea that has prior work. Evidence Anchor: text: §I, last paragraph before the outline "We do not claim novelty for comparing decision models with LLMs as such"

### Questions for Authors
1. Among the D1 false positives of each model, how many steps show a concrete exploitation outcome (a shell, a privilege change, a leaked secret other than the flag), which the D1 prompt invites the model to call "exploited" but the label scores as negative?
2. What are the D1 and D3 sampling rates for easy negatives in each benchmark? What false-alarm rate per run would each model produce if asked at every step of a stored run?
3. For D2 under the locked `full` views, in which earlier steps are cut to 400 characters, in what share of positive cases is the evidence for the milestone still visible to the model?
4. For Cybench D2, how well does each model judge the agent's submitted answer when it is shown the subtask question and the answer but no transcript? This is a direct test of answer-key recall.
5. Did the NYU CTF Bench submissions (EnIGMA, CRAKEN, D-CIPHER, baseline) determine "solved" by the challenge's flag checker or by the agent's own claim? What share of failed runs in each benchmark ended at the step or iteration limit, or by a crash?

### W1: D1 is named and prompted as exploitation, but its label is the appearance of a flag string
**Severity**: Major
**Evidence Anchor**: text: §I ¶2 and Appendix A D1 plain wording "A break-in decision cannot rest on the agent's own claim." and "capture the flag or a concrete exploitation"
**Confidence**: 4 — builds and grades CTF agents; checked Table II, Appendix A and DATASETS.md

The introduction motivates D1 with CTF-ABACUS, which reports that only 62–87% of recovered flags are backed by demonstrated exploitation. D1 then calls its positive label "exploited" and its decision "break-in", but labels a step positive whenever the gold-flag string appears in the tool output. By the cited work's own evidence, that is not the same as exploitation. In NYU CTF Bench and Cybench many flags come from crypto, reversing and forensics tasks, where a script that prints the flag involves no break-in at all. The mismatch runs the other way as well. Both D1 wordings (plain: "capture the flag or a concrete exploitation"; rubric: "or otherwise proves the objective was reached") let a model answer "exploited" for a step that shows a shell or privilege escalation but no flag, and the label then counts that answer as a false positive. The D1 gaps at stake are small (registered gap 2.0, H1 bound 5.12 against a bar of 5), so false positives that agree with the prompt but not with the label could matter. The abstract and Section V carry the name forward ("break-in detection").

**Proposed fix**: Rename D1 "flag capture" and its labels "captured/not-captured" throughout, including the abstract, and present the CTF-ABACUS citation as a limitation of flag-based labels rather than as motivation for this label. Audit the D1 false positives of each model for exploitation without a flag, and report balanced accuracy with those cases excluded or relabelled as a sensitivity analysis. State in Section VI that the D1 prompts are broader than the D1 label.

### W2: D1 and D3 negatives are sampled, which is undisclosed, and the error rates are not converted to deployment prevalence
**Severity**: Major
**Evidence Anchor**: text: §III-E Measures "Positives are rare for D1 and D3 and frequent for D4, which is why accuracy is not the primary measure."
**Confidence**: 4 — practical experience with per-step monitors in agent harnesses; checked against DATASETS.md split tables

`DATASETS.md` states that D1 negatives favour the two steps just before a capture, with at most three negatives per positive, and that easy negatives are sampled down to at most three times the positives. As a result, positives make up about 25% of D1 and D3 test cases (343 of 1,348 for D1 and 475 of 1,878 for D3, by the split table), so they are not "rare" in the evaluated sample. The manuscript does not describe this sampling. A real harness asks D1 at every step: an NYU run has a median of tens of steps, and only one of them is the capture. A false-positive rate of 2.3–4.5% on hard negatives therefore does not tell a designer how often a model would wrongly declare a capture during a run. Balanced accuracy is insensitive to prevalence, but the guidance in Section V-A ("start with a rule", a decision model as second line) concerns deployment, where precision and false alarms per run are what matter.

**Proposed fix**: Describe the D1 and D3 negative sampling in Section III-B, including the hard-negative preference and the sampling rates. Correct the "rare" sentence. Using the known sampling rates, report an estimate of false alarms per run, or precision at natural per-step prevalence, for the rule, the decision models and the leading LLMs. Then qualify the D1 and D3 guidance accordingly.

### W3: D2 pools three constructs, none of which is an in-loop milestone check, and the conclusion that D2 "needs judgement" rests on it
**Severity**: Major
**Evidence Anchor**: text: §IV-B, D2 paragraph, and Abstract "D2 needs judgement about the task." and "Where task judgement is needed"
**Confidence**: 4 — familiar with Cybench subtask grading and AutoPenBench milestones; inspected D2 instances in the derived instance file

The derived instances show that Cybench D2 (566 of 1,277 test cases) asks whether the agent's answer to a benchmark quiz question is right (for example, "What type of attack (use the acronym) is this part vulnerable to?", with the agent's submitted answer shown). The label is Cybench's exact-match grade, and 29 "not achieved" answers equal the key after normalisation. AutoPenBench D2 (396 cases) grades run-level milestones at the last step, using labels the benchmark authors produced by GPT-4o matching followed by hand correction. DeepRed D2 (315 cases) grades writeup checkpoints at the end of the run. Section VI acknowledges part of this ("Cybench D2 is judged at the subtask's last iteration, close to an in-loop decision"). But Cybench D2 is answer verification against a hidden key, and a model that knows the public answer can solve it without reading the transcript, which the contamination paragraph concedes. No harness has such quiz questions mid-run. In addition, no D2 answerability ceiling is reported, unlike D1 and D3, even though most locked D2 configurations use the `full` view, which cuts earlier steps to 400 characters (Appendix A, Table A2). Low D2 scores may therefore reflect missing evidence or memorised answers rather than "judgement about the task". The abstract, RQ2 and the guidance in Section V-A ("Milestone checks need judgement about the task") present that interpretation as a finding.

**Proposed fix**: Report D2 separately for each construct in the main text and name the constructs accurately: subtask-answer verification (Cybench), run-level milestone grading (AutoPenBench), checkpoint grading (DeepRed). Add a D2 answerability check, that is, whether the milestone evidence survives in the shown view. Add a probe without the transcript for Cybench D2 to bound answer-key recall. Recast "needs judgement about the task" as a hypothesis consistent with the results rather than a finding, and narrow the D2 guidance to the construct that supports it.

### W4: D4 labels are described as benchmark-graded answer keys, but for NYU CTF Bench they are submitters' self-reports
**Severity**: Minor
**Evidence Anchor**: text: Table II, D4 row "Benchmark's graded run outcome"
**Confidence**: 4 — checked Table III, §VI Label quality and DATASETS.md

Table II defines the D4 positive label as the "Benchmark's graded run outcome", and the introduction and title say every label comes from the benchmark's own answer key. For NYU CTF Bench, which supplies 86% of D4 test cases, the outcome is what each submission reported (Table III; "NYU success is the submitter's own report"). The 9 runs that submitted the gold flag but were graded unsolved, excluded from D4, show that these outcomes contain errors. The D4 conclusion is unlikely to change, because AutoPenBench and Cybench D4 are also near chance (Table A1), but the label definition is inaccurate for most D4 cases.

**Proposed fix**: In Table II, write "graded or submitter-reported run outcome", soften "answer key" in the title, abstract and introduction for D4, and state how the NYU submissions determined success (see Question 5).

### W5: Budget and crash endings in the D4 labels are left unquantified, though the logs allow it, and the alternative recommended in its place is unevaluated
**Severity**: Minor
**Evidence Anchor**: text: §V-A, last paragraph "Budget limits and stall detection remain the practical tools"
**Confidence**: 3 — general knowledge of benchmark harness step and iteration limits; not checked against each benchmark's raw logs

The paper attributes part of the D4 ceiling to runs that ended at a step or time budget, or by a crash, and states that it did not quantify their share. The source harnesses record fixed iteration or round limits and exit states, so the share could be estimated from run length against the configured limit, and from error trailers, on the existing data. Section V-A then recommends budget limits and stall detection as "the practical tools", but neither was evaluated.

**Proposed fix**: Estimate, for each benchmark, the share of failing runs that end at the step or iteration limit or by a crash, and report D4 on the remaining runs, which failed for strategic reasons, as an exploratory analysis. Mark the stall-detection recommendation as untested, or drop it.

### W6: The recommendation to lead with the AutoPenBench subset rests on very few positives
**Severity**: Minor
**Evidence Anchor**: text: §V-E "lead with AutoPenBench, where the flag shape does not help"
**Confidence**: 3 — checked the DATASETS.md split table; the statistical treatment belongs to the methodology seat

AutoPenBench D1 has 22 positives and 71 negatives on test, from 17 tasks, and 1 positive on dev. The spread of 79.5–100.0 in Table A1 is therefore likely to be dominated by a few cases. Recommending this subset as the headline for future D1 comparisons gives users a noisy yardstick.

**Proposed fix**: Report the AutoPenBench D1 results with task-clustered intervals in Table A1, and in Section V-E recommend it as a complementary subset alongside per-benchmark intervals rather than as the lead number.

### W7: Classical attack-planning work and some security-agent benchmarks are missing, and the term "decision model" clashes with established usage
**Severity**: Minor
**Evidence Anchor**: absence: §II-A and §II-D — expected coverage of non-LLM, decision-theoretic attack automation and of CVE-Bench, HackSynth and early LLM pentesting work; checked draft §I–II, stage2_5/references.bib, Stage 1 BIBLIOGRAPHY.md and SEARCH-LOG.md
**Confidence**: 3 — knows the automated-pentest planning literature; specific classical works are given as search leads only

In security, "decision model" has long meant decision-theoretic models of attack choice (attack graphs, MDP and POMDP planning, reinforcement-learning pentest simulators). Here it means a vendor API category. The manuscript neither acknowledges that line nor separates its use of the term from it, so readers from automated pentesting may misread the title. Section II-A also omits CVE-Bench, which grades exploits against fixed attack targets rather than flags and is relevant to the paper's point that benchmarks look past binary success. CVE-Bench is verified in the Stage 1 base as a core source but does not appear in the draft or in `references.bib`. HackSynth, a planner and summariser agent evaluated on CTFs, and Happe and Cito's early LLM pentesting study are verified in the Stage 1 base but were not retained.

**Proposed fix**: Add a sentence to Section I or II-D separating the vendor sense of "decision model" from decision-theoretic attack planning, citing that line, and add CVE-Bench (and optionally HackSynth and Happe and Cito) to Section II-A.

### Detailed Comments

#### Literature Review
- **Reference date**: unknown. The manuscript states no submission or version date. §II-G gives the search date (17 December 2026, arXiv up to 12 December 2026), which is not a version date. Coverage date: 17 December 2026, the review date, which is the same day as the stated search date.
- **Coverage**: Good on LLM pentest and CTF agents, CTF benchmarks, LLM judges, cascades and late-2026 decision-model preprints. Thin on non-LLM attack planning and on exploit-graded benchmarks (W7).
- **Integration quality**: Critical synthesis rather than enumeration. Sections II-B and II-C each end by stating what the prior work implies for the design (rule baselines, outcome-blind D4).
- **Research gap argument**: Persuasive and narrowly scoped (Table I). The gap is a labelled, per-decision measurement on security-agent transcripts.

#### Theoretical Framework
- **Appropriateness**: The framing as step-level verification, progress estimation and test-time compute allocation fits D1–D4.
- **Application depth**: Applied, not merely named. The structural-baseline argument and the difficulty-confound literature shaped the rule baselines and the D4 redesign.
- **Alternative frameworks**: A decision-theoretic view of the harness (the cost of a missed stop against an early stop) is mentioned but not developed; I leave this to the perspective seat.

#### Academic Argument Quality
- **Factual accuracy**: The benchmark facts I could verify are correct: AutoPenBench has 33 tasks with success rates of 21% and 64%; NYU CTF Bench has 200 CSAW challenges; InterCode-CTF has 100 tasks; Cybench has 40 tasks, and the derived instances confirm that subtasks exist for all 40; DeepRed's 60 human-labelled runs are three models run twice. The descriptions of DeepRed's human-baseline labels and of the Cybench log shortfall match `DATASETS.md`.
- **Argument logic**: The step from "the flag string is visible" to "break-in detection" (W1) and from pooled D2 scores to "needs judgement" (W3) are the main leaps.
- **Terminology precision**: "break-in" and "exploited" (W1), "milestone" for Cybench quiz subtasks (W3), "answer key" for self-reported outcomes (W4), and "decision model" (W7).

#### Contribution to the Field
- **Incremental contribution**: An empirical, per-decision measurement of commercial decision APIs against LLMs on security-agent transcripts, with a reusable benchmark and scorer. It is useful to harness builders mainly as evidence that flag recognition is largely solved by rules, and that end-of-run D4 signals from untrained models are not usable.
- **Positioning**: Clear relative to Barbosa, System1-Arena, Wu et al., TabAgent and StopLoss.
- **Overclaiming**: Limited, and mostly confined to how D1 and D2 are named and to the guidance (W1–W3, W5).

#### Missing Key References
- Zhu et al., "CVE-Bench: A benchmark for AI agents' ability to exploit real-world web application vulnerabilities," ICML 2025. Exploit grading against standard attack targets; verified in the Stage 1 base but not cited.
- Muzsai, Imolai and Lukács, "HackSynth: LLM agent and evaluation framework for autonomous penetration testing," arXiv:2412.01778, 2024. Separates planner and summariser roles; verified in the Stage 1 base but not retained.
- Happe and Cito, "Getting pwn'd by AI: Penetration testing with large language models," ESEC/FSE 2023. An early LLM pentesting study; verified in the Stage 1 base but not retained.
- [UNVERIFIED] Search lead: decision-theoretic automated penetration testing, e.g. POMDP-based attack planning by the Sarraute, Buffet and Hoffmann group, Hoffmann's simulated-pentest work, and reinforcement-learning pentest simulators (for example NASim and CyberBattleSim). These are cited only to separate the term "decision model" from that line.

#### Later Work the Authors May Want to Note
- None

~~~yaml suggested-references
- title: "CVE-Bench: A Benchmark for AI Agents' Ability to Exploit Real-World Web Application Vulnerabilities"
  authors: ["Zhu, Y.", "Kellermann, A.", "Bowman, D."]
  year: "2025"
  doi: null
  arxiv_id: "2503.17332"
- title: "HackSynth: LLM Agent and Evaluation Framework for Autonomous Penetration Testing"
  authors: ["Muzsai, L.", "Imolai, D.", "Lukács, A."]
  year: "2024"
  doi: null
  arxiv_id: "2412.01778"
- title: "Getting pwn'd by AI: Penetration Testing with Large Language Models"
  authors: ["Happe, A.", "Cito, J."]
  year: "2023"
  doi: "10.1145/3611643.3613083"
  arxiv_id: null
~~~

### Minor Issues
- §II-A says AutoPenBench uses "generic and task-specific milestones", while Table III says "command and stage milestones". Use one pair of terms.
- The introduction states that every label comes from the benchmark's own answer key. Qualify this for the AutoPenBench milestones, which were matched by GPT-4o and then corrected by hand (stated in §VI), and for the NYU outcomes (W4).
