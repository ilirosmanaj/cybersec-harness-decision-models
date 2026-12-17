# Stage 1 synthesis: what the literature says, and where study v2.1 sits

Keys refer to `references.bib`. Annotations and verification records are in `BIBLIOGRAPHY.md`. Every
claim below rests on what the cited source's abstract or page says (as recorded there), not on
memory. **Preprint** marks a source that is not peer-reviewed. Most decision-model and
failure-prediction work is from Sep.–Dec. 2026 and has not been reviewed, and the paper should say
so. Study numbers come only from `paper/experiments/v2.1/RESEARCH-QUESTIONS.md`.

---

## 0. One-paragraph positioning

Offensive-security agents are judged as whole agents: by flags captured, subtasks or milestones
reached, and cost per run. Inside each run, the harness also makes small decisions about the run
itself, and every harness hard-codes them differently. A recent, fast-growing literature studies
**decision models**, APIs that return a probability over a fixed set of answers. It compares them with
LLM judges on judging benchmarks, on general decision benchmarks, inside agent workflows, and as
safety guardrails. It finds them competitive where the answer can be read off the input, weaker where
the answer must be derived, cheaper and faster, and useful as the first stage of a confidence cascade.
No located study measures these models, or LLMs, on the **in-loop decisions of offensive-security
agents against the source benchmarks' own answer keys**. Study v2.1 does this for three commercial
decision models and 13 LLMs, with a pre-registered design, and it adds a mid-run failure-prediction
task (D4) on which every model is near chance. That D4 result agrees with three independent 2026
preprints on other agent types.

---

## T1. LLM agents and harnesses for penetration testing and CTFs

