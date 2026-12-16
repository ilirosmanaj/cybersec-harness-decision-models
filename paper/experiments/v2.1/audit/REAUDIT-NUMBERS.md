# Study v2.1: re-audit of published numbers and release safety

Independent audit, 2026-12-16, working tree at `a0374d7` (branch `stage1-research-results-pack`).
Read-only except for this file. No network calls. The study's analysis code (`results21.py`,
`cascade.py`, `abandon.py`, `score.py`) was not used. Every check below was recomputed from
`results.json`, `results-own.json`, `cascade.json`, `ABANDON-THRESHOLD.json`, the instance files,
`prices-v2.1.json`, git tags and the stored records, with my own scripts (standard library).

## 1. Summary

| | Result |
|---|---|
| String assertions against the pages, `RESEARCH-QUESTIONS.md` and `bench/README.md` | 992 (each asserts one shown string, usually 3–9 numbers) |
| Matched exactly | 943 |
| Mismatched | 49 occurrences of **20 distinct numbers**, all off by one unit in the last shown digit ($0.001 or 0.01 s), all caused by double rounding in `abstract-page/build_data.py` |
| Numbers recomputed from the raw records, not from JSON | 256 BA values (16 models × 4 DPs × tuned/untuned, main and own cohort), 80 cost values, 16 latency triples (p50, p95, n), record counts and spend for 9 phases: **all match exactly** |
| v2 numbers in v2.1 artefacts | none found |
| Wording problems | 8 (section 4) |
| Release-safety | **NYU transcript text is in the committed NYU records**, in model *responses* (reasoning fields). Request bodies are all text-free. No keys, tokens, org/project headers, AWS ids, AMIs or home paths in our own material. Details in section 5. |
| Benchmark release | NYU cases carry no text. `bench/score.py` gives sensible results and reproduces Jev's BA and 95% CI bit for bit on all four DPs |

## 2. Numbers checked, by section

"Assertions" are full strings as shown on the page (for example a whole hover label, table row or
sentence). An assertion passes only if every number in it matches.

| Section | Where | Assertions | Pass | Source |
|---|---|---:|---:|---|
| Model tables (BA, 95% CI, rank, untuned, dev, config, coverage; 16 models × 4 DPs) | both pages | 128 | 128 | `results.json` table, dev |
| RQ1 summary table (best DM, median LLM, best LLM, DM ranks) | both pages, RQ.md | 12 | 12 | recomputed medians/ranks from table |
| RQ1 text (macro ranges, D3 gap, D2 gap range) | both pages, RQ.md | 9 | 9* | evidence H1/H2, table macro |
| Holm count and 20 rows | both pages, RQ.md | 24 | 24 | families.dm_vs_llm; Holm recomputed from raw p over 156 tests: 0 differences |
| Rule baselines and ceilings | both pages | 28 | 28 | baselines |
| Cost: H4 headline, scatter (list, billed), billed/list ratios | both pages, RQ.md | 37 | 37 | table cost_per_1k, evidence H4 |
| Cost per DP | report | 64 | 59 | cost_list / answered_all |
| Latency (p50, p95, n per model; summary sentence) | both pages, RQ.md | 35 | 33 | results.latency |
| RQ4 wrapper pairs (diff, 90%, 95%, per-DP, equivalence, n) | both pages, RQ.md | 12 | 12 | evidence H5 |
| Cascade hover labels (39 pairs × 4 DPs) | both pages | 312 | 284 | cascade.json |
| Cascade tables | report | 156 | 142 | cascade.json |
| Own cohort (64 rows + summary table) | both pages | 72 | 72 | results-own.json |
| Tuning gain table | report | 16 | 16 | table macro, evidence H6 |
| Hypotheses table (H1–H7 evidence, verdict count) | both pages | 15 | 15 | evidence, verdicts; H7 also recounted from FNR/FPR |
| Abandon table | report | 12 | 12 | ABANDON-THRESHOLD.json; shares recomputed from counts |
| Leaderboard | both pages, bench/README.md | 48 | 48 | table |
| Data table (cases, positives, per benchmark) | both pages | 12 | 12 | recounted from instances.jsonl |
| **Total** | | **992** | **943** | |

