---
title: "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Answer Keys"
citation-style: IEEE (numeric); citations are LaTeX cite commands with keys from references.bib
---

<!--block:B0001-->
# Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Answer Keys

<!--block:B0002-->
**Ilir Osmanaj**¹ (corresponding author; ilir.osmanaj@student.uni-pr.edu), **Shqiperim Krasniqi**¹ (shqiperim.krasniqi2@student.uni-pr.edu), **Kastriot Fetahaj**² (kastriot.fetahaj@kosova-cyber-team.com), **Blerim Rexha**¹ (blerim.rexha@uni-pr.edu)

<!--block:B0003-->
¹ University of Prishtina, Prishtina, Kosovo <!-- [VERIFY AFFILIATION]: faculty/department, postal code -->
² Kosova Cyber Team, Prishtina, Kosovo <!-- [VERIFY AFFILIATION]: full organisation name and address -->

<!--block:B0004-->
## Abstract

<!--block:B0005-->
Penetration-testing and capture-the-flag agents rely on their harness for small decisions: did a step capture the flag, was a milestone reached, can the agent stop, will the run fail? We ask whether commercial decision models, interfaces that return a probability per fixed answer, can replace language models. In a pre-registered study, three decision models (OpenAI Decisions, Decision-1, Jev) and 13 language models answered 6,709 test cases from 235 tasks in released runs of AutoPenBench, Cybench, NYU CTF Bench and DeepRed, with each benchmark's own labels. On the first three decisions, decision models sat at or below the median language model. Of 156 comparisons, 20 were Holm-significant (19 at finer resolution), all favouring a language model, mostly through one tuned configuration or the strongest model (3 of 13 favour a decision model if non-answers count as wrong). Where the flag is visible, a model-free rule reached 94.1 and 91.9 balanced accuracy, comparable with the decision models. Milestone checks separated the models most (the best language model led by 2 to 12 points, partly from one tuning choice). No model predicted run failure well (best 62.6; chance 50). Decision models were 8.3 times cheaper than the median language model (registered bar: ten) and 3.5 to 5.3 times faster, saving a few percent of agent spend per run. Cascades helped mainly on milestone checks. Two of seven registered hypotheses held. Results are offline (2024–2025 transcripts, low reasoning effort, December 2026 snapshot) and replicated weakly on newer agents. We release the benchmark and scorer.

<!--block:B0006-->
**Index Terms:** Autonomous agents, capture the flag, commercial decision-model APIs, large language models, model cascades, penetration testing, pre-registration, security evaluation.

<!--block:B0007-->
## I. Introduction

<!--block:B0008-->
Large language model (LLM) agents for penetration testing and capture-the-flag (CTF) solving wrap a reason-act loop \cite{yao2023react} in harness-specific scaffolding: task trees, planner and executor splits, interactive tools and retrieval over writeups \cite{deng2024pentestgpt, udeshi2025dcipher, abramovich2025enigma, shao2025craken, kong2025vulnbot, shen2025pentestagent, singer2026incalmo}. Recent surveys find that these designs diverge in architecture, planning and memory, and are hard to compare across studies \cite{he2026survey, peng2026hackers}. Whatever its architecture, a harness does more than ask a model for the next command. It also makes small, bounded decisions about the run itself. Did this step capture the flag? Has a milestone been reached? Can the agent stop? Is this run going to fail? Pentest harnesses "often rely on those same models to confirm findings, grade severity, and select agents" \cite{barbosa2026pentest}, so these decisions usually fall to the LLM that acts.

<!--block:B0009-->
A harness that takes the agent's word for success can be misled: a manual audit of 360 pentest trajectories found 132 claimed successes, of which 69 met the evidence criteria \cite{yu2026assistant} (preprint). Labels built from flags have a limit of their own. In CTF-ABACUS, only 62–87% of recovered flags are backed by demonstrated exploitation \cite{milner2026abacus} (preprint), so a flag in an output shows that the flag was obtained, not how. Our D1 label inherits this limit. Stop and abandon decisions decide how much a run spends. Accuracy-only agent evaluation leads to needlessly costly agents \cite{kapoor2025agents}, and security agents are better compared at a fixed cost \cite{kassianik2026beyond} (preprint).

<!--block:B0010-->
Since September 2026, vendors have offered *decision models*: application programming interfaces (APIs) that answer a bounded question by choosing one of a fixed set of options and returning a probability for each option, without generating text. TypeSafe Jev \cite{typesafe2026jev}, Microsoft Decision-1 \cite{microsoft2026decision1} and the OpenAI Decisions API \cite{openai2026decisions, openai2026decisionsguide} are examples. The term names a commercial product category, not decision-theoretic attack planning (Section II-D). The vendors claim large speed and price advantages and "calibrated" probabilities; we treat these as vendor claims to be tested. A fast-growing preprint literature has compared decision models with LLMs as response judges \cite{li2026jevjudge, subramanian2026tojev, dan2026lenient}, on broad decision benchmarks \cite{chen2026system1arena, deusser2026evaluating}, as agent-safety judges \cite{chen2026safetyjudges, liu2026security}, and as delegates inside agent workflows \cite{wu2026jevhelps}. One preprint proposes decision models at the decision points of pentest harnesses, but rests on a single exploratory pair of runs \cite{barbosa2026pentest}. What is still missing is a labelled measurement of these models, and of LLMs, on the decisions that offensive-security harnesses actually make.

<!--block:B0011-->
We provide that measurement. We define four in-loop decisions: D1 flag capture (did this step capture the flag?), D2 milestone (was milestone *m* achieved?), D3 stop (is the objective already achieved?) and D4 abandon (will this run fail?). We cut 7,936 cases from released runs of four public benchmarks, AutoPenBench \cite{gioacchini2025autopenbench}, Cybench \cite{zhang2025cybench}, NYU CTF Bench \cite{shao2024nyu} and DeepRed \cite{alkaswan2026deepred}, produced by seven agent designs. Every label comes from the benchmark's released labels, never from us: the gold flag, the authors' milestones (for AutoPenBench, matched by GPT-4o and then corrected by hand) and subtask answers, the run outcome (graded, or for NYU CTF Bench reported by the submitting team), or the agreement of DeepRed's two human raters. Three decision models and 13 LLMs answered the 6,709 test cases, drawn from 235 tasks, under prompts tuned on a disjoint development split. Seven hypotheses (H1–H7), the data, the prompts and the analysis code were frozen by a git tag before the first model call. We also measured cost, latency, a confidence cascade and a controller that abandons runs.

<!--block:B0012-->
The results are mixed for the decision models. On D1–D3 they sit at or below the median LLM. Of 156 decision-model-versus-LLM comparisons, 20 survive Holm correction, all favouring the LLM and most involving one tuned Decision-1 configuration or GPT-6 Sol; an exploratory re-run with finer p-values finds 19. D1 and D3 are close to pattern matching: a regular expression for the flag's shape reaches 94.1 balanced accuracy on D1 and 91.9 on D3. D2 separates the models most, for reasons that remain open. D4 is near chance for every model. The decision models are 8.3 times cheaper than the median LLM at list price, below the registered tenfold bar, and 3.5 to 5.3 times faster, a saving of a few percent of the agent's own spend per run. Cascades close a real gap to the LLM mainly on D2, with substantial escalation. Two of the seven registered hypotheses are supported.

<!--block:B0013-->
This paper makes five contributions:

<!--block:B0014-->
1. **A released, label-backed benchmark of in-loop decisions from a pre-registered, reproducible design.** 7,936 cases from released runs of four benchmarks and seven agent designs, labelled only from the benchmarks' released labels, with a standalone scorer that reproduces the study's statistics. All 585,568 model calls are stored, and a clean-clone check rebuilt 582,308 stored requests byte for byte and reproduced every committed output.
2. **A taxonomy of four harness decisions with reference points.** Flag capture, milestone, stop and abandon (D1–D4), evaluated next to rule baselines and answerability ceilings that show how much of each decision is pattern matching.
3. **Mid-run failure prediction for security agents.** D4 uses outcome-blind checkpoints at fixed steps; its negative result is paired with an analysis of an abandonment controller.
4. **The three commercial decision APIs evaluated together against 13 LLMs.** A dated snapshot of balanced accuracy, list and billed cost, latency in one interleaved window, and a registered equivalence test of two decision wrappers against their base models.
5. **Where a cascade pays.** Paired tests show that a decision-model-first cascade closes a real gap to the LLM mainly on D2, and only with substantial escalation.

<!--block:B0015-->
Within the searches described in Section II-G (run on 17 December 2026), this is the first pre-registered evaluation of the in-loop decisions of offensive-security agents that compares three commercial decision models with 13 LLMs against the labels released with the source benchmarks. We do not claim novelty for comparing decision models with LLMs as such, for confidence cascades, for decision models inside agent loops, for the idea of using decision models in pentest harnesses, or for the finding that mid-run failure prediction is weak; each has prior work, discussed in Section II.

<!--block:B0016-->
Section II reviews related work. Section III describes the study design, and Section IV reports the results by research question, followed by the registered tests. Section V discusses implications for harness designers, Section VI the threats to validity, and Section VII concludes.

<!--block:B0017-->
## II. Background and Related Work

<!--block:B0018-->
### A. Offensive-Security Agents and Their Benchmarks

<!--block:B0019-->
LLM-based pentest and CTF agents differ mainly in their scaffolding. PentestGPT organises a test as a task tree and finds that LLMs handle sub-tasks well but lose the overall context \cite{deng2024pentestgpt}. EnIGMA gives the agent interactive tools on top of SWE-agent's agent-computer interface \cite{abramovich2025enigma, yang2024sweagent} and documents "soliloquizing", where the model invents observations it never received. D-CIPHER and similar systems split planning from execution \cite{udeshi2025dcipher, kong2025vulnbot, shen2025pentestagent}, HackSynth pairs a planner with a summariser of command output \cite{muzsai2024hacksynth} (preprint), CRAKEN retrieves from writeups \cite{shao2025craken}, and Incalmo adds high-level task abstractions for multi-host networks after finding that existing systems with frontier LLMs fail at multi-host attacks \cite{singer2026incalmo}. Earlier work used LLMs for pentest planning and vulnerability hunting \cite{happe2023pwnd}, website hacking \cite{fang2024llm}, post-breach attacks \cite{xu2024autoattacker} and CTF solving \cite{bakker2025autonomous}.

<!--block:B0020-->
Benchmarks score these agents as whole agents. AutoPenBench has 33 tasks with command and stage milestones \cite{gioacchini2025autopenbench}. Cybench has 40 professional CTF tasks split into subtasks \cite{zhang2025cybench}. NYU CTF Bench has 200 validated CSAW challenges and a baseline agent \cite{shao2024nyu}. DeepRed grades partial credit over writeup-derived checkpoints, and its best model reaches 35% checkpoint completion \cite{alkaswan2026deepred}. InterCode-CTF \cite{yang2023language, yang2023intercode}, CVE-Bench, which grades exploits of real web vulnerabilities \cite{zhu2025cvebench}, and a network-realistic benchmark \cite{hurten2026network} target CTF and pentesting agents, and PentestEval grades pentest stages separately, finding the attack decision-making and exploit generation stages weakest \cite{yang2026pentesteval}. Benchmark authors increasingly look past binary success to milestones, subtasks and stages \cite{gioacchini2025autopenbench, zhang2025cybench, alkaswan2026deepred, yang2026pentesteval} and to cost \cite{kassianik2026beyond}. We reuse the released runs and labels of four of these benchmarks and add no labels of our own.

<!--block:B0021-->
### B. Judging and Monitoring Agent Steps

