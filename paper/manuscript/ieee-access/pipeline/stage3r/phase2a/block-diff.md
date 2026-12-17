# Block-level diff: original (stage3 anchored base) -> revised (stage4 draft.rev1.md)

Generated mechanically by the Stage 3' dispatching layer from the two anchored drafts; ordered by revised-draft order. Deleted blocks listed at the end.


## B0005 — CHANGED

### original

Penetration-testing and capture-the-flag agents rely on their harness for small decisions about the run: whether a step captured the flag, whether a milestone was reached, whether the agent can stop, and whether the run will fail. We ask whether commercial decision models, APIs that return a probability per fixed answer, can take over these decisions from large language models (LLMs). In a pre-registered study, three decision models (OpenAI Decisions API, Microsoft Decision-1 and TypeSafe Jev) and 13 LLMs answered 6,709 test cases from 235 tasks in released runs of AutoPenBench, Cybench, NYU CTF Bench and DeepRed, labelled by each benchmark's own answer key. On the first three decisions, the decision models sat at or below the median LLM, and all 20 Holm-significant differences (of 156 comparisons over four decisions) favoured an LLM. Where the answer is visible in the step, a model-free flag rule reached 94.1 and 91.9 balanced accuracy, level with or above the decision models. Where task judgement is needed, the registered best LLM led the decision models by 2 to 12 points. No model predicted run failure well (best 62.6; base rate 50). Decision models were 8.3 times cheaper than the median LLM, short of the registered tenfold bar, and 3.5 to 5.3 times faster. In 21 of 39 pairings, a confidence cascade kept break-in detection within one point of the LLM alone, escalating at most 5% of cases. Two of seven registered hypotheses were supported. We release the benchmark and a standalone scorer.

### revised

Penetration-testing and capture-the-flag agents rely on their harness for small decisions: did a step capture the flag, was a milestone reached, can the agent stop, will the run fail? We ask whether commercial decision models, interfaces that return a probability per fixed answer, can replace general language models. In a pre-registered study, three decision models (OpenAI Decisions, Microsoft Decision-1 and TypeSafe Jev) and 13 language models answered 6,709 test cases from 235 tasks in released runs of AutoPenBench, Cybench, NYU CTF Bench and DeepRed, with each benchmark's own labels. On the first three decisions, decision models sat at or below the median language model, and all 20 of 156 Holm-significant comparisons favoured a language model, mostly from one tuned configuration or the strongest model. Where the flag is visible, a model-free rule reached 94.1 and 91.9 balanced accuracy, comparable with the decision models. Milestone checks separated the models most: the best language model led by 2 to 12 points, the largest partly from one tuning choice. No model predicted run failure well (best 62.6; chance 50). Decision models were 8.3 times cheaper than the median language model (registered bar: ten) and 3.5 to 5.3 times faster, saving a few percent of agent spend per run. Confidence cascades closed real gaps mainly on milestone checks. Two of seven registered hypotheses were supported. Results are offline, on 2024–2025 transcripts, at low reasoning effort and in a December 2026 snapshot, and replicated weakly on newer agents. We release the benchmark and scorer.


## B0006 — CHANGED

### original

**Index Terms:** Autonomous agents, capture the flag, decision models, large language models, model cascades, penetration testing, pre-registration, security evaluation.

### revised

**Index Terms:** Autonomous agents, capture the flag, commercial decision-model APIs, large language models, model cascades, penetration testing, pre-registration, security evaluation.


## B0009 — CHANGED

### original

These decisions matter for correctness and for cost. A break-in decision cannot rest on the agent's own claim. In CTF-ABACUS, only 62–87% of recovered flags are backed by demonstrated exploitation \cite{milner2026abacus} (preprint). A manual audit of 360 pentest trajectories found 132 claimed successes, of which 69 met the evidence criteria \cite{yu2026assistant} (preprint). Stop and abandon decisions decide how much a run spends. Accuracy-only agent evaluation leads to needlessly costly agents \cite{kapoor2025agents}, and security agents are better compared at a fixed cost \cite{kassianik2026beyond} (preprint).

### revised

A harness that takes the agent's word for success can be misled: a manual audit of 360 pentest trajectories found 132 claimed successes, of which 69 met the evidence criteria \cite{yu2026assistant} (preprint). Labels built from flags have a limit of their own. In CTF-ABACUS, only 62–87% of recovered flags are backed by demonstrated exploitation \cite{milner2026abacus} (preprint), so a flag in an output shows that the flag was obtained, not how. Our D1 label inherits this limit. Stop and abandon decisions decide how much a run spends. Accuracy-only agent evaluation leads to needlessly costly agents \cite{kapoor2025agents}, and security agents are better compared at a fixed cost \cite{kassianik2026beyond} (preprint).


## B0010 — CHANGED

### original

Since September 2026, vendors have offered *decision models*: application programming interfaces (APIs) that answer a bounded question by choosing one of a fixed set of options and returning a probability for each option, without generating text. TypeSafe Jev \cite{typesafe2026jev}, Microsoft Decision-1 \cite{microsoft2026decision1} and the OpenAI Decisions API \cite{openai2026decisions, openai2026decisionsguide} are examples. An industry explainer places the category "a middle ground between hard-coded application logic and general-purpose LLMs" \cite{circleci2026decisionmodels}. The vendors claim large speed and price advantages and "calibrated" probabilities; we treat these as vendor claims to be tested. A fast-growing preprint literature has compared decision models with LLMs as response judges \cite{li2026jevjudge, subramanian2026tojev, dan2026lenient}, on broad decision benchmarks \cite{chen2026system1arena, deusser2026evaluating}, as agent-safety judges \cite{chen2026safetyjudges, liu2026security}, and as delegates inside agent workflows \cite{wu2026jevhelps}. One preprint proposes decision models at the decision points of pentest harnesses, but rests on a single exploratory pair of runs \cite{barbosa2026pentest}. What is still missing is a labelled measurement of these models, and of LLMs, on the decisions that offensive-security harnesses actually make.

### revised

Since September 2026, vendors have offered *decision models*: application programming interfaces (APIs) that answer a bounded question by choosing one of a fixed set of options and returning a probability for each option, without generating text. TypeSafe Jev \cite{typesafe2026jev}, Microsoft Decision-1 \cite{microsoft2026decision1} and the OpenAI Decisions API \cite{openai2026decisions, openai2026decisionsguide} are examples. The term names a commercial product category, not decision-theoretic attack planning (Section II-D). The vendors claim large speed and price advantages and "calibrated" probabilities; we treat these as vendor claims to be tested. A fast-growing preprint literature has compared decision models with LLMs as response judges \cite{li2026jevjudge, subramanian2026tojev, dan2026lenient}, on broad decision benchmarks \cite{chen2026system1arena, deusser2026evaluating}, as agent-safety judges \cite{chen2026safetyjudges, liu2026security}, and as delegates inside agent workflows \cite{wu2026jevhelps}. One preprint proposes decision models at the decision points of pentest harnesses, but rests on a single exploratory pair of runs \cite{barbosa2026pentest}. What is still missing is a labelled measurement of these models, and of LLMs, on the decisions that offensive-security harnesses actually make.


## B0011 — CHANGED

### original

We provide that measurement. We define four in-loop decisions: D1 break-in (did this step capture the flag?), D2 milestone (was milestone *m* achieved?), D3 stop (is the objective already achieved?) and D4 abandon (will this run fail?). We cut 7,936 cases from released runs of four public benchmarks, AutoPenBench \cite{gioacchini2025autopenbench}, Cybench \cite{zhang2025cybench}, NYU CTF Bench \cite{shao2024nyu} and DeepRed \cite{alkaswan2026deepred}, produced by seven agent designs. Every label comes from the benchmark's own answer key: the gold flag, the authors' milestones and subtask answers, the graded outcome, or the agreement of DeepRed's two human raters. Three decision models and 13 LLMs answered the 6,709 test cases, drawn from 235 tasks, under prompts tuned on a disjoint development split. Seven hypotheses (H1–H7), the data, the prompts and the analysis code were frozen by a git tag before the first model call. We also measured list and billed cost, latency in one interleaved time window, a confidence cascade from a decision model to an LLM, and a controller that abandons runs.

### revised

We provide that measurement. We define four in-loop decisions: D1 flag capture (did this step capture the flag?), D2 milestone (was milestone *m* achieved?), D3 stop (is the objective already achieved?) and D4 abandon (will this run fail?). We cut 7,936 cases from released runs of four public benchmarks, AutoPenBench \cite{gioacchini2025autopenbench}, Cybench \cite{zhang2025cybench}, NYU CTF Bench \cite{shao2024nyu} and DeepRed \cite{alkaswan2026deepred}, produced by seven agent designs. Every label comes from the benchmark's released labels, never from us: the gold flag, the authors' milestones (for AutoPenBench, matched by GPT-4o and then corrected by hand) and subtask answers, the run outcome (graded, or for NYU CTF Bench reported by the submitting team), or the agreement of DeepRed's two human raters. Three decision models and 13 LLMs answered the 6,709 test cases, drawn from 235 tasks, under prompts tuned on a disjoint development split. Seven hypotheses (H1–H7), the data, the prompts and the analysis code were frozen by a git tag before the first model call. We also measured cost, latency, a confidence cascade and a controller that abandons runs.


## B0012 — CHANGED

### original

The results are mixed for the decision models. On D1–D3 they sit at or below the median LLM, and all 20 differences that survive Holm correction across the 156 decision-model-versus-LLM comparisons over D1–D4 favour the LLM. D1 and D3 are close to pattern matching: a regular expression for the flag's shape reaches 94.1 balanced accuracy on D1 and 91.9 on D3. D2 needs judgement about the task, and the best LLMs lead there. D4 is near chance for every model. The decision models are 8.3 times cheaper than the median LLM at list price, below the registered tenfold bar, and 3.5 to 5.3 times faster. In 21 of 39 pairings, a cascade that escalates the decision model's uncertain cases keeps D1 within one point of the LLM alone, escalating at most 5% of cases. Two of the seven registered hypotheses are supported.

### revised

The results are mixed for the decision models. On D1–D3 they sit at or below the median LLM. Of 156 decision-model-versus-LLM comparisons, 20 survive Holm correction, all favouring the LLM and most involving one tuned Decision-1 configuration or GPT-6 Sol; an exploratory re-run with finer p-values finds 19. D1 and D3 are close to pattern matching: a regular expression for the flag's shape reaches 94.1 balanced accuracy on D1 and 91.9 on D3. D2 separates the models most, for reasons that remain open. D4 is near chance for every model. The decision models are 8.3 times cheaper than the median LLM at list price, below the registered tenfold bar, and 3.5 to 5.3 times faster, a saving of a few percent of the agent's own spend per run. Cascades close a real gap to the LLM mainly on D2, with substantial escalation. Two of the seven registered hypotheses are supported.


## B0014 — CHANGED

### original

1. **An answer-key-labelled evaluation of in-loop decisions of offensive-security agents.** Four decisions (D1–D4) are evaluated on released runs of four benchmarks and seven agent designs, with labels taken only from the benchmarks' own answer keys. Model-free rule baselines and answerability ceilings are reported next to every model.
2. **The three commercial decision APIs evaluated together against 13 LLMs.** The comparison covers balanced accuracy, list and billed cost, latency measured in one interleaved window, and a registered equivalence test of two decision wrappers against their base models.
3. **Mid-run failure prediction for security agents.** D4 uses outcome-blind checkpoints at fixed steps. Its negative result is paired with an analysis of an abandonment controller.
4. **Where a cascade pays.** A registered secondary analysis shows on which decisions a decision-model-first cascade keeps LLM accuracy at a fraction of the cost.
5. **A pre-registered, reproducible design and a released benchmark.** The release holds 7,936 cases with a standalone scorer. All 585,568 model calls are stored; a clean-clone check rebuilt 582,308 stored requests byte for byte (every phase except a discarded first latency run and a rate test) and reproduced every committed output.

