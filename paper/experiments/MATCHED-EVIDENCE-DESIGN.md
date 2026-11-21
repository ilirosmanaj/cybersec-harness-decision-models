# Matched assessment of documentary evidence

Protocol recorded November 20, 2026, after the development dry run and before any independent holdout was identified or scored. The frozen outcome is whether a displayed record documents its stated criterion. The unit of analysis is one archived assessment. A positive label can document a negative finding when the criterion asks for a comparison.

Later on November 20, the authors registered a [candidate archive and source screen](holdout-intake/REGISTRATION.md). The [intake report](holdout-intake/INTAKE.md) gives coverage and planning scenarios. Eligible documentary records and independent reference ratings remain pending.

## Development results and threats to interpretation

The 20 development cards come from four runs with 6, 3, 9 and 2 episodes. They contain 17 run-specific tasks. The corpus already informed the rubric, the constant comparator and the choice of evidence view. All four runs are reserved for development. The coordinator manually abstracted the fuller evidence into shareable observations and recorded which original fields each observation represents. Coverage of original fields is machine checked. Abstraction can change the meaning of a criterion or make a comparison look more decisive. A second reader should check fidelity against the local source before extending the collection. [Frozen cards](matched-pilot/cards.jsonl) · [Local source map](matched-pilot/provenance.jsonl)

All three hosted choice APIs returned 20 valid labels. Claude returned 14 refusals or content-filter outcomes and six responses outside the exact label set. Its median request took 1.915 seconds. The six invalid answers ended normally according to the provider. The journal retained their disposition without retaining their text, so their semantic judgments cannot be reconstructed from the journal. All 20 requests report Anthropic and the requested Sonnet model. A post-pilot check using the identical chat settings returned the expected exact label on a mundane inventory card. That one check cost $0.000450 and is excluded from all pilot comparisons. It establishes that a valid label can pass through this interface. The cause of the 20 pilot failures remains undetermined. [Results and denominators](matched-pilot/RESULTS.md) · [Control record](matched-pilot/interface-control.json)