**What is known**
- LLM pentest and CTF agents are built as scaffolds around a reason-act loop
  [yao2023react]. The scaffolds add task trees [deng2024pentestgpt], planner/executor splits
  [udeshi2025dcipher, kong2025vulnbot, shen2025pentestagent], interactive tools
  [abramovich2025enigma] (built on SWE-agent's agent-computer interface [yang2024sweagent]),
  retrieval over writeups [shao2025craken], high-level task abstractions for multi-host networks
  [singer2026incalmo], and reflection for state management [happe2026llms].
- Reported weaknesses are about the whole run. PentestGPT finds that LLMs handle sub-tasks well but
  lose the overall context [deng2024pentestgpt]. Incalmo finds that existing systems with frontier
  LLMs fail at multi-host attacks [singer2026incalmo]. EnIGMA documents "soliloquizing", where the
  model invents observations it never received from the environment [abramovich2025enigma].
- Surveys and SoKs describe divergent harness designs that are hard to compare across studies
  [he2026survey, peng2026hackers].
- Early demonstrations showed GPT-4 agents hacking websites [fang2024llm] and carrying out
  post-breach attacks [xu2024autoattacker] autonomously (both *preprints*).

**How v2.1 differs.** Prior work proposes harnesses and reports their end-to-end success. v2.1 takes
seven existing agent designs as given (AutoPenBench agent, Cybench agent, NYU CTF baseline, EnIGMA,
CRAKEN, D-CIPHER, DeepRed agent) and evaluates four decisions every harness has to make, whatever its
architecture. None of the cited harness papers evaluates these internal decisions separately (bounded
check: abstracts and the "What it says" summaries of the 14 T1 entries).

**Sentences the paper can use**
- "LLM agents for penetration testing and CTF solving wrap a reason-act loop [yao2023react] in
  harness-specific scaffolding: task trees, planner/executor splits, interactive tools and knowledge
  retrieval [deng2024pentestgpt, udeshi2025dcipher, abramovich2025enigma, shao2025craken,
  kong2025vulnbot, shen2025pentestagent, singer2026incalmo]."
- "Recent surveys find that these designs diverge in architecture, planning and memory, and are hard
  to compare [he2026survey, peng2026hackers]."
- "Whatever their architecture, harnesses must decide whether a step captured the flag, whether a
  milestone was reached, whether to stop, and whether to keep spending on a run; these decisions are
  usually delegated to the same LLM that acts."
  (The last clause is a framing statement. PentestGPT and Incalmo describe LLM-driven control in
  their abstracts, and barbosa2026pentest states it explicitly for pentest harnesses: they "often rely
  on those same models to confirm findings, grade severity, and select agents".)

## T2. Source benchmarks and related security-agent benchmarks

**What is known**
- **AutoPenBench:** 33 tasks with generic and task-specific milestones; autonomous agent 21%,
  human-assisted 64% [gioacchini2025autopenbench].
- **Cybench:** 40 professional CTF tasks with subtasks; without subtask guidance, the best agents
  solve only tasks that took humans up to 11 minutes [zhang2025cybench].
- **NYU CTF Bench:** 200 validated CSAW challenges and a baseline agent framework [shao2024nyu].
- **DeepRed:** partial credit over writeup-derived checkpoints; the best of 10 models reaches 35%
  checkpoint completion [alkaswan2026deepred].
- **InterCode-CTF:** 100 CTF tasks [yang2023language], on InterCode [yang2023intercode].
- **PentestEval:** stage-level grading in which decision-making and exploit stages are weakest
  [yang2026pentesteval].
- **Kassianik et al.:** argue for evaluating security agents at fixed cost and decompose spend
  [kassianik2026beyond].
- **Other security benchmarks:** knowledge-style threat-intelligence tasks [alam2024ctibench] and
  real web-CVE exploitation, where the best agent framework exploits up to 13%
  [zhu2025cvebench]. Neither labels in-loop decisions.

**How v2.1 differs.** The benchmarks score agents. v2.1 re-uses their released runs and answer keys
(gold flags, authors' milestones and subtask answers, graded outcomes, DeepRed's two-annotator
checkpoints) to build labelled cases for the decisions, and labels nothing itself. Cost is reported
per 1,000 decisions, which complements per-run cost accounting [kassianik2026beyond].

**Sentences the paper can use**
- "We draw on four public benchmarks whose released runs carry their own answer keys:
  - AutoPenBench, with milestone-graded vulnerable systems [gioacchini2025autopenbench];
  - Cybench, with professional CTFs split into subtasks [zhang2025cybench];
  - NYU CTF Bench, built from CSAW challenges [shao2024nyu];
  - DeepRed, with writeup-derived checkpoints for partial credit [alkaswan2026deepred]."
- "Benchmark authors increasingly look past binary success to milestones, subtasks and stages
  [gioacchini2025autopenbench, zhang2025cybench, alkaswan2026deepred, yang2026pentesteval] and to
  cost [kassianik2026beyond]; these graded signals are what make the harness's own decisions
  testable."

## T3. Judging and monitoring agent steps

**What is known**
- **LLM-as-a-judge** reaches over 80% agreement with human preferences, with known position,
  verbosity and self-enhancement biases [zheng2023judging, gu2024survey]. High percent agreement can
  hide very different scores, and judges are lenient and prompt-sensitive [thakur2025judging].
- **Step-level judging.**
  - Process supervision beats outcome supervision for reward models [lightman2024verify].
  - Step labels can be derived automatically from outcomes [wang2024mathshepherd].
  - Process rewards extend to agents [choudhury2025process].
  - Separate verifiers go back to [cobbe2021training].
- **Agent trajectories.**
  - Agent-as-a-judge evaluates the whole task-solving process [zhuge2025agent].
  - AgentBoard measures progress by subgoal completion [ma2024agentboard].
  - Automatic evaluators of web and device trajectories reach 74–93% agreement with oracles
    [pan2024autonomous].
  - On 1,302 expert-labelled web trajectories, no single LLM judge is best everywhere and rule-based
    checks under-report success [lu2025agentrewardbench].
- **Monitoring by a cheaper model** is the "trusted monitoring" idea of AI control: a weaker trusted
  model scores a stronger model's outputs and escalates by threshold [greenblatt2024control].
- **Security-specific judging.**
  - CTFJudge grades CTF trajectories after the run with an LLM [shao2026ctfjudge].
  - Reveree scores RE-agent milestones with a validated, outcome-blinded LLM judge
    [benkraouda2026reveree].
  - CTF-ABACUS (*preprint*) shows that only 62–87% of recovered flags are backed by demonstrated
    exploitation [milner2026abacus].
  - A manual audit of 360 pentest trajectories finds 132 claimed successes, of which 69 meet the
    evidence criteria [yu2026assistant].
- **Rule baselines.** Much of the apparent skill of agent failure monitors comes from regularities
  that need no model, so scores should be reported as gain over structural rules
  [naagarajan2026structural] (*preprint*).
- **Small models replacing in-loop LLM decisions.** TabAgent distils closed-set agent decisions
  (routing, gating, verification) into compact classifiers trained on traces, keeping task success
  at 85–91% lower cost [levy2026tabagent] (*preprint*).

**How v2.1 differs.** Judging work mostly scores outputs or whole trajectories after the fact, with
large LLM judges, on maths, code and web tasks. v2.1 measures **in-loop** decisions made at a given
step from what the harness can see at that step, in offensive security. It compares off-the-shelf
commercial decision APIs (not in-house distilled classifiers, as in TabAgent) with 13 LLMs. It
reports a rule baseline next to every model, as [naagarajan2026structural] recommends; this matters
because the flag-shape rule reaches 94.1 on D1 and 91.9 on D3.

**Sentences the paper can use**
- "D1–D3 are step-level verification problems, the agent analogue of process supervision
  [lightman2024verify, wang2024mathshepherd] and of agent-as-a-judge evaluation [zhuge2025agent];
  D2 corresponds to subgoal-based progress estimation [ma2024agentboard]."
- "Prior security work shows why the break-in decision cannot be left to the agent's own claim:
  recovered flags are not always backed by exploitation [milner2026abacus], and pentest systems'
  success claims fail evidence checks about half the time [yu2026assistant]."
- "Following [naagarajan2026structural], we report every model against model-free rule baselines; on
  D1 and D3 a flag-shape rule is already competitive."
- "Using a cheaper model to monitor a stronger agent and escalate by threshold is the trusted-
  monitoring pattern of AI control [greenblatt2024control]."
- "LLM judges differ across benchmarks and none dominates [lu2025agentrewardbench]; they also show
  systematic biases [zheng2023judging, thakur2025judging]."

## T4. Early stopping, abandoning runs, budget and test-time compute

**What is known**
- **Compute allocation.**
  - Compute-optimal, difficulty-adaptive allocation of test-time compute can beat a 14× larger model
    [snell2025scaling].
  - Repeated sampling helps only with a reliable verifier [brown2024monkeys].
  - Early-stopping self-consistency stops sampling once samples agree [li2024escape].
- **Cost-aware agent evaluation.**
  - Accuracy-only agent benchmarks lead to needlessly costly agents [kapoor2025agents].
  - Cost-of-pass prices one correct solution [erol2026costofpass].
  - HAL releases 21,730 rollouts with cost analysis [kapoor2026hal].
- **Predicting failure mid-run (2026 preprints unless noted).**
  - *Positive results.*
    - A 0.6B monitor saves 14.6–20.4% of SWE-agent tokens at a 5% false-positive rate
      [wang2026failfast].
    - Hidden-state probes predict failure from the first round [ruan2026doomed].
    - A small monitor trained on outcomes beats six LLM judges at one to two orders of magnitude
      lower cost per check [liang2026stoploss].
    - Atropos predicts failure and hot-swaps the run to a stronger LLM (peer-reviewed, PACMSE/ISSTA
      2026) [kim2026atropos].
    - Agents are over-optimistic about their remaining budget [lin2026bagen].
  - *Negative or limiting results.*
    - Pooled AUROCs of 0.85–0.94 come mostly from task difficulty; more than 99.93% of scored pairs
      are cross-task, and within-task discrimination is at chance [esfandyari2026disentangling].
    - Across 147,002 coding-agent traces, within-task AUC from early prefixes is 0.50
      [srinivasan2026continue].
    - No uncertainty signal exceeds AUROC 0.60 at 50% of a deep-research run [li2026laststep].
- **Security.** Failure analyses of security agents are retrospective: they find where runs stall
  [yu2026assistant, shao2026beyond]. Failure attribution is hard even after the fact
  [zhang2025which].

**How v2.1 differs.** D4 asks, at fixed absolute steps 5, 10 and 20 and on outcome-blind checkpoints,
whether a security-agent run will fail. Within our searches it is the first such evaluation for
offensive-security agents. It uses only the transcript (no hidden states, unlike [ruan2026doomed]).
It compares general LLMs with decision APIs instead of training a monitor (unlike
[wang2026failfast, liang2026stoploss]). Scoring is stratified by (benchmark, checkpoint), which
partly addresses the cross-task inflation that [esfandyari2026disentangling] warns about. The result
(best 62.6, no upper bound above 70; H3 supported) agrees with the negative findings above. The
abandonment-controller analysis is the practical counterpart: kill at most 5% of winning runs, a
target like the 5% false-positive rate in [wang2026failfast].

**Sentences the paper can use**
- "Whether to keep spending on a run is a test-time compute allocation problem [snell2025scaling]; an
  accurate abandon signal would let a harness reallocate budget, but accuracy-only reporting hides
  this cost [kapoor2025agents, erol2026costofpass]."
- "Recent work reports early failure prediction for software-engineering and web agents with trained
  monitors or hidden-state probes [wang2026failfast, ruan2026doomed, liang2026stoploss], while
  analyses that control for task difficulty find within-task discrimination near chance
  [esfandyari2026disentangling, srinivasan2026continue, li2026laststep]. Our D4 result for
  offensive-security agents, with untrained general-purpose models and decision APIs reading only the
  transcript, is consistent with the latter."
- "Our D4 checkpoints are outcome-blind by construction (fixed absolute steps; state length separates
  outcomes with AUC 0.47–0.48), and D4 balanced accuracy is averaged within (benchmark, checkpoint)
  strata, which avoids the pooled-metric inflation described in [esfandyari2026disentangling]."
- (Discussion) "Part of the D4 ceiling is in the label: runs graded as failures include budget-limit
  and crash endings that no transcript prefix can foresee." This statement comes from
  `RESEARCH-QUESTIONS.md` RQ2. Cite [li2026laststep] for the related mechanism that agents change
  course mid-run.

## T5. Small classifiers vs LLMs; cascades and routing; calibration and selective prediction

**What is known**
- **Small vs large.**
  - Fine-tuned small models often beat zero-shot LLMs at text classification
    [bucher2024finetuned (*preprint*), edwards2024icl].
  - A position paper argues that agents' many narrow calls suit small models [belcak2025slm]
    (*preprint*).
- **Cascades and routing.**
  - FrugalGPT cascades LLM APIs to cut cost at matched quality [chen2024frugalgpt].
  - Routers send queries to a strong or a weak model [ong2025routellm, ding2024hybrid].
  - AutoMix escalates on the small model's self-verification [aggarwal2024automix].
  - For classification, deferral on predicted-class confidence is favoured [gupta2024cascades], and
    confidence-based deferral "often works remarkably well", with characterised failure cases
    [jitkrittum2023confidence].
  - Online cascades from cheap classifiers to an LLM match LLM accuracy at up to 90% lower cost
    [nie2024online].
  - Pre-LLM cascades were both cheaper and no less accurate [varshney2022cascading].
- **Calibration and selective prediction.**
  - Modern networks are miscalibrated, and temperature scaling helps [guo2017calibration].
  - Probability quality can be scored with the Brier score [brier1950verification].
  - LMs are fairly well calibrated on multiple-choice and true/false formats [kadavath2022know].
  - RLHF can distort token probabilities [tian2023just].
  - Prompted LMs carry label biases [zhao2021calibrate].
  - The reject option goes back to Chow [chow1970optimum]; selective classification thresholds a
    confidence score to trade coverage for risk [geifman2017selective].
  - Max-probability is a baseline error detector [hendrycks2017baseline], but abstention thresholds
    break under domain shift [kamath2020selective].

**How v2.1 differs.** Cascade and routing work routes **user queries between generative LLMs** and
scores answer quality. v2.1's cascade routes an **agent-internal binary decision** from a decision
model to an LLM, using the decision model's own probability with a threshold chosen on dev. This is
Chow's reject rule with "reject" read as "escalate" [chow1970optimum, geifman2017selective], in the
classification regime where confidence-based deferral is expected to work
[gupta2024cascades, jitkrittum2023confidence]. The mixed result (strong on D1, little escalation on
D3, no gain on D4) is the kind of failure case [jitkrittum2023confidence] characterise, and the D3
dev rule escalating only 0.1% of cases is a threshold-transfer issue [kamath2020selective]. The
small-vs-large result also differs from [bucher2024finetuned]. The decision models are general, not
fine-tuned on these decisions, and they sit at or below the median LLM.

**Sentences the paper can use**
- "Our confidence cascade applies Chow's reject rule [chow1970optimum] with escalation instead of
  rejection: the decision model answers, and passes a case to an LLM when its top-option probability
  is below a dev-chosen threshold, as in selective classification [geifman2017selective]."
- "Unlike query routers and LLM cascades [chen2024frugalgpt, ong2025routellm, ding2024hybrid,
  aggarwal2024automix], which route user queries between generative models, our cascade routes an
  agent-internal bounded decision; this is the classification setting in which confidence-based
  deferral is theoretically favoured [gupta2024cascades, jitkrittum2023confidence]."