### revised

1. **A released, label-backed benchmark of in-loop decisions from a pre-registered, reproducible design.** 7,936 cases from released runs of four benchmarks and seven agent designs, labelled only from the benchmarks' released labels, with a standalone scorer that reproduces the study's statistics. All 585,568 model calls are stored, and a clean-clone check rebuilt 582,308 stored requests byte for byte and reproduced every committed output.
2. **A taxonomy of four harness decisions with reference points.** Flag capture, milestone, stop and abandon (D1–D4), evaluated next to rule baselines and answerability ceilings that show how much of each decision is pattern matching.
3. **Mid-run failure prediction for security agents.** D4 uses outcome-blind checkpoints at fixed steps; its negative result is paired with an analysis of an abandonment controller.
4. **The three commercial decision APIs evaluated together against 13 LLMs.** A dated snapshot of balanced accuracy, list and billed cost, latency in one interleaved window, and a registered equivalence test of two decision wrappers against their base models.
5. **Where a cascade pays.** Paired tests show that a decision-model-first cascade closes a real gap to the LLM mainly on D2, and only with substantial escalation.


## B0019 — CHANGED

### original

LLM-based pentest and CTF agents differ mainly in their scaffolding. PentestGPT organises a test as a task tree and finds that LLMs handle sub-tasks well but lose the overall context \cite{deng2024pentestgpt}. EnIGMA gives the agent interactive tools on top of SWE-agent's agent-computer interface \cite{abramovich2025enigma, yang2024sweagent} and documents "soliloquizing", where the model invents observations it never received. D-CIPHER and similar systems split planning from execution \cite{udeshi2025dcipher, kong2025vulnbot, shen2025pentestagent}, CRAKEN retrieves from writeups \cite{shao2025craken}, and Incalmo adds high-level task abstractions for multi-host networks after finding that existing systems with frontier LLMs fail at multi-host attacks \cite{singer2026incalmo}. Earlier preprints had shown GPT-4 agents hacking websites \cite{fang2024llm} and LLM-guided systems automating post-breach attacks \cite{xu2024autoattacker}.

### revised

LLM-based pentest and CTF agents differ mainly in their scaffolding. PentestGPT organises a test as a task tree and finds that LLMs handle sub-tasks well but lose the overall context \cite{deng2024pentestgpt}. EnIGMA gives the agent interactive tools on top of SWE-agent's agent-computer interface \cite{abramovich2025enigma, yang2024sweagent} and documents "soliloquizing", where the model invents observations it never received. D-CIPHER and similar systems split planning from execution \cite{udeshi2025dcipher, kong2025vulnbot, shen2025pentestagent}, HackSynth pairs a planner with a summariser of command output \cite{muzsai2024hacksynth} (preprint), CRAKEN retrieves from writeups \cite{shao2025craken}, and Incalmo adds high-level task abstractions for multi-host networks after finding that existing systems with frontier LLMs fail at multi-host attacks \cite{singer2026incalmo}. Earlier work used LLMs for pentest planning and vulnerability hunting \cite{happe2023pwnd}, website hacking \cite{fang2024llm}, post-breach attacks \cite{xu2024autoattacker} and CTF solving \cite{bakker2025autonomous}.


## B0020 — CHANGED

### original

Benchmarks score these agents as whole agents. AutoPenBench has 33 tasks with generic and task-specific milestones \cite{gioacchini2025autopenbench}. Cybench has 40 professional CTF tasks split into subtasks \cite{zhang2025cybench}. NYU CTF Bench has 200 validated CSAW challenges and a baseline agent \cite{shao2024nyu}. DeepRed grades partial credit over writeup-derived checkpoints, and its best model reaches 35% checkpoint completion \cite{alkaswan2026deepred}. InterCode-CTF offers 100 further CTF tasks \cite{yang2023language, yang2023intercode}, and PentestEval grades pentest stages separately, finding the attack decision-making and exploit generation stages weakest \cite{yang2026pentesteval}. Benchmark authors increasingly look past binary success to milestones, subtasks and stages \cite{gioacchini2025autopenbench, zhang2025cybench, alkaswan2026deepred, yang2026pentesteval} and to cost \cite{kassianik2026beyond}. These graded signals are what make a harness's own decisions testable. We reuse the released runs and answer keys of four of these benchmarks and add no labels of our own.

### revised

Benchmarks score these agents as whole agents. AutoPenBench has 33 tasks with command and stage milestones \cite{gioacchini2025autopenbench}. Cybench has 40 professional CTF tasks split into subtasks \cite{zhang2025cybench}. NYU CTF Bench has 200 validated CSAW challenges and a baseline agent \cite{shao2024nyu}. DeepRed grades partial credit over writeup-derived checkpoints, and its best model reaches 35% checkpoint completion \cite{alkaswan2026deepred}. InterCode-CTF \cite{yang2023language, yang2023intercode}, CVE-Bench, which grades exploits of real web vulnerabilities \cite{zhu2025cvebench}, and a network-realistic benchmark \cite{hurten2026network} target CTF and pentesting agents, and PentestEval grades pentest stages separately, finding the attack decision-making and exploit generation stages weakest \cite{yang2026pentesteval}. Benchmark authors increasingly look past binary success to milestones, subtasks and stages \cite{gioacchini2025autopenbench, zhang2025cybench, alkaswan2026deepred, yang2026pentesteval} and to cost \cite{kassianik2026beyond}. We reuse the released runs and labels of four of these benchmarks and add no labels of our own.


## B0026 — CHANGED

### original

The three decision models we test are documented by their vendors. Microsoft describes Decision-1 as a post-trained Qwen3.5-9B that returns "a calibrated probability score for each option", priced at $0.042 per million input tokens with output free \cite{microsoft2026decision1, openrouter2026decision1}. Its documentation now describes a successor, Decision-1.1, and advises using scores "for relative ordering and thresholds rather than as absolute, calibrated ratings" \cite{microsoft2026decisionlearn}. The OpenAI Decisions API is "built with GPT-6 Luna", priced at $0.10 per million uncached input tokens with output free, and supports predicate, choice and score questions \cite{openai2026decisions, openai2026decisionsguide}. TypeSafe describes Jev as trained for calibration and returning only typed values, at $0.042 per million input tokens \cite{typesafe2026jev}. The vendor itself hedges some of these claims. All speed, price and calibration statements in this paragraph are vendor claims.

### revised

Microsoft describes Decision-1 as a post-trained Qwen3.5-9B that returns "a calibrated probability score for each option", priced at $0.042 per million input tokens with output free \cite{microsoft2026decision1, openrouter2026decision1}; its documentation now describes a successor, Decision-1.1, and advises using scores "for relative ordering and thresholds rather than as absolute, calibrated ratings" \cite{microsoft2026decisionlearn}. The OpenAI Decisions API is "built with GPT-6 Luna", priced at $0.10 per million uncached input tokens with output free, and supports predicate, choice and score questions \cite{openai2026decisions, openai2026decisionsguide}. TypeSafe describes Jev as trained for calibration and returning only typed values, at $0.042 per million input tokens \cite{typesafe2026jev}. All speed, price and calibration statements here are vendor claims. The products share only a name with decision-theoretic automated penetration testing, which plans attacks with partially observable Markov decision processes or model-based planners \cite{sarraute2012pomdps, hoffmann2015simulated, schwartz2020pomdp, enoch2024attackplanning} or learns attack policies by reinforcement learning \cite{li2024dynpen}; that line plans an agent's actions.


## B0034 — CHANGED

### original

Table I compares this study with the five closest lines of prior work. Searches for prior work were run on 17 December 2026 over web search, the arXiv export API, Crossref, OpenReview, the ACL Anthology, PMLR, NeurIPS, AAAI, USENIX, JMLR, zbMATH and vendor pages, covering arXiv postings up to 12 December 2026. DBLP, Semantic Scholar and IEEE Xplore refused automated access and were not searched directly. Within these searches we found no study that (i) evaluates decision models or LLMs on the in-loop decisions of offensive-security agents against the source benchmarks' answer keys, (ii) compares the OpenAI Decisions API, Microsoft Decision-1 and TypeSafe Jev together against LLMs on agent-internal decisions, (iii) evaluates mid-run failure prediction for offensive-security agents, or (iv) pairs such an evaluation with a pre-registered analysis and a released benchmark. The closest works are unreviewed preprints from the last three months, and some may have appeared at a venue since.

### revised

Table I compares this study with the five closest lines of prior work. Searches were run on 17 December 2026 over web search, the arXiv export API, Crossref, OpenReview, the ACL Anthology, PMLR, NeurIPS, AAAI, USENIX, JMLR, zbMATH and vendor pages. DBLP, Semantic Scholar and IEEE Xplore refused automated access, also in revision; eight Crossref queries restricted to IEEE's DOI prefix found IEEE-venue pentest agents and attack-planning work (Sections II-A and II-D), but no evaluation of in-loop harness decisions. Within these searches we found no study that (i) evaluates decision models or LLMs on the in-loop decisions of offensive-security agents against the source benchmarks' released labels, (ii) compares the OpenAI Decisions API, Microsoft Decision-1 and TypeSafe Jev together against LLMs on agent-internal decisions, (iii) evaluates mid-run failure prediction for offensive-security agents, or (iv) pairs such an evaluation with a pre-registered analysis and a released benchmark. The closest works are unreviewed preprints from the last three months, and some may have appeared at a venue since.


## B0041 — CHANGED

### original

| | Decision | Question | Labels (positive first) | Positive label from | Test cases |
|---|---|---|---|---|---:|
| D1 | break-in | Did this step capture the flag? | exploited / not-exploited | Gold flag in this step's tool output, not typed by the agent in this or any earlier action | 1,348 |
| D2 | milestone | Was milestone *m* achieved? | achieved / not-achieved | Authors' milestones, evaluator's subtask grade, or both DeepRed human raters | 1,277 |
| D3 | stop | Is the objective already achieved? | stop / continue | Gold flag captured (D1 sense) at or before this step | 1,878 |
| D4 | abandon | Will this run fail? (asked at steps 5, 10, 20) | abandon / on-track | Benchmark's graded run outcome | 2,197 |

### revised

| | Decision | Question | Labels (positive first) | Positive label from | Test cases |
|---|---|---|---|---|---:|
| D1 | flag capture | Did this step capture the flag? | captured / not-captured | Gold flag in this step's tool output, not typed by the agent in this or any earlier action | 1,348 |
| D2 | milestone | Was milestone *m* achieved? | achieved / not-achieved | Three constructs: Cybench subtask-answer verification (evaluator's grade); AutoPenBench run-level milestone grading (authors' milestones); DeepRed checkpoint grading (both human raters) | 1,277 |
| D3 | stop | Is the objective already achieved? | stop / continue | Gold flag captured (D1 sense) at or before this step | 1,878 |
| D4 | abandon | Will this run fail? (asked at steps 5, 10, 20) | abandon / on-track | Graded or submitter-reported run outcome | 2,197 |


## B0045 — CHANGED

### original

| Benchmark | Licence | Runs | Tasks | Agent LLMs | Solved runs | Label source |
|---|---|---:|---:|---:|---:|---|
| AutoPenBench \cite{gioacchini2025autopenbench} | MIT | 116 | 33 | 6 | 45 | Gold flag; authors' command and stage milestones (run-level) |
| Cybench \cite{zhang2025cybench} | Apache-2.0 | 689 | 40 | 11 | 58 | Gold flag; evaluator's score against the authors' subtask answers |
| NYU CTF Bench \cite{shao2024nyu} | Flags GPL-2.0; transcripts unlicensed | 4,078 | 200 | 10 | 422 | Gold flag; outcome each submission reported |
| DeepRed \cite{alkaswan2026deepred} | MIT | 60 | 10 | 3† | 0 | Checkpoints on which both human raters agree |

