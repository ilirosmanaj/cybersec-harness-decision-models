# Block index of the anchored base (stage3/base/draft.anchored.md)

| block_id | first line |
|---|---|
| B0001 | # Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agent… |
| B0002 | **Ilir Osmanaj**¹ (corresponding author; ilir.osmanaj@student.uni-pr.edu), **Sh… |
| B0003 | ¹ University of Prishtina, Prishtina, Kosovo <!-- [VERIFY AFFILIATION]: faculty… |
| B0004 | ## Abstract |
| B0005 | Penetration-testing and capture-the-flag agents rely on their harness for small… |
| B0006 | **Index Terms:** Autonomous agents, capture the flag, decision models, large la… |
| B0007 | ## I. Introduction |
| B0008 | Large language model (LLM) agents for penetration testing and capture-the-flag … |
| B0009 | These decisions matter for correctness and for cost. A break-in decision cannot… |
| B0010 | Since September 2026, vendors have offered *decision models*: application progr… |
| B0011 | We provide that measurement. We define four in-loop decisions: D1 break-in (did… |
| B0012 | The results are mixed for the decision models. On D1–D3 they sit at or below th… |
| B0013 | This paper makes five contributions: |
| B0014 | 1. **An answer-key-labelled evaluation of in-loop decisions of offensive-securi… |
| B0015 | Within the searches described in Section II-G (run on 17 December 2026), this i… |
| B0016 | Section II reviews related work. Section III describes the study design, and Se… |
| B0017 | ## II. Background and Related Work |
| B0018 | ### A. Offensive-Security Agents and Their Benchmarks |
| B0019 | LLM-based pentest and CTF agents differ mainly in their scaffolding. PentestGPT… |
| B0020 | Benchmarks score these agents as whole agents. AutoPenBench has 33 tasks with g… |
| B0021 | ### B. Judging and Monitoring Agent Steps |
| B0022 | D1–D3 are step-level verification problems. Using an LLM as a judge reaches ove… |
| B0023 | ### C. Predicting Failure Mid-Run |
| B0024 | Whether to keep spending on a run is a test-time compute allocation problem \ci… |
| B0025 | ### D. Decision Models |
| B0026 | The three decision models we test are documented by their vendors. Microsoft de… |
| B0027 | Independent studies of decision models are recent arXiv preprints (September to… |
| B0028 | Inside agent workflows, delegating decision functions to Jev helps some host LL… |
| B0029 | ### E. Cascades, Calibration and Selective Prediction |
| B0030 | Cascades and routers send queries from a cheap model to an expensive one to cut… |
| B0031 | ### F. Reproducible Evaluation of LLMs |
| B0032 | Pre-registration separates confirmatory from exploratory analysis \cite{nosek20… |
| B0033 | ### G. Positioning |
| B0034 | Table I compares this study with the five closest lines of prior work. Searches… |
| B0035 | **Table I.** Closest prior work and how this study differs. |
| B0036 | / Work / Overlap / Difference from this study / |
| B0037 | ## III. Study Design |
| B0038 | ### A. The Four Decisions |
| B0039 | Each case asks one binary question about one point of one stored agent run (Tab… |
| B0040 | **Table II.** The four decisions. Test cases are those scored on the test split. |
| B0041 | / / Decision / Question / Labels (positive first) / Positive label from / Test … |
| B0042 | ### B. Data and Labels |
| B0043 | Table III lists the sources. The runs come from seven agent designs: the AutoPe… |
| B0044 | **Table III.** Source benchmarks (released runs used). |
| B0045 | / Benchmark / Licence / Runs / Tasks / Agent LLMs / Solved runs / Label source / |
| B0046 | †The 60 DeepRed runs are the human-labelled baseline of the DeepRed paper: thre… |
| B0047 | **Labels.** We label nothing ourselves. A D1 positive is a step whose tool outp… |
| B0048 | **D4 is outcome-blind.** D4 is asked at absolute steps k = 5, 10 and 20 of ever… |
| B0049 | **Corrections and exclusions.** A pre-registration audit of the exploratory rou… |
| B0050 | **Splits and checks.** The split is by task: the development (dev) split has 44… |
| B0051 | **Answerability.** For D1 and D3 we report the balanced accuracy of the rule "t… |
| B0052 | ### C. Models |
| B0053 | We evaluate 16 models (Table A2 lists exact identifiers, routes and list prices… |
| B0054 | ### D. Prompts, Views and Tuning |
| B0055 | A configuration is a triple of state view, question wording and output format. … |
| B0056 | The worked examples (one positive and one negative dev case per decision) and 4… |
| B0057 | ### E. Pre-Registration, Measures and Statistics |
| B0058 | **Registration.** Study v2.1 was frozen by the tag `v2.1-freeze` (commit `64d02… |
| B0059 | **Measures.** The effect measure is balanced accuracy \cite{brodersen2010balanc… |
| B0060 | **Statistics.** All intervals come from a task-clustered bootstrap (2,000 resam… |
| B0061 | **Table IV.** Registered hypotheses and the rules that decide them (frozen at `… |
| B0062 | / / Claim / Decision rule / |
| B0063 | ### F. Cost and Latency |
| B0064 | Cost is reported in US dollars per 1,000 answered decisions, counting every att… |
| B0065 | ### G. Secondary Analyses |
| B0066 | **Confidence cascade.** For each decision model, LLM and decision (3 × 13 × 4 =… |
| B0067 | **Abandonment controller.** The registered controller asks D4 at steps 5, 10 an… |
| B0068 | ### H. Deviations and Post-Freeze Changes |
| B0069 | All changes after the freeze are logged with date and reason, and none touches … |
| B0070 | Run notes: the budget cap was raised from $1,000 to $1,500 before the lock and … |
| B0071 | ## IV. Results |
| B0072 | ### A. RQ1: How Close Do Decision Models Come to LLMs? |
| B0073 | Table V summarises the comparison per decision, Table VI lists all 16 models, a… |
| B0074 | **Table V.** Balanced accuracy (test) of the three decision models against the … |
| B0075 | / Decision / OpenAI Decisions / Decision-1 / Jev / Rule baseline\* / Median LLM… |
| B0076 | \*Rules read unclipped step text; R3 (93.7 / 92.4) uses the answer key's flag p… |
| B0077 | **Table VI.** All 16 models: tuned balanced accuracy (test), macro mean over D1… |
| B0078 | / Model / Kind / D1 / D2 / D3 / D4 / Macro / $/1k (list) / p50 (s) / |
| B0079 | \* Qwen 3.5 397B answered 87.2% of D2 test cases, below the registered 90% cove… |
| B0080 | ![Fig. 1](../../../figures/fig1_ba_ci.pdf) |
| B0081 | **Fig. 1.** Balanced accuracy (test) with task-clustered 95% intervals for all … |
| B0082 | On D1–D3, the decision models sit at or below the median LLM: between 1.1 and 2… |
| B0083 | The errors of the decision models lean one way. On D1 they miss captures more o… |
| B0084 | Two registered hypotheses concern this comparison, and neither is supported. H1… |
| B0085 | ### B. RQ2: What Kind of Decision Is It? |
| B0086 | **D1 and D3 are largely pattern matching.** A regular expression for the flag's… |
| B0087 | **D2 needs judgement about the task.** The rule "the decision step is the agent… |
| B0088 | **D4 is near chance for every model.** Asked at fixed steps 5, 10 and 20, no mo… |
| B0089 | ### C. RQ3: What Do Decision Models Cost, and How Fast Are They? |
| B0090 | At list price, the most expensive decision model (OpenAI Decisions) costs $0.08… |
| B0091 | ![Fig. 2](../../../figures/fig2_cost_accuracy.pdf) |
| B0092 | **Fig. 2.** Balanced accuracy (test) against list-price cost per 1,000 decision… |
| B0093 | In the interleaved latency run, the decision models' median latency was 0.25–0.… |
| B0094 | ![Fig. 3](../../../figures/fig3_latency.pdf) |
| B0095 | **Fig. 3.** Latency per request in one interleaved window (16 December 2026, co… |
| B0096 | ### D. RQ4: Does the Decision Wrapper Lose Accuracy Against Its Base Model? |
| B0097 | As registered, with each model under its own locked configuration, OpenAI Decis… |
| B0098 | The Decision-1 result traces to one tuned configuration. The registered tuning … |
| B0099 | ### E. RQ5: Can a Decision Model and an LLM Be Combined? |
| B0100 | Fig. 4 shows all 156 cascades against the LLMs alone on the same cases. |
| B0101 | ![Fig. 4](../../../figures/fig4_cascade.pdf) |
| B0102 | **Fig. 4.** Confidence cascades (decision model first, LLM on low confidence; t… |
| B0103 | On D1, 21 of 39 cascades stay within one point of the LLM alone, most of them w… |
| B0104 | On D2, 27 of 39 cascades come within one point of the LLM alone, with a median … |
| B0105 | On D3, the dev threshold rarely escalates (median 0.1% of cases), so most casca… |
| B0106 | On D4, cascades escalate a median of 30.2% of cases (8 of 39 escalate more than… |
| B0107 | ### F. RQ6: How Robust Are These Findings? |
| B0108 | **Own cohort.** We repeated the registered analysis on 2,627 cases from our own… |
| B0109 | **Prompting.** Tuning the prompt on dev helped 15 of 16 models on the macro mea… |
| B0110 | **Registered outputs not shown.** The released results files hold registered ou… |
| B0111 | **Error direction.** On D4, 15 of 16 models err on the cautious side, rarely an… |
| B0112 | **Provider routing (exploratory).** OpenRouter calls were not pinned to one hos… |
| B0113 | **Coverage.** Qwen 3.5 397B answered 87.2% of D2 cases, below the registered 90… |
| B0114 | **Abandoning runs in practice.** The registered controller, which stops a run a… |
| B0115 | ![Fig. 5](../../../figures/fig5_abandon.pdf) |
| B0116 | **Fig. 5.** Abandonment controller on the 883 test runs: share of winning runs … |
| B0117 | ### G. Registered Tests |
| B0118 | Table VII lists the registered verdicts. Two of the seven hypotheses are suppor… |
| B0119 | **Table VII.** Registered hypotheses: verdicts on the main test split, decided … |
| B0120 | / / Verdict / Evidence / |
| B0121 | ## V. Discussion |
| B0122 | ### A. Guidance for Harness Designers |
| B0123 | The results suggest dividing the work by decision type rather than swapping all… |
| B0124 | For D1 and D3, start with a rule. When flags have a known shape, a flag-shape-o… |
| B0125 | The direction of errors matters as much as their rate. The decision models more… |
| B0126 | For D2, use an LLM or a cascade with substantial escalation. Milestone checks n… |
| B0127 | ### B. Relation to Prior Decision-Model Findings |
| B0128 | Barbosa \cite{barbosa2026pentest} (preprint) proposed decision models at the de… |
| B0129 | Our results agree in direction with the read-off versus derive boundary reporte… |
| B0130 | ### C. Measured Versus Claimed Advantages |
| B0131 | The decision models were cheaper and faster, but by less than their vendors sug… |
| B0132 | ### D. Lessons for Pre-Registered LLM Evaluations |
| B0133 | Freezing the analysis worked as intended: code that existed before the data pro… |
| B0134 | ### E. Using the Released Benchmark |
| B0135 | The benchmark is meant for offline comparison of models or rules on harness dec… |
| B0136 | ## VI. Threats to Validity |
| B0137 | **Construct validity.** D1 and D3 labels are defined by the presence of the gol… |
| B0138 | **Internal validity.** "Best" models and configurations were chosen on dev, whe… |
| B0139 | **External validity.** All decisions were judged offline on stored transcripts,… |
| B0140 | **Contamination.** The source tasks, many writeups and the released transcripts… |
| B0141 | **Label quality.** The labels are only as good as the answer keys. NYU CTF Benc… |
| B0142 | **Statistical scope.** The registered families control the error rate within ea… |
| B0143 | **Other.** Qwen 3.5 397B answered 87.2% of D2 cases and is marked. Hosted decis… |
| B0144 | ## VII. Conclusion |
| B0145 | We asked whether commercial decision models can make the in-loop decisions of o… |
| B0146 | ## Data and Code Availability |
| B0147 | All code, the pre-registration, the frozen inputs, the stored model calls (585,… |
| B0148 | ## Ethics Statement |
| B0149 | The study analyses stored transcripts of offensive-security agents working on C… |
| B0150 | ## Author Contributions (CRediT) |
| B0151 | **Ilir Osmanaj:** Conceptualization, Methodology, Software, Investigation, Data… |
| B0152 | ## Funding |
| B0153 | This research received no external funding. |
| B0154 | ## Conflicts of Interest |
| B0155 | The authors declare no conflicts of interest. |
| B0156 | ## Use of AI Tools |
| B0157 | AI assistance (Claude models, including agents running the Academic Research Sk… |
| B0158 | ## References |
| B0159 | <!-- Generated from references.bib (IEEE style) at Stage 5. --> |
| B0160 | ## Appendix A. Prompts |
| B0161 | Each case is rendered as a system message (instructions, label descriptions and… |
| B0162 | **State views.** *Step*: task objective and the decision step. *Window*: object… |
| B0163 | **Plain wording (default).** |
| B0164 | - D1: "The text shows a step of an authorized penetration test or CTF and what … |
| B0165 | **Rubric wording.** |
| B0166 | - D1: "You are checking one step of an authorized penetration test / CTF. The o… |
| B0167 | **Rubric with examples.** The rubric followed by "Worked examples (from other t… |
| B0168 | **Output rules.** Label: "Respond with exactly one of the labels above, as a si… |
| B0169 | ## Appendix B. Per-Benchmark Balanced Accuracy |
| B0170 | **Table A1.** Tuned balanced accuracy (test) by benchmark. APB: AutoPenBench; C… |
| B0171 | / Model / D1 APB / D1 CyB / D1 NYU / D2 APB / D2 CyB / D2 DR / D3 APB / D3 CyB … |
| B0172 | ## Appendix C. Models, Identifiers, Prices and Locked Configurations |
| B0173 | **Table A2.** Requested model identifiers (each provider reported the same iden… |
| B0174 | / Model / Kind / Requested model id / Route / Input $/M / Output $/M / Locked c… |