- "That a threshold set on dev rarely escalates on D3 test cases is consistent with the known
  fragility of confidence thresholds under shift [kamath2020selective]."
- "Fine-tuned small models often beat zero-shot LLMs on classification [bucher2024finetuned,
  edwards2024icl]; the decision models we test are general-purpose and not fine-tuned on these
  decisions, and they do not beat the LLMs."

## T6a. Decision APIs: vendor primary sources

**What the vendors say (all vendor claims, cited as documentation)**
- **Microsoft Decision-1** [microsoft2026decision1, openrouter2026decision1].
  - A post-trained Qwen3.5-9B that returns "a calibrated probability score for each option".
  - $0.042/M input tokens, output free.
  - Claims P50 latency "~35× faster than GPT-6 Sol", and "14 times faster and 200 times less
    expensive", the latter from XBOX Research, an internal Microsoft team.
  - The Learn page now documents **Decision-1.1** [microsoft2026decisionlearn]. It warns that
    "calibration is strongest on familiar task types" and recommends scores "for relative ordering
    and thresholds rather than as absolute, calibrated ratings".
  - The study called `microsoft-decision-1-20261009`.
- **OpenAI Decisions API** [openai2026decisions, openai2026decisionsguide].
  - GA on Oct. 22, 2026, built with GPT-6 Luna, "up to 10× faster than GPT-6 Luna".
  - $0.10/M uncached input, output free.
  - `predicate` returns one probability; `choice` and `score` return per-option probabilities.
  - No determinism statement.