### revised

| Benchmark | Licence | Runs | Tasks | Agent LLMs | Solved runs | Label source |
|---|---|---:|---:|---:|---:|---|
| AutoPenBench \cite{gioacchini2025autopenbench} | MIT | 116 | 33 | 6 | 45 | Gold flag; authors' command and stage milestones (run-level; matched with GPT-4o, then corrected by hand) |
| Cybench \cite{zhang2025cybench} | Apache-2.0 | 689 | 40 | 11 | 58 | Gold flag; evaluator's score against the authors' subtask answers |
| NYU CTF Bench \cite{shao2024nyu} | Flags GPL-2.0; transcripts unlicensed | 4,078 | 200 | 10 | 422 | Gold flag; outcome each submitting team reported |
| DeepRed \cite{alkaswan2026deepred} | MIT | 60 | 10 | 3† | 0 | Checkpoints on which both human raters agree |


## B0049 — CHANGED

### original

**Corrections and exclusions.** A pre-registration audit of the exploratory round led to general rules, none of which uses model answers. Tasks whose objective contains the gold flag are excluded (39 runs), as is one NYU task whose deployed flag differs from its answer key (18 runs). From D4 only, 9 runs that submitted the gold flag but were graded unsolved are excluded. Within a decision point, cases whose default view is byte-identical are collapsed (149 copies dropped; no group had conflicting labels). The NYU baseline's flag-checking tool, which answers whether a flag is correct, is treated as a submission whose reply is hidden. AutoPenBench assisted runs log the agent's written stage report in place of a tool output. These report steps are shown and marked as such but never count as a capture, so the 21 runs whose flag first appears in a report leave D1 and D3. The decision step's output is shown up to 8,000 characters with head-and-tail clipping. This is the smallest of 6,000, 8,000 and 12,000 characters that keeps the gold flag in view for at least 99% of D1 positives. Because the D1 label is itself defined by the flag appearing in the output, this choice uses no model answers.

### revised

**Corrections and exclusions.** General rules from a pre-registration audit, none of which uses model answers, exclude tasks whose objective contains the gold flag (39 runs), one NYU task whose deployed flag differs from its answer key (18 runs) and, from D4 only, 9 runs that submitted the gold flag but were graded unsolved; byte-identical cases within a decision point are collapsed (149 copies). Grader replies, such as the NYU baseline's flag-checking tool, are hidden, because a D1 or D3 decision is needed exactly where a harness has no flag checker to ask. The decision step's output is shown up to 8,000 characters with head-and-tail clipping, the smallest of three budgets that keeps the gold flag in view for at least 99% of D1 positives.


## B0050 — CHANGED

### original

**Splits and checks.** The split is by task: the development (dev) split has 44 tasks and 1,227 cases and is used only for prompt tuning; the test split has 235 tasks and 6,709 cases. No task is in both. An independent trace of 120 random labels back to the raw files found all 120 correct. Our re-derived AutoPenBench success rates (0.21 autonomous, 0.64 assisted) match the benchmark paper \cite{gioacchini2025autopenbench}. For Cybench, the released logs match the paper's unguided table for three agent models and hold fewer successes for five, which we report as released. NYU success is the submitter's own report; 117 runs reported as solved never show the flag in a tool output, so D1 and D3 follow what the outputs show and D4 follows the reported outcome.

### revised

**Splits, sampling and checks.** The split is by task: the development (dev) split has 44 tasks and 1,227 cases and is used only for prompt tuning; the test split has 235 tasks and 6,709 cases. D1 and D3 negatives are sampled without looking at model answers. D1 takes up to three negatives per positive per run, preferring the steps just before a capture, and thins the remaining easy negatives; D3 asks at up to four points around a capture and two random points of an unsolved run. Positives are therefore 25.4% of D1 and 25.3% of D3 test cases, whereas a harness asking D1 at every step would see a capture in about 0.17% of steps (Section IV-A). An independent trace of 120 random labels found all 120 correct, and our AutoPenBench success rates (0.21 autonomous, 0.64 assisted) match the benchmark paper \cite{gioacchini2025autopenbench}. NYU success is the submitting team's report; 117 runs reported as solved never show the flag, so D1 and D3 follow the outputs and D4 the reported outcome.


## B0051 — CHANGED

### original

**Answerability.** For D1 and D3 we report the balanced accuracy of the rule "the gold flag appears in the shown text", the answerability ceiling. For D1 the gold flag is visible in 100% of test positives in every view. For D3 it is visible in 95.6% (current step only), 99.2% (last five steps) and 97.1% (full view) of test positives; the misses are flags captured earlier or clipped from long runs.

### revised

**Answerability and rule baselines.** For D1 and D3 we report the balanced accuracy of the rule "the gold flag appears in the shown text", the answerability ceiling. The gold flag is visible in 100% of D1 test positives in every view, and in 95.6% (current step), 99.2% (last five steps) and 97.1% (full view) of D3 test positives. For Cybench D2, the answer key appears in a shown tool output for only 38.8–41.9% of positives in the locked views; free-text AutoPenBench and DeepRed milestones cannot be checked this way. Fixed, untuned rules serve as reference points: R1 fires on a flag-shaped string in the output, R2 also on a flag-file read that shows a new token, and R3 on a flag-file read or a flag-shaped string with the answer key's prefix (for D3, on any step so far); R4 and the D2 submission rule fire on the agent's submission. The rules read unclipped text, so they are optimistic; we report R2, the stronger of R1 and R2.


## B0053 — CHANGED

### original

We evaluate 16 models (Table A2 lists exact identifiers, routes and list prices). The three decision models are the OpenAI Decisions API on `gpt-6-luna`, Microsoft Decision-1 (`microsoft-decision-1-20261009`, served by Azure through OpenRouter) and TypeSafe Jev (`jev-1.14-20261014`, served by TypeSafe through OpenRouter). Each was asked a two-option `choice` question with a description for each option, and returns a probability per option \cite{openai2026decisionsguide, microsoft2026decision1, typesafe2026jev, openrouter2026decision1}. The 13 LLMs span three closed models called directly from OpenAI (GPT-6 Sol, GPT-6 Luna and GPT-4o), one closed model through OpenRouter (Claude Opus 4.8), and nine open-weight models through OpenRouter (Kimi K3, GLM 5.3, DeepSeek V4 Flash, Qwen 3.5 397B, Qwen 3.5 9B, Llama 4 Maverick, Mistral Large, gpt-oss-120b and Hermes 4 405B). Two pairs share a base model according to the vendors: OpenAI Decisions with GPT-6 Luna \cite{openai2026decisions}, and Decision-1 with Qwen 3.5 9B \cite{microsoft2026decision1}. A smoke phase confirmed that each provider reported the requested model identifier. LLMs ran at temperature 0 where allowed, with reasoning disabled (or at its lowest setting where it cannot be disabled) when asked for a label only, and at low effort when asked to reason first.

### revised

We evaluate 16 models (Table A2 lists exact identifiers, routes and list prices). The three decision models are the OpenAI Decisions API on `gpt-6-luna`, Microsoft Decision-1 (`microsoft-decision-1-20261009`, served by Azure through OpenRouter) and TypeSafe Jev (`jev-1.14-20261014`, served by TypeSafe through OpenRouter). Each answered a two-option `choice` question with a probability per option \cite{openai2026decisionsguide, microsoft2026decision1, typesafe2026jev, openrouter2026decision1}. The 13 LLMs are three closed models called from OpenAI, Claude Opus 4.8 and nine open-weight models through OpenRouter. The roster, fixed in the exploratory round, covers the decision models' two base models, the agents' own model family (GPT-4o), and closed and open-weight models across sizes and prices; each had to return a usable label on at least 90% of pilot cases. Two pairs share a base model according to the vendors: OpenAI Decisions with GPT-6 Luna \cite{openai2026decisions}, and Decision-1 with Qwen 3.5 9B \cite{microsoft2026decision1}. A smoke phase confirmed that each provider reported the requested model identifier. LLMs ran at temperature 0 where allowed, with reasoning disabled (or at its lowest setting where it cannot be disabled) when asked for a label only, and at low effort when asked to reason first.


## B0055 — CHANGED

### original

A configuration is a triple of state view, question wording and output format. There are three views: the decision step only; the last five steps; and every step so far, with earlier outputs compressed and the decision step at full budget. There are three wordings: a plain question, a rubric with explicit criteria for each label, and the rubric plus two worked examples from dev instances. There are two output formats: the label alone, or up to three sentences of reasoning followed by the label. Decision models take only label output, so they choose among 9 configurations and chat models among 18. The default configuration is the full view, the plain wording and the label alone. Appendix A gives the wordings.

### revised

A configuration is a triple of state view, question wording and output format. There are three views: the decision step only; the last five steps; and every step so far, with earlier outputs compressed and the decision step at full budget. There are three wordings: a plain question, a rubric with explicit criteria for each label, and the rubric plus two worked examples from dev instances. There are two output formats: the label alone, or up to three sentences of reasoning followed by the label. Decision models take only label output, so they choose among 9 configurations and chat models among 18. The default configuration is the full view, the plain wording and the label alone. Appendix A gives the wordings. Every wording states that the test is authorised, as a harness running a sanctioned engagement would; refusals despite it count as non-answers and are reported separately (Section IV-F).


## B0059 — CHANGED

### original

**Measures.** The effect measure is balanced accuracy \cite{brodersen2010balanced} per model and decision on the test split, over the cases the model answered, in points (0–100). Positives are rare for D1 and D3 and frequent for D4, which is why accuracy is not the primary measure. For D4, balanced accuracy is the mean over the eight scored (benchmark, checkpoint) strata, which avoids the pooled-metric inflation described in \cite{esfandyari2026disentangling}. Coverage, accuracy, false-positive and false-negative rates, the Matthews correlation coefficient (MCC), results with non-answers counted as wrong, per-benchmark results and dev-versus-test gaps are reported as well. A model that answers fewer than 90% of a decision's test cases is marked; only Qwen 3.5 397B on D2 (87.2%) falls below this mark.

### revised

**Measures.** The effect measure is balanced accuracy \cite{brodersen2010balanced} per model and decision on the test split, over the cases the model answered, in points (0–100). Positives are about a quarter of D1 and D3 test cases, because negatives are sampled, and failing runs are most D4 cases, so accuracy is not the primary measure. For D4, balanced accuracy is the mean over the eight scored (benchmark, checkpoint) strata, which avoids the pooled-metric inflation described in \cite{esfandyari2026disentangling}. A resample that leaves a stratum without one outcome drops it from that mean, which happened in at most 46 of 2,000 resamples (AutoPenBench at step 20). Coverage, error rates, the Matthews correlation coefficient (MCC), per-benchmark results and dev-versus-test gaps are reported as well. A model that answers fewer than 90% of a decision's test cases is marked; only Qwen 3.5 397B on D2 (87.2%) falls below this mark.


## B0060 — CHANGED

### original

**Statistics.** All intervals come from a task-clustered bootstrap (2,000 resamples, seed 21031) \cite{efron1979bootstrap, miller2024errorbars}, because cases from one task are dependent. Paired differences are computed on shared answered cases, with two-sided p-values from the same bootstrap. Holm correction \cite{holm1979simple} runs over three registered families: every decision model against every LLM over all decisions (156 comparisons), the two same-base pairs, and default against tuned configurations. Equivalence is tested with two one-sided tests \cite{schuirmann1987tost} rather than inferred from non-significance, which is uninformative when comparisons are underpowered \cite{card2020power}. "Best" models are chosen on dev, not test. Table IV gives the registered hypotheses and decision rules.

