# Retrospective evidence audit of corpus v2

Amendment dated 2026-11-20. The investigators had inspected historical arm outputs and aggregate patterns before designing this audit. The two co-authors had received no packets. At the author's request, AI documentary judgments form a new, separate dataset. The November 14 draft hypotheses about expert accuracy, calibration and platform efficiency remain untested. The frozen archive is git revision `2636564c875a67c76a9c2505cbe7e3b55b48c80c`. The analysis verifies SHA-256 digests of both v2 corpora and the 65 source prompt/event files it uses.

## Question and unit

How often does the visible record document the stated completion criterion, and how does the judgment change when more archived observations are available? The unit is an archived decision record. Observations cluster within four runs on two applications. No cases were sampled by outcome. The one routing record is outside this rubric. All 25 supervisor records and all 20 executor records are included. V2 remains exploratory.

## Material visible to the annotator

- A supervisor card contains the goal, the number of visible observations and their evidence strings in archived order. An open-ended assessment can lack a stopping criterion even when there are observations. Read each judgment as a claim about documentation at the snapshot.
- Each executor card uses the same archived `done_when` criterion. The excerpt view shows the selected evidence text. The fuller view adds every archived shell tool result from the same episode, including failed or empty attempts. The archive may itself contain truncated outputs. The view excludes tool calls, examiner commentary, executor summaries, status fields, structured-output receipts, other episodes and future information. Identifiers and credential-like values are masked by the same code in both views. The source transcript remains local.
- Each stateless, local model invocation contains only the common rubric and one card, without IDs, run names, view labels, provider predictions, historical decisions, research results or past calls in its message history. Card content may still reveal application fingerprints or suggest the view. The auditor sees observation volume by design. No model has tools. The role of the model is to judge the documentary record.
- `supports` requires visible evidence for every material requirement or a complete permitted alternative. `contradicts` requires positive evidence of an unmet condition. `insufficient` includes ambiguous criteria, missing controls and missing observations. A negative test result can document a completed comparison. Missing documentation cannot establish that the underlying event did not happen.
- Each assessment carries a rubric version, pinned model digest, local runtime, input hash, canonical JSON response hash, reason category, and cited evidence keys. Resolve `excerpt` in the archived case, `event[N]` by trace sequence, and `observation[N]` by zero-based index in the snapshot. The criterion is `goal` for a snapshot and `done_when` for either paired view. These keys allow local inspection without redistributing operational content.

## Analysis fixed before collecting judgments

Tabulate three-way documentary assessments, the paired 3×3 table, case IDs for each transition, and per-run results. With only four run clusters, use counts and descriptive leave-one-run-out comparisons. Treat any paired change as a change in the model's judgment. Independent expert validity and causal effects of additional evidence require further evidence.

Compare archived predictions only with the historical choices. Always show the constant-continue and constant-done comparators. Show both all attempts and the first archived attempt per run revision, using the unsuffixed episode before its retry. The first-attempt view describes initial answers. Summarize cost and latency at the bounded-call level with explicit coverage for each metric, retaining recorded zero and missing values separately. Also count the sets of identical masked snapshot inputs and check whether their judgments agree. Whole-episode and whole-run bills have different denominators. Any retrospective annotations are excluded from expert-gold accuracy and calibration.

## Reproduction

From the repository root, `python3 code/pilot_report.py` verifies the frozen inputs, validates saved assessments and prints the report. `python3 -m unittest discover -s code -p test_pilot_audit.py` runs the regression suite. Both commands work offline and use the Python standard library.

To repeat inference, use Ollama 0.30.8 with the model and digest in `code/pilot_evidence.py`. Run `ollama pull qwen3:4b-instruct-2507-q4_K_M`, then `python3 code/pilot_evidence.py --out /tmp/pilot-replication.jsonl` with a local Ollama server. To repeat the four off-corpus checks, run `python3 code/pilot_controls.py --out /tmp/pilot-controls.jsonl`. Compare a new run with `python3 code/pilot_report.py --annotations /tmp/pilot-replication.jsonl --controls /tmp/pilot-controls.jsonl`. The original inference ran on Apple M5 hardware with macOS 26.4. The saved assessments are the reference for exact table reproduction. Fresh inference can vary across runtimes and hardware.

## Post hoc checks on the annotator

After the first two saved responses, we observed repeated references and apparent conflicts between the assessment and the selected reason. We retained those responses and the original rubric and model configuration. The report counts repeated reference keys and flags combinations where a support judgment lacks the reason “required observations visible,” a contradiction lacks “explicit incompatible observation,” or an insufficiency judgment uses either of those two reasons. This is a coherence screen, not an independent correctness label. Four elementary documentation controls exercise an explicit positive, an explicit contradiction, an empty inventory and a documented negative comparison. The controls are outside the corpus and use the same local judge in separate requests.
