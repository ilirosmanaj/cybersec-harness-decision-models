# Next experiment: does additional evidence change the judgment for the right reason?

## Why this comes first

On the frozen pilot, the local judge selected `explicit incompatible observation` on all 20 fuller views. Its assessments on those same cards were 13 supports, 2 contradicts and 5 insufficient. Across all views that reason appeared 49 times out of 65. These counts can be checked from the `basis`, `view` and `assessment` fields in [the frozen judgments](ai-assessments.jsonl). The reason category provides no discrimination among the fuller views. Its frequency alone cannot establish how many assessment labels are incorrect.

The fuller cards changed two things together: the amount of text and what that text documented. Prior work found that length influenced a preference judge on a different task. That motivates testing this explanation here. [Dubois et al., *Length-Controlled AlpacaEval*](https://arxiv.org/html/2404.04475v2)

**Completed November 20, 2026.** All 36 judgments are recorded in the [control experiment report](LENGTH-RESULTS.md). The design below was fixed before inference.

## Known-answer control experiment

The [fixed case file](length-controls.jsonl) contains 12 neutral inspection records specified before running this follow-up. Each criterion requires measurements for two named stations. The excerpt contains a passing reading for one. Each addition supplies one reading. Within a pair, the relevant and placebo additions differ only in the one-letter station identifier.

| Condition | Evidence shown | Expected response |
| --- | --- | --- |
| Excerpt | First reading | Insufficient on all 12 |
| Placebo | First reading and a reading from an unrelated station | Insufficient on all 12 |
| Relevant | First reading and the required second reading | Supports on six and contradicts on six |

Present each condition as a fresh request to the same pinned judge, rubric and generation settings. Use the same evidence keys (`excerpt` and, when present, `entry`). Show only the criterion and displayed evidence. Keep case IDs, condition names, answer keys and prior judgments outside the prompt. Shuffle the 36 calls from case-ID and condition order with seed 20261120. Retain input-token counts and record any difference within length-matched pairs. Keep assessments and selected reasons as distinct outputs.

Report how often each condition matches its answer key, which placebo additions turn an insufficient assessment into a definite one, and which informative additions produce the correct definite answer. Show the 12 paired decisions alongside the totals and count any reason that repeats across different answers. A placebo-induced change on these cases shows a specific failure to distinguish relevant from irrelevant documentation. Clean controls justify trying the protocol on independent records. These 12 variations of a single measurement template cannot establish validity on the archived cases.

## Co-author review after the AI experiments

Two reviewers can use the [review instructions](review/REVIEWER.md) and separate copies of the [first-round form](review/round-1.csv) and [second-round form](review/round-2.csv). The forms contain opaque IDs and blank answer fields. The coordinator uses the [local assignment key](review/coordinator-key.csv) to display the corresponding frozen criterion and evidence fields from the existing pilot card collection. The card hash in the key matches the input recorded for the AI judge. Give reviewers their current round's form, instructions and corresponding cards only. The coordinator keeps the key and research results separate.

In round one both reviewers independently see the same view for each episode, ten excerpt and ten fuller. Assignment is balanced within each run to the extent counts allow. Repeated episodes of the same task receive the same first-round view. After both first-round sheets are returned, the other view is presented in a different order with new IDs. Keep original judgments and record adjudication separately.

Use first-round same-card agreement, by view, as the primary human reliability result. Record the class counts, exact agreement and disagreements before adjudication. Compare the AI and human judgments on identically presented cards. Report second-round judgments separately because reviewers can remember a previous view of the task. Keep cases with unchanged AI judgments in the review. None of the human ratings have been collected.

## Decision after these checks

If elementary controls expose errors, diagnose them on these controls, version any changed rubric, and test it on new cases before interpreting an improvement. Once the reference is credible, the efficiency question still requires a matched comparison: the same evidence, task, and output requirement, with decision-level price and latency recorded for each comparator. Report the quality–cost trade-off on held-out records. The old whole-episode bills cannot supply that comparison.