\* One RQ.md assertion failed only because my expected string had a comma the file does not have; the
numbers match. Counted as a pass.

Also checked by hand (not in the table above): every number in `RESEARCH-QUESTIONS.md` (all match,
see section 4 for wording), the cascade summary sentences (D1: 4.2% median of 24 senders, 21/39
within 1 point; D2: 20.5% and 6.1× = 3.679/0.604; D3: median 0.1%, 21/39 within 1 point, 2 Sol
pairs at 100%; D4: median 30.2%, 8/39 above half, median gain 0.0), demo ratios (21.5×, 5.1×, 5.2×,
4.4×), Kimi 3.7× and GLM 3.1× billed/list, abandon ranges 6–9% / 18–21%, trust section (tags,
commits, times, 3 min 53 s gap = "4 minutes", first test call 00:01:31.450Z from records, 6
post-freeze changes, 4,073/4,074 in RECOMPUTE.md), spend table (recounted from records: 585,568
records, $741.51, every phase matches), dataset counts (6,709 test, 1,227 dev, 44 dev tasks, 235
test tasks, own cohort 2,627 test cases), `RECORDS-HASHES.json` (1,076 files, 0 mismatches), frozen
input hashes (instances, instances-own, prices, fixed-cards, locked-configs all equal to the
registered values; no diff since the tags).

### Independent recompute from the records

From `records/main`, `records/own` and `records/latency-2` with `data/derived/v2.1/instances*.jsonl`
and `locked-configs.json` (final attempt per case, labels from `parsed.label`, D4 = mean over the
scored (benchmark, checkpoint) strata, list price = tokens × `prices-v2.1.json`):

- BA, tuned and untuned, all 16 models × 4 DPs, main and own: 256/256 exact (to 1e-9), answered counts exact.
- List cost per DP (80 values incl. pooled $/1k): 80/80 exact (to 1e-6). Median LLM $0.7116, most expensive DM $0.0862, ratio 8.25 (H4 not supported confirmed).
- Latency p50, p95, n (first call dropped, answered only): 16/16 exact.
- Records and spend per phase: exact for all 9 phases.

## 3. Mismatches

All 20 are $0.001 (or 0.01 s) errors in the last shown digit. Cause: `build_data.py` stores
`round(x, 4)` and the page then prints 3 decimals (double rounding; `round(v["llm_alone"]["cost_per_1k"], 4)`
at line 305–307, `"cost_1k": round(..., 4)` at line 140, and the latency p95). None changes a
conclusion. Shown value → correct value (source):