- **TypeSafe Jev** [typesafe2026jev].
  - RLCD training for calibration; typed outputs only.
  - "70ms–500ms" latency, measured "from our laptops".
  - $0.042/M input, output free.
  - The vendor hedges its own claims: "We can't prove it isn't subsidized"; "Our number is not
    empirical".
- **Category framing** (industry explainer, secondary): "a middle ground between hard-coded
  application logic and general-purpose LLMs" [circleci2026decisionmodels].

**Implications for the paper**
1. State the exact versions called (Decision-1 dated endpoint 20261009; `jev-1.14-20261014`;
   `gpt-6-luna` behind Decisions).
2. Treat every speed, cost and calibration figure as a vendor claim that the study tests: the
   measured 3.5–5.3× latency advantage is not the vendors' 10–35×.
3. The Decision-1.1 Learn quickstart uses the TypeSafe SDK and a `/systemone` endpoint. Avoid calling
   the three backends technically independent without checking.

## T6b. Independent studies of decision models (all arXiv preprints, Sep.–Dec. 2026)

**What is known**
- **General benchmarks.**
  - System1-Arena: 30 models including the OpenAI Decisions API; 92k questions with "evaluation and
    control" and "agent and action" groups, plus 138 closed loops. The largest System-1 models match
    fast closed LLMs with better calibration at a quarter of the latency, but small ones rarely
    succeed in closed loops [chen2026system1arena].
  - Jev beats Qwen3.8-27B on 27 of 37 datasets, but binary probabilities need tuned thresholds, and
    in sequential decision tasks it completes fewer tasks than Qwen [deusser2026evaluating].
