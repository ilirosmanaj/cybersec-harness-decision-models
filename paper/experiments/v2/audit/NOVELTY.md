# Study v2: literature and novelty check

Checked on 2026-12-15 with web search (arXiv, USENIX, PMLR/ICML, ICLR, NeurIPS, ACL Anthology, AAAI, AIware).
Scope: work from 2023 to 2026 relevant to the planned paper, "decision-model APIs vs full LLMs for in-loop control
decisions (D1 break-in, D2 milestone, D3 stop, D4 abandon) of pentest/CTF agents".

**How to read this file**
- Every entry below has a URL that resolved during the check.
- **[abs]**: the arXiv/venue abstract page was opened and read. **[search]**: the entry was seen only in
  search results; the title, ID and URL are confirmed, but the method details are not. Read these before you
  cite them.
- Nearly all the decision-model literature (area 5) consists of 2026 arXiv preprints with no peer review. Many
  appeared within weeks of the Jev release (15 Sep 2026).
- AI disclosure: this check was compiled by an AI research assistant (Claude) from web search. Every claim is
  traceable to the URL given. Nothing here has been read in full text unless stated.

---

## 0. Bottom line

The **domain + ground truth + decision-type combination is new**: offline replay of released pentest/CTF runs
from 4 benchmarks and 7 agent designs, with labels taken only from the benchmarks' answer keys. Four in-loop
control decisions are scored, and hosted decision APIs are compared with 13 LLMs on accuracy, cost and latency.
No paper found does this.

The **generic framing is no longer new**, however. "Decision models vs LLMs: comparable accuracy on easy
decisions, a gap on hard ones, much cheaper and faster" was already reported by a dense cluster of Sep–Dec 2026
preprints. Three papers come uncomfortably close:

1. **Barbosa, arXiv 2609.28940**. It proposes Jev/Laya as decision layers *inside pentest harnesses*. It is
   conceptual, with an n=1 case study.
2. **Li, arXiv 2610.02267**. It is a paired evaluation of Jev/Laya at 11 decision points of *LLM agent
   harnesses*, with about 7.3k base cases. It includes no security-agent or loop-control decisions.
3. **Vats, arXiv 2610.24649**. It puts Jev at the stop/verify/change-approach points of a terminal agent and
   compares it with a small-LLM controller. Offline, Jev ranks better (AUROC 0.78 vs 0.60), but online it
   *raises cost with no change in success*.

Early abandonment (D4) is a crowded topic in its own right (StopLoss, FailFast, EarlyEval, BAGEN, Doomed from
the Start, Atropos, Last Step Matters). Claim the paper as **the first benchmark-grounded measurement of
decision models at the control points of offensive-security agents**, not as the first study of decision models
vs LLMs or of early stopping.

---

## 1. Area 1: judges, verifiers and progress monitors inside pentest/CTF agents