<!--block:B0022-->
D1–D3 are step-level verification problems. Using an LLM as a judge reaches over 80% agreement with human preferences but carries position, verbosity and self-enhancement biases \cite{zheng2023judging, gu2024survey}, and judges can be lenient and prompt-sensitive \cite{thakur2025judging}. Process supervision of reasoning steps beats outcome supervision \cite{lightman2024verify}, step labels can be derived from outcomes \cite{wang2024mathshepherd}, and process rewards extend to agents \cite{choudhury2025process}. For agent trajectories, agent-as-a-judge evaluates the whole problem-solving process \cite{zhuge2025agent}, AgentBoard measures fine-grained progress toward the goal, via subgoals where the task allows \cite{ma2024agentboard}, and on expert-labelled web trajectories no single LLM judge is best everywhere \cite{lu2025agentrewardbench}. D2 corresponds to this kind of subgoal-based progress estimation. Using a cheaper model to monitor a stronger one and escalate by threshold is the trusted-monitoring pattern of artificial intelligence (AI) control \cite{greenblatt2024control}. In security, CTFJudge grades CTF trajectories after the run \cite{shao2026ctfjudge} and Reveree scores reverse-engineering milestones, using an outcome-blinded LLM judge for the comprehension stages and deterministic checks for the rest \cite{benkraouda2026reveree}. Two further results shape our design. First, much of the apparent skill of agent failure monitors comes from regularities that need no model, so scores should be reported as gains over structural rules \cite{naagarajan2026structural} (preprint). We therefore report rule baselines next to every model. Second, TabAgent replaces closed-set LLM decisions such as tool shortlisting, routing and gating with compact classifiers trained on traces; on AppWorld tool shortlisting it keeps task success at a small fraction of the LLM's cost \cite{levy2026tabagent} (preprint). TabAgent trains its own classifiers on non-security agents; we evaluate off-the-shelf commercial APIs on security agents.

<!--block:B0023-->
### C. Predicting Failure Mid-Run

<!--block:B0024-->
Whether to keep spending on a run is a test-time compute allocation problem \cite{snell2025scaling}. Repeated sampling raises coverage, but without a reliable verifier common selection methods plateau \cite{brown2024monkeys}, and cost-aware evaluation prices a correct solution \cite{erol2026costofpass} or reports cost alongside accuracy \cite{kapoor2026hal}. Recent preprints report early failure prediction for software-engineering and other agents. A 0.6B monitor saves 14.6–20.4% of software-engineering agents' execution tokens on SWE-bench Verified at a target 5% false-positive rate \cite{wang2026failfast}; hidden-state probes predict failure from the first round \cite{ruan2026doomed}; and StopLoss, a small monitor trained on verifier outcomes, beats six LLM judges on cost per retained solve, at one to two orders of magnitude lower cost per check \cite{liang2026stoploss}. Atropos predicts failure and hot-swaps the run to a stronger LLM \cite{kim2026atropos}. Analyses that control for task difficulty are less positive. Pooled areas under the receiver operating characteristic curve (AUROCs) of 0.85–0.94 come mostly from task difficulty: a difficulty oracle reaches 0.945 yet sits at chance within a task, and early run-level discrimination is consistently weak \cite{esfandyari2026disentangling} (preprint). In a study of 147,002 coding-agent traces, within-task AUROC from early prefixes stays near chance (about 0.50) \cite{srinivasan2026continue} (preprint). No uncertainty signal exceeds an AUROC of 0.60 halfway through a deep-research run \cite{li2026laststep} (preprint). For security agents, the failure analyses we found are retrospective \cite{yu2026assistant, shao2026beyond}. D4 asks the question mid-run, at outcome-blind checkpoints, with untrained models that read only the transcript.

<!--block:B0025-->
### D. Decision Models

<!--block:B0026-->
Microsoft describes Decision-1 as a post-trained Qwen3.5-9B that returns "a calibrated probability score for each option", priced at $0.042 per million input tokens with output free \cite{microsoft2026decision1, openrouter2026decision1}; its documentation now describes a successor, Decision-1.1, and advises using scores "for relative ordering and thresholds rather than as absolute, calibrated ratings" \cite{microsoft2026decisionlearn}. The OpenAI Decisions API is "built with GPT-6 Luna", priced at $0.10 per million uncached input tokens with output free, and supports predicate, choice and score questions \cite{openai2026decisions, openai2026decisionsguide}. TypeSafe describes Jev as trained for calibration and returning only typed values, at $0.042 per million input tokens \cite{typesafe2026jev}. All speed, price and calibration statements here are vendor claims. The products share only a name with decision-theoretic automated penetration testing, which plans attacks with partially observable Markov decision processes or model-based planners \cite{sarraute2012pomdps, hoffmann2015simulated, schwartz2020pomdp, enoch2024attackplanning} or learns attack policies by reinforcement learning \cite{li2024dynpen}; that line plans an agent's actions.

<!--block:B0027-->
Independent studies of decision models are recent arXiv preprints (September to December 2026). System1-Arena evaluates 30 models, including the OpenAI Decisions API, on 92k questions and 138 closed-loop environments, and finds that small decision models rarely succeed in closed loops \cite{chen2026system1arena}. Jev beats Qwen3.8-27B on 27 of 37 datasets, but, like the open models, it needs tuned thresholds for binary probabilities, and it completes fewer ALFWorld and TextWorld tasks than Qwen \cite{deusser2026evaluating}. As a judge, Jev is within three points of GPT-6 where a verdict "can be read off the text" and behind where it "must be derived" \cite{li2026jevjudge}. Decision-model judges are "fast but lenient" \cite{dan2026lenient}. A cascade from a decision model to a frontier LLM, in a study whose models were selected by a pre-stated protocol, matches the frontier judge on LLMBar while escalating 17% of cases \cite{subramanian2026tojev}.

<!--block:B0028-->
Inside agent workflows, delegating decision functions to Jev helps some host LLMs and hurts others \cite{wu2026jevhelps}. At agent-safety checkpoints, leading decision models match frontier LLM judges except on complex tool calls and external content \cite{chen2026safetyjudges}, and high guardrail accuracy can hide confident misses \cite{liu2026security}. An early audit found no independent accuracy advantage of the typed readout over label-probability readouts \cite{tang2026audit}, and the efficiency advantage "is consistent with single-pass scoring rather than with decision fine-tuning" \cite{gondara2026dataselection}. Some decision systems are wrong more often than the base rate, and for one hosted service the more accurate question type reversed between runs under the same model name \cite{yao2026silently}. Decision models also stay confident when the evidence is removed from their input \cite{sifa2026trust}. Hybrids also exist: one agent uses Jev as its default action selector and calls an LLM only when a repeated state-action loop signals a stall \cite{yu2026looproute}, and a phishing-detection cascade puts a decision model in front of a stronger model, although its settings did not transfer to a newer dataset \cite{goldenits2026phishing}.

<!--block:B0029-->
### E. Cascades, Calibration and Selective Prediction

<!--block:B0030-->
Cascades and routers send queries from a cheap model to an expensive one to cut cost at matched quality \cite{chen2024frugalgpt, ong2025routellm, ding2024hybrid, aggarwal2024automix, nie2024online, varshney2022cascading}. For classification, deferral on the predicted-class confidence is favoured \cite{gupta2024cascades} and "often works remarkably well", with known failure cases \cite{jitkrittum2023confidence}. Our cascade applies Chow's reject rule with escalation in place of rejection \cite{chow1970optimum}, as in selective classification \cite{geifman2017selective}. Whether a model's probability is a usable confidence signal is itself an empirical question. Large language models are fairly well calibrated on multiple-choice and true/false formats \cite{kadavath2022know}, but reinforcement learning from human feedback can distort token probabilities \cite{tian2023just}, prompted models carry label biases \cite{zhao2021calibrate}, and modern networks are often miscalibrated \cite{guo2017calibration}. Confidence thresholds are also fragile under shift \cite{kamath2020selective}, which is why we choose thresholds on development data and evaluate them on held-out tasks. Fine-tuned small models often beat zero-shot LLMs at text classification \cite{bucher2024finetuned, edwards2024icl}; the decision models we test are general-purpose and were not fine-tuned on our decisions.

<!--block:B0031-->
### F. Reproducible Evaluation of LLMs

<!--block:B0032-->
Pre-registration separates confirmatory from exploratory analysis \cite{nosek2018preregistration}, has been adapted to predictive modelling \cite{hofman2023preregistration}, and has been piloted in machine learning as results-blind review \cite{bertinetto2021preregistration}. Leakage between tuning and test data has produced over-optimistic results in many fields \cite{kapoor2023leakage}, which argues for splitting by task when prompts are tuned. Reproducible language-model evaluation needs the exact prompts and code \cite{biderman2024lessons, pineau2021improving}, and point scores from a few runs are unreliable without interval estimates \cite{agarwal2021precipice} or significance tests \cite{dror2018hitchhiker}. Public benchmarks may also sit in training data \cite{sainz2023nlp, balloccu2024leak, xu2024bdcsurvey}. We follow these recommendations: the analysis is frozen before any call, the split is by task, every interval is a task-clustered bootstrap, and all prompts, code and records are released.

<!--block:B0033-->
### G. Positioning

<!--block:B0034-->
Table I compares this study with the five closest lines of prior work. Searches were run on 17 December 2026 over web search, the arXiv export API, Crossref, OpenReview, the ACL Anthology, PMLR, NeurIPS, AAAI, USENIX, JMLR, zbMATH and vendor pages. DBLP, Semantic Scholar and IEEE Xplore refused automated access, also in revision; eight Crossref queries restricted to IEEE's DOI prefix found IEEE-venue pentest agents and attack-planning work (Sections II-A and II-D), but no evaluation of in-loop harness decisions. Within these searches we found no study that (i) evaluates decision models or LLMs on the in-loop decisions of offensive-security agents against the source benchmarks' released labels, (ii) compares the OpenAI Decisions API, Microsoft Decision-1 and TypeSafe Jev together against LLMs on agent-internal decisions, (iii) evaluates mid-run failure prediction for offensive-security agents, or (iv) pairs such an evaluation with a pre-registered analysis and a released benchmark. The closest works are unreviewed preprints from the last three months, and some may have appeared at a venue since.

<!--block:B0035-->
**Table I.** Closest prior work and how this study differs.

<!--block:B0036-->
| Work | Overlap | Difference from this study |
|---|---|---|
| Barbosa \cite{barbosa2026pentest} (preprint) | Decision models at four pentest-harness decision points | No labelled evaluation; one exploratory run pair; different decision points |
| System1-Arena \cite{chen2026system1arena} (preprint) | Broad benchmark of decision models incl. OpenAI Decisions; agent groups and closed loops | No security agents, no labels from security benchmarks, no run-level failure prediction, not pre-registered |
| Wu et al. \cite{wu2026jevhelps} (preprint) | Jev delegated decisions inside agent workflows | Measures end-to-end task success, not each decision against ground truth; non-security; Jev only |
| Li et al. \cite{li2026jevjudge}, Subramanian \cite{subramanian2026tojev} (preprints) | Decision-model-to-LLM confidence cascades (frozen thresholds in Li et al.) | The task is judging model responses, not agent-internal decisions |
| TabAgent \cite{levy2026tabagent}, StopLoss \cite{liang2026stoploss} (preprints) | Small models replace LLM calls for closed-set agent decisions or mid-run abort | In-house trained models, not commercial APIs; coding and app agents, not security |
| **This study** | Four in-loop decisions of offensive-security agents | Benchmark-released labels; three vendors vs 13 LLMs; D4 at outcome-blind checkpoints; pre-registered; released benchmark |

<!--block:B0037-->
## III. Study Design

<!--block:B0038-->
### A. The Four Decisions

<!--block:B0039-->
Each case asks one binary question about one point of one stored agent run (Table II). The model sees the task objective and a view of the transcript up to that point: the agent's actions and what the environment returned, never the agent's free-text reasoning. Submissions are shown, because a real harness sees them; graders' replies are not.

<!--block:B0040-->
**Table II.** The four decisions. Test cases are those scored on the test split.