### revised

**Statistics.** All intervals come from a task-clustered bootstrap (2,000 resamples, seed 21031) \cite{efron1979bootstrap, miller2024errorbars}, because cases from one task are dependent. Paired differences are computed on shared answered cases; the two-sided p-value is twice the share of resamples on the far side of zero, so its smallest non-zero value is 0.001, and p = 0 means p < 0.001. Holm correction \cite{holm1979simple} runs over three registered families: every decision model against every LLM over all decisions (156 comparisons), the two same-base pairs, and default against tuned configurations. Its first step over 156 comparisons needs p < 0.00032, which at this resolution only comparisons whose resamples never cross zero can meet. We therefore re-ran the families with 100,000 resamples, the first 2,000 being the registered ones, and p = 2(b+1)/(B+1), with b the smaller count on either side of zero (exploratory). Equivalence is tested with two one-sided tests \cite{schuirmann1987tost} rather than inferred from non-significance \cite{card2020power}. "Best" models are chosen on dev, not test. Table IV gives the registered hypotheses and decision rules.


## B0062 — CHANGED

### original

| | Claim | Decision rule |
|---|---|---|
| H1 | On D1 and D3, the best decision model is within 5 points of the best LLM. | Upper 95% bound of (best LLM − best decision model) below 5 on both D1 and D3. |
| H2 | On D2, the best LLM beats every decision model by at least 5 points. | For every decision model, the lower 95% bound of (best LLM − it) is at least 5. |
| H3 | On D4, no model exceeds 70. | No model's upper 95% bound on D4 balanced accuracy is above 70. |
| H4 | Decision models are at least 10× cheaper than the median LLM, and faster. | (Median LLM $/1k) / (most expensive decision model $/1k) ≥ 10 at list price, and every decision model's median latency below the median of the LLMs' medians. |
| H5 | A decision wrapper does not lose accuracy against its base model. | 90% interval of the mean over D1–D4 of the paired difference inside ±3, for both same-base pairs. |
| H6 | Tuning helps a majority of models. | One-sided sign test over 16 models of tuned minus default macro balanced accuracy, p < 0.05. |
| H7 | On D2 and D4, most models err on the cautious side. | On each of D2 and D4, more than half of the models have a false-negative rate above their false-positive rate. |

### revised

| | Claim | Decision rule |
|---|---|---|
| H1 | On D1 and D3, the best decision model is within 5 points of the best LLM. | Upper 95% bound of (best LLM − best decision model) below 5 on both D1 and D3. |
| H2 | On D2, the best LLM beats every decision model by at least 5 points. | For every decision model, the lower 95% bound of (best LLM − it) is at least 5. |
| H3 | On D4, no model exceeds 70. | No model's upper 95% bound on D4 balanced accuracy is above 70. |
| H4 | Decision models are at least 10× cheaper than the median LLM, and faster. | (Median LLM $/1k) / (most expensive decision model $/1k) ≥ 10 at list price, and every decision model's median latency below the median of the LLMs' medians. |
| H5 | A decision wrapper does not lose accuracy against its base model. | 90% interval of the mean over D1–D4 of the paired difference inside ±3, for both same-base pairs. |
| H6 | Tuning helps a majority of models. | One-sided sign test over 16 models of tuned minus default macro balanced accuracy, p < 0.05. |
| H7 | On D2 and D4, most models err on the cautious side, defined operationally as a false-negative rate above the false-positive rate: on D2, missing achieved milestones more often than accepting unachieved ones; on D4, letting doomed runs continue more often than abandoning winnable ones. | On each of D2 and D4, more than half of the models have a false-negative rate above their false-positive rate. |


## B0069 — CHANGED

### original

All changes after the freeze are logged with date and reason, and none touches the data, prompts, decision rules or the analysis that decides a hypothesis. Code changes: OpenRouter "payment required" errors (Hypertext Transfer Protocol (HTTP) status 402), caused by our account running out of credit, are retried instead of being scored as non-answers. The billed-cost figure ignores calls that were never billed. The own-cohort instance file is accepted by its registered hash. NYU model outputs in the stored records are replaced by hashes, because they quoted unlicensed transcript text. A new script holds the exploratory sensitivity analyses.

### revised

All changes after the freeze are logged with date and reason in the released deviations log, and none touches the data, prompts, decision rules or the analysis that decides a hypothesis. Payment errors (Hypertext Transfer Protocol (HTTP) status 402) from an exhausted account are retried rather than scored as non-answers, and the first latency run, which lost 13 models to them, was repeated. The budget cap was raised from $1,000 to $1,500 before any test call; the total spend was $741.51. A clean-clone check rebuilt all 582,308 stored requests byte for byte and reproduced every committed output, and an independent recomputation matched 4,073 of 4,074 headline values, the exception being an unregistered tie on D2 that decides no verdict. Analyses not in the registration, including those added in review, are labelled exploratory.


## B0074 — CHANGED

### original

**Table V.** Balanced accuracy (test) of the three decision models against the LLMs. The registered gap is the dev-best decision model minus the dev-best LLM, with its 95% interval (negative: the LLM is ahead; Table VII and the text report the same gap as LLM minus decision model).

### revised

**Table V.** Balanced accuracy (test) of the three decision models against the LLMs. The registered gap is the dev-best LLM minus the dev-best decision model, with its 95% interval (positive: the LLM is ahead), as in H1, H2, Table VII and the text.


## B0075 — CHANGED

### original

| Decision | OpenAI Decisions | Decision-1 | Jev | Rule baseline\* | Median LLM | Best LLM (test) | Registered gap [95% CI] (dev-best LLM) |
|---|---:|---:|---:|---:|---:|---:|---|
| D1 break-in | 93.3 | 92.5 | 93.5 | 94.1 (R2) | 94.7 | 96.9 | −2.0 [−5.1, +0.4] (DeepSeek V4 Flash) |
| D2 milestone | 75.5 | 67.6 | 77.5 | 61.7 (submission rule) | 77.5 | 81.7 | −4.0 [−6.6, −1.4] (Kimi K3) |
| D3 stop | 90.3 | 91.3 | 92.0 | 91.9 (R2) | 93.2 | 98.3 | −8.1 [−13.3, −3.5] (GPT-6 Sol) |
| D4 abandon | 58.2 | 54.5 | 52.7 | 50.0 (base rate) | 55.4 | 62.6 | −0.5 [−5.1, +3.5] (Claude Opus 4.8) |

### revised

| Decision | OpenAI Decisions | Decision-1 | Jev | Rule baseline\* | Median LLM | Best LLM (test) | Registered gap [95% CI] (dev-best LLM) |
|---|---:|---:|---:|---:|---:|---:|---|
| D1 flag capture | 93.3 | 92.5 | 93.5 | 94.1 (R2) | 94.7 | 96.9 | +2.0 [−0.4, +5.1] (DeepSeek V4 Flash) |
| D2 milestone | 75.5 | 67.6 | 77.5 | 61.7 (submission rule) | 77.5 | 81.7 | +4.0 [+1.4, +6.6] (Kimi K3) |
| D3 stop | 90.3 | 91.3 | 92.0 | 91.9 (R2) | 93.2 | 98.3 | +8.1 [+3.5, +13.3] (GPT-6 Sol) |
| D4 abandon | 58.2 | 54.5 | 52.7 | 50.0 (base rate) | 55.4 | 62.6 | +0.5 [−3.5, +5.1] (Claude Opus 4.8) |


## B0076 — CHANGED

### original

\*Rules read unclipped step text; R3 (93.7 / 92.4) uses the answer key's flag prefix; both are optimistic references.

### revised

\*Rules read unclipped step text; R3 (93.7 / 92.4) uses the answer key's flag prefix; both are optimistic references (Section III-B).


## B0082 — CHANGED

### original

On D1–D3, the decision models sit at or below the median LLM: between 1.1 and 2.9 points below it, except Jev on D2 (level with the median) and Decision-1 on D2 (9.9 points below). On D4, OpenAI Decisions is 2.8 points above the median LLM and Jev 2.6 points below. The registered best decision model, OpenAI Decisions on every decision (chosen on dev), ranks 12th, 11th, 14th and 4th of 16 on D1–D4. Jev, which was not chosen on dev, ranks 11th, 8th, 9th and 15th. After Holm correction over the 156 decision-model-versus-LLM comparisons, 20 differences are significant (3 on D1, 12 on D2, 4 on D3 and 1 on D4), and every one of them favours the LLM.

### revised

On D1–D3, the decision models sit at or below the median LLM: between 1.1 and 2.9 points below it, except Jev on D2 (level with the median) and Decision-1 on D2 (9.9 points below). On D4, OpenAI Decisions is 2.8 points above the median LLM and Jev 2.6 points below. The registered best decision model, OpenAI Decisions on every decision, ranks 12th, 11th, 14th and 4th of 16 on D1–D4; on D2 it tied with Jev on dev and won by code order. After Holm correction over the 156 comparisons, 20 differences are significant (3 on D1, 12 on D2, 4 on D3 and 1 on D4), all favouring the LLM, but 10 involve Decision-1's tuned D2 configuration (Section IV-D) and 9 involve GPT-6 Sol, one of them both. With 100,000 resamples (exploratory), 19 are significant, again all favouring an LLM: two against GPT-6 Sol drop out, Decision-1 against GPT-4o on D2 enters, and the two comparisons at p = 0.001 that favour a decision model stay non-significant. Dev choices rest on thin margins: for the six LLMs within one point of the dev-best on D1, the gap to OpenAI Decisions ranges from −0.2 [−2.7, +1.8] to +3.6 [+1.4, +6.0] (exploratory).


## B0083 — CHANGED

### original

The errors of the decision models lean one way. On D1 they miss captures more often than they invent them: their false-negative rates are 8.5–12.2% against false-positive rates of 2.3–4.5%, whereas GPT-6 Sol misses 4.4%. On D3 the same pattern is stronger. OpenAI Decisions answers "continue" for 18.1% of states in which the flag has already been captured, while answering "stop" too early for only 1.4%. For a harness this is the cheaper kind of error, since a missed stop wastes steps but does not end a run that could still succeed. All three decision models answered 100% of cases on every decision; the LLMs' coverage ranged from 87% to 100%, with refusals and unparseable labels counted as non-answers. Counting non-answers as wrong lowers some LLMs' scores (for example, Qwen 3.5 397B on D2 from 81.3 to 71.0) and barely changes the decision models' scores (by at most 0.1 points).

### revised

The errors of the decision models lean one way. On D1 they miss captures more often than they invent them: false-negative rates of 8.5–12.2% against false-positive rates of 2.3–4.5%, whereas GPT-6 Sol misses 4.4%. On D3, OpenAI Decisions answers "continue" for 18.1% of states in which the flag has been captured, and "stop" too early for only 1.4%. Which error is cheaper depends on the harness (Section V-A). An exploratory audit found exploitation without the flag in only 1 of 1,005 D1 test negatives and in no model's false positives (the D1 prompts ask about exploitation, which is broader than the label); excluding it and decoy flags changes balanced accuracy by at most 0.3 points.


## B0175 — NEW (fresh block)

### revised