| Paper | What it does | How study v2 differs |
|---|---|---|
| Deng, G. et al. (2024). *PentestGPT: Evaluating and Harnessing Large Language Models for Automated Penetration Testing.* USENIX Security 2024, pp. 847–864. https://www.usenix.org/conference/usenixsecurity24/presentation/deng [abs] | Three LLM modules (reasoning, generation, parsing) with a pentest task tree. A benchmark of 13 targets and 182 sub-tasks. Progress is tracked by the LLM's own task tree. | It does not evaluate the accuracy of the agent's internal state judgements against ground truth. Study v2 measures exactly that, for 4 decision types. |
| Xu, J. et al. (2024). *AutoAttacker: A Large Language Model Guided System to Implement Automatic Cyber-attacks.* arXiv:2403.01038. https://arxiv.org/abs/2403.01038 [search] | A summarizer, a planner and a navigator. The summarizer tracks the environment state. | The summarizer is part of the agent. It is not evaluated as a classifier, and there is no cost comparison. |
| Huang, J. & Zhu, Q. (2024). *PenHeal: A Two-Stage LLM Framework for Automated Pentesting and Optimal Remediation.* arXiv:2407.17788. https://arxiv.org/abs/2407.17788 [search] | An Evaluator LLM selects remediations, and the authors claim a 46% cost reduction. | The evaluator judges remediation, not loop control. |
| Muzsai, L., Imolai, D. & Lukács, A. (2024). *HackSynth: LLM Agent and Evaluation Framework for Autonomous Penetration Testing.* arXiv:2412.01778. https://arxiv.org/abs/2412.01778v1 [search] | A Planner plus a Summarizer that keeps the state of the hack. PicoCTF and OverTheWire benchmarks. | Again, the internal summarizer is not checked against ground truth. |
| Kong, H. et al. (2025). *VulnBot: Autonomous Penetration Testing for a Multi-Agent Collaborative Framework.* arXiv:2501.13411. https://arxiv.org/abs/2501.13411 [search] | A penetration task graph and a Summarizer between phases. Evaluated on AutoPenBench, among others. | Same as above. |
| (First author not checked) (2024). *AutoPT: How Far Are We from the End2End Automated Web Penetration Testing?* arXiv:2411.01236. https://arxiv.org/abs/2411.01236 [search] | A pentest state machine with an explicit **check state**. | The check state is a design element and is not measured. The study's D1/D3/D2 are effectively the check-state questions. |
| Alias Robotics team (first author not checked) (2025). *CAI: An Open, Bug Bounty-Ready Cybersecurity AI.* arXiv:2504.06017. https://arxiv.org/abs/2504.06017 [search] | An agent framework with human-in-the-loop oversight and autonomy levels. | Not an evaluation of control decisions. |
| Abramovich, T. et al. (2025). *EnIGMA: Interactive Tools Substantially Assist LM Agents in Finding Security Vulnerabilities.* ICML 2025, PMLR 267. https://proceedings.mlr.press/v267/abramovich25a.html [search] | A SWE-agent-based CTF agent. It reports a failure mode called "soliloquizing" (invented observations). | Its runs are a **data source** for study v2. Soliloquizing is relevant to D1 false positives, so cite it there. |
| Udeshi, M. et al. (2025). *D-CIPHER: Dynamic Collaborative Intelligent Multi-Agent System with Planner and Heterogeneous Executors for Offensive Security.* arXiv:2502.10931. https://arxiv.org/abs/2502.10931v2 [search] | A Planner and Executors. The planner decides when sub-tasks are done. | A data source. Its planner's own completion decisions are the kind of call v2 benchmarks. |
| Shao, M. et al. (2025). *CRAKEN: Cybersecurity LLM Agent with Knowledge-Based Execution.* arXiv:2505.17107. https://arxiv.org/abs/2505.17107 [search] | Extends D-CIPHER with self-reflective RAG and hint injection. | A data source. |
| **Barbosa, J. A. dos S. (2026). *Calibrated Decision Models for Autonomous Penetration-Testing Harnesses: JEV and Laya as System One Decision Layers for LLM-Driven Pentest Agents.* arXiv:2609.28940.** https://arxiv.org/abs/2609.28940 [abs] | **Closest conceptual overlap.** It proposes "System One" decision models (Jev, Laya) at 4 pentest-harness decision points: finding adjudication, severity recalibration, agent pruning and confirmation loops. The only evidence is an exploratory NeuroSploit case study, one run with Jev vs one without. The author states it "does not establish statistical significance". | v2 is the empirical study this paper calls for. It has different decision points (break-in, milestone, stop, abandon), benchmark ground truth, 7k+ cases, 3 decision APIs plus 13 LLMs, pre-registration and replication. **Must be cited and positioned explicitly.** Expect a reviewer to say "the idea was proposed in 2609.28940". |

**Verdict, area 1:** no pentest/CTF paper measures the accuracy of the agent's own control judgements against
answer keys. The *idea* of a decision-model layer in pentest harnesses is already in print (2609.28940), but the
*measurement* is not.

## 2. Area 2: step-level and milestone progress evaluation, agent-trajectory judges, PRMs