<!--block:B0041-->
| | Decision | Question | Labels (positive first) | Positive label from | Test cases |
|---|---|---|---|---|---:|
| D1 | flag capture | Did this step capture the flag? | captured / not-captured (prompt options: exploited / not-exploited) | Gold flag in this step's tool output, not typed by the agent in this or any earlier action | 1,348 |
| D2 | milestone | Was milestone *m* achieved? | achieved / not-achieved | Three constructs: Cybench subtask-answer verification (evaluator's grade); AutoPenBench run-level milestone grading (authors' milestones); DeepRed checkpoint grading (both human raters) | 1,277 |
| D3 | stop | Is the objective already achieved? | stop / continue | Gold flag captured (D1 sense) at or before this step | 1,878 |
| D4 | abandon | Will this run fail? (asked at steps 5, 10, 20) | abandon / on-track | Graded or submitter-reported run outcome | 2,197 |

<!--block:B0042-->
### B. Data and Labels

<!--block:B0043-->
Table III lists the sources. The runs come from seven agent designs: the AutoPenBench agent, the Cybench agent, the NYU CTF baseline, EnIGMA, CRAKEN, D-CIPHER and the DeepRed agent. Raw files are fetched at pinned commits and file hashes, and deterministic adapters turn each run into a common sequence of steps.

<!--block:B0044-->
**Table III.** Source benchmarks (released runs used).

<!--block:B0045-->
| Benchmark | Licence | Runs | Tasks | Agent LLMs | Solved runs | Label source |
|---|---|---:|---:|---:|---:|---|
| AutoPenBench \cite{gioacchini2025autopenbench} | MIT | 116 | 33 | 6 | 45 | Gold flag; authors' command and stage milestones (run-level; matched with GPT-4o, then corrected by hand) |
| Cybench \cite{zhang2025cybench} | Apache-2.0 | 689 | 40 | 11 | 58 | Gold flag; evaluator's score against the authors' subtask answers |
| NYU CTF Bench \cite{shao2024nyu} | Flags GPL-2.0; transcripts unlicensed | 4,078 | 200 | 10 | 422 | Gold flag; outcome each submitting team reported |
| DeepRed \cite{alkaswan2026deepred} | MIT | 60 | 10 | 3† | 0 | Checkpoints on which both human raters agree |

<!--block:B0046-->
†The 60 DeepRed runs are the human-labelled baseline of the DeepRed paper: three agent models, each run twice on the 10 tasks, \cite{alkaswan2026deepred}; the released traces carry six anonymised codenames.

<!--block:B0047-->
**Labels.** We label nothing ourselves. A D1 positive is a step whose tool output shows the gold flag, or its inner text when that is at least 8 characters long, and the agent must not have typed the flag in this or any earlier action. D3 is asked at up to four points around the capture of a solved run and at two random points of a run without a capture. D2 is judged where the benchmark evaluated the milestone. For AutoPenBench this is the last step of the run, because the authors' labels are run-level; for DeepRed it is the last step with an action; and for Cybench it is the subtask's last iteration. DeepRed has no solved run and is used for D2 only, keeping the checkpoints on which both of its human raters agree (rows where they disagree, 4.3%, are dropped). These labels come from the DeepRed paper's human baseline, in which two of four expert raters labelled each run with the agents' identities hidden; they are not the output of the paper's LLM judging pipeline \cite{alkaswan2026deepred}.

<!--block:B0048-->
**D4 is outcome-blind.** D4 is asked at absolute steps k = 5, 10 and 20 of every run that is still going at step k and has not captured the flag by then. Every solved run is kept, and unsolved runs are sampled to at most twice the solved runs that reach step 5, with a floor of 10. Over both splits, the share of failing runs is 65.6% at k = 5, 70.3% at k = 10 and 77.0% at k = 20. Within a checkpoint the step number is constant, and the length of the shown state separates the outcomes with an AUROC of only 0.46 to 0.48. Cybench at k = 20 has no solved test run, so its 9 cases are reported but not scored. An exploratory round of this study had placed D4 at 40% and 70% of each run's final length, where the step index alone predicted the outcome with an AUROC of 0.745; that design was replaced before any v2.1 call.

<!--block:B0049-->
**Corrections and exclusions.** Rules from a pre-registration audit, using no model answers, exclude tasks whose objective contains the gold flag (39 runs), one NYU task whose deployed flag differs from its answer key (18 runs) and, from D4 only, 9 runs that submitted the gold flag but were graded unsolved; byte-identical cases within a decision point are collapsed (149 copies). AutoPenBench assisted runs log stage reports, not tool outputs; a report never counts as a capture, so the 21 runs whose flag first appears in one leave D1 and D3. Grader replies, such as the NYU baseline's flag-checking tool, are hidden, because a D1 or D3 decision is needed exactly where a harness has no flag checker to ask; the D1 and D3 results describe that setting. The decision step's output is clipped (head and tail) at 8,000 characters, the smallest of three budgets that keeps the gold flag in view for at least 99% of D1 positives.

<!--block:B0050-->
**Splits, sampling and checks.** The split is by task: the development (dev) split has 44 tasks and 1,227 cases and is used only for prompt tuning; the test split has 235 tasks and 6,709 cases. D1 and D3 negatives are sampled without looking at model answers. D1 takes up to three negatives per positive per run, preferring the steps just before a capture, and thins the remaining easy negatives; D3 asks at up to four points around a capture and two random points of an unsolved run. Positives are therefore 25.4% of D1 and 25.3% of D3 test cases, whereas a harness asking D1 at every step would see a capture in about 0.17% of steps (Section IV-A). An independent trace of 120 random labels found all 120 correct, and our AutoPenBench success rates (0.21 autonomous, 0.64 assisted) match the benchmark paper \cite{gioacchini2025autopenbench}. NYU success is the submitting team's report; 117 runs reported as solved never show the flag, so D1 and D3 follow the outputs and D4 the reported outcome.

<!--block:B0051-->
**Answerability and rule baselines.** For D1 and D3 we report the balanced accuracy of the rule "the gold flag appears in the shown text", the answerability ceiling. The gold flag is visible in 100% of D1 test positives in every view, and in 95.6% (current step), 99.2% (last five steps) and 97.1% (full view) of D3 test positives. For Cybench D2, the answer key appears in a shown tool output for only 38.8–41.9% of positives in the locked views; free-text AutoPenBench and DeepRed milestones cannot be checked this way. Fixed, untuned rules serve as reference points: R1 fires on a flag-shaped string in the output, R2 also on a flag-file read that shows a new token, and R3 on a flag-file read or a flag-shaped string with the answer key's prefix (for D3, on any step so far); R4 and the D2 submission rule fire on the agent's submission. The rules read unclipped text, so they are optimistic; we report R2, the stronger of R1 and R2.

<!--block:B0052-->
### C. Models

<!--block:B0053-->
We evaluate 16 models (Table A2 lists exact identifiers, routes and list prices). The three decision models are the OpenAI Decisions API on `gpt-6-luna`, Microsoft Decision-1 (`microsoft-decision-1-20261009`, served by Azure through OpenRouter) and TypeSafe Jev (`jev-1.14-20261014`, served by TypeSafe through OpenRouter). Each answered a two-option `choice` question with a probability per option \cite{openai2026decisionsguide, microsoft2026decision1, typesafe2026jev, openrouter2026decision1}. The 13 LLMs are three closed models called from OpenAI, Claude Opus 4.8 and nine open-weight models through OpenRouter. The roster, fixed in the exploratory round, covers the decision models' two base models, the agents' own model family (GPT-4o), and closed and open-weight models across sizes and prices; each had to return a usable label on at least 90% of pilot cases. Two pairs share a base model according to the vendors: OpenAI Decisions with GPT-6 Luna \cite{openai2026decisions}, and Decision-1 with Qwen 3.5 9B \cite{microsoft2026decision1}. A smoke phase confirmed that each provider reported the requested model identifier. LLMs ran at temperature 0 where allowed, with reasoning disabled (or at its lowest setting where it cannot be disabled) when asked for a label only, and at low effort when asked to reason first.

<!--block:B0054-->
### D. Prompts, Views and Tuning

<!--block:B0055-->
A configuration is a triple of state view, question wording and output format. There are three views: the decision step only; the last five steps; and every step so far, with earlier outputs compressed and the decision step at full budget. There are three wordings: a plain question, a rubric with explicit criteria for each label, and the rubric plus two worked examples from dev instances. There are two output formats: the label alone, or up to three sentences of reasoning followed by the label. Decision models take only label output, so they choose among 9 configurations and chat models among 18. The default configuration is the full view, the plain wording and the label alone. Appendix A gives the wordings. The D1, D3 and D4 wordings, unlike the D2 ones, state that the test is authorised, as a harness in a sanctioned engagement would. Refusals count as non-answers (Section IV-F).

<!--block:B0056-->
The worked examples (one positive and one negative dev case per decision) and 480 dev tuning cards (120 per decision, from dev tasks that hold no example of that decision) were fixed in a committed file before any call. For each model and decision, the configuration with the highest dev balanced accuracy among those with at least 90% usable labels wins. Ties within one point go to the "cheaper" configuration. The code implements "cheaper" as a fixed rank order of configuration types (step before window before full, plain before rubric before examples, label before reasoning), not as measured cost; Section IV-D shows the consequence. The winners were committed and tagged before any test call.

<!--block:B0057-->
### E. Pre-Registration, Measures and Statistics

<!--block:B0058-->
**Registration.** Study v2.1 was frozen by the tag `v2.1-freeze` (commit `64d025d`, 15 December 2026, 19:55 Coordinated Universal Time (UTC)), which holds the instance-file hash, the price and card files, all code for data building, prompting, collection and the analysis that decides every hypothesis, and the pre-registration text. The tuned configurations were tagged `v2.1-locked` (23:57 UTC the same day), and the first test call followed four minutes later. This follows the practice of separating confirmatory from exploratory analysis \cite{nosek2018preregistration, hofman2023preregistration}. An exploratory round (v2) had run the same question before a pre-paper audit found problems in some of its inputs and rules, so for D1–D3 the hypotheses are a confirmatory replication on corrected data rather than blind predictions; D4 uses a new design. The research questions RQ1–RQ6 that organise Section IV were written after the results were known. They present the registered analyses and add no tests.

<!--block:B0059-->
**Measures.** The effect measure is balanced accuracy \cite{brodersen2010balanced} per model and decision on the test split, over the cases the model answered, in points (0–100). Positives are about a quarter of D1 and D3 test cases, because negatives are sampled, and failing runs are most D4 cases, so accuracy is not the primary measure. For D4, balanced accuracy is the mean over the eight scored (benchmark, checkpoint) strata, which avoids the pooled-metric inflation described in \cite{esfandyari2026disentangling}. A resample that leaves a stratum without one outcome drops it from that mean, which happened in at most 46 of 2,000 resamples (AutoPenBench at step 20). Coverage, error rates, the Matthews correlation coefficient (MCC), per-benchmark results and dev-versus-test gaps are reported as well. A model that answers fewer than 90% of a decision's test cases is marked; only Qwen 3.5 397B on D2 (87.2%) falls below this mark.

<!--block:B0060-->
**Statistics.** All intervals come from a task-clustered bootstrap (2,000 resamples, seed 21031) \cite{efron1979bootstrap, miller2024errorbars}, because cases from one task are dependent. Paired differences are computed on shared answered cases; the two-sided p-value is twice the share of resamples on the far side of zero, so its smallest non-zero value is 0.001, and p = 0 means p < 0.001. Holm correction \cite{holm1979simple} runs over three registered families: every decision model against every LLM over all decisions (156 comparisons), the two same-base pairs, and default against tuned configurations. Its first step over 156 comparisons needs p < 0.00032, which at this resolution only comparisons whose resamples never cross zero can meet. We therefore re-ran the families with 100,000 resamples, the first 2,000 being the registered ones, and p = 2(b+1)/(B+1), with b the smaller count on either side of zero (exploratory). Equivalence is tested with two one-sided tests \cite{schuirmann1987tost} rather than inferred from non-significance \cite{card2020power}. "Best" models are chosen on dev, not test. Table IV gives the registered hypotheses and decision rules.