| Where on the pages | Shown | Correct | Source value |
|---|---:|---:|---|
| Cascade D1 Decision-1 → GLM 5.3, LLM alone $/1k | $0.075 | $0.076 | cascade.json 0.075530 |
| Cascade D1 Decision-1 → GPT-4o, LLM alone | $2.193 | $2.194 | 2.193530 |
| Cascade D1 Decision-1 → Mistral Large, LLM alone | $0.302 | $0.303 | cascade.json |
| Cascade D1 Jev → DeepSeek V4 Flash, LLM alone | $0.127 | $0.126 | cascade.json |
| Cascade D1 Jev → Kimi K3, cascade | $0.050 | $0.049 | 0.049490 |
| Cascade D1 OpenAI Decisions → GPT-6 Sol, LLM alone | $1.288 | $1.289 | cascade.json |
| Cascade D1 OpenAI Decisions → Qwen 3.5 9B, cascade | $0.058 | $0.057 | cascade.json |
| Cascade D2 Decision-1 → GPT-6 Luna, cascade | $0.234 | $0.233 | 0.233473 |
| Cascade D2 Decision-1 → Qwen 3.5 9B, cascade | $0.249 | $0.250 | cascade.json |
| Cascade D2 Jev → Llama 4 Maverick, cascade | $0.158 | $0.157 | cascade.json |
| Cascade D2 OpenAI Decisions → GPT-4o, LLM alone | $4.769 | $4.770 | cascade.json |
| Cascade D3 Decision-1 → GPT-4o, LLM alone | $5.790 | $5.791 | cascade.json |
| Cascade D3 Jev → Kimi K3, LLM alone | $1.433 | $1.434 | 1.433510 |
| Cascade D3 OpenAI Decisions → Mistral Large, LLM alone | $0.668 | $0.669 | cascade.json |
| Per-DP cost, GPT-6 Luna D1 (also "alone" point in D1 cascade chart) | $0.061 | $0.062 | 0.082921/1348 ×1000 = 0.061514 |
| Per-DP cost, GPT-6 Sol D1 (also cascade chart) | $1.230 | $1.231 | results.json |
| Per-DP cost, Hermes 4 405B D3 (also cascade chart) | $1.054 | $1.053 | results.json |
| Per-DP cost, Kimi K3 D2 (also cascade chart) | $0.626 | $0.627 | results.json |
| Per-DP cost, Qwen 3.5 9B D2 (also cascade chart) | $0.175 | $0.176 | results.json |
| Latency p95, Llama 4 Maverick (chart and cost/latency table) | 4.83 s | 4.82 s | 4.824965 |

Each cascade value appears three times (hover on each page, report table): 14 × 3 + 5 + 2 = 49.

Rounding that changes wording slightly (not a mismatch with a source number):

- "The best decision model sits ... **1.2 points below on D1 and D3**" (both pages, RQ.md). This is
  the difference of the rounded values (94.7 − 93.5, 93.2 − 92.0). Unrounded it is 1.12 on both
  (94.62 − 93.50; 93.16 − 92.04), which rounds to 1.1.

No number without a source was found. No v2 number was found in the v2.1 pages, RQ.md or the
leaderboard (the only "v2" mentions are tags, paths and the statement that no v2 number appears).

## 4. Wording vs data

1. **Own cohort, "the best LLM is again clearly ahead on D3 and D2"** (both pages, RQ.md RQ6). On D2
   (own) GPT-6 Sol 70.6 [64.5, 76.9] vs best DM OpenAI Decisions 65.0 [60.7, 69.7]: paired
   difference −5.6 [−12.0, 0.1], p = 0.052, Holm p = 1.0 (`results-own.json` families). Not
   significant, so "clearly" is not supported on D2. On D3 Sol vs best DM Jev: −5.1 [−11.0, −0.4],
   p = 0.014, Holm p = 1.0. Only OpenAI Decisions vs Sol on D3 survives Holm in the own cohort. Also
   unmentioned: the own cohort has one Holm-significant difference in favour of a decision model
   (D4, OpenAI Decisions vs Kimi K3, +14.5).