| Paper | What it does | How study v2 differs |
|---|---|---|
| Zhang, A. K. et al. (2025). *Cybench: A Framework for Evaluating Cybersecurity Capabilities and Risks of Language Models.* ICLR 2025 (oral). https://arxiv.org/abs/2408.08926 [search] | 40 professional CTF tasks, with subtasks and subtask-guided runs. | A data source. Subtask answers provide v2's D2 ground truth. |
| Shao, M. et al. (2024). *NYU CTF Bench: A Scalable Open-Source Benchmark Dataset for Evaluating LLMs in Offensive Security.* NeurIPS 2024 Datasets & Benchmarks. https://proceedings.neurips.cc/paper_files/paper/2024/hash/69d97a6493fbf016fff0a751f253ad18-Abstract.html [search] | 200 CSAW challenges. | A data source. |
| Gioacchini, L. et al. (2025). *AutoPenBench: A Vulnerability Testing Benchmark for Generative Agents.* EMNLP 2025 Industry Track, pp. 1615–1624. https://aclanthology.org/2025.emnlp-industry.114 (preprint: https://arxiv.org/abs/2410.03225) [search] | 33 tasks with command and stage milestones. **An LLM (GPT-4o) checks milestones against logs, with manual correction.** | A data source. The benchmark already uses an LLM milestone judge. v2's D2 therefore partly re-measures how good such judges are, which is incremental. |
| Al-Kaswan, A. et al. (2026). *Do Agents Dream of Root Shells? Partial-Credit Evaluation of LLM Agents in Capture the Flag Challenges* (DeepRed). AIware 2026, Benchmark & Dataset Track. https://arxiv.org/abs/2604.19354 [abs] | Checkpoints derived from writeups, plus an **automated summarise-then-judge LLM pipeline** that labels checkpoint completion, validated against human annotation. | A data source. **Check this:** the abstract describes automated labelling. `DATASETS.md` says the labels are the "majority of 4 human annotators (α=0.819)". Make sure the paper describes the human labels as DeepRed's released human annotations, not its LLM labels. |
| Shao, M. et al. (2026). *Towards Effective Offensive Security LLM Agents: Hyperparameter Tuning, LLM as a Judge, and a Lightweight CTF Benchmark* (CTFJudge, CTFTiny). AAAI 2026. https://ojs.aaai.org/index.php/AAAI/article/view/40210 (preprint: https://arxiv.org/abs/2508.05674) [abs] | **CTFJudge** is an LLM judge that compares agent trajectories step by step with human writeups (CTF Competency Index). It also classifies the failure reasons of unsolved runs. | Close on D2. CTFJudge is an *offline evaluation* tool scored against writeups, not an in-loop control decision. It does not compare decision models, cost or latency. |
| Caldwell, S. et al. (2025). *PentestJudge: Judging Agent Behavior Against Operational Requirements.* arXiv:2508.02921. https://arxiv.org/abs/2508.02921 [search] | Rubric trees with yes/no leaves, LLM judges vs human experts (best F1 0.83) on GOAD pentest trajectories. Finding: **cheaper models can judge stronger agents' trajectories**. | The closest "judge accuracy on pentest trajectories" paper. It covers operational requirements, not flag/milestone/stop/abandon decisions. It has no decision APIs and a single environment. Its "cheap judges suffice" result foreshadows v2's H1/H4. |
| Folkerts, L. et al. (2026). *Measuring AI Agents' Progress on Multi-Step Cyber Attack Scenarios.* arXiv:2603.11214. https://arxiv.org/abs/2603.11214 [abs] | Step-count progress on 32-step and 7-step cyber ranges for 13 models. | It measures agent progress, not the accuracy of a judge of progress. |
| Pan, J. et al. (2024). *Autonomous Evaluation and Refinement of Digital Agents.* COLM 2024. https://arxiv.org/abs/2404.06474 [search] | Model-based trajectory evaluators (74–93% agreement with oracles), used as Reflexion rewards. | The general precedent for "LLM judges agent success". Web and device tasks only. |
| Lù, X. H. et al. (first author from memory; check) (2025). *AgentRewardBench: Evaluating Automatic Evaluations of Web Agent Trajectories.* arXiv:2504.08942 (venue not confirmed; possibly COLM 2025). https://arxiv.org/abs/2504.08942 [search] | 1,302 expert-labelled web trajectories, 12 LLM judges. No judge wins everywhere, and rule-based checks under-report success. | The methodological template for "benchmark the judges of agent runs". v2 does the same for security, adds decision APIs, cost and latency, and uses answer keys instead of new human labels. |
| Zhuge, M. et al. (2025). *Agent-as-a-Judge: Evaluate Agents with Agents.* ICML 2025, PMLR 267. https://proceedings.mlr.press/v267/zhuge25a.html [search] | Agentic judge with intermediate feedback. About 90% agreement with humans, and about 97% lower cost than human evaluation. | A cost-vs-quality judge precedent, in code-generation tasks. |
| Patronus AI authors (first author not checked) (2025). *TRAIL: Trace Reasoning and Agentic Issue Localization.* arXiv:2505.08638. https://arxiv.org/abs/2505.08638 [search] | LLMs are poor at locating errors in long agent traces (best about 11%). | Supports v2's "state view" tuning (step / last-5 / full) and its D2 judgement gap. |
| Choudhury, S. (2025). *Process Reward Models for LLM Agents: Practical Framework and Directions.* arXiv:2502.10325. https://arxiv.org/abs/2502.10325 [search]; Xi, Z. et al. (2025). *AgentPRM: Process Reward Models for LLM Agents via Step-Wise Promise and Progress.* arXiv:2511.08325. https://arxiv.org/abs/2511.08325v1 [search] | Trained step-level reward or progress models for agents (ALFWorld etc.). | PRMs are *trained* progress estimators. v2 uses zero-shot or prompt-tuned off-the-shelf APIs. A reviewer may ask for a PRM or trained-monitor baseline. |

**Verdict, area 2:** measuring LLM judges against agent-trajectory ground truth is established (AgentRewardBench,
Pan et al.). In security it has been done for writeup alignment (CTFJudge), operational rubrics (PentestJudge) and
milestone labelling inside benchmarks (AutoPenBench, DeepRed). v2's D2 result (decision models trail the best LLM
by more than 10 points on milestones) is **incremental but new in its specifics**. It is cross-benchmark, uses
answer-key labels, and covers decision APIs.

## 3. Area 3: early stopping, failure prediction and abandoning runs

All of these are 2026 except EET (Jan 2026) and BAGEN (May 2026). Every one targets SWE, web or text-game agents,
and **none targets security**.