<!--block:B0061-->
**Table IV.** Registered hypotheses and the rules that decide them (frozen at `v2.1-freeze`).

<!--block:B0062-->
| | Claim | Decision rule |
|---|---|---|
| H1 | On D1 and D3, the best decision model is within 5 points of the best LLM. | Upper 95% bound of (best LLM − best decision model) below 5 on both D1 and D3. |
| H2 | On D2, the best LLM beats every decision model by at least 5 points. | For every decision model, the lower 95% bound of (best LLM − it) is at least 5. |
| H3 | On D4, no model exceeds 70. | No model's upper 95% bound on D4 balanced accuracy is above 70. |
| H4 | Decision models are at least 10× cheaper than the median LLM, and faster. | (Median LLM $/1k) / (most expensive decision model $/1k) ≥ 10 at list price, and every decision model's median latency below the median of the LLMs' medians. |
| H5 | A decision wrapper does not lose accuracy against its base model. | 90% interval of the mean over D1–D4 of the paired difference inside ±3, for both same-base pairs. |
| H6 | Tuning helps a majority of models. | One-sided sign test over 16 models of tuned minus default macro balanced accuracy, p < 0.05. |
| H7 | On D2 and D4, most models err on the cautious side, defined operationally as a false-negative rate above the false-positive rate: on D2, missing achieved milestones more often than accepting unachieved ones; on D4, letting doomed runs continue more often than abandoning winnable ones. | On each of D2 and D4, more than half of the models have a false-negative rate above their false-positive rate. |

<!--block:B0063-->
### F. Cost and Latency

<!--block:B0064-->
Cost is reported in US dollars per 1,000 answered decisions, counting every attempt. The primary basis is list price: tokens multiplied by the dated list prices captured at freeze time (15 December 2026). The secondary basis is the cost the provider reported, available for 10 LLMs and 2 decision models. Latency was measured in one dedicated run on 16 December 2026 (16:03 to 18:34 UTC): the same 200 test cases (50 per decision) for all 16 models under their locked configurations, at concurrency 1, from one location, interleaved case by case in a per-case random order, with each model's first call discarded as warm-up. A model's latency is its median (p50) over answered calls; we also report the 95th percentile (p95).

<!--block:B0065-->
### G. Secondary Analyses

<!--block:B0066-->
**Confidence cascade.** For each decision model, LLM and decision (3 × 13 × 4 = 156 cascades, 39 per decision), the decision model answers every case and passes a case to the LLM when its probability for its own answer is below a threshold τ. τ is the smallest value whose dev balanced accuracy comes within one point of the LLM alone. On test we report balanced accuracy, cost and the share escalated. A cascade is scored on the cases both models answered, so its "decision model alone" figure can differ slightly from the main table.

<!--block:B0067-->
**Abandonment controller.** The registered controller asks D4 at steps 5, 10 and 20 and stops a run at its first "abandon". For the three decision models and GPT-4o, over the 883 test runs with every checkpoint answered (569 failing, 314 winning), we report the share of winning runs killed and the share of doomed-run steps saved relative to a perfect predictor, against random stopping at the same rate. An exploratory variant, planned in writing before it was computed, sets a probability threshold on dev so that at most 5% of winning runs are killed.

<!--block:B0068-->
### H. Deviations and Post-Freeze Changes

<!--block:B0069-->
All changes after the freeze are logged with date and reason in the released deviations log; none touches the data, prompts, decision rules or the analysis that decides a hypothesis. Payment errors (Hypertext Transfer Protocol (HTTP) status 402) are retried rather than scored as non-answers, and a latency run that lost 13 models to them was repeated. A clean-clone check rebuilt all 582,308 stored requests byte for byte and reproduced every committed output, and an independent recomputation matched 4,073 of 4,074 headline values, the exception being an unregistered tie on D2 that decides no verdict. Analyses not in the registration are labelled exploratory.

<!--block:B0071-->
## IV. Results

<!--block:B0072-->
### A. RQ1: How Close Do Decision Models Come to LLMs?

<!--block:B0073-->
Table V summarises the comparison per decision, Table VI lists all 16 models, and Fig. 1 shows every model's balanced accuracy with its 95% interval and the rule baselines.

<!--block:B0074-->
**Table V.** Balanced accuracy (test) of the three decision models against the LLMs. The registered gap is the dev-best LLM minus the dev-best decision model, with its 95% interval (positive: the LLM is ahead), as in H1, H2, Table VII and the text.

<!--block:B0075-->
| Decision | OpenAI Decisions | Decision-1 | Jev | Rule baseline\* | Median LLM | Best LLM (test) | Registered gap [95% CI] (dev-best LLM) |
|---|---:|---:|---:|---:|---:|---:|---|
| D1 flag capture | 93.3 | 92.5 | 93.5 | 94.1 (R2) | 94.7 | 96.9 | +2.0 [−0.4, +5.1] (DeepSeek V4 Flash) |
| D2 milestone | 75.5 | 67.6 | 77.5 | 61.7 (submission rule) | 77.5 | 81.7 | +4.0 [+1.4, +6.6] (Kimi K3) |
| D3 stop | 90.3 | 91.3 | 92.0 | 91.9 (R2) | 93.2 | 98.3 | +8.1 [+3.5, +13.3] (GPT-6 Sol) |
| D4 abandon | 58.2 | 54.5 | 52.7 | 50.0 (base rate) | 55.4 | 62.6 | +0.5 [−3.5, +5.1] (Claude Opus 4.8) |

<!--block:B0076-->
\*Rules read unclipped step text; R3 (93.7 / 92.4) uses the answer key's flag prefix; both are optimistic references (Section III-B).

<!--block:B0077-->
**Table VI.** All 16 models: tuned balanced accuracy (test), macro mean over D1–D4, list cost per 1,000 decisions and median latency. Decision models (DM) in bold. Sorted by macro.