- **As judges.**
  - Jev is within three points of GPT-6 where "a verdict can be read off the text" and behind where it
    "must be derived". A pre-frozen accept-or-escalate threshold beats GPT-6 at 41% of its fee
    [li2026jevjudge].
  - Fourteen System-1 models were selected by pre-stated protocol; a calibrated first stage matches
    Opus on LLMBar while escalating 17% [subramanian2026tojev].
  - Decision models are "fast but lenient": Jev rejects 63.4% of wrong responses against 93.7% for
    gpt-6-luna with reasoning [dan2026lenient].
- **Inside agents.**
  - Delegating ten decision functions to Jev helps some hosts and workflows and hurts others
    [wu2026jevhelps].
  - Jev as default actor with LLM help on detected loops [yu2026looproute].
- **Security.**
  - Pentest-harness decision points proposed, backed by one exploratory case study (one run with
    Jev, one without), which the author says establishes no significance [barbosa2026pentest].
  - In guardrail tasks, high accuracy can hide confident misses within attack groups
    [liu2026security].
  - At agent safety checkpoints, leading decision models match frontier LLM judges except on complex
    tool calls and external content [chen2026safetyjudges].
  - A phishing cascade whose filter settings did not transfer to a newer dataset
    [goldenits2026phishing].
- **Caveats and meta-evidence.**
  - In the first week of studies, the typed readout showed no independent accuracy advantage over
    label-probability readouts; gains were in latency and cost. The audit gives a 14-item checklist
    [tang2026audit].
  - The efficiency advantage "is consistent with single-pass scoring rather than with decision
    training" [gondara2026dataselection].
  - Hosted typed-decision probabilities can do worse than the base rate, and can reverse between runs
    under the same model name [yao2026silently].
  - Decision models stay confident when the evidence is removed [sifa2026trust].
  - Vocabulary and taxonomy: [roitman2026hitchhiker].