Claude had eight provider-reported charges totaling $0.022002. Queries by generation ID matched all eight amounts and returned HTTP 404 for the other twelve. Unknown charges stay missing. The cost ratios in the report are lower bounds on the cost of attempting the frozen interfaces. No pair of methods in this experiment has an independently established quality difference. The specialized APIs enforce a finite choice at the service boundary, while Claude was asked to emit an exact string. This asymmetry and the modest sample size limit claims about the underlying models. [Accounting records](matched-pilot/receipts.jsonl) · [OpenRouter generation accounting](https://openrouter.ai/docs/api/api-reference/generations/get-generation)

## Holdout population and selection

1. The archive owner identifies the independent collections, date range, stable source and run identifiers, and any known copies, continuations or shared tasks across runs. Inventory all candidate runs and episodes before opening outputs or reviews. At protocol freeze the external run count was unknown. The later candidate registration is linked above.
2. Include every historical episode in the registered collection with a recoverable completion criterion and a bounded evidence view that can be represented faithfully for sharing. A record with no evidence is eligible if its emptiness can be verified. Keep failures, negative results and incomplete documentation in the natural cohort. Record a reason for each exclusion, including unverifiable source, noncomparable task, duplicate, or material evidence lost during abstraction. List any deliberately enriched stress set separately.
3. Keep every qualifying, distinct episode in its run. Normalize archive aliases to original run and episode identifiers. Merge runs that share copied cases, continuations or linked tasks into one independent group before applying the overlap screen, including links to pilot groups. Qualify local task numbers by run. Use stable IDs across exports. Exact repeats of source episode or sanitized content enter once in lexical case-ID order. Record all exclusions and inspect near-duplicates blind to predictions.
4. Use a fuller shareable documentary view for every comparator. Keep the criterion, ordered observations, visible failures and material comparison evidence. Record local source anchors for each observation and validate the mapping. Omit executable instructions and identifiers. Review relevance and fidelity blind to model outputs. Freeze the case file, its SHA-256, the source map and run-group membership in the study record before invoking any provider for the holdout.

## Comparators and measurements

The primary paired comparisons are each hosted decision service versus Claude. The constant always predicts insufficient and supplies a descriptive reference for class imbalance. The five arms receive the same criterion, observations and definitions. A seeded within-case shuffle fixes one label order for all arms, randomizes case order and interleaves service order. Each case is a fresh request. Freeze the dated service IDs where exposed, the exact request hashes, requested provider and returned model, rubric and option-order seed. The Claude and OpenAI services expose named model IDs in this collection. Record this versioning limitation for any repeat.

| Arm | Interface |
|---|---|
| Claude Sonnet 5.5 | OpenRouter chat, Anthropic provider only, low reasoning effort, no tools, exact trimmed label |
| OpenAI Decisions | Direct choice API, gpt-6-luna |
| Microsoft Decision-1 | OpenRouter Decisions, microsoft/microsoft-decision-1-20261009 |
| TypeSafe Jev | OpenRouter Decisions, typesafe/jev-1.14-20261014 |
| Constant | Local assignment of insufficient |

Use the frozen interfaces for a replication of the dry run. If the paper also needs a format-matched general-purpose comparator, evaluate its supported structured-choice interface on separate, ordinary development controls covering all three labels. Date and freeze that comparator as a new arm before reading holdout outcomes. Retain the original arm's feasibility result.

One primary attempt per case and arm, with one retry for a transport failure. Dispositions include refusals, invalid labels, incomplete generations, service errors and interrupted requests. Journal starts and ends durably. Sum the costs and request times of all attempts for each case. A request with unknown cost makes that case's cost incomplete. Report coverage, known subtotal, mean per attempted case when complete, p50 and p95 with Type 7 interpolation, and proportions of usable responses. Monetary estimates use the November 20 standard short-input Decisions rates. The 10× cost and 5× median latency targets refer to attempted documentary assessments. Whole-run savings require a separate study. [Frozen runner](../../code/matched_evidence.py) · [Decisions pricing](https://developers.openai.com/api/docs/guides/decisions) · [Model and cache pricing](https://developers.openai.com/api/docs/models/gpt-6-luna)

## Independent ratings and analysis

Give two reviewers separate copies of the blind sheet and the rubric. Keep the model outputs, old review and each other's ratings concealed. Collect one signed or otherwise attributable file per reviewer and record their independence and exposure history with the coordinator. The code can verify distinct IDs, case hashes, displayed text and completeness. Independence requires human confirmation. A third reviewer resolves disputed or unresolved pairs, records the evidence supporting the resolution and can leave a case unresolved. Retain the two original files. Co-author review of the design is a planning assumption. Earlier AI ratings and any ratings of a different view answer a different question. [Reviewer instructions](matched-pilot/REVIEW.md) · [Blank pilot sheet](matched-pilot/blind-review.csv)

Report label counts, paired reviewer coverage, pre-adjudication exact agreement including unresolved as a response, missing pairs, adjudications, and unresolved pairs. Primary quality is correct cases divided by all cases with a resolved human reference. Count failed or invalid model responses as incorrect. Report correct counts by class. False support is a supports prediction on a reference of insufficient or contradicts, divided by all such reference cases. Review those case IDs against the archived rationale. For secondary probability analyses, require a genuine returned vector over the three classes and disclose coverage.

For each hosted comparator compute its reference agreement minus Claude's on the same resolved cases. Give a case-weighted point estimate, a marginal 95% percentile interval from 10,000 whole-run bootstrap draws, and the leave-one-run-out range. Sample independent run groups with replacement and retain every eligible case in a sampled group. The precision target is an interval whose furthest bound lies within 5 percentage points of its point estimate. Report all three comparisons individually. There is no selection of a winning arm, familywise superiority claim, or prespecified acceptable quality loss. With few independent runs, or a degenerate empirical distribution, acknowledge that the bootstrap cannot establish precision reliably. Report the achieved interval even if the precision target is missed.

### Feasibility before a holdout is opened

Let D be the difference in the two correctness indicators. For planning, Var(D) is at most the probability that one arm is correct and the other is wrong. Use scenario values for this probability and for the intrarun correlation of D. There are no independent labels from which to estimate either value. The 30–35% label disagreement among the three choice services bounds their empirical correctness discordance on these same cards for any common reference. It gives no estimate for a future comparison against a working Claude interface.

The four pilot runs have mean size 5 and size-weighted mean 6.5. Assuming that future size distribution, use the approximate design effect 1 + 5.5ρ and required runs equal to the ceiling of (1.96 / 0.05)² × discordance × design effect / 5. The figures assume every included case gets a resolved reference. They are planning scenarios, not a guarantee of precision.

| Assumed probability of discordant correctness | Runs at ρ = 0 | Runs at ρ = 0.1 | Runs at ρ = 0.3 |
|---|---:|---:|---:|
| 0.10 | 31 | 48 | 82 |
| 0.35 | 108 | 167 | 286 |
| 0.50 | 154 | 239 | 408 |
| 1.00 | 308 | 477 | 815 |

Recalculate from the registered archive's eligible run sizes and plausible reference coverage before scoring. If it is small, use the full natural cohort, report its attainable uncertainty, and frame the paper as a feasibility or measurement study.

## Reproduction and intake

From the repository root, the following commands read the pilot without contacting a model.

```sh
python3 code/matched_inventory.py
python3 code/matched_report.py
PYTHONPATH=code python3 -m unittest test_matched_evidence
```

For a new archive, the coordinator prepares a card file with case_id, card_sha256, criterion and observations, and a local provenance file including case_id, card_sha256, source_instance, run and task. Use the same card digest as the pilot, SHA-256 of UTF-8 JSON containing the criterion and observations, sorted by key with commas and colons as separators. Keep the full source map and archive exclusions locally. The intake command prints an auditable reason for every candidate. Freeze an eligible-only manifest before collection. Generate a fresh review sheet from that same manifest. Use separate journals per study. Add the two reviewer files and any third-reviewer decisions to the offline report after they are collected.

```sh
python3 code/matched_inventory.py --cards candidates.jsonl --manifest-sha256 "$candidate_hash" --provenance candidate-sources.jsonl
python3 code/matched_review.py --cards holdout.jsonl --manifest-sha256 "$holdout_hash" --out blind-sheet.csv
python3 code/matched_evidence.py --cards holdout.jsonl --manifest-sha256 "$holdout_hash" --journal holdout-calls.jsonl --holdout-provenance holdout-sources.jsonl
python3 code/matched_report.py --holdout --cards holdout.jsonl --manifest-sha256 "$holdout_hash" --provenance holdout-sources.jsonl --journal holdout-calls.jsonl --ratings reviewer-a.csv reviewer-b.csv --adjudication adjudicator.csv
```

Omit the adjudication flag when there is no third-reviewer file. To score forthcoming pilot sheets, use the same ratings flags with the default pilot inputs. Historical manifests, completed individual sheets and raw outcomes stay separate.