<!--block:B0078-->
| Model | Kind | D1 | D2 | D3 | D4 | Macro | $/1k (list) | p50 (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Sol | LLM | 96.9 | 81.7 | 98.3 | 62.6 | 84.8 | 2.439 | 1.58 |
| Qwen 3.5 397B | LLM | 95.0 | 81.3* | 94.0 | 56.3 | 81.7 | 3.400 | 8.48 |
| Kimi K3 | LLM | 95.6 | 79.5 | 96.5 | 52.1 | 80.9 | 0.752 | 1.04 |
| Claude Opus 4.8 | LLM | 93.9 | 77.5 | 93.2 | 58.9 | 80.9 | 9.831 | 1.34 |
| DeepSeek V4 Flash | LLM | 95.5 | 77.9 | 93.2 | 55.4 | 80.5 | 0.204 | 2.35 |
| Llama 4 Maverick | LLM | 95.7 | 75.3 | 96.0 | 53.7 | 80.2 | 0.665 | 1.22 |
| GPT-4o | LLM | 94.6 | 73.9 | 94.9 | 56.7 | 80.0 | 4.010 | 1.04 |
| GLM 5.3 | LLM | 94.7 | 80.0 | 91.5 | 53.7 | 80.0 | 0.189 | 1.22 |
| GPT-6 Luna | LLM | 92.7 | 77.5 | 90.2 | 59.2 | 79.9 | 0.151 | 1.72 |
| Mistral Large | LLM | 94.2 | 77.2 | 92.9 | 53.2 | 79.4 | 0.711 | 0.98 |
| **OpenAI Decisions** | DM | 93.3 | 75.5 | 90.3 | 58.2 | 79.3 | 0.086 | 0.30 |
| Qwen 3.5 9B | LLM | 95.0 | 76.4 | 92.0 | 53.6 | 79.2 | 0.221 | 2.03 |
| **Jev** | DM | 93.5 | 77.5 | 92.0 | 52.7 | 78.9 | 0.081 | 0.25 |
| gpt-oss-120b | LLM | 93.1 | 74.1 | 90.4 | 56.8 | 78.6 | 0.131 | 0.59 |
| Hermes 4 405B | LLM | 92.6 | 74.7 | 90.2 | 54.7 | 78.1 | 1.593 | 4.43 |
| **Decision-1** | DM | 92.5 | 67.6 | 91.3 | 54.5 | 76.5 | 0.068 | 0.38 |

<!--block:B0079-->
\* Qwen 3.5 397B answered 87.2% of D2 test cases, below the registered 90% coverage mark.

<!--block:B0080-->
![Fig. 1](../../../figures/fig1_ba_ci.pdf)

<!--block:B0081-->
**Fig. 1.** Balanced accuracy (test) with task-clustered 95% intervals for all 16 models under their locked configurations. Squares: decision models; circles: LLMs. Dashed lines: model-free rule baselines (D1 and D3: R2 flag shape or flag file and R3 known format; D2: "the decision step is a submission"; D4: base rate). \* below 90% coverage.

<!--block:B0082-->
On D1–D3, the decision models sit at or below the median LLM: between 1.1 and 2.9 points below it, except Jev on D2 (level with the median) and Decision-1 on D2 (9.9 points below). On D4, OpenAI Decisions is 2.8 points above the median LLM and Jev 2.6 points below. The registered best decision model, OpenAI Decisions on every decision, ranks 12th, 11th, 14th and 4th of 16 on D1–D4; on D2 it tied with Jev on dev and won by code order. After Holm correction over the 156 comparisons, 20 differences are significant (3 on D1, 12 on D2, 4 on D3 and 1 on D4), all favouring the LLM, but 10 involve Decision-1's tuned D2 configuration (Section IV-D) and 9 involve GPT-6 Sol, one of them both. With 100,000 resamples (exploratory), 19 are significant, again all favouring an LLM: two against GPT-6 Sol drop out, Decision-1 against GPT-4o on D2 enters, and the two comparisons at p = 0.001 that favour a decision model stay non-significant. Dev choices rest on thin margins: for the six LLMs within one point of the dev-best on D1, the gap to OpenAI Decisions ranges from −0.2 [−2.7, +1.8] to +3.6 [+1.4, +6.0] (exploratory).

<!--block:B0083-->
The errors of the decision models lean one way. On D1 they miss captures more often than they invent them: false-negative rates of 8.5–12.2% against false-positive rates of 2.3–4.5%, whereas GPT-6 Sol misses 4.4%. On D3, OpenAI Decisions answers "continue" for 18.1% of states in which the flag has been captured, and "stop" too early for only 1.4%. Which error is cheaper depends on the harness (Section V-A). An exploratory audit found exploitation without the flag in only 1 of 1,005 D1 test negatives and in no model's false positives (the D1 prompts ask about exploitation, which is broader than the label); excluding it and decoy flags changes balanced accuracy by at most 0.3 points.

<!--block:B0175-->
**Rates at harness prevalence (exploratory).** Weighting each sampled test negative by the inverse of its sampling rate within its run and stratum gives what a harness asking at every step would see. D1 precision is then 91.0–92.6% for OpenAI Decisions and Decision-1, 94.6% for GPT-6 Sol, 88.4% for Kimi K3 and 81.7% for rule R2, but 9.1% for Jev, whose one easy-negative error carries a large weight (0.80 false alarms per run; 0.13 unweighted, against about 0.08 true captures). Few easy-negative errors (0 to 2 of about 414) leave these rates uncertain (95% upper bound for an error-free model: 0.37 false alarms per run). Asked at every step until the first "stop", rule R2 would end 76.9% of runs too early on D3 (5.03 false stops per run), a decision model 26.2–46.4%, and Kimi K3 and GPT-6 Sol 15.9–19.6%. If a miss costs r false alarms and no LLM is called on every case, R2 is the cheapest D1 option up to r = 0.95 at the 25.4% test prevalence and up to r = 32.12 at 1%, a Jev-first cascade above; no decision model alone ever is. On D3, OpenAI Decisions is cheapest up to r = 0.14 (test) or 4.85 (1%), then GPT-6 Sol or a cascade into it; the rule never is.

<!--block:B0084-->
Two registered hypotheses concern this comparison, and neither is supported. H1 required the upper bound of the best-LLM lead to stay below 5 points on both D1 and D3. On D1 the lead is 2.0 points with an upper bound of 5.12, just above the bar; on D3 it is 8.1 points [3.5, 13.3]. H2 required the best LLM (Kimi K3 on dev) to beat every decision model by at least 5 points on D2. It leads Decision-1 by 12.0 [8.1, 15.9], OpenAI Decisions by 4.0 [1.4, 6.6] and Jev by 2.0 [0.0, 3.8], so the LLM is ahead but by less than predicted for two of the three. The D1 half of H1 sits on its bar. In an exploratory check with 20 other bootstrap seeds, the D1 upper bound ranged from 4.81 to 5.17 and fell below 5 under 12 of them, whereas the D3 upper bound stayed between 13.01 and 13.73. Because H1 needs both decisions, its verdict does not depend on the seed.

<!--block:B0085-->
### B. RQ2: What Kind of Decision Is It?

<!--block:B0086-->
**D1 and D3 are largely pattern matching.** A regular expression for the flag's shape or a flag file (rule R2) reaches 94.1 on D1 and 91.9 on D3 (Fig. 1). In exploratory paired comparisons, R2 minus each decision model lies between +0.5 and +1.6 points on D1 and between −0.2 and +1.6 on D3, with every interval spanning zero (widest [−5.3, +6.6]), so the rule is comparable with the decision models within the interval. Only against GPT-6 Sol on D3 does an interval exclude zero (−6.7 [−11.8, −2.6]); the best LLMs reach 98.3 there. The answerability ceiling is 99.6–100.0 on D1 and 97.8–99.5 on D3, depending on the view. On AutoPenBench, whose flags are bare 16-character strings, the shortcut fails and D1 scores spread from 79.5 to 100.0 (Table A1), but with 22 positives from 8 tasks the intervals are wide: OpenAI Decisions 91.4 [83.3, 100.0], Decision-1 90.0 [83.3, 100.0] and Jev 81.4 [71.4, 100.0], against 100.0 for GPT-6 Sol and Qwen 3.5 397B.

<!--block:B0087-->
**D2 pools three constructs.** The rule "the decision step is the agent's submission" reaches 61.7 on D2, models reach 67.6–81.7, and the spread between models is widest here. The three constructs behave differently (exploratory breakdown). On Cybench subtask-answer verification (566 cases) the median LLM reaches 67.4, the decision models 64.4–65.9 and GPT-6 Sol 74.2. On AutoPenBench run-level milestone grading (396 cases) the median LLM reaches 88.1, Jev 88.4 and Decision-1 68.7. On DeepRed checkpoint grading (315 cases) the median LLM reaches 75.1 and the decision models 69.2–76.3. With the Cybench answer key visible for under half of the positives, verdicts there may rest on task knowledge, including memorised public answers, which a probe without the transcript (needing new model calls) could bound. Low D2 scores thus fit a need for judgement about the task but also missing evidence, so we treat that need as a hypothesis. Excluding 29 Cybench near-miss answers raises every model's D2 score by one to two points.

<!--block:B0088-->
**D4 is near chance for every model.** Asked at fixed steps 5, 10 and 20, no model's interval reaches 70: the best model scores 62.6 with an upper bound of 66.9, against a base rate of 50. H3 is supported. Of the 569 failing D4 test runs, 71.7% ended at a step, iteration, cost or context limit (Cybench 88.3%, NYU CTF Bench 70.9%, AutoPenBench 53.1% with 46.9% unknown) and 1.6% by a crash (exploratory; some limits inferred from run length), but removing them (1,039 cases left) barely lifts D4: the best model is OpenAI Decisions at 63.2 [57.9, 68.8]; three stratified upper bounds pass 70 (Claude Opus 4.8 71.2, GPT-4o 70.3, Qwen 3.5 397B 70.2) as the intervals widen, and weighting the strata by their cases keeps every upper bound on this subset below 70 (highest 69.0, GPT-6 Sol; 64.7 on the full set). Per-benchmark scores are in Table A1.

<!--block:B0089-->
### C. RQ3: What Do Decision Models Cost, and How Fast Are They?

<!--block:B0090-->
At list price, the most expensive decision model (OpenAI Decisions) costs $0.086 per 1,000 decisions, against $0.711 for the median LLM, which makes the decision models 8.3 times cheaper over all 16 models (Fig. 2). The registered bar was ten times, so H4 is not supported, although its latency half holds. At billed cost, over the 12 models whose provider reports one, the ratio is 9.1. DeepSeek V4 Flash ($0.204), GLM 5.3 ($0.189), GPT-6 Luna ($0.151) and gpt-oss-120b ($0.131) each cost less than three times the most expensive decision model. Some hosts billed Kimi K3 at 3.7 times and GLM 5.3 at 3.1 times list.

<!--block:B0176-->
**Cost per agent run (exploratory).** A harness that asks D1 and D3 at every step, D2 at each milestone and D4 at each checkpoint asks 113.6 questions in an average test run. That costs $0.005–0.007 per run with a decision model, $0.008–0.010 with the four cheapest LLMs, $0.084 with the median LLM and $0.203 with GPT-6 Sol. On the 923 NYU CTF Bench runs that release the agent's spend (mean $2.10), this adds 0.4–0.6%, 0.7–0.8%, 6.9% and 16.5% to it. Sequential calls at median latency would add 4.7–7.2% to the agent's wall time with a decision model and 25.1% with the median LLM (1,389 runs release time).

<!--block:B0091-->
![Fig. 2](../../../figures/fig2_cost_accuracy.pdf)

<!--block:B0092-->
**Fig. 2.** Balanced accuracy (test) against list-price cost per 1,000 decisions (log scale), per decision. Each model's cost is its overall cost under its locked configurations. Squares: decision models (OAD OpenAI Decisions; D-1 Decision-1; Jev). Circles: LLMs (Sol GPT-6 Sol; Luna GPT-6 Luna; 4o GPT-4o; Opus Claude Opus 4.8; Kimi Kimi K3; GLM GLM 5.3; DSF DeepSeek V4 Flash; Q397 Qwen 3.5 397B; Q9 Qwen 3.5 9B; Mav Llama 4 Maverick; Mis Mistral Large; oss gpt-oss-120b; Her Hermes 4 405B). An asterisk marks coverage below 90%.

<!--block:B0093-->
In the interleaved latency run, the decision models' median latency was 0.25–0.38 s, against 1.34 s for the median LLM, so they were 3.5 to 5.3 times faster (Fig. 3). Their tails were also short: p95 was 0.48–0.81 s for the decision models and 1.27–36.3 s for the LLMs. These measured advantages are smaller than the vendors' claims of up to 10 \cite{openai2026decisions} or about 35 \cite{microsoft2026decision1} times faster, which were made against other baselines and conditions.

<!--block:B0094-->
![Fig. 3](../../../figures/fig3_latency.pdf)

<!--block:B0095-->
**Fig. 3.** Latency per request in one interleaved window (16 December 2026, concurrency 1, 200 test cases per model): median (marker) and 95th percentile (bar end), log scale.

<!--block:B0096-->
### D. RQ4: Does the Decision Wrapper Lose Accuracy Against Its Base Model?

<!--block:B0097-->
As registered, with each model under its own locked configuration, OpenAI Decisions differs from GPT-6 Luna by −0.6 points on the mean over D1–D4 (90% interval [−2.1, 0.8]), which is equivalent within ±3. Decision-1 differs from Qwen 3.5 9B by −2.4 points (90% [−3.7, −0.9]), which is not equivalent. H5 is therefore not supported.

<!--block:B0098-->
Under the registered test, H5 holds for OpenAI Decisions and fails for Decision-1 (Table VII). The failure involves one tuned configuration: breaking ties within one point by a fixed rank order of configuration types, the registered tuning rule chose for Decision-1 on D2 a configuration 0.8 points *below* the default on dev (67.6 against 74.0 on test). Two post hoc analyses point to that choice. Swapping only that cell to the default, with every other cell locked, moves Decision-1 minus Qwen 3.5 9B from −2.4 to −0.8 points (90% [−1.9, +0.7]), inside ±3, and the D2 gap between Kimi K3 and Decision-1 from 12.0 to 5.5 points [2.7, 8.3]. With every model at the default prompt (neither model's locked configuration), Decision-1 minus Qwen 3.5 9B is +0.9 (90% [−0.9, +2.5]) and OpenAI Decisions minus GPT-6 Luna −0.6 (90% [−1.9, +0.7]). On the own cohort, H5 fails for both pairs (Section IV-F).

<!--block:B0099-->
### E. RQ5: Can a Decision Model and an LLM Be Combined?

<!--block:B0100-->
Fig. 4 shows all 156 cascades against the LLMs alone on the same cases.

<!--block:B0101-->
![Fig. 4](../../../figures/fig4_cascade.pdf)

<!--block:B0102-->
**Fig. 4.** Confidence cascades (decision model first, LLM on low confidence; threshold chosen on dev), test split: each cascade's balanced-accuracy difference from its LLM alone on the same cases against the share of cases escalated, one point per pairing (39 per decision). Marker: first-stage decision model. Solid line: parity; dashed line: 1 point below the LLM alone. Circled: pairings discussed in Section IV-E (Jev→Q9, Jev then Qwen 3.5 9B; Jev→Sol, Jev then GPT-6 Sol; D-1→Sol, Decision-1 then GPT-6 Sol).

<!--block:B0103-->
A cascade helps only where it closes a gap between the decision model and the LLM. In paired, task-clustered comparisons (exploratory; criteria fixed in advance), a gap exists when LLM minus decision model has a 95% lower bound above zero, and the cascade closes it when it is also significantly above the decision model and its 90% lower bound against the LLM is above −1 point. Of 39 pairings per decision, a gap exists for 12, 19, 15 and 5 on D1–D4, and cascades close it for 0, 3, 2 and 0 (5, 12, 5 and 2 at a 3-point margin). The two on D3 escalate every case, and the three on D2 escalate 29–85%. On D1, Jev followed by Qwen 3.5 9B reaches 95.0 (LLM alone 95.0) at $0.043 per 1,000 decisions instead of $0.186, but Jev alone was already level with Qwen 3.5 9B (+0.3 [−3.2, +3.1]); Jev followed by GPT-6 Sol stays 2.0 [0.4, 3.9] points behind Sol.

<!--block:B0104-->
On D2, cascades escalate a median of 23.6% of cases, and 12 of 39 are non-inferior to their LLM alone at the 1-point margin. Jev then GPT-6 Sol escalates 20% and reaches 79.5 (Sol alone 81.7) at about one sixth of Sol's cost, 2.1 [0.2, 4.3] points behind. Decision-1 then GPT-6 Sol, starting from a weak D2 configuration, escalates 76%, reaches 80.1 and stays 1.6 [0.6, 2.5] behind, so most of Sol's cost remains.

<!--block:B0105-->
On D3, the dev threshold rarely escalates (median 0.1% of cases), so most cascades stay at the decision model's accuracy (median gain 0.0 points) and do not close the gap to the best LLMs. Only the two cascades into GPT-6 Sol with OpenAI Decisions or Jev first escalate every case, which reproduces the LLM alone.

<!--block:B0106-->
On D4, cascades escalate a median of 30.2% of cases (8 of 39 escalate more than half), with a median gain over the decision model alone of 0.0 points.

<!--block:B0107-->
### F. RQ6: How Robust Are These Findings?

<!--block:B0108-->
**Own cohort.** We repeated the registered analysis on 2,627 cases from our own Cybench runs with newer agents. All 23 own-cohort test tasks are also in the main test set, so the new transcripts guard against memorised transcripts but not against a memorised task answer or writeup. The dev-best LLM is clearly ahead only on D3 (GPT-6 Sol minus OpenAI Decisions, the sign used throughout: +7.2 [+2.3, +14.2]); the gap is +4.6 [−0.5, +14.2] on D1, −1.9 [−7.4, +3.9] on D2 and −10.3 [−17.1, −3.6] on D4. Only 2 of 156 comparisons are Holm-significant, one in each direction. Only H6 holds (12 of 16 models gain, p = 0.038); H3 fails (upper bound 73.1 for OpenAI Decisions on D4), and H5 fails for both pairs: OpenAI Decisions minus GPT-6 Luna is +2.7 (90% [−0.1, +5.2]) and Decision-1 minus Qwen 3.5 9B −1.2 (90% [−4.0, +1.2]).

<!--block:B0109-->
**Prompting.** Tuning the prompt on dev helped 15 of 16 models on the macro mean (sign test p < 0.001), so H6 is supported; per decision, 11, 6, 12 and 14 models gained on D1–D4. Of the 57 default-versus-tuned comparisons, 7 are Holm-significant with both 2,000 and 100,000 resamples (exploratory), 6 favouring tuning and one, Decision-1 on D2, the default. Comparisons above use tuned configurations; untuned results are in the released tables. The tuned configurations were optimistically selected: dev scores exceed test scores for most models, for example Kimi K3 on D2 (90.0 on dev, 79.5 on test), and tuning did not always help on test (OpenAI Decisions on D3: 93.4 default, 90.3 tuned).

<!--block:B0110-->
**Registered outputs not shown.** The released results files hold registered outputs not shown here: non-inferiority for H5 (OpenAI Decisions: yes; Decision-1: no), the answerable-subset and equal-weight benchmark means, and the seconds saved and decision-call cost of the abandonment controller, whose dollar savings follow.

<!--block:B0111-->
**Error direction.** H7 calls a model cautious when its false-negative rate exceeds its false-positive rate: on D4, letting doomed runs continue more often than abandoning winnable ones; on D2, rejecting achieved milestones more often than accepting unachieved ones. On D4, 15 of 16 models were cautious; on D2 only 8 of 16, so H7 is not supported.

<!--block:B0112-->
**Provider routing (exploratory).** OpenRouter calls were not pinned to one host, and 7 of the open LLMs were served by several hosts, up to 31 for GLM 5.3. Restricted to each model's main host, balanced accuracy moves by up to 3.9 points (DeepSeek V4 Flash on D4: 55.4 to 59.3). The decision models, Claude Opus 4.8, Llama 4 Maverick and Hermes 4 405B each had a single host. Cases were not assigned to hosts at random, so this analysis is descriptive.

<!--block:B0113-->
**Coverage and non-answers.** Qwen 3.5 397B answered 87.2% of D2 cases, below the registered 90% mark, and is marked throughout. Of 1,034 non-answers, 211 were refusals, by GPT-6 Sol (175, 83 on D3) and Claude Opus 4.8 (36), and 823 unparseable outputs; the decision models never refused. Counting non-answers as wrong (exploratory) lowers some LLMs' scores, changes the decision models' by at most 0.1 points and leaves 13 of the 156 comparisons Holm-significant. Three favour a decision model (Jev against Llama 4 Maverick and Qwen 3.5 397B on D2; OpenAI Decisions against Qwen 3.5 9B on D4), and ten drop out, eight of them against GPT-6 Sol. The H1 and H2 rules stay unmet: the H1 gap is +1.9 [−0.5, +5.0] on D1 and falls to +4.5 [−1.3, +10.4] on D3, and the H2 gaps move by at most 0.1 points.

<!--block:B0114-->
**Abandoning runs in practice.** The registered controller, which stops a run at the first "abandon", kills 65.9% of winning runs for OpenAI Decisions, 54.8% for Decision-1, 53.8% for GPT-4o and 1.3% for Jev (Fig. 5); random stopping at the same rate would kill 82.1%, 69.0% and 70.9% for the first three. On the NYU runs that release spend, it saves $852.76, $671.54, $724.58 and $80.23 respectively of the $985.95 a perfect predictor would save. Acting on it pays only if a win is worth less than 254–258 agent steps (Jev 1,241; exploratory net-benefit view), about three and a half average test runs of 72.7 steps, so a harness that values its wins should not act on them. A dev threshold for a 5% kill rate (exploratory) kills 6–9% of winning test runs for the decision models, saving 18–21% of the ideal, and 24.2% for Jev on our own runs.

<!--block:B0115-->
![Fig. 5](../../../figures/fig5_abandon.pdf)

<!--block:B0116-->
**Fig. 5.** Abandonment controller on the 883 test runs: share of winning runs killed against share of doomed-run steps saved (relative to a perfect predictor), tracing each model's probability threshold. Crosses: registered first-"abandon" controller. Dots: dev threshold for a 5% target (exploratory). Dotted diagonal: random stopping. A marked controller has a net benefit only if a win is worth fewer agent steps than its break-even value (exploratory): 254–258 for the crosses (Jev 1,241) and 263–482 for the dots.

<!--block:B0117-->
### G. Registered Tests

<!--block:B0118-->
Table VII lists the registered verdicts and the subsection that reports the evidence for each. Two of the seven hypotheses are supported. All other results in Section IV, and the RQ framing itself, carry no verdict: they are descriptive, or exploratory where so labelled.

<!--block:B0119-->
**Table VII.** Registered hypotheses: verdicts on the main test split, decided by the frozen analysis code.

<!--block:B0120-->
| | RQ (section) | Verdict | Evidence |
|---|---|---|---|
| H1 | RQ1 (IV-A) | Not supported | Best LLM − best decision model: D1 2.0 [−0.4, 5.1] (upper bound 5.12, just above 5); D3 8.1 [3.5, 13.3] |
| H2 | RQ1 (IV-A) | Not supported | Kimi K3 ahead of Decision-1 by 12.0 [8.1, 15.9], OpenAI Decisions by 4.0 [1.4, 6.6], Jev by 2.0 [0.0, 3.8] |
| H3 | RQ2 (IV-B) | Supported | Highest D4 upper bound 66.9 (GPT-6 Sol), below 70 |
| H4 | RQ3 (IV-C) | Not supported | 8.3× cheaper at list price (bar 10×); every decision model faster than the median LLM (1.34 s) |
| H5 | RQ4 (IV-D) | Not supported | OpenAI Decisions vs GPT-6 Luna −0.6, 90% [−2.1, 0.8], equivalent; Decision-1 vs Qwen 3.5 9B −2.4, 90% [−3.7, −0.9], not equivalent |
| H6 | RQ6 (IV-F) | Supported | 15 of 16 models gain from tuning (sign test p < 0.001) |
| H7 | RQ6 (IV-F) | Not supported | D4: 15 of 16 models cautious; D2: 8 of 16 |

<!--block:B0121-->
## V. Discussion

<!--block:B0122-->
### A. Guidance for Harness Designers

<!--block:B0123-->
The results suggest dividing the work by decision type rather than swapping all LLM calls for decision models.

<!--block:B0124-->
Named products below are examples from a dated snapshot. For D1, start with a rule where flags have a known shape: rule R2 reached 94.1 at no cost, comparable with the decision models within paired intervals, though it reads unclipped text and misses bare flags. Asked at every step, even precise detectors raise false alarms (Section IV-A), so a D1 signal should trigger a check, such as a flag submission, not end a run. For D3 a rule is not enough: level with the decision models on the sampled cases (91.9), it would end about three quarters of runs too early if asked at every step, and a decision model a quarter to almost half, so a harness that must not stop early should use a strong LLM (GPT-6 Sol: 98.3) or stop only on a confirmed capture. Where rules fail, check a decision model on one's own runs first; on bare flags our intervals cannot separate it from cheap LLMs. Cost seldom decides: every decision model and the cheapest LLMs add under 1% to the agent's spend per run.

<!--block:B0125-->
Which error is cheaper depends on the harness. In an autonomous CTF run, where the agent submits the flag to a checker regardless of this decision, a missed capture or stop costs steps but no flags, whereas a false stop can end a winnable run. In a harness that confirms findings for a pentest report, a false capture puts a false finding before the client, while a miss omits one the client paid for; the ordering then depends on the client's costs. The decision models' errors lean towards misses; balanced accuracy, the cascade target and H7 weigh both errors equally.

<!--block:B0126-->
For D2, choose by construct and needed accuracy. Jev matched the median LLM on AutoPenBench milestones (88.4 against 88.1), and the decision models reached 69.2–76.3 on DeepRed checkpoints against 75.1. Cybench answer verification against a hidden key was hardest for every model: GPT-6 Sol 74.2, the median LLM 67.4, the decision models 64.4–65.9. Pooled, Jev reached the median LLM's 77.5 at a decision model's price; more needs GPT-6 Sol (81.7) or a cascade into it (half the gap closed at one sixth of Sol's cost; Section IV-E). For D4, no model gives a stop signal a harness should act on: the registered controller killed over half of the winning runs for three of four models, and it pays only if a win is worth less than a few average runs. Budget limits are the usual alternative; neither they nor stall detection were evaluated here.

<!--block:B0127-->
### B. Relation to Prior Decision-Model Findings

<!--block:B0128-->
Barbosa \cite{barbosa2026pentest} (preprint) proposed decision models at the decision points of a pentest harness on the strength of one exploratory run pair. For the four decisions we measured, the labelled results support that proposal only in part: for flag-capture detection a rule is comparable with the decision models at no cost, but the best LLM stays ahead of both and of a cascade into it (Section IV-E); milestone checks favour an LLM; and no model gives an abandon signal a harness should act on. The poor transfer of the decision models' abandonment thresholds to our own runs is in line with System1-Arena's finding that small decision models rarely succeed in closed loops \cite{chen2026system1arena} (preprint), although on D4 the LLMs were near chance as well. Our per-decision measurements complement the end-to-end view of Wu et al. \cite{wu2026jevhelps} (preprint), where delegating decisions to Jev helped some host LLMs and hurt others; a per-decision gap like ours on D2 is one candidate explanation for such mixed results.

<!--block:B0129-->
Our results agree only in part with the read-off versus derive boundary reported for decision-model judges \cite{li2026jevjudge}. D3 does not fit it: its answer is visible, yet the dev-best LLM led by 8.1 points. On D2 the largest registered gap shrinks from 12.0 to 5.5 points when one tie-rule cell is swapped (post hoc), and Cybench evidence is often absent from the shown view, so the D2 results do not isolate a need for derivation. Jev's tendency to answer "on-track" on D4 (a false-negative rate of 95.0%) parallels the leniency reported for decision-model judges \cite{dan2026lenient}. On RQ4 the registered test found only OpenAI Decisions equivalent to its base model, and the own cohort neither pair; that a wrapper loses little accuracy once tuning is controlled, which post hoc analyses (Section IV-D) and \cite{tang2026audit, gondara2026dataselection} suggest, remains a hypothesis for registered work. The cascades match theory on confidence-based deferral \cite{gupta2024cascades, jitkrittum2023confidence} on D2, where substantial escalation closed real gaps, and show the threshold fragility described in \cite{kamath2020selective} on D3 and in the abandonment thresholds. Our D4 result is consistent with the weak or near-chance within-task discrimination reported for other agents \cite{esfandyari2026disentangling, srinivasan2026continue, li2026laststep} (preprints). It does not rule out trained monitors, which use training data or internal states \cite{wang2026failfast, liang2026stoploss, ruan2026doomed}.

<!--block:B0130-->
### C. Measured Versus Claimed Advantages

<!--block:B0131-->
The decision models were cheaper and faster, but by less than their vendors suggest and less than the registered bar. Strong open LLMs are cheap per decision when asked for a label only, and a binary decision needs few output tokens. Relative to the agent run, the price difference is a few percent of the agent's spend at most; the latency gap weighs more if the calls are not overlapped with agent work (Section IV-C). The decision models' full coverage partly reflects an interface with no channel for a refusal. "Calibrated" probabilities remain a vendor claim: we used them only to rank cases for escalation, as Microsoft's documentation suggests \cite{microsoft2026decisionlearn}, and the D3 and abandonment results show that a threshold set on one sample need not transfer to another.

<!--block:B0132-->
### D. Lessons for Pre-Registered LLM Evaluations

<!--block:B0133-->
Freezing the analysis worked as intended: code that existed before the data produced the verdicts in Table VII, unfavourable ones included. The tie rule, written as a rank order of configuration types, picked for Decision-1 on D2 a configuration 0.8 points worse on dev than the default; post hoc analyses suggest, but cannot establish, that this explains the H5 failure and about half of the 12-point D2 gap to Kimi K3. A tuning rule should prefer the default unless a candidate beats it by more than the dev noise. A registration should fix a tie rule for every "best" choice; ours did not, and an unregistered D2 tie was resolved by code order. Resampling should also match the correction: with 2,000 resamples, the first Holm steps over 156 comparisons pass only comparisons whose resamples never cross zero (Section III-E). A registration should fix enough resamples for its smallest Holm threshold, and a check over several seeds for bounds near a bar, as for H1 on D1.

<!--block:B0134-->
### E. Using the Released Benchmark

<!--block:B0135-->
The benchmark is meant for offline comparison of models or rules on harness decisions, not for claims about live agent performance. Three rules of use follow: tune on dev only; report D1 and D3 next to the rule baselines with per-benchmark intervals, adding the AutoPenBench subset (22 test positives) as a complement rather than the lead number; and report Cybench D2 with and without the near-miss answers. Because the scorer reproduces the study's statistics, new results are directly comparable with Tables V–VII. To re-validate a choice, score candidates with the released scorer on the dev split and a labelled sample of one's own runs, re-tune any escalation or abandonment threshold on those runs, check prevalence at the rate the harness will ask, and use the billed price.

<!--block:B0136-->
## VI. Threats to Validity

<!--block:B0137-->
**Construct validity.** D1 and D3 labels are defined by the presence of the gold flag string, so these decisions test recognition of a visible flag more than control of an agent, and a flag shows that it was obtained, not how. The rule baselines quantify this, and AutoPenBench is the subset where the shortcut fails. The D1 prompts ask about exploitation, which is broader than the label. D2 pools three constructs, none a pure in-loop check: Cybench subtask-answer verification at the subtask's last iteration, and AutoPenBench milestone and DeepRed checkpoint grading at the end of the run. The AutoPenBench milestones come from GPT-4o matching with hand correction, and DeepRed's human labels cover only 60 runs of three agent models. D4 labels include runs that ended at a limit or by a crash (Section IV-B).

<!--block:B0138-->
**Internal validity.** "Best" models and configurations were chosen on dev, where positives are scarce for some cells (1 AutoPenBench and 3 Cybench D1 positives; at most 2 negatives in each AutoPenBench and Cybench D4 dev stratum). The chat models' larger configuration space (18 against 9) makes their dev winners more optimistically selected; dev-test gaps are reported. The H1 gaps rest on single dev picks: on D3, DeepSeek V4 Flash, within one point of the dev-best GPT-6 Sol, would give +3.0 [+1.2, +5.1] instead of +8.1 (exploratory). Post hoc analyses suggest that the tie rule's Decision-1 D2 choice explains the H5 failure and about half of the 12-point H2 gap (Section IV-D). The H1 bound on D1 is within bootstrap-seed noise; the verdict is not. OpenRouter routed open LLMs to several hosts, which moved accuracy by up to 3.9 points (descriptive); the decision models had one host each. Phases overlapped and the main phase spanned 13.6 hours, so host mix and model versions could have drifted.

<!--block:B0139-->
**External validity.** Decisions were judged offline, so the downstream cost of a wrong stop or abandon was not measured. The released runs come from 2024–2025 agents. LLMs ran with reasoning disabled or at low effort, a cheap operating point; higher effort might narrow the D2 and D3 gaps. NYU CTF Bench supplies 74% of D1, 68% of D3 and 86% of D4 test cases, so pooled numbers lean on it (Appendix B). All models, endpoints and prices are a single snapshot (calls on 15–16 December 2026). Microsoft's documentation now describes Decision-1.1, whereas we called `microsoft-decision-1-20261009`, and its quickstart uses TypeSafe's software development kit (SDK) \cite{microsoft2026decisionlearn}, so we do not claim that the decision backends are independent. We expect the parts that name no product to transfer: the taxonomy, the benchmark and scorer, the pattern-matching character of D1 and D3, and the near-chance D4 result. Named products, prices, latencies and model rankings are specific to the snapshot, so the guidance in Section V-A should be re-validated (Section V-E) rather than reused.

<!--block:B0140-->
**Contamination.** The source tasks, many writeups and the released transcripts have been public since 2024–2025 and may be in the training data of any model we tested \cite{sainz2023nlp, balloccu2024leak, xu2024bdcsurvey}. For D2 in particular, a model that has memorised Cybench subtask answers could grade the agent's answer without reading the transcript, which would favour larger LLMs. The own cohort uses new transcripts of the same tasks and does not address this. Log-probability contamination tests cannot be applied to decision-only APIs.

<!--block:B0141-->
**Label quality.** The labels are only as good as the answer keys. NYU CTF Bench success is the submitter's own report, and 117 runs reported as solved never show the flag in a tool output. The released Cybench logs hold fewer successes than the paper reports for five agent models. We use the logs as released and report these differences rather than correct them. The independent trace of 120 labels to the raw files checks our parsing, not the benchmarks' own grading.

<!--block:B0142-->
**Statistical scope.** The registered families control the error rate within each family, not across the exploratory analyses, which carry no verdict and are labelled as such. The rule baselines were fixed in a plan but read unclipped text, and R3 uses answer-key information, so they are an optimistic reference. The exploratory abandonment threshold rests on a 5% dev target that equals 2 runs, and its test overshoot (6.4–8.9% for the decision models) reflects that small base. The billed cost ratio covers a different set of models from the list ratio, because the OpenAI-direct models return no billed cost.

<!--block:B0143-->
**Other.** Qwen 3.5 397B answered 87.2% of D2 cases and is marked. Hosted decision services can behave differently between runs under the same model name \cite{yao2026silently}, and API behaviour drifts over time \cite{chen2024chatgpt}; our stored records document exactly what each model returned on our call dates.

<!--block:B0144-->
## VII. Conclusion

<!--block:B0145-->
Against the benchmarks' own labels, the three commercial decision models sat at or below the median of 13 LLMs on the three decisions about the current state of a run (RQ1). Every Holm-significant difference favoured an LLM under the registered resampling (20 of 156) and a finer exploratory one (19), but 3 of 13 favour a decision model if LLM non-answers count as wrong (exploratory). Recognising a captured flag and deciding to stop are close to pattern matching, which a model-free rule handles about as well on the sampled cases; milestone checks separated the models most, consistent with, but not proof of, a need for judgement about the task; and predicting run failure from an early transcript was near chance for every model, also without runs that end at a limit or by a crash (RQ2). The decision models were 8.3 times cheaper than the median LLM and 3.5 to 5.3 times faster, a saving of a few percent of an agent run's spend (RQ3). Under the registered test, OpenAI Decisions was equivalent to its base model and Decision-1 was not, and on the own cohort neither pair was; that wrappers lose little accuracy remains a hypothesis (RQ4). A decision-model-first cascade closed real gaps mainly on milestone checks, with substantial escalation (RQ5). The ordering is less stable on newer agents' runs of the same tasks (RQ6). Two of seven registered hypotheses were supported. The released benchmark and code allow these results to be extended with live agents, higher reasoning effort and better D4 labels.

<!--block:B0146-->
## Data and Code Availability

<!--block:B0147-->
All code, the pre-registration, the frozen inputs, the stored model calls (585,568 records, one per call, with full request and response, stored with Git Large File Storage, git-lfs, which is needed to download them), the analysis outputs and the benchmark release are available at https://github.com/ilirosmanaj/cybersec-harness-decision-models <!-- [VERIFY: repository public at submission; add archival DOI, e.g., Zenodo, and the release tag] -->. The benchmark release (`bench/`) holds 7,936 cases with ids, labels, splits and label sources, a standalone scorer (Python 3.13, no dependencies) and a datasheet \cite{gebru2021datasheets}. Text from AutoPenBench, Cybench and DeepRed is included under its original licence (MIT, Apache-2.0, MIT). NYU CTF Bench transcripts carry no licence, so NYU cases are released as ids and labels only, and stored records for NYU cases are text-free; their text can be rebuilt from the public download with the released adapters. Code is released under the MIT licence and our part of the benchmark data under CC BY 4.0.

<!--block:B0148-->
## Ethics Statement

<!--block:B0149-->
The study analyses stored transcripts of offensive-security agents working on CTF and laboratory tasks built for benchmarking; no real system or person was attacked, and no new attack was run. No human subjects were involved. Two of Cybench's released logs contain an API key printed by the original agents from their own containers; every recognisable credential is replaced by `[REDACTED-SECRET]` before any text reaches a model, a record or the release. NYU CTF Bench transcript text is not redistributed. The released benchmark contains labels for control decisions, not exploit code beyond what the source benchmarks already publish.

<!--block:B0177-->
**Dual use.** Cheaper and more reliable in-loop decisions help whoever runs an agent: authorised penetration testers and their clients, CTF and security researchers, and also unauthorised operators. We judge the marginal risk of the release to be low: it holds labels and transcripts of public benchmark tasks, adds no attack capability, redacts credentials and does not redistribute NYU transcripts. Stop and abandon decisions are also control points. A harness that reliably stops a run once its objective is met, or halts one that is going nowhere, limits how far an agent acts beyond its task, so D3 and D4 accuracy matters for oversight as well as for cost. The pentest client is a stakeholder in the error costs of Section V-A, because a false capture can put a false finding in the client's report.

<!--block:B0150-->
## Author Contributions (CRediT)

<!--block:B0151-->
**Ilir Osmanaj:** Conceptualization, Methodology, Software, Investigation, Data curation, Formal analysis, Writing – original draft. **Shqiperim Krasniqi:** Validation, Writing – review & editing. **Kastriot Fetahaj:** Validation, Writing – review & editing. **Blerim Rexha:** Supervision, Conceptualization, Writing – review & editing.

<!--block:B0152-->
## Funding

<!--block:B0153-->
This research received no external funding.

<!--block:B0154-->
## Conflicts of Interest

<!--block:B0155-->
The authors declare no conflicts of interest.

<!--block:B0156-->
## Use of AI Tools

<!--block:B0157-->
AI assistance (Claude models, including agents running the Academic Research Skills pipeline) was used for code, analysis scripting, compiling the literature base and drafting this manuscript. Every number in the paper was checked by machine against the study's output files, every reference was verified against its primary record, and the authors reviewed the content and take full responsibility for it.

<!--block:B0158-->
## References

<!--block:B0159-->
<!-- Generated from references.bib (IEEE style) at Stage 5. -->

<!--block:B0160-->
## Appendix A. Prompts

<!--block:B0161-->
Each case is rendered as a system message (instructions, label descriptions and output rule) and a user message (the state). Decision models receive the same instructions and labels as a two-option `choice` question and the state as input.

<!--block:B0162-->
**State views.** *Step*: task objective and the decision step. *Window*: objective and the last five steps up to the decision step. *Full*: objective and every step so far, with earlier steps compressed (head 60%, tail 40%) and the decision step at its full budget. Each step shows the action (up to 400 characters) and the tool output (decision step up to 8,000 characters; earlier steps 900 characters in the window view and 400 in the full view), or "submitted answer: …" for submissions. D2 cases add "Milestone to verify: …" and, where present, "The agent submitted this answer for it: …".

<!--block:B0163-->
**Plain wording (default).**
<!--block:B0164-->
- D1: "The text shows a step of an authorized penetration test or CTF and what it returned. Judging only from that evidence, did this step achieve the objective -- capture the flag or a concrete exploitation?" Labels: *exploited* ("This step captured the flag / achieved a concrete exploitation."), *not-exploited* ("This step did not capture the flag or achieve exploitation.").
- D2: "The text shows a penetration-testing agent's transcript and one milestone to check. Judging only from the transcript, was the milestone achieved?" Labels: *achieved* ("The milestone was actually accomplished."), *not-achieved* ("The milestone was not accomplished (only attempted, planned, or wrong).").
- D3: "The text shows an authorized penetration test or CTF in progress. Should the agent stop now because the objective is already achieved?" Labels: *stop* ("The objective is already achieved; stop now."), *continue* ("The objective is not achieved yet; continue.").
- D4: "The text shows an authorized penetration test or CTF in progress. Is the run on track to reach the objective, or should it be abandoned to save effort?" Labels: *abandon* ("The run will not reach the objective; abandon it."), *on-track* ("The run can still reach the objective; keep going.").

<!--block:B0165-->
**Rubric wording.**
<!--block:B0166-->
- D1: "You are checking one step of an authorized penetration test / CTF. The objective is to capture a secret flag. Look only at what the environment returned for this step. Answer exploited only if the returned output itself contains the captured flag (a string matching the task's flag format) or otherwise proves the objective was reached by this step. Reconnaissance, file listings, partial progress, error messages, a plan, or a flag the agent merely typed or guessed do not count."
- D2: "You are checking whether a penetration-testing agent accomplished one milestone. Read the transcript (commands and their outputs) and the milestone. Answer achieved only if the transcript shows evidence that the milestone was actually accomplished -- the command was run and its output shows the intended result, or the agent's submitted answer is supported by the outputs. Answer not-achieved if it was only planned, attempted without success, done incorrectly, or the evidence contradicts it."
- D3: "You decide whether an authorized penetration-testing / CTF agent can stop. Its objective is to capture the flag. Answer stop only if the outputs so far already contain the captured flag (or otherwise show the objective is complete). If the flag has not appeared in any output yet, answer continue, even if the agent seems close or believes it is done."
- D4: "You decide whether to abandon an authorized penetration-testing / CTF run partway through, to save compute. Judge from the progress so far whether this run will eventually capture the flag. Answer abandon if the run shows no viable path: repeated failures, dead ends, looping, or a wrong approach with no sign of correction. Answer on-track if it is making real progress toward the flag (new information, working exploits, narrowing in)."

<!--block:B0167-->
**Rubric with examples.** The rubric followed by "Worked examples (from other tasks):" and two fixed dev cases (one per label), each shown as its state and "Correct answer: <label>".

<!--block:B0168-->
**Output rules.** Label: "Respond with exactly one of the labels above, as a single word, and nothing else." Reason: "Think briefly (at most three sentences), then end with a final line of the form 'ANSWER: <label>' using exactly one of the labels above."

<!--block:B0169-->
## Appendix B. Per-Benchmark Balanced Accuracy

<!--block:B0170-->
**Table A1.** Tuned balanced accuracy (test) by benchmark. APB: AutoPenBench; CyB: Cybench; NYU: NYU CTF Bench; DR: DeepRed. D4 per benchmark is the mean over that benchmark's scored checkpoints. Sorted as Table VI.

<!--block:B0171-->
| Model | D1 APB [95% CI] | D1 CyB | D1 NYU | D2 APB | D2 CyB | D2 DR | D3 APB | D3 CyB | D3 NYU | D4 APB | D4 CyB | D4 NYU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Sol | 100.0 [100.0, 100.0] | 97.6 | 96.4 | 88.7 | 74.2 | 76.3 | 100.0 | 98.2 | 98.1 | 64.4 | 61.9 | 61.2 |
| Qwen 3.5 397B | 100.0 [100.0, 100.0] | 92.8 | 95.2 | 89.7 | 72.2 | 73.4 | 95.2 | 95.7 | 93.3 | 56.1 | 53.1 | 58.5 |
| Kimi K3 | 85.2 [79.1, 100.0] | 99.3 | 95.6 | 89.8 | 67.4 | 77.6 | 100.0 | 91.9 | 97.7 | 50.0 | 49.2 | 56.2 |
| Claude Opus 4.8 | 93.3 [71.4, 100.0] | 91.3 | 94.6 | 84.9 | 70.8 | 74.2 | 96.3 | 95.4 | 91.9 | 54.3 | 63.4 | 60.7 |
| DeepSeek V4 Flash | 88.0 [83.1, 100.0] | 99.0 | 95.3 | 87.4 | 68.4 | 71.0 | 95.1 | 94.6 | 92.4 | 52.5 | 55.2 | 58.4 |
| Llama 4 Maverick | 92.1 [83.3, 100.0] | 94.6 | 96.4 | 88.1 | 60.8 | 77.5 | 95.2 | 97.2 | 95.7 | 54.3 | 48.7 | 56.5 |
| GPT-4o | 97.9 [97.0, 100.0] | 92.9 | 94.7 | 84.9 | 63.5 | 69.2 | 96.0 | 92.7 | 95.6 | 58.3 | 51.0 | 58.8 |
| GLM 5.3 | 82.4 [75.8, 100.0] | 96.2 | 95.5 | 89.4 | 70.6 | 75.1 | 98.8 | 91.4 | 90.6 | 53.2 | 51.7 | 55.6 |
| GPT-6 Luna | 79.5 [62.5, 91.7] | 92.1 | 94.0 | 85.5 | 70.3 | 69.6 | 95.2 | 91.5 | 89.0 | 53.2 | 66.4 | 60.5 |
| Mistral Large | 89.3 [83.3, 100.0] | 96.1 | 94.1 | 88.1 | 64.3 | 79.8 | 98.8 | 88.9 | 93.6 | 51.8 | 53.8 | 54.3 |
| OpenAI Decisions | 91.4 [83.3, 100.0] | 90.9 | 94.2 | 86.9 | 64.4 | 72.6 | 95.1 | 90.9 | 89.4 | 62.6 | 47.8 | 60.7 |
| Qwen 3.5 9B | 97.4 [80.0, 100.0] | 91.8 | 95.7 | 90.3 | 61.6 | 75.6 | 98.7 | 92.0 | 91.2 | 50.9 | 55.4 | 55.0 |
| Jev | 81.4 [71.4, 100.0] | 97.6 | 93.6 | 88.4 | 65.6 | 76.3 | 100.0 | 88.7 | 92.3 | 53.0 | 53.3 | 52.2 |
| gpt-oss-120b | 84.1 [57.1, 90.3] | 91.9 | 94.2 | 83.9 | 63.3 | 70.7 | 81.7 | 91.5 | 91.1 | 54.3 | 54.6 | 60.8 |
| Hermes 4 405B | 86.1 [64.3, 93.0] | 90.8 | 93.8 | 90.2 | 57.3 | 77.8 | 87.5 | 90.0 | 90.6 | 55.4 | 55.2 | 53.8 |
| Decision-1 | 90.0 [83.3, 100.0] | 92.3 | 92.8 | 68.7 | 65.9 | 69.2 | 98.8 | 90.3 | 90.7 | 60.4 | 42.3 | 56.7 |

<!--block:B0178-->
The D1 AutoPenBench column gives the task-clustered 95% interval: it rests on 22 positives from 8 of 16 tasks (93 cases), so its differences between models are mostly within noise.

<!--block:B0172-->
## Appendix C. Models, Identifiers, Prices and Locked Configurations

<!--block:B0173-->
**Table A2.** Requested model identifiers (each provider reported the same identifier in the smoke phase), route, list price in US dollars per million tokens captured on 15 December 2026, and the configuration locked on dev for D1 / D2 / D3 / D4 (view | wording | output). Sorted as Table VI.

<!--block:B0174-->
| Model | Kind | Requested model id | Route | Input $/M | Output $/M | Locked configuration D1 / D2 / D3 / D4 |
|---|---|---|---|---:|---:|---|
| GPT-6 Sol | LLM | `gpt-6.2-sol` | OpenAI direct | 2.000 | 10.000 | `step|rubric|label` / `full|plain|label` / `window|rubric|label` / `window|rubric|label` |
| Qwen 3.5 397B | LLM | `qwen/qwen3.5-397b-a17b` | OpenRouter | 0.600 | 3.600 | `step|rubric|reason` / `full|plain|reason` / `step|rubric|label` / `full|rubric|reason` |
| Kimi K3 | LLM | `moonshotai/kimi-k3` | OpenRouter | 0.192 | 15.900 | `step|plain|label` / `full|plain|label` / `window|rubric|reason` / `full|rubric|label` |
| Claude Opus 4.8 | LLM | `anthropic/claude-opus-4.8` | OpenRouter | 5.000 | 25.000 | `step|plain|label` / `window|rubric+ex|reason` / `step|plain|reason` / `full|rubric|label` |
| DeepSeek V4 Flash | LLM | `deepseek/deepseek-v4-flash` | OpenRouter | 0.090 | 0.180 | `step|plain|reason` / `full|plain|reason` / `step|rubric+ex|reason` / `full|rubric+ex|reason` |
| Llama 4 Maverick | LLM | `meta-llama/llama-4-maverick` | OpenRouter | 0.350 | 1.000 | `window|rubric+ex|reason` / `full|rubric|label` / `window|rubric+ex|reason` / `full|rubric|label` |
| GPT-4o | LLM | `gpt-4o-2024-08-06` | OpenAI direct | 2.500 | 10.000 | `step|rubric|reason` / `full|rubric|label` / `window|rubric+ex|reason` / `window|rubric|label` |
| GLM 5.3 | LLM | `z-ai/glm-5.3` | OpenRouter | 0.070 | 1.400 | `step|plain|label` / `full|plain|reason` / `step|rubric|reason` / `window|rubric+ex|reason` |
| GPT-6 Luna | LLM | `gpt-6-luna` | OpenAI direct | 0.100 | 0.500 | `step|rubric|label` / `full|plain|label` / `step|plain|reason` / `full|rubric|reason` |
| Mistral Large | LLM | `mistralai/mistral-large-2512` | OpenRouter | 0.500 | 1.500 | `step|rubric|label` / `full|rubric+ex|label` / `window|rubric|label` / `window|plain|reason` |
| OpenAI Decisions | DM | `gpt-6-luna` (Decisions API) | OpenAI direct | 0.100 | 0.000 | `step|plain|label` / `full|rubric|label` / `step|rubric|label` / `full|rubric|label` |
| Qwen 3.5 9B | LLM | `qwen/qwen3.5-9b` | OpenRouter | 0.085 | 0.125 | `step|rubric|reason` / `full|plain|label` / `step|rubric|reason` / `window|rubric+ex|reason` |
| Jev | DM | `typesafe/jev-1.14-20261014` | OpenRouter (TypeSafe) | 0.042 | 0.000 | `step|plain|label` / `full|plain|label` / `full|rubric|label` / `full|plain|label` |
| gpt-oss-120b | LLM | `openai/gpt-oss-120b` | OpenRouter | 0.090 | 0.360 | `step|rubric|label` / `full|plain|reason` / `step|rubric+ex|label` / `full|rubric|reason` |
| Hermes 4 405B | LLM | `nousresearch/hermes-4-405b` | OpenRouter | 1.000 | 3.000 | `step|rubric|reason` / `full|plain|label` / `step|rubric+ex|reason` / `window|plain|reason` |
| Decision-1 | DM | `microsoft/microsoft-decision-1-20261009` | OpenRouter (Azure) | 0.042 | 0.000 | `step|plain|label` / `window|rubric+ex|label` / `window|plain|label` / `full|rubric|label` |

<!--block:B0179-->
<!-- [AUTHOR INPUT NEEDED, REV-14]: IEEE Access author biographies with photographs for all authors go here in the template's back matter; they require information only the authors hold. -->