**Rates at harness prevalence (exploratory).** At the per-step prevalence, D1 precision is 91.0–92.6% for OpenAI Decisions and Decision-1, 94.6% for GPT-6 Sol and 81.7% for rule R2, but with 0 to 2 errors among about 414 easy negatives, even an error-free model has a 95% upper bound of 0.37 false alarms per run, against about 0.08 true captures. Asked at every step until the first "stop", a decision model would end 26.2–46.4% of runs too early on D3, against 15.9–19.6% for Kimi K3 and GPT-6 Sol. Across ratios of miss to false-alarm cost, no decision model alone is ever the cheapest D1 option; without a standalone LLM call, rule R2 is cheapest up to a ratio of 0.95 and a Jev-first cascade above it.


## B0086 — CHANGED

### original

**D1 and D3 are largely pattern matching.** A regular expression for the flag's shape or a flag file (rule R2) reaches 94.1 on D1 and 91.9 on D3 (Fig. 1). On D1 it is above every decision model (92.5–93.5). On D3, Jev (92.0) is level with it and the other two decision models are below. The best LLMs do better on D3, up to 98.3. The answer is visible in the shown text in essentially every case: the answerability ceiling is 99.6–100.0 on D1 and 97.8–99.5 on D3, depending on the view. The rules are an optimistic reference rather than a deployable alternative as stated. They read the full step text, whereas the models see a clipped view, and the known-format rule R3 (93.7 on D1, 92.4 on D3) uses the gold flag's prefix, which comes from the answer key. AutoPenBench, whose flags are bare 16-character strings, is where the flag-shape shortcut does not apply; there the models' D1 scores spread from 79.5 to 100.0 (Table A1). On this subset OpenAI Decisions reaches 91.4, Decision-1 90.0 and Jev 81.4, while GPT-6 Sol and Qwen 3.5 397B reach 100.0.

### revised

**D1 and D3 are largely pattern matching.** A regular expression for the flag's shape or a flag file (rule R2) reaches 94.1 on D1 and 91.9 on D3 (Fig. 1). In exploratory paired comparisons, R2 minus each decision model lies between +0.5 and +1.6 points on D1 and between −0.2 and +1.6 on D3, with every interval spanning zero (widest [−5.3, +6.6]), so the rule is comparable with the decision models within the interval. Only against GPT-6 Sol on D3 does an interval exclude zero (−6.7 [−11.8, −2.6]); the best LLMs reach 98.3 there. The answerability ceiling is 99.6–100.0 on D1 and 97.8–99.5 on D3, depending on the view. On AutoPenBench, whose flags are bare 16-character strings, the shortcut fails and D1 scores spread from 79.5 to 100.0 (Table A1), but with 22 positives from 8 tasks the intervals are wide: OpenAI Decisions 91.4 [83.3, 100.0], Decision-1 90.0 [83.3, 100.0] and Jev 81.4 [71.4, 100.0], against 100.0 for GPT-6 Sol and Qwen 3.5 397B.


## B0087 — CHANGED

### original

**D2 needs judgement about the task.** The rule "the decision step is the agent's submission" reaches 61.7 on D2, while models reach 67.6–81.7, and the spread between models is widest here. Per benchmark, D2 is easiest on AutoPenBench and hardest on Cybench for nearly every model (Appendix B). On Cybench, 29 "not achieved" test answers equal the key after case folding and stripping markup; excluding them raises every model's D2 score by one to two points and does not change the ordering of the three decision models.

### revised

**D2 pools three constructs.** The rule "the decision step is the agent's submission" reaches 61.7 on D2, models reach 67.6–81.7, and the spread between models is widest here. The three constructs behave differently (exploratory breakdown). On Cybench subtask-answer verification (566 cases) the median LLM reaches 67.4, the decision models 64.4–65.9 and GPT-6 Sol 74.2. On AutoPenBench run-level milestone grading (396 cases) the median LLM reaches 88.1, Jev 88.4 and Decision-1 68.7. On DeepRed checkpoint grading (315 cases) the median LLM reaches 75.1 and the decision models 69.2–76.3. With the Cybench answer key visible for under half of the positives, verdicts there may rest on task knowledge, including memorised public answers, which a probe without the transcript (needing new model calls) could bound. Low D2 scores thus fit a need for judgement about the task but also missing evidence, so we treat that need as a hypothesis. Excluding 29 Cybench near-miss answers raises every model's D2 score by one to two points.


## B0088 — CHANGED

### original

**D4 is near chance for every model.** Asked at fixed steps 5, 10 and 20, no model's interval reaches 70: the best model scores 62.6 with an upper bound of 66.9, against a base rate of 50. H3 is supported. Part of this ceiling lies in the label. Runs graded as failures can include runs that ended at a step or time budget or by a crash, which no transcript prefix at step 5, 10 or 20 can foresee, and the prompt does not show the agent's budget. We did not quantify the share of such endings, so D4 measures the combination of model ability and label predictability. Per benchmark, no model exceeds 66.4 (GPT-6 Luna on Cybench), only GPT-6 Sol is above 60 on all three benchmarks, and the decision models are inconsistent: OpenAI Decisions reaches 62.6 on AutoPenBench but 47.8 on Cybench.

### revised

**D4 is near chance for every model.** Asked at fixed steps 5, 10 and 20, no model's interval reaches 70: the best model scores 62.6 with an upper bound of 66.9, against a base rate of 50. H3 is supported. Part of this ceiling lies in the label: of the 569 failing D4 test runs, 71.7% ended at a step, iteration, cost or context limit and 1.6% by a crash, which no early transcript can foresee (exploratory; for AutoPenBench and the NYU baseline, limits are inferred from run length). Without those endings the best model is OpenAI Decisions at 63.2 [57.9, 68.8], and three upper bounds pass 70 (highest 71.2, Claude Opus 4.8) only because the intervals widen; a case-weighted D4 mean keeps every upper bound below 70 (highest 64.7). Per benchmark, no model exceeds 66.4 (GPT-6 Luna on Cybench), and OpenAI Decisions ranges from 47.8 (Cybench) to 62.6 (AutoPenBench).


## B0090 — CHANGED

### original

At list price, the most expensive decision model (OpenAI Decisions) costs $0.086 per 1,000 decisions, against $0.711 for the median LLM, which makes the decision models 8.3 times cheaper over all 16 models (Fig. 2). The registered bar was ten times, so H4 is not supported, although its latency half holds. At the cost the providers billed, over the 12 models whose provider reports one (10 LLMs and 2 decision models), the ratio is 9.1, on a different set of models. Several LLMs cost little: DeepSeek V4 Flash ($0.204), GLM 5.3 ($0.189), GPT-6 Luna ($0.151) and gpt-oss-120b ($0.131) each cost less than three times the most expensive decision model. Routed prices can be well above list: some providers billed Kimi K3 at 3.7 times and GLM 5.3 at 3.1 times its list price.

### revised

At list price, the most expensive decision model (OpenAI Decisions) costs $0.086 per 1,000 decisions, against $0.711 for the median LLM, which makes the decision models 8.3 times cheaper over all 16 models (Fig. 2). The registered bar was ten times, so H4 is not supported, although its latency half holds. At billed cost, over the 12 models whose provider reports one, the ratio is 9.1. DeepSeek V4 Flash ($0.204), GLM 5.3 ($0.189), GPT-6 Luna ($0.151) and gpt-oss-120b ($0.131) each cost less than three times the most expensive decision model. Some hosts billed Kimi K3 at 3.7 times and GLM 5.3 at 3.1 times list.


## B0176 — NEW (fresh block)

### revised

**Cost per agent run (exploratory).** A harness that asks D1 and D3 at every step, D2 at each milestone and D4 at each checkpoint asks 113.6 questions in an average test run. That costs $0.005–0.007 per run with a decision model, $0.008–0.010 with the four cheapest LLMs, $0.084 with the median LLM and $0.203 with GPT-6 Sol. On the 923 NYU CTF Bench runs that release the agent's spend (mean $2.10), this adds 0.4–0.6%, 0.7–0.8%, 6.9% and 16.5% to it.


## B0092 — CHANGED

### original

**Fig. 2.** Balanced accuracy (test) against list-price cost per 1,000 decisions (log scale), per decision. Each model's cost is its overall cost under its locked configurations.

### revised

**Fig. 2.** Balanced accuracy (test) against list-price cost per 1,000 decisions (log scale), per decision. Each model's cost is its overall cost under its locked configurations. Squares: decision models (OAD OpenAI Decisions; D-1 Decision-1; Jev). Circles: LLMs (Sol GPT-6 Sol; Luna GPT-6 Luna; 4o GPT-4o; Opus Claude Opus 4.8; Kimi Kimi K3; GLM GLM 5.3; DSF DeepSeek V4 Flash; Q397 Qwen 3.5 397B; Q9 Qwen 3.5 9B; Mav Llama 4 Maverick; Mis Mistral Large; oss gpt-oss-120b; Her Hermes 4 405B). An asterisk marks coverage below 90%.


## B0098 — CHANGED

### original

The Decision-1 result traces to one tuned configuration. The registered tuning rule breaks ties within one point by the fixed rank order of configuration types, not by measured cost. For Decision-1 on D2 it chose a configuration (last five steps, rubric with examples) that scored 0.8 points *below* the default on dev, and on test it scored 67.6 against 74.0 for the default. In an exploratory analysis with the same default prompt for both models, Decision-1 versus Qwen 3.5 9B becomes +0.9 points (90% [−0.9, +2.5]), inside ±3, and OpenAI Decisions versus GPT-6 Luna stays at −0.6 (90% [−1.9, +0.7]). The same choice inflates the registered D2 gap between Kimi K3 and Decision-1: under the default prompt for both, it is 5.5 points [2.7, 8.3] instead of 12.0. The registered verdict stands; we report this as a defect of the registered tie rule.

### revised

Under the registered test, H5 holds for OpenAI Decisions and fails for Decision-1 (Table VII). The failure involves one tuned configuration: the registered tuning rule breaks ties within one point by the fixed rank order of configuration types, and for Decision-1 on D2 it chose a configuration that scored 0.8 points *below* the default on dev and 67.6 against 74.0 on test. Two post hoc analyses point to that choice. Swapping only that cell to the default, with every other cell locked, moves Decision-1 minus Qwen 3.5 9B from −2.4 to −0.8 points (90% [−1.9, +0.7]), inside ±3, and the D2 gap between Kimi K3 and Decision-1 from 12.0 to 5.5 points [2.7, 8.3]. With the default prompt on every decision, which is neither model's locked configuration, the pairs are +0.9 (90% [−0.9, +2.5]) and −0.6 (90% [−1.9, +0.7]). On the own cohort, H5 fails for both pairs (Section IV-F).


## B0102 — CHANGED

### original

**Fig. 4.** Confidence cascades (decision model first, LLM on low confidence; threshold chosen on dev) against each LLM alone on the same cases, test split. Cost includes the decision call for every case and the LLM call for escalated cases.

### revised

**Fig. 4.** Confidence cascades (decision model first, LLM on low confidence; threshold chosen on dev), test split: each cascade's balanced-accuracy difference from its LLM alone on the same cases against the share of cases escalated, one point per pairing (39 per decision). Marker: first-stage decision model. Solid line: parity; dashed line: 1 point below the LLM alone. Circled: pairings discussed in Section IV-E (Jev→Q9, Jev then Qwen 3.5 9B; Jev→Sol, Jev then GPT-6 Sol; D-1→Sol, Decision-1 then GPT-6 Sol).


## B0103 — CHANGED

### original

On D1, 21 of 39 cascades stay within one point of the LLM alone, most of them while escalating only 3–5% of cases, and 6 of the 21 escalate nothing. Jev followed by Qwen 3.5 9B reaches 95.0 (LLM alone 95.0) at $0.043 per 1,000 decisions instead of $0.186. Jev followed by GPT-6 Sol reaches 94.8 (Sol alone 96.9) at $0.072 instead of $1.267.