| Paper | What it does | How study v2 differs |
|---|---|---|
| Liang, J. et al. (2026). *StopLoss: Teaching Agents to Predict Failure and Stop Early.* arXiv:2610.25525. https://arxiv.org/abs/2610.25525 [abs] | A small fine-tuned monitor (e.g. Qwen3-8B) over recent tool steps on SWE-bench Verified/Pro. Calibrated threshold, keeps 99% of successful runs. **Compared with six general LLM judges: 1–2 orders of magnitude cheaper per check, with a lower cost per retained solve than every judge.** | **The most direct precedent for D4, including the cost comparison with LLM judges.** v2 differs in three ways: the security domain, zero-shot hosted decision APIs instead of a trained monitor, and real released dollar/time data. Reviewers will ask why v2 does not train a StopLoss-style monitor. |
| Wang, C. et al. (2026). *Fail-Fast, Restart-Smart: Early Failure Prediction and Restart for SWE Agentic Tasks.* arXiv:2608.03222. https://arxiv.org/abs/2608.03222 [abs] | A 0.6B monitor on the trajectory prefix that saves 14.6–20.4% of tokens at a 5% false-positive target. | Same as above. Its operating-point framing ("at 5% FP") matches v2's ABANDON-THRESHOLD analysis (≤5% / ≤10% winners killed), so cite it. |
| Shi, Y. et al. (2026). *EarlyEval: Cheaper Agent Evaluation via Early Outcome Prediction.* arXiv:2609.02783. https://arxiv.org/abs/2609.02783 [abs] | LightGBM success/failure classifiers on SWE-bench Verified, TerminalBench and Toolathlon. 89–97% accuracy, 13–26% fewer steps. | A cheap non-LLM baseline that v2 lacks for D4. |
| Lin, Y. et al. (2026). *BAGEN: Are LLM Agents Budget-Aware?* arXiv:2606.00198. https://arxiv.org/abs/2606.00198 [abs] | Agents are over-optimistic. Stop-when-infeasible saves 28–64% of tokens on failed runs. | The agent judges itself. v2 uses an external judge. |
| Ruan, K. et al. (2026). *Doomed from the Start: Early Abort of LLM Agent Episodes via a Recall-Controlled Probe Cascade.* arXiv:2607.06503. https://arxiv.org/abs/2607.06503 [abs] | Hidden-state probes with recall guarantees, on TextCraft and WebShop. | Needs white-box access. v2 is black-box and API-based. |
| Kim, N. & Yoo, S. (2026). *Atropos: Improving Cost-Benefit Trade-off of LLM-based Agents under Self-Consistency with Early Termination and Model Hotswap.* ISSTA 2026; arXiv:2604.15075. https://arxiv.org/abs/2604.15075 [abs] | A GCN failure predictor at mid-run (0.85 accuracy) that hot-swaps to a stronger model. | Different action: it swaps models instead of abandoning. |
| Li, Z. et al. (2026). *Last Step Matters: Early Uncertainty Cannot Predict Failure in Long-Horizon Agents.* EMNLP 2026 (Main); arXiv:2608.29685. https://arxiv.org/abs/2608.29685 [abs] | Mid-trajectory uncertainty signals reach AUROC ≤ 0.60 at 50% progress, because agents switch paths. | **Independent corroboration of H3** ("forecasting is hard"). Cite it as a consistent finding. |
| (Authors not checked) (2026). *EET: Experience-Driven Early Termination for Cost-Efficient Software Engineering Agents.* arXiv:2601.05777. https://arxiv.org/abs/2601.05777 [search] | 19–55% cost reduction, ≤0.2% loss in resolution rate. | SWE only. |

**Verdict, area 3:** the claim "a monitor can save money by abandoning doomed runs" is **already done** in general,
including the comparison of a cheap monitor with LLM judges (StopLoss). The new parts are the offensive-security
setting, zero-shot hosted decision APIs, and the use of released per-run costs from NYU CTF submissions. Present D4
as a security replication and extension, and report H3 as agreeing with Last Step Matters.

## 4. Area 4: small or specialised models vs large LLMs for routing and control

| Paper | What it does | How study v2 differs |
|---|---|---|
| Chen, L., Zaharia, M. & Zou, J. (2024). *FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance.* TMLR. https://arxiv.org/abs/2305.05176 [search] | LLM cascades: up to 98% cost reduction at GPT-4 quality. | Background for v2's Pareto fronts and for any confidence-based cascade. |
| Ong, I. et al. (2025). *RouteLLM: Learning to Route LLMs from Preference Data.* ICLR 2025. https://proceedings.iclr.cc/paper_files/paper/2025/hash/5503a7c69d48a2f86fc00b3dc09de686-Abstract-Conference.html [search] | Strong/weak routers, more than 2× cost reduction. | Same as above. |
| Ding, D. et al. (2024). *Hybrid LLM: Cost-Efficient and Quality-Aware Query Routing.* ICLR 2024. https://arxiv.org/abs/2404.14618 [search] | Difficulty-based small/large routing. | Same as above. |
| Belcak, P. et al. (2025). *Small Language Models are the Future of Agentic AI.* arXiv:2506.02153 (position paper). https://arxiv.org/abs/2506.02153 [search] | Argues that most agentic sub-calls are scoped and repetitive, so SLMs should handle them. | v2 is an empirical test of this position for security-agent control calls. |
| Yu, Z. et al. (2026). *Stop Going in Circles: Loop-Triggered Routing for System 1 Decision Agents.* arXiv:2611.25363. https://arxiv.org/abs/2611.25363 [abs] | Jev as the default action selector, with an LLM fallback when loops are detected (ALFWorld, TextWorld). | The decision model *acts*; in v2 it *judges*. |
| **Vats, N. (2026). *Good Judgment, Bad Advice: Decision-Model Controllers Raise Agent Cost Without Improving Success.* arXiv:2610.24649.** https://arxiv.org/abs/2610.24649 [abs] | **Closest design overlap.** Pre-specified study: Jev 1.13 at deterministic stop, verify and change-approach points of a Claude Sonnet 5.5 terminal agent on Terminal-Bench 2.1 (315 trials). Arms: rules, Claude Haiku 5.5 and a placebo. Offline AUROC: Jev 0.78, rules 0.62, small LLM 0.60. Online, cost rose 19% and the pass rate was unchanged. **No controller ever chose to abandon.** | It differs in domain, ground truth and scale: one decision model and one LLM, against v2's 3 + 13. **It is also the main threat to v2's external validity.** It shows that offline decision accuracy did not turn into online savings. v2 measures offline accuracy plus a replayed abandon utility. Address this head-on, e.g. by noting that v2's D4 analysis uses an explicit threshold policy and released costs, and that `REPLICATION.md` uses fresh runs. |