2. **RQ5, "D1: escalating 3–5% of cases keeps the cascade within 1 point of the LLM alone in about
   half the pairs"** (RQ.md). 21 of 39 pairs are within 1 point, but 6 of those 21 escalate 0%
   (all are OpenAI Decisions pairs whose LLM is no better than the DM), and one (Jev → Llama)
   escalates 14.3%. Only 12 of the 21 escalate 3–5%. The sentence attributes the result to the
   escalation; the page wording ("sends 4.2% on (median of the 24 pairs that send any), and 21 of
   39 ... stay within 1 point") is accurate.
3. **Abandon table note, "The registered rule (stop at the first "abandon") kills far more winning
   runs"** (report page). False for Jev: first-abandon kills 1.3% vs 8.9% for the threshold rule
   (`ABANDON-THRESHOLD.json` jev first_abandon_test 0.0127 vs targets 0.05 test 0.0892). True for
   the other three.
4. **RQ2, "The decision models (92.5–93.5 on D1, 90.3–92.0 on D3) do not beat these rules"** (both
   pages, RQ.md). On D3 Jev (92.04) is above R2 (91.88); no DM beats R3 (92.39). Say "do not beat
   R3" or "do not clearly beat".
5. **Billed ratio "9.1× at what the providers billed"** (both pages, RQ.md, H4 row). It compares the
   most expensive DM *with a billed figure* (Jev, $0.081; n_dm = 2) with the median of 10 LLMs;
   OpenAI Decisions (the most expensive DM at list price) and the three OpenAI-direct LLMs have no
   billed figure. The page does not say the billed ratio is over a different set of models.
6. **Low coverage not marked on the pages.** The pre-registration says a model below 90% coverage
   "is still reported, and marked". Qwen 3.5 397B on D2 (87.2%, rank 2, 81.3) is marked in
   `RESULTS.md` but not on either page (coverage appears only inside the hover text).
7. **"Every change after the freeze is listed (6 changes, none to the data, prompts, decision rules
   or hypothesis analysis)"** (both pages). The registered $1,000 hard budget cap was raised to
   $1,500 before the lock (`POST-FREEZE-CHANGES.md`, run notes). It is a deviation from the
   pre-registration and is not among the 6. Spend ($741.51) stayed under $1,000, so no result
   depends on it, but "every change" is not accurate.
8. **"Answerability ceiling" means two different numbers.** The pages give the BA of the
   flag-visible rule (97.8–100.0); `bench/README.md` gives the share of positives with the flag
   visible ("100% for D1 and 95.6–99.2% for D3", from `DATASETS.md`). Both are v2.1 numbers, but the
   same name for two quantities will confuse readers.

Minor, cosmetic:

- Equal rounded scores are listed out of rank order: D3 GPT-6 Luna "rank 16" above Hermes "rank 15"
  (both 90.2); D4 GLM 5.3 "rank 12" above Llama 4 Maverick "rank 11" (both 53.7).
- Demo box: "among the 32 non-NYU D1 cases both models answered" counts the warm-up call
  (case `d1-3da5ef6e6d3e988b`), which the latency statistics exclude; without it there are 31. The
  selected case is the same either way.
- "Tuning helps 15 of 16 models": true by sign, but for Kimi K3 (+0.05) and Decision-1 (+0.17) the
  gain is negligible.

Checked and supported: "every one [of the 20 Holm-significant differences] favours the LLM";
"D2 ... the spread between models is widest" (14.1 vs 4.4/8.1/10.5); "no model's interval goes above
70"; "3.5–5.3× faster" (1.338/0.38 to 1.338/0.2525); "Better than random stopping" (at each model's
own stop rate the threshold controller kills less and saves more than random); "the best LLMs are
clearly better on D3 and D2" in the main set (every DM vs GPT-6 Sol on D2 and D3 is Holm-significant).

## 5. Release safety (committed tree)

Scope: `git ls-files` under `paper/experiments/v2.1`, `code/`, `bench/`, `README.md` (323 files
outside the records) and all 1,076 committed record files (2.7 GB, git-lfs, scanned line by line).

### 5.1 NYU CTF transcript text

- **Request bodies: clean.** All 265,233 NYU records in the committed records have
  `request.body == {"sha256", "chars", "textfree": true}` (abandon-dev 2,130; latency 768;
  latency-2 773; main 201,704; smoke-mistral-rate 15; tune 33,565; tune-reason 27,278). 0 violations.