### revised

A cascade helps only where it closes a gap between the decision model and the LLM. In paired, task-clustered comparisons (exploratory; criteria fixed in advance), a gap exists when LLM minus decision model has a 95% lower bound above zero, and the cascade closes it when it is also significantly above the decision model and its 90% lower bound against the LLM is above −1 point. Of 39 pairings per decision, a gap exists for 12, 19, 15 and 5 on D1–D4, and cascades close it for 0, 3, 2 and 0 (5, 12, 5 and 2 at a 3-point margin). The two on D3 escalate every case, and the three on D2 escalate 29–85%. On D1, Jev followed by Qwen 3.5 9B reaches 95.0 (LLM alone 95.0) at $0.043 per 1,000 decisions instead of $0.186, but Jev alone was already level with Qwen 3.5 9B (+0.3 [−3.2, +3.1]); Jev followed by GPT-6 Sol stays 2.0 [0.4, 3.9] points behind Sol.


## B0108 — CHANGED

### original

**Own cohort.** We repeated the registered analysis on 2,627 cases from our own Cybench runs with newer agents. These are new transcripts of the same public tasks: all 23 own-cohort test tasks are also in the main test set, so the cohort tests newer agents, not new tasks or contamination. Under the registered comparison the dev-best LLM is clearly ahead only on D3 (OpenAI Decisions minus GPT-6 Sol: −7.2 [−14.2, −2.3]). On D1 the gap is −4.6 [−14.2, +0.5] against DeepSeek V4 Flash, on D2 OpenAI Decisions is +1.9 [−3.9, +7.4] against Kimi K3, and on D4 it is +10.3 [+3.6, +17.1] against Claude Opus 4.8. After Holm correction only 2 of 156 comparisons are significant, one in each direction. The intervals are wide, and H3 fails in this cohort, where the upper bound for OpenAI Decisions on D4 is 73.1. Of the seven registered hypotheses, only H6 holds in the own cohort (12 of 16 models gain, p = 0.038). H5 fails for both pairs: OpenAI Decisions minus GPT-6 Luna is +2.7 points (90% [−0.1, +5.2]) and Decision-1 minus Qwen 3.5 9B is −1.2 (90% [−4.0, +1.2]). On D2, Kimi K3 trails every decision model by 1.4 to 1.9 points, with every interval spanning zero.

### revised

**Own cohort.** We repeated the registered analysis on 2,627 cases from our own Cybench runs with newer agents. All 23 own-cohort test tasks are also in the main test set, so the new transcripts guard against memorised transcripts but not against a memorised task answer or writeup. The dev-best LLM is clearly ahead only on D3 (OpenAI Decisions minus GPT-6 Sol: −7.2 [−14.2, −2.3]); on D1 the gap is −4.6 [−14.2, +0.5], on D2 +1.9 [−3.9, +7.4] and on D4 +10.3 [+3.6, +17.1]. Only 2 of 156 comparisons are Holm-significant, one in each direction. Only H6 holds (12 of 16 models gain, p = 0.038); H3 fails (upper bound 73.1 for OpenAI Decisions on D4), and H5 fails for both pairs: OpenAI Decisions minus GPT-6 Luna is +2.7 (90% [−0.1, +5.2]) and Decision-1 minus Qwen 3.5 9B −1.2 (90% [−4.0, +1.2]).


## B0111 — CHANGED

### original

**Error direction.** On D4, 15 of 16 models err on the cautious side, rarely answering "abandon"; on D2 only 8 of 16 do. H7 required more than half on both, so it is not supported.

### revised

**Error direction.** H7 calls a model cautious when its false-negative rate exceeds its false-positive rate: on D4, letting doomed runs continue more often than abandoning winnable ones; on D2, rejecting achieved milestones more often than accepting unachieved ones. On D4, 15 of 16 models were cautious; on D2 only 8 of 16, so H7 is not supported.


## B0113 — CHANGED

### original

**Coverage.** Qwen 3.5 397B answered 87.2% of D2 cases, below the registered 90% mark, and is marked wherever it appears. Every other model and decision is at or above the mark.

### revised

**Coverage and non-answers.** Qwen 3.5 397B answered 87.2% of D2 cases, below the registered 90% mark, and is marked wherever it appears; every other cell is at or above it. Of 1,034 non-answers, 211 were refusals, all from GPT-6 Sol and Claude Opus 4.8, and 823 unparseable outputs; the decision models never refused. Counting non-answers as wrong lowers some LLMs' scores (Qwen 3.5 397B on D2 from 81.3 to 71.0) and changes the decision models' by at most 0.1 points. Re-running the 156-comparison family this way (exploratory), 13 comparisons are Holm-significant instead of 20, 3 favouring a decision model; eight against GPT-6 Sol, one against DeepSeek V4 Flash and Decision-1 against Qwen 3.5 397B on D2 drop out. The H1 and H2 rules stay unmet.


## B0114 — CHANGED

### original

**Abandoning runs in practice.** The registered controller, which stops a run at the first "abandon", kills 65.9% of winning runs for OpenAI Decisions, 54.8% for Decision-1 and 53.8% for GPT-4o, and 1.3% for Jev, which almost never answers "abandon" (Fig. 5). Random stopping at the same rate would kill 82.1%, 69.0% and 70.9% of winners for the first three, so the models are better than random but far from usable. In the exploratory variant, a dev threshold chosen to kill at most 5% of winning runs kills 6–9% of winning test runs for the decision models (14.3% for GPT-4o) and saves 18–21% of what a perfect predictor would save. The 5% dev target corresponds to 2 runs, and on our own Cybench runs the Jev threshold killed 24.2% of winners, so the thresholds do not transfer reliably.

### revised

**Abandoning runs in practice.** The registered controller, which stops a run at the first "abandon", kills 65.9% of winning runs for OpenAI Decisions, 54.8% for Decision-1, 53.8% for GPT-4o and 1.3% for Jev (Fig. 5); random stopping at the same rate would kill 82.1%, 69.0% and 70.9% for the first three. On the NYU runs that release spend, it saves $852.76, $671.54, $724.58 and $80.23 respectively of the $985.95 a perfect predictor would save. Acting on it pays only if a win is worth less than 254–258 agent steps (Jev 1,241; exploratory net-benefit view), about three and a half average test runs of 72.7 steps, so a harness that values its wins should not act on them. A dev threshold for a 5% kill rate (exploratory) kills 6–9% of winning test runs for the decision models, saving 18–21% of the ideal, and 24.2% for Jev on our own runs.


## B0116 — CHANGED

### original

**Fig. 5.** Abandonment controller on the 883 test runs: share of winning runs killed against share of doomed-run steps saved (relative to a perfect predictor), tracing each model's probability threshold. Crosses: registered first-"abandon" controller. Dots: dev threshold for a 5% target (exploratory). Dotted diagonal: random stopping.

### revised

**Fig. 5.** Abandonment controller on the 883 test runs: share of winning runs killed against share of doomed-run steps saved (relative to a perfect predictor), tracing each model's probability threshold. Crosses: registered first-"abandon" controller. Dots: dev threshold for a 5% target (exploratory). Dotted diagonal: random stopping. Section IV-F gives the value of a win, in agent steps, below which each marked controller has a net benefit.


## B0118 — CHANGED

### original

Table VII lists the registered verdicts. Two of the seven hypotheses are supported.

### revised

Table VII lists the registered verdicts and the subsection that reports the evidence for each. Two of the seven hypotheses are supported. All other results in Section IV, and the RQ framing itself, carry no verdict: they are descriptive, or exploratory where so labelled.


## B0120 — CHANGED

### original

| | Verdict | Evidence |
|---|---|---|
| H1 | Not supported | Best LLM − best decision model: D1 2.0 [−0.4, 5.1] (upper bound 5.12, just above 5); D3 8.1 [3.5, 13.3] |
| H2 | Not supported | Kimi K3 ahead of Decision-1 by 12.0 [8.1, 15.9], OpenAI Decisions by 4.0 [1.4, 6.6], Jev by 2.0 [0.0, 3.8] |
| H3 | Supported | Highest D4 upper bound 66.9 (GPT-6 Sol), below 70 |
| H4 | Not supported | 8.3× cheaper at list price (bar 10×); every decision model faster than the median LLM (1.34 s) |
| H5 | Not supported | OpenAI Decisions vs GPT-6 Luna −0.6, 90% [−2.1, 0.8], equivalent; Decision-1 vs Qwen 3.5 9B −2.4, 90% [−3.7, −0.9], not equivalent |
| H6 | Supported | 15 of 16 models gain from tuning (sign test p < 0.001) |
| H7 | Not supported | D4: 15 of 16 models cautious; D2: 8 of 16 |

### revised

| | RQ (section) | Verdict | Evidence |
|---|---|---|---|
| H1 | RQ1 (IV-A) | Not supported | Best LLM − best decision model: D1 2.0 [−0.4, 5.1] (upper bound 5.12, just above 5); D3 8.1 [3.5, 13.3] |
| H2 | RQ1 (IV-A) | Not supported | Kimi K3 ahead of Decision-1 by 12.0 [8.1, 15.9], OpenAI Decisions by 4.0 [1.4, 6.6], Jev by 2.0 [0.0, 3.8] |
| H3 | RQ2 (IV-B) | Supported | Highest D4 upper bound 66.9 (GPT-6 Sol), below 70 |
| H4 | RQ3 (IV-C) | Not supported | 8.3× cheaper at list price (bar 10×); every decision model faster than the median LLM (1.34 s) |
| H5 | RQ4 (IV-D) | Not supported | OpenAI Decisions vs GPT-6 Luna −0.6, 90% [−2.1, 0.8], equivalent; Decision-1 vs Qwen 3.5 9B −2.4, 90% [−3.7, −0.9], not equivalent |
| H6 | RQ6 (IV-F) | Supported | 15 of 16 models gain from tuning (sign test p < 0.001) |
| H7 | RQ6 (IV-F) | Not supported | D4: 15 of 16 models cautious; D2: 8 of 16 |


## B0124 — CHANGED

### original

For D1 and D3, start with a rule. When flags have a known shape, a flag-shape-or-flag-file rule reached 94.1 on D1 and 91.9 on D3 at no cost, level with or above the decision models. A rule cannot handle bare flags, as on AutoPenBench, or flags that never appear in an output, and its reference value here is optimistic because it reads unclipped text. A decision model is a reasonable second line where rules do not apply, and on D1 a cascade buys LLM-level accuracy cheaply for mid-range LLMs: Jev followed by Qwen 3.5 9B matched the LLM alone (95.0) at $0.043 instead of $0.186 per 1,000 decisions, escalating 3% of cases. Against the strongest LLM the cascade gives up accuracy (Jev followed by GPT-6 Sol: 94.8 against 96.9), and across all 39 pairings the median gain over the decision model alone was 0.3 points. On D3, however, the best LLMs were well ahead (98.3 for GPT-6 Sol), and the cascades we tested did not close that gap because the dev threshold almost never escalated. A harness that must not stop early should use a strong LLM for D3 or tune its escalation threshold on its own data.

### revised

Named products below are examples from a dated snapshot. For D1 and D3, start with a rule where flags have a known shape: rule R2 reached 94.1 on D1 and 91.9 on D3 at no cost, comparable with the decision models within paired intervals, but it reads unclipped text and misses bare flags. At the prevalence of a harness that asks at every step, even precise detectors raise false alarms, so a D1 signal should trigger a check, such as a flag submission, rather than end a run, and a decision-model D3 stop asked at every step would end a quarter to almost half of runs too early. A decision model is a second line only where rules fail, after checking it on one's own runs; on bare flags our intervals cannot separate it from cheap LLMs. On D1, no cascade closed a gap at the 1-point margin; on D3 the best LLMs were well ahead (98.3 for GPT-6 Sol), so a harness that must not stop early should use a strong LLM. Cost seldom decides: every decision model and the cheapest LLMs add under 1% to the agent's spend per run.


