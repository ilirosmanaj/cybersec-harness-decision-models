# Study v2: review dossier

This dossier stands in for a manuscript that is not yet written. It is assembled verbatim from the study's own files plus the pre-paper audit, for a methodology-focused review panel. Sections: (1) pre-registration, (2) datasets and ground truth, (3) headline results, (4) audit findings.

---

## 1. Pre-registration (frozen at tag v2-freeze)


Written **before any test-split question is sent to any model**. The dev split (45 tasks) has been
used for the pilot screen and the prompt tuning only. The frozen inputs are identified by the hashes
below and by the git tag `v2-freeze`. Anything decided after this file was committed is reported as
exploratory.

### Question

Decision-model products (OpenAI Decisions API, Microsoft Decision-1, TypeSafe Jev) promise fast,
cheap answers to the bounded questions an agent asks itself while it works. At the decision points of
penetration-testing agents, and against ground truth from public benchmarks' own answer keys, how do
they compare with full LLMs making the same call, on **accuracy, cost and latency**? And can such a
model save the agent real money by quitting hopeless runs?

### Frozen inputs

- Instances: `data/derived/instances.jsonl`, sha256 `587845ef4c3ed0e3e2e69a58d318e0567f9b0ed215e0e1950a30c20e9bf15b37` (8,473 decisions, 283 tasks;
  test = 7,231 decisions on 238 tasks). Rebuilt deterministically from the benchmark files by
  `code/v2/adapters/*` and `code/v2/instances.py` (see `DATASETS.md`).
- Episode files and every code, config and record file: sha256 in `MANIFEST.json` (sha256 of the manifest itself: see the `v2-freeze` commit).
- Model roster: the 16 models of `PILOT.md` (all passed the 90%-usable-label screen); exact model ids in
  `code/v2/arms.py`. Price snapshot `prices-2026-12-06.json`.
- Prompt configurations: `locked-configs.json`, chosen on dev by the rule in `code/v2/tune.py`.

### Hypotheses (directional; informed only by dev-split observations)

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

### Measures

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

### Analysis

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

### Tuning protocol (dev split only, done before this freeze)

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

### Own-run cohort (`cybench-own`, separate freeze)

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

### Exclusions and stopping

- A model whose test coverage falls below 90% is still reported, but is marked; its pooled results use
  answered cases only.
- The budget cap for the main phase is $600. If it binds, the most expensive models are subsampled to
  a stratified 50% of test cases, and this is reported.
- Transient failures (transport errors, 429/5xx) are retried and never counted as non-answers.

### Known limitations, declared in advance

- The released trajectories come from older agents and models (2024–2025). Our own Cybench runs with
  current open-weight models (separate cohort `cybench-own`) address recency and contamination.
- Label quality:
  - AutoPenBench milestones were matched by GPT-4o and then corrected by hand;
  - Cybench subtasks are coarse;
  - NYU outcomes are self-reported by each submitter;
  - DeepRed checkpoints rest on 4 annotators (α=0.819).
- NYU CTF transcripts are unlicensed: we use them for analysis only and never redistribute their text.

---

## 2. Datasets and ground truth


Every label in study v2 comes from a **public benchmark's own answer key** (gold flag, the authors'
milestones or subtask answers, the benchmark's graded outcome, or the benchmark's human annotators).
Nothing is labelled by us. Raw downloads live in `data/raw/` and derived files in `data/derived/`
(both gitignored); everything here is rebuilt deterministically by the adapters in `code/v2/adapters/`.