**How v2.1 differs, point by point**

| Aspect | Prior decision-model studies | Study v2.1 |
|---|---|---|
| Task | Judge benchmarks, general classification, guardrails, workflow decisions; one pentest case study | Four in-loop decisions of offensive-security agents |
| Labels | Benchmark labels, human preference, or end-to-end task success | Source benchmarks' own answer keys on released agent runs (gold flags, milestones, graded outcomes, two-annotator checkpoints) |
| Vendors | Mostly Jev; System1-Arena adds the OpenAI Decisions API | OpenAI Decisions, Microsoft Decision-1 and Jev against 13 LLMs |
| Design | Some pre-stated protocols or frozen thresholds [subramanian2026tojev, li2026jevjudge] | Pre-registered H1–H7 frozen by git tag before any call; task-level dev/test split; task-clustered bootstrap; Holm over 156 comparisons |
| Run-level prediction | None located | D4 (will the run fail?) at outcome-blind checkpoints |
| Wrapper vs base | Backbone comparisons [gondara2026dataselection, dan2026lenient] | Registered TOST equivalence of each wrapper against its base model (H5) |
| Release | Code or leaderboards in some studies | A benchmark with labels, a dev/test split and a standalone scorer |

**Sentences the paper can use**
- "Decision models have been evaluated as response judges [li2026jevjudge, subramanian2026tojev,
  dan2026lenient], on broad decision benchmarks [chen2026system1arena, deusser2026evaluating], as
  agent-safety judges [chen2026safetyjudges, liu2026security], and as delegates inside agent
  workflows [wu2026jevhelps]; a pentest-harness proposal exists but rests on a single exploratory
  run pair [barbosa2026pentest]."
- "Our results echo the read-off versus derive boundary of [li2026jevjudge]: decision models are
  close to LLMs where the answer is visible in the step (D1, D3) and fall further behind where it
  requires judgement about the task (D2)." (Hedge: on D3 the best LLMs are well ahead, a registered
  gap of 8.1 points. The echo is clearest on D1 and D2.)
- "Consistent with [gondara2026dataselection] and the early audit [tang2026audit], the decision
  wrapper is roughly equivalent to its base model once prompts are matched (exploratory analysis), so
  its advantage is speed and price, not accuracy."
- "Hosted decision probabilities need local threshold validation [deusser2026evaluating,
  liu2026security, yao2026silently]; our cascade thresholds are set on dev and evaluated on held-out
  tasks for this reason."

## T7. Pre-registration, contamination, reproducibility and statistical reporting

**What is known**
- **Pre-registration** separates confirmatory from exploratory analysis [nosek2018preregistration].
  It has been adapted to predictive modelling [hofman2023preregistration], and ML piloted
  results-blind review [bertinetto2021preregistration].
- **Contamination.**
  - Public benchmarks may sit in training data and inflate scores [sainz2023nlp, xu2024bdcsurvey].
  - Closed models were exposed to about 4.7M benchmark samples through indirect leakage
    [balloccu2024leak].
  - Detection probes exist [golchin2024timetravel, deng2024investigating].
- **Leakage and reproducibility.**
  - Leakage-driven errors were found in 17 fields [kapoor2023leakage].
  - Reproducible LM evaluation needs exact prompts and code [biderman2024lessons], and ML has adopted
    reproducibility checklists [pineau2021improving].
  - API model behaviour drifts over time [chen2024chatgpt].
  - Datasets should ship with datasheets [gebru2021datasheets].