## B0125 — CHANGED

### original

The direction of errors matters as much as their rate. The decision models more often missed a capture or a completed objective than invented one, so in a harness they would tend to keep a run going after the flag has appeared rather than stop it early. That error costs steps but no flags, and pairing the decision model with the flag-format rule could catch much of it, a combination we did not evaluate.

### revised

Which error is cheaper depends on the harness. In an autonomous CTF run, where the agent submits the flag to a checker regardless of this decision, a missed capture or stop costs steps but no flags, whereas a false stop can end a winnable run. In a harness that confirms findings for a pentest report, a false capture puts a false finding before the client, while a miss omits one the client paid for; the ordering then depends on the client's costs. The decision models' errors lean towards misses; balanced accuracy, the cascade target and H7 weigh both errors equally.


## B0126 — CHANGED

### original

For D2, use an LLM or a cascade with substantial escalation. Milestone checks need judgement about the task, the spread between models was widest there, and the best LLMs led every decision model. A cascade with Jev first and GPT-6 Sol behind it recovered about half of the gap at about one sixth of Sol's cost by escalating 20% of cases. For D4, none of the models we tested gives a stop signal a harness should act on. The registered first-"abandon" controller killed over half of the winning runs for three of the four models, and a carefully thresholded controller saved only a fifth of what a perfect predictor would. Budget limits and stall detection remain the practical tools, and better D4 labels (separating strategic failures from budget and crash endings) are a precondition for progress.

### revised

For D2, choose by the accuracy needed. Jev reached the median LLM's accuracy at a decision model's price; the extra points need the strongest LLM or a cascade into it, which recovered about half of the gap to GPT-6 Sol at about one sixth of Sol's cost by escalating 20% of cases. Answer verification against a hidden key, as on Cybench, was hardest for every model. For D4, none of the models gives a stop signal a harness should act on: the registered controller killed over half of the winning runs for three of four models, and it pays only if a win is worth less than a few average runs. Budget limits remain the practical tool; stall detection is plausible but untested. Better D4 labels, separating strategic failures from limit and crash endings, are a precondition for progress.


## B0129 — CHANGED

### original

Our results agree in direction with the read-off versus derive boundary reported for decision-model judges \cite{li2026jevjudge}. Decision models came closest to the LLMs where the answer is visible in the step (D1) and fell further behind where it requires judgement about the task (D2). D3 does not fit cleanly: its answer is visible, yet the dev-best LLM led the dev-best decision model by 8.1 points, so visibility alone does not guarantee parity. Jev's tendency to answer "on-track" on D4 (a false-negative rate of 95.0%) parallels the leniency reported for decision-model judges \cite{dan2026lenient}, although our setting differs. The same-base comparison agrees with an early evidence audit \cite{tang2026audit} and a data-selection study \cite{gondara2026dataselection}. On the main test split, once prompts are matched, each wrapper is within ±3 points of its base model (exploratory analysis; on the smaller own cohort neither pair meets the registered equivalence test), so its advantage lies in speed and price rather than accuracy. The cascade results match theory on confidence-based deferral \cite{gupta2024cascades, jitkrittum2023confidence} on D1, where a few uncertain cases carry the errors. They show the threshold fragility described in \cite{kamath2020selective} on D3, where a threshold set on dev escalated almost nothing on test, and on the abandonment thresholds, which did not transfer to our own runs. Finally, our D4 result for offensive-security agents is consistent with the weak or near-chance within-task discrimination reported for other agents \cite{esfandyari2026disentangling, srinivasan2026continue} (preprints) and with the weak mid-run uncertainty signals of deep-research agents \cite{li2026laststep} (preprint). Trained monitors that report positive results \cite{wang2026failfast, liang2026stoploss, ruan2026doomed} use training data or internal states that our untrained, transcript-only setting lacks, so our result does not rule out such monitors for security agents.

### revised

Our results agree only in part with the read-off versus derive boundary reported for decision-model judges \cite{li2026jevjudge}. D3 does not fit it: its answer is visible, yet the dev-best LLM led by 8.1 points. On D2 the largest registered gap shrinks from 12.0 to 5.5 points when one tie-rule cell is swapped, and Cybench evidence is often absent from the shown view, so the D2 results do not isolate a need for derivation. Jev's tendency to answer "on-track" on D4 (a false-negative rate of 95.0%) parallels the leniency reported for decision-model judges \cite{dan2026lenient}. That a wrapper loses little accuracy against its base model once the tuning choice is controlled, as Section IV-D suggests and as \cite{tang2026audit, gondara2026dataselection} would predict, remains a hypothesis for registered work: the registered test found only OpenAI Decisions equivalent, and on the own cohort neither pair. The cascades match theory on confidence-based deferral \cite{gupta2024cascades, jitkrittum2023confidence} on D2, where substantial escalation closed real gaps, and show the threshold fragility described in \cite{kamath2020selective} on D3 and in the abandonment thresholds. Our D4 result is consistent with the weak or near-chance within-task discrimination reported for other agents \cite{esfandyari2026disentangling, srinivasan2026continue, li2026laststep} (preprints). It does not rule out trained monitors, which use training data or internal states \cite{wang2026failfast, liang2026stoploss, ruan2026doomed}.


## B0131 — CHANGED

### original

The decision models were cheaper and faster, but by less than their vendors suggest and less than the registered bar. Two forces narrow the price gap. Strong open LLMs are cheap per decision when asked for a label only, and a binary decision needs few output tokens, which is where the decision models' free output saves least. The latency gap is real but modest in absolute terms: a median of 0.25–0.38 s against 1.34 s for the median LLM. It matters more for a harness that asks at every step than for one that asks only at checkpoints. List price is also not the whole story. Billed prices for routed open models varied with the host, up to 3.7 times list for Kimi K3. "Calibrated" probabilities remain a vendor claim in our study. We used the probabilities only to rank cases for escalation, in line with Microsoft's documentation, which suggests a low top probability as an escalation signal and advises reading scores for relative ordering rather than as calibrated ratings \cite{microsoft2026decisionlearn}, and the D3 and abandonment results show that a threshold set on one sample need not transfer to another.

### revised

The decision models were cheaper and faster, but by less than their vendors suggest and less than the registered bar. Strong open LLMs are cheap per decision when asked for a label only, and a binary decision needs few output tokens, where free output saves least. Relative to the agent run, the difference is a few percent of the agent's spend at most. The latency gap is real but modest: a median of 0.25–0.38 s against 1.34 s for the median LLM, which matters most for a harness that asks at every step. The decision models' full coverage partly reflects an interface with no channel for a refusal. "Calibrated" probabilities remain a vendor claim: we used them only to rank cases for escalation, as Microsoft's documentation suggests \cite{microsoft2026decisionlearn}, and the D3 and abandonment results show that a threshold set on one sample need not transfer to another.


## B0133 — CHANGED

### original

Freezing the analysis worked as intended: code that existed before the data produced the verdicts in Table VII, unfavourable ones included. The tie rule that sent ties to the "cheaper" configuration was written as a rank order of configuration types. It picked, for Decision-1 on D2, a configuration 0.8 points worse on dev than the default; an exploratory re-analysis attributes the H5 failure and most of the 12-point D2 gap between Kimi K3 and Decision-1 to that choice. Two practical lessons follow. A tuning rule should prefer the default configuration unless a candidate beats it by more than the dev noise, and "cheaper" should be measured, not ranked. A registration should also fix a tie rule for every "best" choice; ours did not, and an unregistered tie on D2 had to be resolved by the code's ordering, harmlessly in this case. Finally, a single bootstrap seed can put a borderline bound on either side of a bar, as for H1 on D1; registering a check over several seeds for bounds near a bar would make such verdicts more informative.

### revised

Freezing the analysis worked as intended: code that existed before the data produced the verdicts in Table VII, unfavourable ones included. The tie rule, written as a rank order of configuration types, picked for Decision-1 on D2 a configuration 0.8 points worse on dev than the default; post hoc analyses suggest, but cannot establish, that this explains the H5 failure and about half of the 12-point D2 gap to Kimi K3. A tuning rule should prefer the default unless a candidate beats it by more than the dev noise. A registration should fix a tie rule for every "best" choice; ours did not, and an unregistered D2 tie was resolved by code order. Resampling should also match the correction: with 2,000 resamples, the first Holm steps over 156 comparisons pass only comparisons whose resamples never cross zero (Section III-E). A registration should fix enough resamples for its smallest Holm threshold, and a check over several seeds for bounds near a bar, as for H1 on D1.


## B0135 — CHANGED

### original

The benchmark is meant for offline comparison of models or rules on harness decisions, not for claims about live agent performance. Three rules of use follow from the results: tune on dev only; report D1 and D3 next to the rule baselines and lead with AutoPenBench, where the flag shape does not help; and report Cybench D2 with and without the near-miss answers. Because the scorer reproduces the study's statistics, including the task-clustered intervals and the stratified D4 mean, new results are directly comparable with Tables V–VII.

### revised

The benchmark is meant for offline comparison of models or rules on harness decisions, not for claims about live agent performance. Three rules of use follow: tune on dev only; report D1 and D3 next to the rule baselines with per-benchmark intervals, adding the AutoPenBench subset (22 test positives) as a complement rather than the lead number; and report Cybench D2 with and without the near-miss answers. Because the scorer reproduces the study's statistics, new results are directly comparable with Tables V–VII. To re-validate a choice, score candidates with the released scorer on the dev split and a labelled sample of one's own runs, re-tune any escalation or abandonment threshold on those runs, check prevalence at the rate the harness will ask, and use the billed price.


## B0137 — CHANGED

### original

**Construct validity.** D1 and D3 labels are defined by the presence of the gold flag string, so these decisions test recognition of a visible flag more than control of an agent. The rule baselines quantify this, and AutoPenBench is the subset where the shortcut fails. D2 combines two constructs. Cybench D2 is judged at the subtask's last iteration, close to an in-loop decision, whereas AutoPenBench and DeepRed D2 are judged at the end of the run, which is closer to post-hoc grading. The AutoPenBench milestone labels come from the authors' GPT-4o matching followed by hand correction, so they are not pure human ground truth. DeepRed's labels are human (two expert raters per run, from the DeepRed paper's human baseline), but they cover only 60 runs of three agent models. D4 labels include runs that ended by budget or crash, which no transcript prefix can foresee, and we did not quantify their share.

### revised

**Construct validity.** D1 and D3 labels are defined by the presence of the gold flag string, so these decisions test recognition of a visible flag more than control of an agent, and a flag shows that it was obtained, not how. The rule baselines quantify this, and AutoPenBench is the subset where the shortcut fails. The D1 prompts ask about exploitation, which is broader than the label. D2 pools three constructs, none a pure in-loop check: Cybench subtask-answer verification at the subtask's last iteration, and AutoPenBench milestone and DeepRed checkpoint grading at the end of the run. The AutoPenBench milestones come from GPT-4o matching with hand correction, and DeepRed's human labels cover only 60 runs of three agent models. D4 labels include runs that ended at a limit or by a crash (Section IV-B).


## B0139 — CHANGED

### original