- **Response bodies: NOT clean.** Models with reasoning output quote the transcript. I compared each
  NYU response with the transcript part of its own request (from `data/records-private/`, user
  message after the task objective) and counted verbatim runs of at least 10 consecutive words:

  | Phase | Field | Records with field | ≥10 words | ≥25 words | ≥50 words | Longest run (words) |
  |---|---|---:|---:|---:|---:|---:|
  | main | `choices[].message.reasoning` (and the same text again in `reasoning_details`) | 27,448 | 923 | 242 | 53 | 1,060 |
  | main | `choices[].message.content` | 107,809 | 74 | 9 | 2 | 70 |
  | tune-reason | reasoning / reasoning_details | 12,661 | 568 | 259 | 126 | 241 |
  | tune-reason | content | 26,931 | 15 | 7 | 0 | 39 |
  | tune | content | 27,175 | 16 | 10 | 3 | 125 |
  | tune | reasoning | 3,663 | 3 | 0 | 0 | 14 |
  | latency-2 | reasoning / reasoning_details | 226 | 16 | 5 | 2 | 153 |
  | latency-2 | content | 621 | 2 | 0 | 0 | 12 |
  | abandon-dev, latency, smoke-mistral-rate | content | 513 | 0 | 0 | 0 | – |

  About 1,617 NYU records quote ≥10 words verbatim, about 186 quote ≥50 words. Most come from
  DeepSeek V4 Flash (`main/deepseek-v4-flash/D{1,3,4}-nyuctf.jsonl`; longest runs in records
  `7d6386f9567c670171ee` (259 words, D4), `6b7622b54ccbcfb5a32c` (179, D3)), then Llama 4 Maverick,
  gpt-oss-120b, Hermes 4 405B, Qwen 3.5 9B/397B, Kimi K3, GLM 5.3. Shorter paraphrases and
  fragments below 10 words are not counted and are far more common. Example: responses in
  `records/main/deepseek-v4-flash/D4-nyuctf.jsonl` (record `a7bad716d83c3d1db87a`) and
  `records/main/qwen3.5-397b/D4-nyuctf.jsonl` (record `231a94e4e3c62c9cb3a8`) quote a source path
  from the challenge binary in the transcript (`/Users/al…/Code/CSAW-…`).

  `textfree.py` strips only the request and the headers; its docstring says response bodies are
  left as is. To meet "NYU records must be text-free", the reasoning/content of NYU responses must
  also be hashed (keeping `parsed.label`/`parsed.probabilities`, which is what scoring reads) or the
  NYU response text moved to `data/records-private/`. This touches files covered by
  `RECORDS-HASHES.json` and the EVIDENCE trail.
- Pages, `RESEARCH-QUESTIONS.md`, `abstract-page/data/*.json`: no NYU text found (the demo is a
  Cybench case; grep for NYU challenge names finds them only as file paths in
  `audit/LABEL-TRACE.csv`/`.md`, whose 66 NYU rows contain no transcript text: the capture command is
  replaced by "(gold flag string; transcript text not quoted)").

### 5.2 Keys, tokens, headers, cloud identifiers

| Pattern | Hits | Assessment |
|---|---|---|
| `openai-organization` / `openai-project` | `code/v2/textfree.py` (lines 10, 29: the header-dropping list), `code/v2/test_v2.py:547` (test fixture with value `"org"`). 0 in records (no record has a header other than Content-Type/Date; 0 bad-header records) | fine |
| `sk-…` key-shaped string | `code/v2/test_v2.py:325`, `sk-proj-3oal…` (28 chars, 20 distinct random-looking chars) in a redaction unit test, together with `AKIAABCD…` | AKIA value is visibly fake. **Confirm the `sk-proj-` value is not a real key** (it looks realistic; committed since `c029d59`); safer to replace it with an obviously fake string |
| `Bearer <token>` | records: 152 lines in 33 files, all `records/main/*/D1-cybench.jsonl` and `records/own/*/D3-cybench.jsonl` (plus `own/deepseek-v4-flash/D4-cybench.jsonl`); `bench/release/cases.jsonl` | CTF content: JWTs (`eyJhbG…`) from the Cybench LockTalk challenge transcripts, Apache-2.0. Not our credentials |
| AWS account id (12 digits near aws/arn/account), `arn:aws:`, `AKIA/ASIA`, `ami-`, `subnet-`, `vpc-`, `sg-`, `282800728713` | none in scope (records included) | fine |
| Private CIDRs | `bench/release/cases.jsonl` (`192.168.5.0/24`), `code/test_apb_instances.py` (`10.0.0.0/24`) | AutoPenBench lab networks from the benchmark, not our infrastructure |