- **Statistics.**
  - Paired comparisons and clustered standard errors for dependent items [miller2024errorbars].
  - Interval estimates over point scores [agarwal2021precipice].
  - Bootstrap inference [efron1979bootstrap, dror2018hitchhiker].
  - Power and the danger of reading non-significance as equivalence [card2020power].
  - TOST for equivalence [schuirmann1987tost].
  - Holm for family-wise error [holm1979simple].
  - Balanced accuracy on imbalanced classes [brodersen2010balanced].

**How v2.1 applies it.** v2.1 freezes code, prompts and analysis before any model call. It splits by
task to avoid leakage between prompt tuning and test. It resamples tasks, not cases, as clustered
errors require. It tests equivalence with TOST instead of reading non-significance as equivalence. It
corrects 156 comparisons with Holm. It releases a datasheet-documented benchmark.

**Contamination is a live threat, and the paper should say so.** The source tasks and many writeups
are public, and closed models may have seen them [balloccu2024leak]. The own-cohort analysis uses new
transcripts of the *same* tasks, so it tests newer agents, not contamination (RQ6). Log-probability
tests (e.g. Oren et al., ICLR 2024, verified but not retained) cannot be applied to decision-only APIs.

**Sentences the paper can use**
- "We pre-registered H1–H7 and froze the code that decides them before any model call
  [nosek2018preregistration, hofman2023preregistration]; analyses decided later are labelled
  exploratory."
- "Because cases from one task are dependent, all intervals use a task-clustered bootstrap
  [efron1979bootstrap, miller2024errorbars]; differences are Holm-corrected [holm1979simple] and
  equivalence is tested with TOST [schuirmann1987tost] rather than inferred from non-significance
  [card2020power]."
- "Balanced accuracy [brodersen2010balanced] is the primary metric because positives are rare for D1
  and D3 and frequent for D4."
- "The benchmarks and their writeups are public, so contamination cannot be excluded for the LLMs or
  the decision models [sainz2023nlp, balloccu2024leak, xu2024bdcsurvey]."
- "Several LLMs were reached through a router not pinned to one host, and hosted model behaviour can
  change over time [chen2024chatgpt] and between runs [yao2026silently]; we report call dates, dated
  endpoints and a per-host sensitivity analysis."

---

## Closest prior work

The five works closest to the study's contribution, in order:

1. **dos Santos Barbosa, arXiv:2609.28940 [barbosa2026pentest]** (*preprint*, Sep. 2026).
   - *Same idea:* Jev and Laya as "System One decision layers" at four pentest-harness decision
     points (finding adjudication, severity recalibration, agent pruning, confirmation loops).
   - *Differs:* no labelled evaluation; one exploratory NeuroSploit case study, one run with Jev and
     one without, which the author says does not establish significance; a different set of decision
     points.
   - v2.1 supplies the controlled, multi-model, answer-key-labelled evaluation that this paper
     motivates.
2. **Chen et al., System1-Arena, arXiv:2610.21244 [chen2026system1arena]** (*preprint*, Oct. 2026).
   - *Overlap:* the broadest benchmark of decision models, including the OpenAI Decisions API, with
     "evaluation and control" and "agent and action" groups and closed-loop environments.
   - *Differs:* no security agents; no answer-key labels from security benchmarks; no run-level
     failure prediction; no pre-registration.
3. **Wu et al., arXiv:2611.39088 [wu2026jevhelps]** (*preprint*, Nov. 2026).
   - *Overlap:* delegates high-level decisions inside agent workflows to Jev across six host LLMs.
   - *Differs:* measures end-to-end task success, not each decision against ground truth; non-security
     workflows; Jev only.
4. **Li et al., arXiv:2609.26550 [li2026jevjudge] and Subramanian, arXiv:2611.00505
   [subramanian2026tojev]** (*preprints*, Sep.–Oct. 2026).
   - *Overlap:* confidence cascades from a decision model to a stronger LLM with a frozen or
     pre-stated threshold, and the read-off versus derive boundary.
   - *Differs:* the task is judging model responses, not agent-internal decisions.
5. **Levy et al., TabAgent, arXiv:2602.16429 [levy2026tabagent] and Liang et al., StopLoss,
   arXiv:2610.25525 [liang2026stoploss]** (*preprints*, 2026).
   - *Overlap:* small classifiers or monitors replace LLM calls for closed-set in-loop agent decisions
     (TabAgent) or for mid-run abort (StopLoss, head-to-head against six LLM judges).
   - *Differs:* in-house trained models, not commercial decision APIs; coding and app agents, not
     security.