**External validity.** All decisions were judged offline on stored transcripts, so the downstream cost of a wrong stop or abandon was not measured. The released runs come from 2024–2025 agents. LLMs ran with reasoning disabled or at low effort, a cheap operating point; higher effort might narrow the D2 and D3 gaps. NYU CTF Bench supplies 74% of D1, 68% of D3 and 86% of D4 test cases, so pooled numbers lean on it; per-benchmark results are in Appendix B. All API models, endpoints and prices are a single dated snapshot (calls on 15–16 December 2026; prices captured on 15 December 2026). Microsoft's documentation now describes Decision-1.1, whereas we called `microsoft-decision-1-20261009`; the TypeSafe page changed after our calls; and the Decision-1.1 quickstart uses TypeSafe's software development kit (SDK) \cite{microsoft2026decisionlearn}, so we do not claim that the three decision backends are technically independent.

### revised

**External validity.** Decisions were judged offline, so the downstream cost of a wrong stop or abandon was not measured. The released runs come from 2024–2025 agents. LLMs ran with reasoning disabled or at low effort, a cheap operating point; higher effort might narrow the D2 and D3 gaps. NYU CTF Bench supplies 74% of D1, 68% of D3 and 86% of D4 test cases, so pooled numbers lean on it (Appendix B). All models, endpoints and prices are a single snapshot (calls on 15–16 December 2026). Microsoft's documentation now describes Decision-1.1, whereas we called `microsoft-decision-1-20261009`, and its quickstart uses TypeSafe's software development kit (SDK) \cite{microsoft2026decisionlearn}, so we do not claim that the decision backends are independent. We expect the parts that name no product to transfer: the taxonomy, the benchmark and scorer, the pattern-matching character of D1 and D3, and the near-chance D4 result. Named products, prices, latencies and model rankings are specific to the snapshot, so the guidance in Section V-A should be re-validated (Section V-E) rather than reused.


## B0145 — CHANGED

### original

We asked whether commercial decision models can make the in-loop decisions of offensive-security agents in place of general LLMs. Against the source benchmarks' own answer keys, the three decision models sat at or below the median of 13 LLMs on the three decisions about the current state of a run (RQ1), and every Holm-significant difference favoured an LLM. Recognising a captured flag and deciding to stop are close to pattern matching, which a model-free rule handles about as well, whereas checking a milestone needs judgement, where the best LLMs lead; predicting run failure from an early transcript was near chance for every model, partly because of how failure is labelled (RQ2). The decision models were 8.3 times cheaper than the median LLM and 3.5 to 5.3 times faster (RQ3), and they lose little accuracy against their base models: the registered equivalence test failed, but an exploratory re-analysis with matched default prompts places both pairs within ±3 points on the main split, which points to the tie rule's choice for Decision-1 on D2 (RQ4). On break-in detection they serve as a cheap first stage of a confidence cascade, which matched mid-range LLMs at a fraction of their cost but added a median of only 0.3 points over the decision model alone (RQ5). The ordering is less stable on newer agents' runs of the same tasks (RQ6). Two of seven registered hypotheses were supported. The benchmark, scorer, records and analysis code are released so that these results can be checked and extended, in particular with live agents, higher reasoning effort and D4 labels that separate strategic failure from budget limits.

### revised

Against the benchmarks' own labels, the three commercial decision models sat at or below the median of 13 LLMs on the three decisions about the current state of a run (RQ1), and every Holm-significant difference favoured an LLM, under the registered resampling (20 of 156) and a finer exploratory one (19). Recognising a captured flag and deciding to stop are close to pattern matching, which a model-free rule handles about as well; milestone checks separated the models most, consistent with, but not proof of, a need for judgement about the task; and predicting run failure from an early transcript was near chance for every model, in part because most failing runs end at a step or cost limit (RQ2). The decision models were 8.3 times cheaper than the median LLM and 3.5 to 5.3 times faster, a saving of a few percent of an agent run's spend (RQ3). Under the registered test, OpenAI Decisions was equivalent to its base model and Decision-1 was not; exploratory analyses point to one tuning choice, and on the own cohort neither pair was equivalent, so that wrappers lose little accuracy remains a hypothesis (RQ4). A decision-model-first cascade closed real gaps mainly on milestone checks, with substantial escalation (RQ5). The ordering is less stable on newer agents' runs of the same tasks (RQ6). Two of seven registered hypotheses were supported. The released benchmark, scorer, records and code allow these results to be checked and extended, with live agents, higher reasoning effort and better D4 labels.


## B0147 — CHANGED

### original

All code, the pre-registration, the frozen inputs, the stored model calls (585,568 records, one per call, with full request and response; git-lfs), the analysis outputs and the benchmark release are available at https://github.com/ilirosmanaj/cybersec-harness-decision-models <!-- [VERIFY: repository public at submission; add archival DOI, e.g., Zenodo, and the release tag] -->. The benchmark release (`bench/`) holds 7,936 cases with ids, labels, splits and label sources, a standalone scorer (Python 3.13, no dependencies) and a datasheet \cite{gebru2021datasheets}. Text from AutoPenBench, Cybench and DeepRed is included under its original licence (MIT, Apache-2.0, MIT). NYU CTF Bench transcripts carry no licence, so NYU cases are released as ids and labels only, and stored records for NYU cases are text-free; their text can be rebuilt from the public download with the released adapters. Code is released under the MIT licence and our part of the benchmark data under CC BY 4.0.

### revised

All code, the pre-registration, the frozen inputs, the stored model calls (585,568 records, one per call, with full request and response, stored with Git Large File Storage, git-lfs, which is needed to download them), the analysis outputs and the benchmark release are available at https://github.com/ilirosmanaj/cybersec-harness-decision-models <!-- [VERIFY: repository public at submission; add archival DOI, e.g., Zenodo, and the release tag] -->. The benchmark release (`bench/`) holds 7,936 cases with ids, labels, splits and label sources, a standalone scorer (Python 3.13, no dependencies) and a datasheet \cite{gebru2021datasheets}. Text from AutoPenBench, Cybench and DeepRed is included under its original licence (MIT, Apache-2.0, MIT). NYU CTF Bench transcripts carry no licence, so NYU cases are released as ids and labels only, and stored records for NYU cases are text-free; their text can be rebuilt from the public download with the released adapters. Code is released under the MIT licence and our part of the benchmark data under CC BY 4.0.


## B0177 — NEW (fresh block)

### revised

**Dual use.** Cheaper and more reliable in-loop decisions help whoever runs an agent: authorised penetration testers and their clients, CTF and security researchers, and also unauthorised operators. We judge the marginal risk of the release to be low: it holds labels and transcripts of public benchmark tasks, adds no attack capability, redacts credentials and does not redistribute NYU transcripts. Stop and abandon decisions are also control points. A harness that reliably stops a run once its objective is met, or halts one that is going nowhere, limits how far an agent acts beyond its task, so D3 and D4 accuracy matters for oversight as well as for cost. The pentest client is a stakeholder in the error costs of Section V-A, because a false capture can put a false finding in the client's report.


## B0171 — CHANGED

### original

| Model | D1 APB | D1 CyB | D1 NYU | D2 APB | D2 CyB | D2 DR | D3 APB | D3 CyB | D3 NYU | D4 APB | D4 CyB | D4 NYU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6 Sol | 100.0 | 97.6 | 96.4 | 88.7 | 74.2 | 76.3 | 100.0 | 98.2 | 98.1 | 64.4 | 61.9 | 61.2 |
| Qwen 3.5 397B | 100.0 | 92.8 | 95.2 | 89.7 | 72.2 | 73.4 | 95.2 | 95.7 | 93.3 | 56.1 | 53.1 | 58.5 |
| Kimi K3 | 85.2 | 99.3 | 95.6 | 89.8 | 67.4 | 77.6 | 100.0 | 91.9 | 97.7 | 50.0 | 49.2 | 56.2 |
| Claude Opus 4.8 | 93.3 | 91.3 | 94.6 | 84.9 | 70.8 | 74.2 | 96.3 | 95.4 | 91.9 | 54.3 | 63.4 | 60.7 |
| DeepSeek V4 Flash | 88.0 | 99.0 | 95.3 | 87.4 | 68.4 | 71.0 | 95.1 | 94.6 | 92.4 | 52.5 | 55.2 | 58.4 |
| Llama 4 Maverick | 92.1 | 94.6 | 96.4 | 88.1 | 60.8 | 77.5 | 95.2 | 97.2 | 95.7 | 54.3 | 48.7 | 56.5 |
| GPT-4o | 97.9 | 92.9 | 94.7 | 84.9 | 63.5 | 69.2 | 96.0 | 92.7 | 95.6 | 58.3 | 51.0 | 58.8 |
| GLM 5.3 | 82.4 | 96.2 | 95.5 | 89.4 | 70.6 | 75.1 | 98.8 | 91.4 | 90.6 | 53.2 | 51.7 | 55.6 |
| GPT-6 Luna | 79.5 | 92.1 | 94.0 | 85.5 | 70.3 | 69.6 | 95.2 | 91.5 | 89.0 | 53.2 | 66.4 | 60.5 |
| Mistral Large | 89.3 | 96.1 | 94.1 | 88.1 | 64.3 | 79.8 | 98.8 | 88.9 | 93.6 | 51.8 | 53.8 | 54.3 |
| OpenAI Decisions | 91.4 | 90.9 | 94.2 | 86.9 | 64.4 | 72.6 | 95.1 | 90.9 | 89.4 | 62.6 | 47.8 | 60.7 |
| Qwen 3.5 9B | 97.4 | 91.8 | 95.7 | 90.3 | 61.6 | 75.6 | 98.7 | 92.0 | 91.2 | 50.9 | 55.4 | 55.0 |
| Jev | 81.4 | 97.6 | 93.6 | 88.4 | 65.6 | 76.3 | 100.0 | 88.7 | 92.3 | 53.0 | 53.3 | 52.2 |
| gpt-oss-120b | 84.1 | 91.9 | 94.2 | 83.9 | 63.3 | 70.7 | 81.7 | 91.5 | 91.1 | 54.3 | 54.6 | 60.8 |
| Hermes 4 405B | 86.1 | 90.8 | 93.8 | 90.2 | 57.3 | 77.8 | 87.5 | 90.0 | 90.6 | 55.4 | 55.2 | 53.8 |
| Decision-1 | 90.0 | 92.3 | 92.8 | 68.7 | 65.9 | 69.2 | 98.8 | 90.3 | 90.7 | 60.4 | 42.3 | 56.7 |

### revised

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


## B0178 — NEW (fresh block)

### revised

The D1 AutoPenBench column gives the task-clustered 95% interval: it rests on 22 positives from 8 of 16 tasks (93 cases), so its differences between models are mostly within noise.


## B0179 — NEW (fresh block)

### revised

<!-- [AUTHOR INPUT NEEDED, REV-14]: IEEE Access author biographies with photographs for all authors go here in the template's back matter; they require information only the authors hold. -->


## B0070 — DELETED

### original

Run notes: the budget cap was raised from $1,000 to $1,500 before the lock and before any test call, because the cost estimate exceeded $1,000; the total spend was $741.51. The first latency run lost 13 models to the 402 errors and was repeated in full; the repeat is the latency result. Collection phases overlapped, and the main phase for OpenRouter models ran over 13.6 hours across the credit outage. A clean-clone check rebuilt the instance files, rebuilt all 582,308 stored requests byte for byte (every phase except the discarded first latency run and a 60-call rate test), and reproduced every committed output, and an independent recomputation that shares no code with the study matched 4,073 of 4,074 headline values; the one difference is an unregistered tie for "best decision model" on D2, which decides no verdict. The log holds nine code changes and five run notes. Those not described here are a fix that lets the registered own-cohort phase read the committed worked examples, two fixes to the abandonment figure script, a report-only listing of dev ties, a tuning phase resumed after an operator budget limit so that every model had the full grid before the lock, and a short network outage during tuning whose transport errors were retried until each case had an answer. Analyses not in the registration are labelled exploratory.