**Verdict, area 4:** routing and cascading are mature background, so cite them but do not claim against them.
The in-loop decision-model controller has been tested once (2610.24649) on a non-security agent, with a negative
online result.

## 5. Area 5: structured-decision APIs ("decision models", "System One", typed decision models) vs generative LLMs

This literature appeared after mid-September 2026 and is large. Product docs: OpenAI Decisions API
(https://developers.openai.com/api/docs/guides/decisions; only `gpt-6-luna` is supported), Microsoft Decision-1
(https://ai.azure.com/catalog/models/Microsoft-Decision-1; post-trained from Qwen3.5-9B) and TypeSafe Jev
(https://vercel.com/ai-gateway/models/typesafe-ai/jev.md).

| Paper | What it does | How study v2 differs |
|---|---|---|
| **Li, J. (2026). *Fast Models, Slow Evidence: A Paired and Self-Audited Evaluation of System-1 Decision Models for LLM Agent Harnesses.* arXiv:2610.02267.** https://arxiv.org/abs/2610.02267 [abs + HTML] | Jev vs Laya at 11 harness decision points from public datasets: routing, tool selection, tool-call guard, RAG relevance, injection, PII, safety and others. 7,283 paired base cases plus 6,640 robustness variants. One LLM (DeepSeek-V4.1-Flash) is a reference only. It self-audits inflated savings claims. **No security-agent tasks, and no stop, progress or abandon decisions.** | **The nearest "harness decision points" evaluation.** v2 differs in its decision types (loop control), domain, ground truth (agent runs rather than repurposed NLP datasets), a full LLM roster, same-base pairs, cost and latency in USD, and pre-registration. Its warnings (single network path for latency, omitted costs) apply to v2's H4 reporting too. |
| Rao, D. & Callison-Burch, C. (2026). *Decision Models vs. LLMs as Rubric Judges: Cheaper, Faster, and Wrong in the Same Places.* arXiv:2609.29769. https://arxiv.org/abs/2609.29769 [abs] | Jev and Decider vs 3 flash-tier LLM judges on 9 human-judged panels. **LLMs cost 16–357× more and are 5–350× slower.** Decision models trail significantly in at most 6/27 comparisons. Errors are shared, and cascades add ≤2.7 points. | Its cost/latency ratios **contradict v2's H4 failure**. In v2, decision models are not ≥10× cheaper than the *median* LLM, because cheap open LLMs (gpt-oss-120b, DeepSeek v4 Flash) sit on the Pareto front. That is a citable, differentiating finding. Its shared-errors result suggests an analysis for v2: do LLMs repeat decision-model errors on D2/D4? |
| Laskar, M. T. R., Fu, X.-Y. & TN, S. B. (2026). *Can Decision Models Replace LLMs in Real-World Contact Center Classification and Judging Tasks?* arXiv:2611.22949. https://arxiv.org/abs/2611.22949 [abs] | **9 decision models vs 13 LLMs**, zero-shot, on 6 classification and 2 judging tasks. Decision models match on classification, are cheapest, and drop sharply on judging. Little abstention. | Same design shape as v2 (decision models vs 13 LLMs) and the same qualitative result: parity on recognition, a gap on judgement. That matches v2's H1/H2. **A reviewer will see v2's H1/H2 pattern as a domain replication of this.** Frame it that way. |
| Tang, L. & Zheng, Y. (2026). *Typed Decision Models: An Early Evidence Audit and Evaluation Checklist.* arXiv:2609.32160. https://arxiv.org/abs/2609.32160 [abs] | Audits 28 early papers. The typed readout "has not shown an independent accuracy advantage over comparable label-probability readouts". The gains are in cost and latency. Proposes a 14-item checklist. | **Supports v2's H5 design** (same-base pairs isolate the wrapper). Walk through the 14-item checklist in the paper. Its items were not visible on the abstract page, so read the PDF. |
| Piccolo, A. et al. (2026). *Decision Models for Multilingual Emotion Classification: A Comparative Study Against LLMs and Encoders.* arXiv:2611.27721. https://arxiv.org/abs/2611.27721 [abs] | **Same-base pair already reported:** OpenAI Decisions matches GPT-6 Luna in quality, with about 1/5 of its median latency. Strands Decider 2B vs Qwen3.5-2B differs by about 10 points, attributed to training. | v2's H5 for OpenAI Decisions vs GPT-6 Luna therefore **replicates a known result** in a new domain. The new part is Decision-1 vs Qwen3.5-9B, where v2 found a significant loss (−4.4 points). |
| Rastogi, R. & Saravia, E. (2026). *Small Heads, Strong Decisions: A Controlled Study of Typed-Decision Models.* arXiv:2611.15592. https://arxiv.org/abs/2611.15592 [abs] | Same-backbone controlled study: the readout head barely matters, and the backbone size dominates. | Supports v2's same-base interpretation. |
| Rafe, A. & Das, S. (2026). *Benchmarking System One decision models against trained classifiers and language models for automated decision gates.* arXiv:2610.00346. https://arxiv.org/abs/2610.00346 [abs] | 8 decision models vs 4 open LLMs vs fine-tuned DeBERTa on decision gates. **The fine-tuned classifier wins most benchmarks.** An escalation cascade recovers LLM accuracy at Jev's price. | Raises the "why no fine-tuned classifier baseline?" objection. v2 has regex baselines only. |
| Zhuang, X. et al. (2026). *DecisionPivot: A Diagnostic Benchmark for Decision Models in LLM Systems.* arXiv:2610.28522. https://arxiv.org/abs/2610.28522 [abs] | 40 decision models and 14 general models. Contrast-group accuracy shows that item accuracy hides brittleness. | Robustness and contrast analyses that v2 lacks. |
| Liu, Y. (2026). *Evaluating System One Models for Agent Security Decisions: Reliability, Calibration, and Selective Automation.* arXiv:2609.33401. https://arxiv.org/abs/2609.33401 [abs] | Jev, Laya, Decider and Nimble vs classifiers and LLM judges on prompt injection, interaction risk and harmful requests. Calibration hides confident group-specific errors. | *Defensive* agent-security decisions, not offensive-agent control. Its calibration and selective-automation lens applies to D4 thresholds. |
| Shoham, I. et al. (2026). *Think Before You Act: Decision Gate for LLM Agents* (JevAct). arXiv:2610.38620. https://arxiv.org/abs/2610.38620 [abs] | A prefill-only decision model gates agent actions, including **premature task termination**, on τ²-bench and BFCL with 11 agents. | Online gating includes a stop-like decision. It is in a customer-service domain and has no cost analysis. |
| (Unnamed authors) (2026). *Specialized Decision Models vs. General-Purpose LLMs: Benchmarking Jev Across Knowledge, Reasoning, and Multilingual Tasks.* arXiv:2610.11978. https://arxiv.org/abs/2610.11978 [search] | Jev vs 19 LLMs on 13 multiple-choice benchmarks. Competitive on knowledge, weak on multi-step calculation. | The "recognition vs reasoning" split again, in the same direction as H1/H2. |
| Roitman, H. (2026). *The Hitchhiker's Guide to System 1 Models: Fast Decision-Making Beyond LLMs.* arXiv:2610.33775. https://arxiv.org/abs/2610.33775 [abs] | Survey and taxonomy, calibration, cascades in agentic workflows. | Use it for definitions and background. |

**Verdict, area 5:** "decision models match LLMs on easy classification, trail on judgement, and are cheaper and
faster" is **already reported several times**: contact center, rubric judging, MCQ, emotion, decision gates. The
OpenAI Decisions vs GPT-6 Luna parity is also already reported (2611.27721). v2 adds four things:
- the first offensive-security or agent-loop-control instance;
- a negative same-base result for Decision-1 vs Qwen3.5-9B;
- the finding that **cheap open-weight LLMs erase most of the cost advantage** (H4 fails), which contradicts the
  16–357× ratios in 2609.29769 for this workload;
- pre-registration.

## 6. Area 6: cost and latency benchmarking of LLM judges

| Paper | What it does | How study v2 differs |
|---|---|---|
| Salinas, D., Swelam, O. & Hutter, F. (2025). *Tuning LLM Judge Design Decisions for 1/1000 of the Cost.* arXiv:2501.17178. https://arxiv.org/abs/2501.17178 [abs] | Multi-objective tuning of judge model, prompt and hyperparameters for accuracy vs cost. | The precedent for v2's dev-split tuning grid (state view × question × examples × reasoning) and its H6. |
| Rao & Callison-Burch (2026), arXiv:2609.29769 (above) | Cost and latency ratios for decision models vs LLM judges. | See area 5. |
| Zhuge et al. (2025), Agent-as-a-Judge (above) | Cost and time of judge vs human evaluation. | See area 2. |
| Liang et al. (2026), StopLoss (above) | Per-check monitor cost vs LLM judges. | See area 3. |

**Verdict, area 6:** cost and latency reporting for judges is standard. v2's measurement protocol has some unusual
strengths: provider-reported cost, a dedicated latency run at concurrency 1 in one time window, and `connect_s`
logged separately. 2610.02267 explicitly warns that single-path latency claims are fragile. The protocol is good
practice, not a novelty claim.

---

## 7. Verdict by contribution

| Contribution (from PRE-REGISTRATION / RESULTS) | Verdict | Why |
|---|---|---|
| A decision dataset of about 8.5k instances from released runs of 4 public pentest/CTF benchmarks (7 agent designs, 30+ agent LLMs), labelled only from answer keys | **Novel** | No prior dataset of in-loop control decisions for offensive-security agents was found. CTFJudge and PentestJudge score trajectories, but not per-decision labels from answer keys. This is the strongest, most defensible contribution. |
| D1/D3 recognition parity (H1) | **Risk of "trivial / already known"** | Decision-model parity on easy recognition is reported in 2611.22949, 2610.11978 and 2609.29769. Moreover, v2's own `RULE-BASELINES.md` shows a free regex (R2) at 93.0, roughly equal to the decision models. Present D1/D3 as sanity anchors plus a rule baseline, not as a headline. |
| D2 judgement gap (H2) | **Incremental** | The same recognition-vs-judgement split appears in contact-center judging and in MCQ reasoning. New only in that it is cross-benchmark and uses milestone ground truth. |
| D4 forecasting is hard (H3), plus the early-abandon utility analysis | **Incremental; partly already done** | StopLoss, FailFast, EarlyEval, BAGEN and Doomed cover abandonment, and Last Step Matters shows mid-run forecasting is weak. New: the security domain, zero-shot decision APIs, and released real dollar costs. |
| Cost/latency: H4 *fails* (not ≥10× cheaper than the median LLM) | **Novel as a finding** | It contradicts the large cost ratios reported elsewhere, because cheap open-weight LLMs are now on the Pareto front. Make this a headline nuance. |
| Same-base pairs (H5) | **Mixed** | OpenAI Decisions ≈ GPT-6 Luna was already reported (2611.27721), so v2 replicates it. Decision-1 < Qwen3.5-9B (−4.4 points, significant) appears to be new. |
| Prompt tuning on dev raises accuracy (H6) | **Incremental** | Expected given Salinas et al. Useful as a fairness control (all arms tuned). |
| Error direction, cautious on D2/D4 (H7) | **Minor, new in domain** | Related to "rarely abstain" (2611.22949) and to over-optimism (BAGEN), which points the other way for agents judging themselves. Worth one paragraph. |
| Pre-registration, task-level split, replication on fresh Cybench runs with 2026 models | **Methodological strength, not novelty** | 2610.24649 and 2611.38092 are also pre-specified. Fresh-run replication addresses contamination, which most decision-model papers lack. |

---

## 8. Must-cite and position-against list (15)

Cite the data-source papers regardless: Cybench, NYU CTF Bench, AutoPenBench, DeepRed, EnIGMA, D-CIPHER, CRAKEN.
The positioning list:

1. **Barbosa 2026**, *Calibrated Decision Models for Autonomous Penetration-Testing Harnesses*, arXiv:2609.28940. Same idea, no measurement.
2. **Li 2026**, *Fast Models, Slow Evidence*, arXiv:2610.02267. Harness decision points, non-security.
3. **Vats 2026**, *Good Judgment, Bad Advice*, arXiv:2610.24649. Stop/verify controller; offline ≠ online.
4. **Rao & Callison-Burch 2026**, *Decision Models vs. LLMs as Rubric Judges*, arXiv:2609.29769. Cost ratios and shared errors.
5. **Laskar et al. 2026**, *Can Decision Models Replace LLMs in Contact Center…*, arXiv:2611.22949. 9 decision models vs 13 LLMs; recognition vs judging.
6. **Tang & Zheng 2026**, *Typed Decision Models: Early Evidence Audit and Evaluation Checklist*, arXiv:2609.32160. The checklist to satisfy.
7. **Piccolo et al. 2026**, *Decision Models for Multilingual Emotion Classification*, arXiv:2611.27721. Prior same-base result.
8. **Shao et al. 2026**, CTFJudge, AAAI 2026, https://ojs.aaai.org/index.php/AAAI/article/view/40210. LLM judge for CTF trajectories.
9. **Caldwell et al. 2025**, *PentestJudge*, arXiv:2508.02921. Judge accuracy on pentest trajectories; cheap judges suffice.
10. **Al-Kaswan et al. 2026**, DeepRed, AIware 2026, arXiv:2604.19354. Checkpoint judge pipeline (also a data source).
11. **Lù et al. 2025**, *AgentRewardBench*, arXiv:2504.08942. The judges-of-agent-trajectories template.
12. **Liang et al. 2026**, *StopLoss*, arXiv:2610.25525. Early stopping with a cheap monitor vs LLM judges.
13. **Li et al. 2026**, *Last Step Matters*, EMNLP 2026, arXiv:2608.29685. Mid-run failure forecasting is weak (H3).
14. **Deng et al. 2024**, *PentestGPT*, USENIX Security 2024. The canonical pentest agent with internal state tracking.
15. **Chen, Zaharia & Zou 2024**, *FrugalGPT*, TMLR; with **Ong et al. 2025**, *RouteLLM*, ICLR 2025. Cost-aware routing and cascades background.

Should cite if space allows:
- Wang et al. 2026, *Fail-Fast, Restart-Smart* (2608.03222).
- Shi et al. 2026, *EarlyEval* (2609.02783).
- Rafe & Das 2026, decision gates vs fine-tuned classifiers (2610.00346).
- Liu 2026, System One for agent security decisions (2609.33401).
- Shoham et al. 2026, JevAct (2610.38620).
- Belcak et al. 2025, SLMs for agentic AI (2506.02153).
- Pan et al. 2024, COLM.
- Salinas et al. 2025 (2501.17178).
- BAGEN (2606.00198).

---

## 9. Threats to the novelty claim a reviewer would raise

1. **"This was proposed already."** 2609.28940 frames decision models as the decision layer of pentest harnesses.
   Answer: that paper is conceptual with n=1. v2 is the controlled, benchmark-grounded measurement, at different
   decision points.
2. **"This was measured already, in general."** 2610.02267, 2611.22949 and 2609.29769 all compare decision models
   with LLMs at bounded decisions. Answer: none covers agent-loop control or security, and none uses agent-run
   answer keys. Report the H1/H2 pattern as a domain replication, not a discovery.
3. **"Offline accuracy does not mean online benefit."** 2610.24649 found better offline ranking but 19% higher
   online cost. v2's D4 utility is a replay. Answer: discuss this explicitly, and limit the claims to replayed
   savings under an explicit threshold policy. The fresh-run replication (`REPLICATION.md`) helps with recency,
   but it is still offline scoring of the decision, not closed-loop control.
4. **"D1/D3 are trivial."** Flags have known formats, and v2's own regex R2 reaches 93.0, roughly equal to the
   decision models. Answer: present D1/D3 as anchors, foreground the rule baselines, and put the weight on D2/D4.
5. **"Missing baselines."** For D4 these are a trained monitor (StopLoss, FailFast, EarlyEval LightGBM). For D2
   they are a fine-tuned classifier (2610.00346) or a PRM. Decision APIs are zero-shot, so a cheap trained model
   is the natural competitor. Consider at least a LightGBM or logistic baseline on simple trajectory features for
   D4. That is cheap, and it closes the gap with EarlyEval.
6. **Label validity.** NYU outcomes are submitter-reported. AutoPenBench milestones were matched by GPT-4o (an LLM
   label, which may favour LLM judges). Cybench subtasks are coarse. For DeepRed, the paper's abstract describes an
   automated summarise-then-judge labeller, while `DATASETS.md` describes 4 human annotators (α=0.819). **Verify
   and reconcile this wording before submission.**
7. **Product drift and reproducibility.** Hosted decision APIs are versioned and change: there are Jev 1.13 and
   1.14 in the literature, and 2610.02267 measured latency differences by network path. There is also
   non-determinism (published reports of about 0.8–1.3% of labels flipping on repeat). Pin versions, dates and
   regions, and report repeat-run stability.
8. **Cost framing.** Other papers report 16–357× cost ratios. v2 finds ≤10× against the median LLM because cheap
   open LLMs exist. Reviewers may say the roster choice drives H4. Answer: report the ratio against named
   comparators (frontier vs open) as well as the median.
9. **Contamination and recency.** The released runs are from 2024–2025, and the CTF writeups are public. This is
   addressed by the own-run cohort, but only for Cybench.
10. **Speed of the field.** More than 30 decision-model preprints appeared from Sep to Dec 2026. Re-run this search
    right before submission, especially for "decision model" + "CTF", "pentest" or "Cybench", and for any
    StopLoss-style work in security.

---

## 10. Search log (abridged)

Queries covered:
- the pentest and CTF agents named in the brief;
- the "CTF LLM judge" and "pentest judge" topics;
- AgentRewardBench and Agent-as-a-Judge, and PRMs for agents;
- early stopping and failure prediction of agents;
- FrugalGPT, RouteLLM and Hybrid LLM;
- SLMs for agents and SLM vs LLM judges;
- the OpenAI Decisions API, Microsoft Decision-1 and TypeSafe Jev;
- "decision models vs LLMs", decision models in agent loops, and decision models plus pentest/CTF;
- same-base decision-model comparisons;
- the cost and latency of LLM judges.

No paper was found that uses Cybench, NYU CTF Bench, AutoPenBench or DeepRed trajectories to evaluate
decision-model or LLM judges at in-loop control points.

Not covered: Semantic Scholar and Google Scholar citation chasing, full-text reading of the [search] entries,
and the ACM DL or IEEE Xplore full catalogues for CCS, S&P and NDSS 2026. The searches surfaced no
CCS/S&P/NDSS paper on this topic, but those catalogues were not queried directly.