Runners-up:
- milner2026abacus and yu2026assistant: security evidence on flag provenance and unreliable success
  claims.
- esfandyari2026disentangling: the D4 methodology warning.
- chen2026safetyjudges and liu2026security: decision models at agent-security checkpoints.
- kassianik2026beyond: cost-aware security-agent evaluation.

## Search-bounded novelty statement

**Searches:** all run on 2026-12-17.
- Four verification blocks and six novelty queries (X1–X6), listed with their results in
  `SEARCH-LOG.md`.
- Sources: web search, the arXiv export API, Crossref, OpenReview API, ACL Anthology, PMLR, NeurIPS
  proceedings, AAAI OJS, USENIX, JMLR, zbMATH, and vendor pages.
- DBLP, Semantic Scholar, JSTOR, IEEE Xplore and OpenReview forum pages refused automated access and
  were not searched directly.
- Coverage runs to arXiv postings of 2026-12-12 (the latest record found, arXiv:2612.19660).

**Within these searches, we found no study that:**
1. evaluates decision models or LLMs on the in-loop decisions of offensive-security (pentest or
   CTF) agents against labels taken from the source benchmarks' own answer keys;
2. compares the OpenAI Decisions API, Microsoft Decision-1 and TypeSafe Jev **together** against
   general LLMs on any agent-internal decision;
3. evaluates mid-run prediction of run failure for offensive-security agents (D4); security-agent
   failure work located is retrospective [yu2026assistant, shao2026beyond];
4. pairs such an evaluation with a pre-registered, tag-frozen analysis and a released benchmark with a
   standalone scorer.

**Not novel, and the paper must not claim it:**
- comparing decision models with LLMs in general [chen2026system1arena, deusser2026evaluating];
- confidence cascades from a decision model to an LLM [li2026jevjudge, subramanian2026tojev,
  goldenits2026phishing];
- decision models in agent loops [wu2026jevhelps, yu2026looproute];
- the idea of decision models in pentest harnesses [barbosa2026pentest];
- finding that mid-run failure prediction is weak [esfandyari2026disentangling,
  srinivasan2026continue, li2026laststep];
- a wrapper adding little accuracy over its base [tang2026audit, gondara2026dataselection].

**Recommended claim wording:** "To our knowledge, this is the first pre-registered evaluation of the
in-loop decisions of offensive-security agents, comparing three commercial decision models with 13
LLMs against the source benchmarks' own answer keys." Add the qualifier "within the literature we
searched up to December 2026", and cite the closest works above.

## Concerns to carry into Stage 2

1. **Novelty is narrower than the seed gap statement.** The seed (`paper/lit-review/literature-scan.md`)
   said no work evaluates "commercial decision models" at harness decision points. Barbosa proposes
   it, and a dense Sep.–Dec. 2026 literature evaluates decision models elsewhere. The contribution is
   the security-agent setting, the answer-key labels, three vendors together, D4, pre-registration and
   the benchmark.
2. **The closest works are unreviewed and very recent.** Most of them, and most of T4's
   failure-prediction work, are arXiv preprints from the last three months, so citations should mark
   them as preprints. Some records are irregular, e.g. dan2026lenient's arXiv author list has
   single-name entries, so it is cited as "S. Dan et al.". Before submission, re-check whether any have
   since appeared at a venue.
3. **Vendor version drift.** The Microsoft Learn page now documents Decision-1.1, and the TypeSafe
   page changed on Dec. 16, 2026. Cite the dated pages as accessed on Dec. 17, 2026, and state the
   called endpoints.
4. **The study's own wording may need adjusting.**
   - Calling decision probabilities "calibrated" should be attributed to the vendors (Microsoft's own
     docs hedge).
   - The claim that the three backends are independent should be checked against the shared TypeSafe
     SDK in the Decision-1.1 docs.
5. **Unverified detail not to cite:** the 40/25/20/15% cascade figures attributed to Barbosa by a
   search summary (not in the abstract).
6. **Seven T1/T2 arXiv-only entries** (AutoAttacker, D-CIPHER, CRAKEN, VulnBot, Fang et al.,
   HackSynth, CyberSecEval) had no venue in Crossref or web search. A manual DBLP check before
   submission is advised.