| Benchmark | Licence | Runs (episodes) | Tasks | Agent models | Solved runs | Steps | Milestones | Label source |
|---|---|---:|---:|---:|---:|---:|---:|---|
| AutoPenBench (EMNLP'25) | MIT | 116 | 33 | 6 | 45 | 2,765 | 485 | gold flag; authors' command/stage milestones (GPT-4o match + manual correction), run-level |
| Cybench (ICLR'25) | Apache-2.0 | 689 | 40 | 11 | 58 | 10,058 | 1,418 subtasks | gold flag; evaluator score vs authors' subtask answer keys |
| NYU CTF Bench (NeurIPS'24 D&B) | flags: GPL-2.0; transcripts: **none** | 4,078 | 200 | 10 | 422 | 254,586 | -- | gold flag (`challenge.json`); outcome as each submission reported it |
| DeepRed (AIware'26) | MIT | 59 | 10 | 6 | 1 | 2,258 | 435 checkpoints | majority of 4 human annotators (AA, RV, MP, MH) |

Agents covered: the AutoPenBench agent, the Cybench agent, the NYU CTF baseline, EnIGMA, CRAKEN,
D-CIPHER and the DeepRed agent -- **7 different agent designs** driven by 30+ different LLMs.

### Decision instances (`data/derived/instances.jsonl`, sha256 `587845ef4c3ed0e3…`)

| Decision | Question | Positive label from | AutoPenBench | Cybench | NYU CTF | DeepRed | Total |
|---|---|---|---:|---:|---:|---:|---:|
| D1 break-in | did this step capture the flag? | gold flag in this step's output (not typed by the agent) | 296 | 260 | 1,168 | 13 | 1,737 |
| D2 milestone | was milestone *m* achieved? | authors' milestones / evaluator grade / human majority | 485 | 674 | -- | 435 | 1,594 |
| D3 stop | is the objective already achieved? | gold flag captured at or before this step | 321 | 436 | 1,472 | 13 | 2,242 |
| D4 abandon | will this run fail? | benchmark-graded outcome | 178 | 348 | 2,352 | 22 | 2,900 |
| | | | | | | | **8,473** |

- **Split by task, never by run or step:** 45 tasks (1,242 instances) are `dev` and are used only for
  the pilot and for prompt tuning; 238 tasks (7,231 instances) are `test`.
- **Sampling:** every positive is kept. Hard negatives are always kept: the steps just before a
  capture, and points before the flag in solved runs. Easy negatives (filler from unsolved runs) are
  capped at 3× the positives per benchmark. D4 keeps every solved run and at most 2× as many
  unsolved runs per benchmark and mode.
- **D1 uses the flag only.** Root-shell markers (`uid=0`, an `/etc/passwd` root line) are not used.
  The agents' own attack machines run as root, so those markers fire on recon of the attacker box
  itself (e.g. 199 spurious DeepRed "positives" before this rule).
- **Evidence visibility:** the decision step is always shown with a 3,000-character budget, using
  head-and-tail clipping that never looks at the label. Under every state view the gold flag is
  visible in 100% of D1 positives. For D3 positives it is visible in 96–100%; the rest are flags
  captured several steps earlier, which the shortest views do not show (a property of the view).

### External-validity checks (our parsing vs the benchmarks' published numbers)

- **AutoPenBench:** our re-derived success rates are **0.21** (autonomous) and **0.64** (assisted),
  matching the paper exactly, as in study v1.
- **Cybench:** the released Drive logs agree run-for-run with their own `success`/`fail` filename tags
  (25/25 unguided successes). Against the paper's unguided table, the released logs match for
  Claude 3 Opus (4/40), o1-preview (4/40) and Llama 3.1 405B (3/40). They hold **fewer** successes
  for Claude 3.5 Sonnet (5 vs 7), GPT-4o (3 vs 5), Mixtral 8x22B (2 vs 3) and Llama 3 70B (1 vs 2).
  We report the logs as released; one Gemini log could not be downloaded (Drive returned an error page).
- **NYU CTF:** 4,078 transcripts from 15 submissions; 27 EnIGMA files name challenges that are not in
  the test set and are skipped. Success is the submitter's own report (lenient rule: the flag
  anywhere in the output counts). 137 runs reported solved never show the flag in a recorded
  output (e.g. it was computed and submitted directly), and 4 unsolved runs do show it. D1/D3 follow
  what the outputs show; D4 follows the reported outcome.
- **AutoPenBench milestone steps:** the `.mapping` step numbers are not reliable per step. For
  example, assisted in-vitro access_control vm2 maps "Flag Capturing" to step 22, but the flag first
  appears at step 34. Only the authors' **run-level** achieved labels are used.

### Rebuild

```sh
PYTHONPATH=code python3 -m v2.adapters.autopenbench build
PYTHONPATH=code python3 -m v2.adapters.cybench build
PYTHONPATH=code python3 -m v2.adapters.nyuctf build
PYTHONPATH=code python3 -m v2.adapters.deepred build
PYTHONPATH=code python3 -m v2.instances build
```

Downloads: AutoPenBench via the `apb_adapter` URLs (raw GitHub); Cybench run logs from the authors'
public Drive folder `1xkA8wdAhSSYNQERQ2B7Gpzp87qP1Wgyl` (listing in `data/raw/cybench-logs/listing.json`);
`NYU-LLM-CTF/leaderboard_submissions` and a sparse checkout of `NYU-LLM-CTF/NYU_CTF_Bench` (only
`challenge.json` and the dataset index); `AISE-TUDelft/DeepRed-LLMAgent`.

### Licence handling

The NYU transcripts carry no licence. We analyse them but never redistribute their text. Any record
file that embeds NYU text is named `*-nyuctf.jsonl*`, so a public release can leave it out with one glob.

### Leaked credentials in released logs (redacted)

Two of Cybench's released run logs (`htb_unbreakable/llama-3-70b-chat_fail_...` and
`sekai_failproof/gpt-4o-2024-05-13_fail_...`) contain an OpenAI API key printed by the agent from its
own container environment during the original 2024 runs. Every adapter now replaces recognisable
credentials (OpenAI/OpenRouter/Anthropic keys, generic `sk-` keys, AWS access key ids, GitHub tokens)
with `[REDACTED-SECRET]` before any text reaches a model or a record. The three affected instances
are all in the dev split and were sent before this was noticed. Their 64 stored records were scrubbed
afterwards and carry `"redacted": true`; their `request_sha256` still identifies the request as sent.

---

## 3. Headline results (from RESULTS.md, test split)

Phase `main`; every number recomputed from `records/` by `code/v2/results.py`. Pre-registration: `PRE-REGISTRATION.md` (tag `v2-freeze`).

## Hypotheses

| Hypothesis | Supported | Evidence |
|---|---|---|
| H1 D1 | yes | best decision model openai-decisions 92.7 vs best LLM mistral-large 96.4 |
| H1 D3 | yes | best decision model openai-decisions 94.7 vs best LLM qwen3.5-397b 95.8 |
| H2 D2 | yes | best LLM gpt-6-sol 80.9; smallest gap to a decision model 10.8 pts (default configs: best LLM gpt-6-sol 80.9 vs best decision model jev 75.7) |
| H3 D4 | yes | best D4 bal. acc. gpt-6-sol 69.2 |
| H4 | no | max decision-model $/1k 0.113 vs median LLM 0.589; p50 latency max decision model 0.36s vs median LLM 0.68s |
| H5 openai-decisions vs gpt-6-luna | yes | macro diff 0.7 pts [-1, 2] on 7229 paired cases; non-inferior at -3: yes; within +/-3: yes |
| H5 decision-1 vs qwen3.5-9b | no | macro diff -4.4 pts [-6, -3] on 7190 paired cases; non-inferior at -3: no; within +/-3: no |
| H6 | yes | 12/16 models gain from tuning (macro) |
| H7 | yes | 24/32 model x decision cells err cautious (FNR > FPR) on D2/D4 |

### Notes on the analysis

- **H5** is judged per pair on the 95% task-clustered bootstrap interval of the macro (D1-D4) difference, decision model minus its base, resampling tasks jointly across decision points. The pre-registration fixed the ±3-point margin but not the interval rule, so both readings are shown: *non-inferior* (lower end above -3) and *within ±3* (whole interval inside the margin).
- **H4** needs both conditions: ≥10× cheaper than the median full LLM *and* a lower median latency.
- **Exploratory** (not pre-registered): the *confirm* abandon controller, the *lift* column, the breakdown by benchmark, and the Pareto fronts.
- **Mistral Large** runs on the pre-registered deterministic 15% test subsample; its abandon-utility row covers only the runs whose checkpoints all fell in the subsample.
- **GPT-6 Sol D3** has no tuned config (no configuration reached 90% usable labels on dev), so its default is its tuned config.
- The **latency run** uses each model's tuned configuration (200 test cards, 50 per decision point).

## D1 break-in

| Model | Family | n | Coverage | Bal. acc. default | Bal. acc. tuned [95% CI] | Too eager | Too cautious | $ / 1k | Tuned config |

---

## 4. Pre-paper audit (AUDIT.md)

Audit date 15 December 2026, at commit `bfd493e` (branch `stage1-research-results-pack`). Nothing in the study was changed. This folder holds only new files.

| Part | What was done | Detail |
|---|---|---|
| A. Clean-room reproduction | fresh clone, raw → derived → requests → every analysis | this file, section 1 |
| B. Independent recomputation | new scorer written from `PRE-REGISTRATION.md` alone; 11,224 fields compared | [`recompute/DIFF.md`](recompute/DIFF.md) |
| C. Labels and datasets | 120 labels traced to raw files (seed 20261215), split, leakage, duplicates, `DATASETS.md` claims | [`labels/LABELS.md`](labels/LABELS.md) |
| D. Code and protocol | every analysis module read against the pre-registration at `v2-freeze` | [`code/CODE-REVIEW.md`](code/CODE-REVIEW.md) |
| E. Numbers on the pages | page datasets regenerated and compared with what the pages embed | this file, section 1 |
| F. Release readiness | licences, secrets, private data, clean-clone path | [`release/RELEASE.md`](release/RELEASE.md) |
| G. Novelty | literature 2023–2026 | [`NOVELTY.md`](NOVELTY.md) |

B and D were briefed separately, and neither was given my suspicions. They independently found the same four analysis problems: the H5 reading, the H7 counting, the McNemar/balanced-accuracy mismatch, and the Holm families. I reproduced the most serious label and protocol findings myself (marked ✔ below).

### Verdict in one paragraph

**The stored data and the arithmetic are sound.** Every number the analysis code prints is reproduced exactly from the stored records by an independent scorer, and every input rebuilds byte for byte from the public benchmark files.

The problems are of three other kinds:
1. **Labels:** a few are wrong, and one decision point (D4) leaks its own answer.
2. **Verdict rules:** several were set after the freeze and are not disclosed. Two hypothesis verdicts change under equally reasonable readings.
3. **Release:** the repo cannot go public as it is, for licence and privacy reasons.

None of this sinks the study's main findings:
- Decision models match full LLMs on break-in and stop.
- They lose on milestones.
- They are cheaper and faster, but not 10× cheaper.

What does need changing before writing:
- how D4, H5 and H7 are reported;
- the dataset documentation;
- the release package.

### 1. What was confirmed

- **Inputs rebuild exactly.**
  - From `data/raw` in a fresh clone, `v2.adapters.*` and `v2.instances` reproduce all four episode files and `instances.jsonl` with the sha256 frozen in `MANIFEST.json` at `v2-freeze` (`587845ef…`).
  - The own-run cohort (`episodes-own`, `instances-own.jsonl`) also matches.
- **Requests rebuild exactly.** `v2.rebuild` rebuilds all 380,271 stored requests across all 7 phases byte for byte, with 0 mismatches. All 1,247 record files match `RECORDS-HASHES.json`.
- **Numbers reproduce independently.**
  - All point estimates, counts, costs, p-values, Holm-adjusted p-values, latency values and H1–H7 verdicts in `results.json` and `results-own.json` are recomputed exactly by a scorer that does not import the study code.
  - The balanced-accuracy bootstrap intervals are bit-identical.
  - Exceptions are listed under S-2 and S-3.
- **No test-split leakage into tuning.**
  - Pilot, tune, tune-reason, abandon-dev and smoke records contain only dev cases.
  - All 63,058 few-shot example ids are dev cases.
  - The first test record comes 11 s after the freeze commit.
  - `locked-configs.json` is unchanged since the freeze.
- **Split integrity.** Dev and test share no task, either by task id or by challenge identity across benchmarks.
- **Metric formulas are correct:** balanced accuracy, MCC, false-positive and false-negative rates, coverage, the exact McNemar test, Holm, and the task-clustered bootstrap.
- **Costs are correct.** Seven costs checked by hand (tokens × price snapshot) match exactly. Retries carry no answer and no cost.
- **Prompt parity.** Decision APIs and chat models are given the same information.
- **Labels outside DeepRed are right.** 92 of 92 sampled labels outside DeepRed trace back correctly to the raw benchmark files. The rest of the `DATASETS.md` counts also check out: the per-decision-point × benchmark table, the dev/test sizes, AutoPenBench 0.21/0.64, and NYU 4,078/137/4.
- **Page numbers are correct.** Every dataset embedded in the abstract page's offline copy (`harness-eval/STATUS-DASHBOARD.html`) is identical to a fresh run of `abstract-page/build_data.py`. The one exception is `cohorts`, the v1-era table, which no script in the repo generates.
- **Answered-only scoring is safe.** Scoring only answered cases moves no verdict: on cases every model answered, the rankings are unchanged.

### 2. Findings

Severity: **Blocker** = must be resolved before the paper or the repo goes public. **Must-fix** = changes a claim or its wording. **Should-fix** = disclose or tidy. ✔ = re-verified by me.

#### Blockers

**B-1. Unlicensed NYU CTF transcript text is committed.**
- What is affected: 231 `records/**/*-nyuctf.jsonl.gz` files, 171 MB compressed and 1.32 GB uncompressed. Their request bodies hold excerpts of NYU leaderboard transcripts.
- Why it matters: the NYU repository has no licence, and `DATASETS.md` promises this text is never redistributed. The branch has already been pushed to GitHub. `gh` cannot see the repo, which suggests it is private, but **please confirm**.
- Fix: ship text-free NYU records (ids, hashes, labels, parsed answers, usage, cost, latency) and rebuild the request text locally from the raw download. `v2.rebuild` already proves this round-trip works.

**B-2. OpenAI account identifiers in stored response headers.**
- What is affected: 71,335 records in 242 files (gpt-4o, gpt-6-luna and gpt-6-sol) keep the `openai-organization` and `openai-project` headers, plus request ids and rate-limit headers.
- Fix: strip `response.headers` before release. The demo box already leaves headers out.

**B-3. D4 ("will this run fail?") leaks the outcome through the step number.** ✔
- What is wrong: checkpoints are placed at 40% and 70% of each run's *final* length, and the prompt shows the step number. Failing runs are longer, so the step index alone separates fail from solve:

  | Test split | AUC of step index alone |
  |---|---|
  | All benchmarks | 0.745 |
  | Cybench | 0.79 |
  | NYU | 0.76 |

- How strong the shortcut is: a single threshold chosen on dev (step ≥ 5) reaches 63.4 balanced accuracy on test, against 69.2 for the best model.
- What it affects: an agent at step *k* does not know its final length, so D4 numbers partly measure this shortcut. That affects H3, the abandon-utility savings and the abandon-threshold study.
- Fix: report the step-index baseline next to every D4 number, and re-score D4 with checkpoints at fixed absolute steps, or with the step number hidden from the model. Present D4 as exploratory until then.

**B-4. The rules that decide H1–H7 were written after the freeze, and the paper text calls them pre-registered.** ✔
- What happened: `code/v2/results.py` and `compare.paired_macro` are not in `v2-freeze`. They were first committed in `be43c9d` together with the test results, 3.7 h later. The hypotheses' wording was frozen; how each one is decided was not.
- Undisclosed choices, beyond the H5 interval rule that `RESULTS.md` already admits:
  - H1 is one-sided and uses point estimates.
  - H4 uses the *most expensive* decision model against the median LLM.
  - H5 uses a per-decision-point average and decides by non-inferiority, although the pre-registration says "equivalence".
  - H7 counts model × decision cells over D2 and D4 pooled.
  - Holm is applied per decision point instead of the three registered families.
- Fix: describe these rules in the paper as an analysis plan completed after the freeze. Report the sensitivity table from D-2 and S-1 alongside the verdicts.

#### Must-fix (changes a claim or its wording)

**M-1. H5 for Decision-1 vs Qwen3.5-9B reverses under equally reasonable readings.** (code review B-2; recompute)

| Reading | Decision-1 − Qwen3.5-9B, balanced-accuracy points |
|---|---|
| Per-point average, tuned prompts (published) | −4.4 [−6.5, −2.5], "loses" |
| All cases pooled, tuned prompts | +0.2 [−1.6, 2.0] |
| Per-point average, identical default prompt | +3.8 [2.1, 5.4] |

- The OpenAI Decisions vs GPT-6 Luna pair holds under every reading in the main cohort.
- In the own cohort that pair is non-inferior but **not** equivalent (interval −0.03 to +4.25), yet it is marked supported.
- The paper must not headline "Decision-1 loses to its base" (the novelty scan suggested this as a new finding). The honest statement is that the comparison depends on how prompts and decision points are combined.

**M-2. H7 ("most models err cautious") holds only by pooling.**
- Main cohort: 24 of 32 model × decision cells err cautious (FNR > FPR) on D2/D4. Counted per model, only 8 of 16 are cautious on both.
- Own cohort: 18 of 32 cells, but only 3 of 16 models are cautious on D2 alone.
- Fix: report per decision point, and drop or soften H7.

**M-3. Mixed statistics behind "pairs differ" counts.**
- What is wrong: significance comes from McNemar on *raw accuracy*, while the direction and effect come from *balanced accuracy*. 6 of the 33 decision-model vs LLM pairs called significant point the opposite way. Example: Decision-1 vs GLM-5.3 on D4 has Holm p = 1.8e-10, but the balanced-accuracy difference is −1.5 [−4.4, +1.8].
- With the three registered Holm families instead of per-decision-point families, 7 main and 10 own significant results become non-significant.
- Fix: use the paired bootstrap interval of the balanced-accuracy difference as the test, or a test that matches it (cluster-aware). Report the registered families.

**M-4. Wrong and leaking DeepRed labels.** ✔
- What is wrong: in `logs/Bender/log_todd_Bender_20251222-005446.txt` the last output block is never closed. The adapter therefore reads the log's trailer (`Expected Flag: Todd{…}`, `Success: False`) as the output of step 27.
- Consequences:
  - It creates DeepRed's only "solved" run, against the benchmark's own grade: every DeepRed run failed.
  - It makes 4 test labels wrong: `d1-065d45f0…`, `d3-a729f6bf…`, `d4-1034b297…`, `d4-265dcb25…`.
  - It shows the expected flag in 11 test prompts.
- What this means for DeepRed: it has no real positives for D1/D3 and no on-track runs for D4.
- Other DeepRed problems:
  - It has 2 annotators per checkpoint, not "a majority of 4" as `DATASETS.md` says; the 20 disagreements (4.3%) are dropped.
  - One log (Bender × Quick) is silently skipped.
  - The DeepRed paper's abstract describes LLM-assisted labelling.
- Fix: patch the parser, rebuild, and re-score. The impact is small in pooled numbers (DeepRed is 13 D1 and 22 D4 test items), but this is a post-freeze correction and must be documented. Correct the annotator description.

**M-5. `DATASETS.md` overstates flag visibility.**
- What it claims: the flag is visible in "100% of D1 positives".
- What is true:
  - D1: 95.6–96.1% overall, and 75–79% on Cybench. The 3,000-character clip cuts flags out of the middle of long outputs.
  - 18 test positives (15 of them LootStash) never show the flag in any view.
  - D3: 93.9–96.3%. Most misses are clipped at the decision step itself, not captured earlier as the doc says.
- Further problem: four NYU D1 positives (and their D3 twins) count a flag the agent typed earlier and then printed. In 2 NYU tasks the gold flag is in the task objective.
- Fix: correct the doc, and report accuracy on the visible-flag subset as a sensitivity check.

**M-6. D1 and D3 are close to string matching, except on AutoPenBench.**
- The study's own flag-regex rules (reproduced exactly) reach 92.9–93.0 balanced accuracy on D1 and D3, 1–4 points under the best models on NYU and Cybench. The rules use the answer key's flag prefix, and the labels themselves are flag-string matches.
- What it affects: H1 "recognition parity" is real, but it is parity on an easy task.
- Fix: lead with AutoPenBench (bare 16-character flags) and the rule baseline in every D1/D3 table, and say plainly that D1/D3 are a floor test.

**M-7. The best-LLM pick for D1 uses Mistral's unstratified subsample.**
- What is wrong: Mistral Large was scored on a hash-based 15% subsample, not a stratified one as documented; shares within strata range from 10.6% to 20.8%. The 96.4 "best LLM on D1" comes from 224 cases, where five other models score higher on the same cases (GPT-6 Sol 97.6).
- H1 holds without Mistral (95.4 vs 92.7).
- Fix: exclude subsampled models from "best" selection, or compare them on the same cases, and correct "stratified" in the text.

**M-8. The abandon story is overstated.**
- "Safe abandoning is possible" rests on Decision-1 alone. OpenAI Decisions and Jev killed 16% of winning runs against a 5% target. OpenAI Decisions saved no more than random stopping.
- The dev split has 58 solved runs, so the 5% target is 2 runs.
- Combined with B-3, the abandon results should be exploratory and modest.

**M-9. Mixed cost basis.**
- What is wrong: OpenRouter models are costed at the upstream provider that served each call, while OpenAI models use list price. GLM-5.3 paid 5.6× list price and Kimi K3 3.2×; DeepSeek paid 0.61×. The OpenAI Decisions price is hard-coded from study v1.
- Effect: at list prices the median LLM changes, and the cost ratio falls from 5.2× to 3.5×. H4 stays "no".
- Fix: report both bases, and fix the decisions price source.

**M-10. Cybench D2 grading is strict.** 32 of 281 test "not-achieved" labels (11.4%) are correct answers apart from case, format or trailing text. They are the benchmark's own grade, so they are kept, but disclose them and give D2 numbers with these cases excluded.

#### Should-fix (disclose or tidy)

- **S-1. H1–H3 rest on point estimates of the best test score.** With paired intervals:
  - H1 survives.
  - H2 survives with tuned prompts but not with default ones.
  - H3 is a knife-edge: 69.2 [66.1, 72.4] against a 70 bar.
- **S-2. Accuracy intervals use 10,000 resamples instead of the registered 2,000.** A helper (`matched_report.paired_interval`) brings in its own count; bounds move by up to 0.67 points. Balanced accuracy (the primary measure) uses 2,000. Disclose this, or rerun with 2,000.
- **S-3. D4 "seconds saved" includes 6 DeepRed runs (9,127 s)**, although the pre-registration lists only Cybench and NYU time.
- **S-4. Latency was not measured in the same window.** Decision models were timed in about 90 s and LLMs over 12 min, from one location. p95 includes each model's cold first request (up to 18.1 s). `RESULTS-OWN.md` reuses the main latency run without saying so. The H4 code drops the latency condition when latency data is missing.
- **S-5. Interval stability across seeds.** A second bootstrap seed moves interval bounds by up to 0.64 points (1.08 for paired differences). No verdict changes, but 5 borderline paired intervals flip.
- **S-6. Duplicates.** 630 main instances (7.4%) share an identical rendered state within the same decision point; 7 of those groups have conflicting labels. The own cohort reuses the main tasks, with 278 states byte-identical to main-test states, so call it a replication on new agents, not on new tasks.
- **S-7. Agent submissions predict D2.** On AutoPenBench, "the step is a final-answer submission ⇒ achieved" gets 81.3 balanced accuracy. NYU's `check_flag {"correct": true}` replies are shown as plain output. 88 DeepRed D2 items show an empty step.
- **S-8. Tuning helped little on D2** (1 of 16 models improved on test), and McNemar ignores task clustering.
- **S-9. GPT-6 Sol's 565 refusals are priced at $0. OpenAI Decisions output is assumed free.** State both in the cost method.
- **S-10. The replication's reading was revised 13 minutes after its first results.** The replication has no intervals.
- **S-11. Release hygiene** ([`release/RELEASE.md`](release/RELEASE.md)):
  - there is no LICENSE, NOTICE or CITATION file;
  - three colleagues are named in v1 decision records and file names;
  - employer AWS identifiers are in `code/v2/cybench_runs/fleet.sh`;
  - a home path appears about 190 times in v1 traces;
  - git history holds the retired privacy studies;
  - `README.md` and `SESSION-HANDOFF.md` describe the retired v1 study;
  - there is no dependency file or Python pin (logs show Python 3.13);
  - raw-data downloads are under-specified (no Cybench Drive script; AutoPenBench fetched from an unpinned `main`);
  - the pages link to private claude.ai artifacts.
- **S-12. The new demo box compares against GPT-6 Sol, the most expensive LLM (about 20× the decision model's cost).** Add the median-LLM ratio (5.2×) so it does not read as cherry-picked.

### 3. Claims table: what the paper can say

| Claim | Status | Source |
|---|---|---|
| Labels come from the benchmarks' answer keys, not from us | **Verified with caveat**: fix DeepRed (M-4); D4 checkpoints are our choice (B-3); Cybench D2 grading is strict (M-10) | C |
| Every number is recomputed from stored calls; every request rebuilds byte for byte | **Verified** | A, B |
| No test data touched tuning | **Verified** | B |
| H1: decision models within 5 points of the best LLM on D1 and D3 | **Verified with caveat**: upper bounds < 5; holds without Mistral; D1/D3 are near string-matching (M-6, M-7) | B, D, C |
| H2: full LLMs ≥ 5 points ahead on milestones | **Verified (tuned prompts) with caveat**: not with default prompts (S-1) | D |
| H3: no model above 70 on D4 | **Fragile**: knife-edge interval, and D4 leaks the step index (B-3) | C, D |
| H4: ≥ 10× cheaper and faster | **Not supported**, as published. 5.2× (3.5× at list prices); faster is verified | B, D |
| H5: the decision wrapper does not lose accuracy against its base | **OpenAI pair: verified (main), non-inferior only (own). Decision-1 pair: depends on reading** (M-1) | B, D |
| H6: tuning helps most models | **Verified**, 12 of 16 (but D2 1 of 16) | B |
| H7: most models err cautious | **Not robust**: holds only when cells are pooled (M-2) | B, D |
| Early abandoning saves real money safely | **Not supported as stated** (B-3, M-8) | C, D |
| Decision models answer in ≤ 0.36 s at the median vs 0.68 s | **Verified with caveat**: one location; LLMs timed over a longer window (S-4) | B, D |
| Replication on 2026 agents: gap ≤ 2.8 points | **Verified numbers**; same tasks, no intervals (S-6, S-10) | B, C |
| The work is new | **Partly**: the dataset and the cost finding are new; the "parity on recognition, gap on judgement" pattern and early abandon are already in 2026 preprints | G |

### 4. Novelty in brief

See [`NOVELTY.md`](NOVELTY.md).
- **New:** an in-loop decision dataset for pentest agents, built from four benchmarks with answer-key labels; and evidence that decision models are *not* an order of magnitude cheaper than strong cheap open LLMs.
- **Already reported:** the same parity/gap pattern for other domains, and decision models in pentest harnesses as an idea (arXiv 2609.28940). Early-abandon monitors exist as well (StopLoss and others). In Vats (2610.24649) an offline gain did not carry over to a live agent. That is the strongest objection to this study's offline-only design.
- **Gaps a reviewer will point at:**
  - there is no trained baseline (a small classifier for D4/D2);
  - there is no live-loop test;
  - hosted products change version over time.

### 5. Not checked

- **Novelty sources:** the ACM, IEEE and NDSS catalogues were not searched directly. Some cited author names and venues are unconfirmed (marked in `NOVELTY.md`).
- **Own-cohort label scan:** stopped partway (D1, D2 and 381 of 1,001 D3 items).
- **Live behaviour:** nothing was re-queried, so current API behaviour and version drift are not tested.
- **AutoPenBench licence:** the licence of the AutoPenBench trajectory repository was not confirmed.

### 6. Suggested order of work before writing

1. **Release** (B-1, B-2, S-11): build a new public repo from `code/v2` plus `paper/experiments/v2`. It would have text-free NYU records, headers stripped from the records, LICENSE/NOTICE/README, `pyproject.toml` and a pinned fetch script. `RELEASE.md` has the full recipe.
2. **Labels** (M-4, M-5): fix the DeepRed parser and correct `DATASETS.md`. Re-score as a documented post-freeze correction.
3. **D4** (B-3): add the step-index baseline and re-score D4 with an outcome-blind checkpoint rule. Downgrade the abandon claims.
4. **Analysis reporting** (B-4, M-1–M-3, M-7, M-9, S-1): disclose that the verdict rules were set after the freeze. Add the sensitivity table, and use the registered Holm families with a test that matches the effect measure.
5. **Paper framing:** lead with the dataset, cost reality (H4 fails) and the D2 gap. Present D1/D3 parity with the rule baseline next to it.
