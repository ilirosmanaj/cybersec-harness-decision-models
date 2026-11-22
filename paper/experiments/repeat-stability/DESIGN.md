# Repeat-call stability: frozen comparison plan

Written and committed on 2026-11-22, before any repeat round was collected. The draft concedes
that "repeated calls would be needed to estimate within-service variation over time." This study
collects them.

## What is being measured

How often a decision service changes its answer when nothing about the question changes. Three
axes are separated:

1. **Same-day repeat.** The identical request, issued again within the same UTC day. Whatever
   moves here is the service's own answer-to-answer variation at a fixed configuration.
2. **Repeat on a later day.** The identical request, issued days later. This adds anything that
   changed behind the endpoint between the two dates.
3. **Same-day reorder.** The same case, the same day, with the two allowed labels presented in
   the opposite order. This is the wording-sensitivity probe the plan called for.

A pair of rounds that differs on both the day and the option order confounds two axes. Such pairs
are reported but excluded from the axis tables.

## The cohorts are not resampled

Both published cohorts are re-used exactly as they stand: PrivacyQA (512 cases, 8 policy
clusters) and OPP-115 (392 passages, 94 policies). This study makes no sampling decision of its
own. Each cohort is re-verified against its own frozen manifest hash when it is loaded, and the
question, label set, five arms, twelve-way sharding and retry policy are the published ones.
A round therefore differs from the published collection only in **when** it was issued and in
**which order the two allowed labels were shown**.

## Round identity

`r0` is the published collection, collected 2026-11-20 and read-only. Repeat rounds are `r1`,
`r2`, ... each in its own directory with its own append-only journals. Nothing is ever merged:
`matched_evidence.load_journal` rejects a journal whose recorded design differs from the
recomputed plan, so a round that was not collected under the plan it claims cannot be read at all.

The option order is a per-shard draw, so a round is validated shard by shard. Reversal is applied
after the draw and consumes no random state, which means a reordered round visits the same cards
and the same arms in the same sequence as the published plan.

**A caveat about fingerprints.** `request_sha256` is taken over a key-sorted rendering of the
request. OpenAI Decisions carries the allowed labels as an ordered list and Claude carries them
inside a prompt string, so reversal changes their fingerprint. Microsoft Decision-1 and TypeSafe
Jev carry them as an object, whose key-sorted rendering is the same either way, so reversal leaves
their fingerprint unchanged even though the bytes actually sent differ. The report checks that the
sent request differs for all four arms and refuses to render if it ever does not. `option_order`
is recorded on every journal row and validated against the plan for every arm, so a reordered
round is fully identified regardless.

## Pre-specified analysis

- **Unit.** One case for one service.
- **A change** is any difference in the answer *state*. An invalid label, a refusal and a rate
  limit are states in their own right: a service that answers on one round and abstains on the
  next has changed its answer and is counted as having done so. This follows the project's
  existing finding that coverage changes the comparison.
- **Designated pair.** For each axis, the lowest-numbered pair of rounds that isolates it. Every
  other pair is reported too, so the designated choice cannot conceal a larger movement.
- **Intervals.** `matched_report.paired_interval`, resampling whole policies 10,000 times at
  `INTERVAL_SEED = 21031`, the seed every interval in this repository shares.
- **Primary outcome.** Flip rate per service per axis, with its policy-clustered interval.
- **Secondary outcomes.** Movement of the positive-choice score; how many cases cross the cutoff
  locked for the natural-prevalence census; the cutoff refitted from each round; the
  OpenAI-minus-Decision-1 difference recomputed per round against its published interval;
  accuracy per round.
- **Control.** The `constant` arm is answered locally with no request. Its flip rate is zero by
  construction. A non-zero value there is a fault in the accounting, not a result.

## What this design can and cannot support

- **Prespecified:** the axes, the designated-pair rule, the estimator, the unit and the treatment
  of abstention. All of it is committed and tagged before the first repeat request.
- **Not prospective:** `r0` was collected and published two days earlier and its results are
  already known. This study prespecifies how the repeat is analysed, not what the published round
  said.
- **Rounds are append-only and the report enumerates every round directory on disk.** A deleted
  round would show as a gap in the numbering.
- **Server-side caching cannot be excluded from outside.** A repeat flip rate of zero is
  consistent with a deterministic service and with a cached response. The reordered round is the
  positive control: it shares no sent request with the published one, so if the same pipeline
  records flips under reordering, a zero under repetition is not a collector artefact.
- **Binary labels admit one reversal.** Reordering re-presents every case, but there is only one
  alternative presentation, so this bounds order sensitivity rather than mapping it.
- **Round-to-round comparisons are not independent.** Every round covers the same cases.
- **A flip rate is not an error rate.** It bounds how much of a difference between two services
  could be produced by asking twice.
- PrivacyQA has 8 policy clusters. Its intervals are correspondingly wide, and this is a property
  of the published cohort, not of this analysis.

## Collection

```sh
uv run --env-file .env --no-project --python 3.13 --with numpy==2.2.6 \
  python code/repeat_stability.py collect /path/to/OPP-115_v1_0.zip \
  --cohort opp115 --round r1 --order frozen
```

`plan` prices a round from the published one. `audit` describes every round on disk and issues no
request. `report` regenerates `RESULTS.md` and `rounds.json` from the journals alone.
