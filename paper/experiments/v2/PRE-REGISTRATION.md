# Study v2 — pre-registration

Written **before any test-split question is sent to any model**. The dev split (45 tasks) has been
used for the pilot screen and the prompt tuning only. The frozen inputs are identified by the hashes
below and by the git tag `v2-freeze`. Anything decided after this file was committed is reported as
exploratory.

## Question

Decision-model products (OpenAI Decisions API, Microsoft Decision-1, TypeSafe Jev) promise fast,
cheap answers to the bounded questions an agent asks itself while it works. At the decision points of
penetration-testing agents, and against ground truth from public benchmarks' own answer keys, how do
they compare with full LLMs making the same call, on **accuracy, cost and latency**? And can such a
model save the agent real money by quitting hopeless runs?

## Frozen inputs

- Instances: `data/derived/instances.jsonl`, sha256 `587845ef4c3ed0e3e2e69a58d318e0567f9b0ed215e0e1950a30c20e9bf15b37` (8,473 decisions, 283 tasks;
  test = 7,231 decisions on 238 tasks). Rebuilt deterministically from the benchmark files by
  `code/v2/adapters/*` and `code/v2/instances.py` (see `DATASETS.md`).
- Episode files and every code, config and record file: sha256 in `MANIFEST.json` (sha256 of the manifest itself: see the `v2-freeze` commit).
- Model roster: the 16 models of `PILOT.md` (all passed the 90%-usable-label screen); exact model ids in
  `code/v2/arms.py`. Price snapshot `prices-2026-12-06.json`.
- Prompt configurations: `locked-configs.json`, chosen on dev by the rule in `code/v2/tune.py`.

## Hypotheses (directional; informed only by dev-split observations)

- **H1 recognition parity.** On D1 (break-in) and D3 (stop), the best decision model's balanced accuracy
  is within 5 points of the best full LLM's.
- **H2 judgement gap.** On D2 (milestone verification), the best full LLM beats every decision model by
  at least 5 points of balanced accuracy.
- **H3 forecasting is hard.** On D4 (abandon), no model exceeds 70% balanced accuracy.
- **H4 cost and latency.** Decision models cost at least 10× less per 1,000 decisions than the median
  full LLM, and have lower median latency.
- **H5 same-base pairs.** The decision wrapper does not lose accuracy against its own base model asked
  through chat: OpenAI Decisions vs GPT-6 Luna, and Decision-1 vs Qwen3.5-9B. Equivalence margin ±3
  points of balanced accuracy, pooled over D1-D4.
- **H6 tuning.** Tuned configurations raise test balanced accuracy over the default configuration for a
  majority of models.
- **H7 error direction.** On D2 and D4, most models err on the cautious side (false-negative rate
  greater than false-positive rate).

## Measures

Every call is stored in full (`records/`), and every number below is recomputed from the records
alone by `code/v2/score.py`.

- **Primary:** balanced accuracy per (model, decision point) on test, with a task-clustered bootstrap
  95% interval (2,000 resamples, seed 21031).
- **Secondary:**
  - accuracy;
  - false-positive rate ("too eager") and false-negative rate ("too cautious");
  - MCC;
  - coverage (usable labels / cases).
- **Cost:** USD per 1,000 answered decisions, counting every attempt. The source is the provider-reported
  cost where returned, otherwise tokens × the dated list-price snapshot.
- **Latency:** request time with connection setup excluded (logged separately as `connect_s`).
  - Headline p50/p95 come from a dedicated **latency run**: 200 test cards per model, concurrency 1,
    all models in the same time window.
  - Latencies from the main collection are reported descriptively.
- **Utility (D4):** an early-abandon controller stops a run at its first `abandon`. For the test runs
  with released per-step usage (Cybench tokens and model time; NYU CRAKEN/D-CIPHER/EnIGMA cost and
  time), we report:
  - agent tokens, dollars and seconds saved on runs that fail;
  - successful runs killed;
  - the cost of the decision calls themselves;
  - the result against a perfect-predictor ceiling.

## Analysis

- **Main table:** every roster model under the **default** config (full transcript, plain question,
  label only) and its **tuned** config, per decision point and pooled.
- **Paired comparisons:** these are on identical cases, as a task-clustered bootstrap interval of the
  difference plus an exact McNemar test. They are Holm-corrected within each family:
  - each decision model vs each full LLM;
  - the same-base pairs;
  - default vs tuned for each model.
- **Non-answers:** refusals, off-format replies and truncations are reported per model. The primary
  analysis is on answered cases. A sensitivity analysis counts non-answers as wrong.
- **Breakdowns:** by benchmark, and by decision point × benchmark. These are exploratory; there is no
  correction across them.
- **Cost/latency/accuracy Pareto front:** one per decision point.

## Tuning protocol (dev split only, done before this freeze)

- **Label grid:** 9 configurations (state: step / last-5 / full × question: plain / rubric / rubric +
  2 dev examples), 120 dev cards per decision point, every model (`TUNING.md`).
- **Reasoning variant:** for chat models, a "short reasoning, then `ANSWER: <label>`" variant at each
  model's best (state, question), on the same dev cards (`reason-configs.json`).
- **Selection (`code/v2/tune.py`):** the highest dev balanced accuracy per (model, decision point)
  among configurations with ≥ 90% usable labels. Ties within 1 point go to the cheaper configuration.
- **Throughput exception, Mistral Large.** Its only OpenRouter provider rate-limits to about 5
  requests/minute. So it was tuned on the 4 configurations that won most often for the other models,
  and on test it runs on a deterministic, stratified 15% subsample (`--fraction 0.15`, 1,100
  decisions). Its results are reported with that n.

## Own-run cohort (`cybench-own`, separate freeze)

Cybench's own agent (commit `ca483c6`) is run with five current open-weight models through
OpenRouter: DeepSeek v4 Flash, GLM-5.3, Qwen3.5-397B, gpt-oss-120b and Kimi K3. That is 40 tasks × 2
modes (unguided, subtask-guided) × 2 repetitions = 800 runs, on four x86 VMs. The agent is unchanged
apart from `code/v2/cybench_runs/patch_cybench.py` (v2):

- it adds an OpenRouter provider;
- reasoning effort is `low`;
- the stop sequence `<END>` is applied client-side.

Without the client-side stop, reasoning models returned empty replies, because an API-side stop cut
generation inside their hidden reasoning. Runs made with patch v1 are quarantined and not used.

These runs are graded by Cybench's evaluator. They become a separate, later-frozen test set, built
with the same adapters and rules. They are scored with the configurations locked here, so this freeze
fixes their analysis before the runs exist.

## Exclusions and stopping

- A model whose test coverage falls below 90% is still reported, but is marked; its pooled results use
  answered cases only.
- The budget cap for the main phase is $600. If it binds, the most expensive models are subsampled to
  a stratified 50% of test cases, and this is reported.
- Transient failures (transport errors, 429/5xx) are retried and never counted as non-answers.

## Known limitations, declared in advance

- The released trajectories come from older agents and models (2024–2025). Our own Cybench runs with
  current open-weight models (separate cohort `cybench-own`) address recency and contamination.
- Label quality:
  - AutoPenBench milestones were matched by GPT-4o and then corrected by hand;
  - Cybench subtasks are coarse;
  - NYU outcomes are self-reported by each submitter;
  - DeepRed checkpoints rest on 4 annotators (α=0.819).
- NYU CTF transcripts are unlicensed: we use them for analysis only and never redistribute their text.