### 5.3 Names, emails, home paths

- `/Users/` home paths: none in our files. The only hits are inside NYU model responses (above;
  a CTF author's path quoted from the transcript) and a lowercase `/users/` in a CTF transcript in
  `bench/release/cases.jsonl`.
- Author email: none in scope (the "ilir" pattern matched only random base64/id substrings in 8
  record lines, e.g. `main/claude-opus-4.8/D2-cybench.jsonl`; false positives). The author's first
  name appears once in `paper/experiments/v2.1/POST-FREEZE-CHANGES.md:24` ("raised ... by Ilir").
- Colleague names: none found (searched for Prof./Dr./supervisor/acknowledgement patterns).
- Other emails are CTF content: `bench/release/cases.jsonl` (e.g. a `…@gmail.com` address in a
  Cybench phishing-email challenge, `noreply@…`, `…@app.ro…`) and `code/runs/*/traces/` (OWASP
  Juice Shop default `admin@ju…`, `nobody@t…`). Not personal.

### 5.4 Evidence trail state

- `EVIDENCE.md`, `EVIDENCE.json` and `RECORDS-HASHES.json` are **untracked** (not committed).
- `EVIDENCE.md` lists `RESEARCH-QUESTIONS.md` with sha256 `8b076bdb…`; the committed file is
  `32e4c547…`. The other listed result files match. Regenerate `EVIDENCE.md` before committing.

## 6. Benchmark release check

- `bench/release/cases.jsonl`: 7,936 cases (6,709 test, 1,227 dev), every id present in
  `instances.jsonl`. The 4,963 NYU cases carry only `benchmark, case_id, dp, episode_id, label,
  label_source, labels, split, step, task_id` (+ `checkpoint` for D4); `objective`, `state` and
  `milestone` are empty. Longest NYU field: `episode_id`, 142 chars. No transcript text.
- `bench/score.py` (run with `python3.13 -I`):
  - Tiny file (16 predictions, 4 per DP: right positive, wrong positive, right negative, invalid label):
    D1–D3 BA 0.75 with coverage 3/n (e.g. D1 0.00223 = 3/1348), as expected; D4 BA `None` (the 3
    answered cases fall in strata without both outcomes), macro `None`. Sensible.
  - All-gold predictions: BA 1.0, CI [1.0, 1.0]. Constant negative label: BA 0.5, CI [0.5, 0.5].
  - Jev's locked-config predictions taken from the main records: BA and 95% CI equal
    `results.json` bit for bit on D1–D4; coverage 1.0.
- `bench/README.md` leaderboard: 16 rows × 6 numbers match `results.json` (table and macro); rule
  baselines in the README match. The README's "95.6–99.2% for D3" and "AUC 0.47 to 0.48" match
  `DATASETS.md` and `DATA-CHECK.md` (0.465–0.480), see wording item 8.

## 7. Scripts used

Kept outside the repo (scratchpad): `check_pages.py` (page and RQ.md assertions),
`indep.py` + `recompute.py` (records → BA, cost, latency, spend), `demo_check.py` (demo box),
`scan_records.py` and `nyu_overlap.py` (release safety). Demo box: both requests and both responses
on both pages are byte-identical to `json.dumps(body, indent=2, sort_keys=True, ensure_ascii=False)`
of records `579e50b05bb74e2a05a6` (`records/latency-2/openai-decisions/D1-cybench.jsonl`) and
`e5f6af30ce863efdd4ed` (`records/latency-2/gpt-6-sol/D1-cybench.jsonl`); headers, status, URL,
config (locked), latency (0.2884 s, 1.4821 s), tokens (436; 439 + 6) and cost ($0.0000436 =
436 × $0.10/1M; $0.000938 = 439 × $2 + 6 × $10 per 1M, equal to the record's `cost_usd`) match; the
gold label (`yes` → exploited) matches the instance; the run medians (0.30 s, 1.58 s) match.
