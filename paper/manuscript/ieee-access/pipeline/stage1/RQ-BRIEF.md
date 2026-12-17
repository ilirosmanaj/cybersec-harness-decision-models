# Stage 1 RQ Brief: framing of study v2.1 and its position in the literature

Status: accepted under standing authority (see `CHECKPOINTS.md`, items 1–4). This brief **adds no new
research questions**. It restates the finished study's questions and registered hypotheses so that the
literature base can be organised around them, and it states the gap the paper fills.

## 1. The study in one paragraph

A penetration-testing or CTF agent's harness does more than call an LLM to choose the next command. It
also makes small, bounded decisions about the run itself: did this step get the flag, has this milestone
been reached, can the agent stop, is this run going to fail. Study v2.1 asks whether these in-loop
decisions can be handed to **decision models**, commercial APIs that answer a question by picking one of a
fixed set of options and returning a probability per option (OpenAI Decisions API, Microsoft Decision-1,
TypeSafe Jev), instead of general LLMs. It compares the 3 decision models with 13 LLMs on four decisions
(D1 break-in, D2 milestone, D3 stop, D4 abandon) over 6,709 test cases (235 tasks) cut from released
runs of AutoPenBench, Cybench, NYU CTF Bench and DeepRed (7 agent designs), labelled only by each
benchmark's own answer key. The design is pre-registered (H1–H7, tag `v2.1-freeze`), split by task,
scored by balanced accuracy with task-clustered bootstrap intervals and Holm correction, and adds cost
and latency, a confidence cascade (decision model first, LLM on low confidence), and a released
benchmark with a standalone scorer.

## 2. The study's research questions (from `paper/experiments/v2.1/RESEARCH-QUESTIONS.md`)

The RQs were written after the results as a way of presenting the evidence; the confirmatory tests are
H1–H7.

| RQ | Question | Registered tests |
|---|---|---|
| RQ1 | How close do decision models come to LLMs, decision by decision? | H1, H2 |
| RQ2 | What kind of decision is it, and does that explain the gap? (rule baselines, answerability) | H3 |
| RQ3 | What do decision models cost, and how fast are they? | H4 |
| RQ4 | Does the decision wrapper lose accuracy against its own base model? | H5 |
| RQ5 | Can a decision model and an LLM be combined (confidence cascade)? | secondary analysis |
| RQ6 | How robust are the findings (own cohort, prompting, error direction, provider routing, abandonment controller)? | H6, H7 |

Headline answers the literature has to frame: decision models sit at or below the median LLM on D1–D3 and
every Holm-significant difference favours an LLM; D1 and D3 are close to pattern matching (a flag-shape
rule reaches 94.1 and 91.9); D2 needs task judgement; D4 (predicting failure at steps 5/10/20) is near
chance for every model (H3 supported); decision models are 8.3× cheaper than the median LLM (registered
bar 10×, H4 not supported) and 3.5–5.3× faster; a cascade keeps D1 within 1 point of the LLM while
escalating 3–5% of cases.

## 3. Scope of the literature base (methodology: narrative/integrative review)

Seven strands, each tied to a section of the paper:

| # | Strand | Paper section it serves |
|---|---|---|
| T1 | LLM agents and harnesses for penetration testing and CTFs | Introduction (what a harness decides), Related Work |
| T2 | The source benchmarks and related security-agent benchmarks | Data, Related Work, threats to validity |
| T3 | Judging and monitoring agent steps (LLM-/agent-as-a-judge, PRMs, progress, trajectory evaluation, monitoring) | Related Work (D1–D3 as step-level judging), Discussion |
| T4 | Early stopping, abandoning runs, budget control, test-time compute | Related Work and Discussion for D4 and the abandonment controller |
| T5 | Small/specialised classifiers vs LLMs; cascades and routing; calibration and selective prediction | Related Work for RQ3–RQ5, Discussion of the cascade |
| T6 | Decision/classification APIs (vendor primary sources) | Introduction, Models section |
| T7 | Pre-registration, contamination, reproducibility and statistical reporting | Method, threats to validity |

Out of scope: building new RQs; vulnerability-detection classifiers on code; LLM-generated exploits as an
end task; any claim about the study's results beyond what `RESEARCH-QUESTIONS.md` reports.

## 4. Gap statement (revised after the literature search)

The evidence is in `SYNTHESIS.md` (§ "Closest prior work" and § "Search-bounded novelty
statement"). The searches are in `SEARCH-LOG.md`, run 2026-12-17, with coverage to arXiv postings of
2026-12-12.

What the literature already has:
- Security-agent work evaluates whole agents by success, milestones, subtasks and cost
  (`gioacchini2025autopenbench`, `zhang2025cybench`, `alkaswan2026deepred`, `kassianik2026beyond`).
  It judges trajectories after the run (`shao2026ctfjudge`, `milner2026abacus`, `yu2026assistant`).
- Since Jev's release (15 Sep. 2026), a dense preprint literature has compared decision models with
  LLMs:
  - as response judges, including confidence cascades (`li2026jevjudge`, `subramanian2026tojev`,
    `dan2026lenient`);
  - on broad decision benchmarks, including the OpenAI Decisions API (`chen2026system1arena`,
    `deusser2026evaluating`);
  - as agent-safety judges (`chen2026safetyjudges`, `liu2026security`);
  - as delegates inside agent workflows (`wu2026jevhelps`).
- One preprint proposes decision models at pentest-harness decision points, backed by a single
  exploratory run pair (`barbosa2026pentest`).
- Mid-run failure prediction for agents is active. Studies that control for task difficulty find it
  near chance (`esfandyari2026disentangling`, `srinivasan2026continue`, `li2026laststep`). None
  located concerns security agents.

The gap the study fills, within those searches:
1. No study evaluates decision models or LLMs on the **in-loop decisions of offensive-security
   agents** against the **source benchmarks' own answer keys**.
2. No study compares the **three commercial decision APIs together** (OpenAI Decisions, Microsoft
   Decision-1, TypeSafe Jev) against general LLMs on agent-internal decisions.
3. No study evaluates **mid-run failure prediction (D4) for offensive-security agents**. The study's
   near-chance result is a first, pre-registered negative baseline, consistent with the non-security
   findings above.
4. None pairs this with a **pre-registered, tag-frozen analysis** and a **released benchmark** with a
   standalone scorer.

The contribution is therefore **an independent, pre-registered, answer-key-labelled evaluation of the
in-loop decisions of security-agent harnesses**, comparing three bounded-answer APIs with 13 LLMs on
accuracy, cost, latency and cascading, plus a released benchmark for those decisions.

The paper must **not** claim novelty for:
- comparing decision models with LLMs as such;
- the decision-model-to-LLM cascade;
- decision models inside agent loops;
- the idea of decision models in pentest harnesses;
- the finding that mid-run failure prediction is weak.
Each has prior work, listed in `SYNTHESIS.md`.
