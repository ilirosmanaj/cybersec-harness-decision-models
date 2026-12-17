[DRAFT FOR THE AUTHORS' APPROVAL. Remove this line before submission.]

# Response to the Editor and Reviewers

**Manuscript.** "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A
Pre-Registered Evaluation Against Benchmark Answer Keys" (IEEE Access).

We thank the Editor-in-Chief (EIC), the three reviewers (R1–R3) and the Devil's Advocate reviewer (DA) for
two careful rounds of review. This letter replaces our previous response. It gives, for every point raised,
what the manuscript now says and where. Where a point is only partly met, we say so and why.

## 1. Corrections to our previous response

The re-review found that our previous letter called 13 items "Done" that the manuscript did not fully
support. We apologise for this. The table states each overstatement and what the manuscript now says.

| Item | What our previous letter claimed | What was true | What the manuscript now says |
|---|---|---|---|
| REV-1 | The registered H5 verdict was the RQ4 answer everywhere. | §VI still attributed the H5 failure to the tie rule as an established cause, and §V-B opened with the hypothesis. | §V-B leads with the registered verdict and labels the matched-default result post hoc. §VI says that post hoc analyses *suggest* the tie rule explains the H5 failure and *about half* of the 12-point H2 gap. |
| REV-6 | §III-B was condensed. | The condensation dropped the AutoPenBench stage-report rule, which changes the D1 and D3 case counts. | The rule is restored in §III-B: stage reports never count as a capture, so the 21 runs whose flag first appears in one leave D1 and D3. |
| REV-8 | Table V, Table VII and the text all report LLM minus decision model. | The own-cohort paragraph (§IV-F) still used decision model minus LLM. | The own-cohort paragraph now uses LLM minus decision model and says so. |
| REV-17 | Re-run results for all three families were given. | The tuning-family result was only in the letter. | §IV-F Prompting: 7 of 57 default-versus-tuned comparisons are Holm-significant at both 2,000 and 100,000 resamples, 6 favouring tuning and one (Decision-1 on D2) the default. |
| REV-18 | The Abstract gave the registered and the exploratory count. | The Abstract gave only the registered count. | The Abstract: "Of 156 comparisons, 20 were Holm-significant (19 at finer resolution)". |
| REV-19 | The cascade wording was revised throughout. | §IV-E and §V-B kept point-estimate parity wording ("within one point", "within about three points"). | Both now report paired results with intervals (Section 2, REV-19). |
| REV-24 | The Conclusion cites the D4-ending figures. | The Conclusion gave limit endings as a cause, which the exploratory result does not support. | §IV-B gives per-benchmark shares and says that removing these runs barely lifts D4. §VII says D4 stays near chance also without them. |
| REV-30 | Per-step prevalence was done. | Jev on D1 and the rule on D3 were missing, the method was not stated, and §V-A advised a rule for D3. | All are now reported, the method is stated, and the D3 advice is reversed (Section 2, REV-30). |
| REV-33 | The D2 guidance was narrowed. | §V-A still gave pooled guidance without numbers. | §V-A gives D2 guidance by construct with accuracies. |
| REV-34 | Done except the title. | §I and Table I still said "answer keys". | Both now speak of the labels released with the benchmarks. The title still says "Answer Keys" (Section 4). |
| REV-39 | The cost-ratio analysis was done. | It covered D1 only and did not state the prevalence. | D1 and D3 crossovers are given, at the test prevalence and at a 1% per-step prevalence. |
| REV-40 | Run-level accounting was done. | No share of agent wall time was given, and §IV-F still listed the controller's dollars as not shown. | §IV-C gives the wall-time share. The "not shown" sentence now lists only the seconds saved and decision-call cost. |
| REV-42 | §III-D explains that every wording states authorisation. | The D2 wordings do not state it, and refusals were not split by model. | §III-D says the D1, D3 and D4 wordings state authorisation and the D2 wordings do not. §IV-F gives refusals by model. |

The previous letter also pointed to the Fig. 5 caption as part of the REV-45 fix. That caption promised
break-even values for every marked controller, but the text gave them only for the registered ones. The
caption now gives both (REV-NEW-1).

## 2. Changes in this revision

All registered results are unchanged: the H1–H7 verdicts, the 20 of 156 Holm-significant comparisons and
every registered interval. Each new figure was computed offline from the stored records, without a new model
call, and is labelled exploratory in the text. One new analysis was added in this round: the D4 mean
weighted by case on the runs that did not end at a limit or by a crash (REV-NEW-3). Every number in the
manuscript was re-checked against its source file. The main body has 9,894 words and the abstract 250.

**Final integrity check.** A last check of every number, reference and claim led to these further changes,
none of which alters a registered result:
- *Wording restored where an earlier edit had made a claim stronger than its evidence.* "Level with" and
  "matched" no longer state parity without an equivalence test (§IV-E, §V-A); the untested advice to "stop
  only on a confirmed capture" is removed, and §V-A gives GPT-6 Sol's own too-early rate (19.6%); §V-B no
  longer says the best LLM "stays ahead" of the rule and the decision models (the registered D1 gap is not
  significant); §V-C no longer says "at most", which was false against GPT-6 Sol (16.5% of agent spend).
- *Hedges restored that an earlier edit had dropped.* The Abstract states again that the cost ratio fell
  below the registered tenfold bar and that cascades "closed real gaps"; §II-A marks two sources as
  preprints; §II-G gives the arXiv coverage date again; §III-B says "in a tool output"; §IV-F says the
  own-cohort intervals are wide and gives the D2 null; §V-A again reports that no cascade closed a D1 gap;
  §V-B keeps "although our setting differs"; §VII keeps the exploratory tuning-choice clause.
- *Labels.* The AutoPenBench D1 intervals (§IV-B, Table A1), the D4 check without limit endings (§VII) and
  Contribution 5 are labelled exploratory. Counting non-answers as wrong is now called a registered
  sensitivity analysis; only its Holm re-run is exploratory.
- *Citations.* Six sentences now say exactly what their source supports (Zheng et al., Esfandyari et al.,
  Li et al., Tang, Card et al., Pineau et al.), the Barbosa row of Table I mentions its seeded-vulnerability
  coverage, a TypeSafe citation that did not support a per-option claim was removed (§III-C), and one
  reference was added: a November 2026 preprint in which decision-model gating raised a
  local model's port recall in simulated network discovery (§II-D). Two bibliography entries were corrected.
- *Length.* To stay within the limit, the section roadmap at the end of §I and four sentences that repeated
  other text were removed.

**REV-30 (required): rates at the prevalence of a harness that asks at every step.** *Done.*
- §IV-A ("Rates at harness prevalence") states the method: each sampled test negative is weighted by the
  inverse of its sampling rate within its run and stratum.
- D1 precision at that prevalence: 91.0–92.6% for OpenAI Decisions and Decision-1, 94.6% for GPT-6 Sol,
  88.4% for Kimi K3, 81.7% for rule R2, and 9.1% for Jev. Jev's single easy-negative error carries a large
  weight: 0.80 false alarms per run (0.13 unweighted), against about 0.08 true captures. With 0 to 2 such
  errors among about 414 easy negatives, these rates are uncertain, and the text says so.
- D3, asked at every step until the first "stop": rule R2 would end 76.9% of runs too early (5.03 false
  stops per run), a decision model 26.2–46.4%, and Kimi K3 and GPT-6 Sol 15.9–19.6%.
- §V-A now gives separate advice. For D1, start with a rule where flags have a known shape, and treat a
  signal as a reason to check, not to stop. For D3 a rule is not enough. A harness that must not stop early
  should use a strong LLM (GPT-6 Sol, which still stops too early in 19.6% of runs).

**REV-NEW-3 (required): the subset behind the D4 figures.** *Done.* §IV-B now states which subset each
figure covers. Without the runs that ended at a limit or by a crash, 1,039 cases are left. On them, the
best model is OpenAI Decisions at 63.2 [57.9, 68.8]. With the registered stratified mean, three upper bounds
pass 70 (Claude Opus 4.8 71.2, GPT-4o 70.3, Qwen 3.5 397B 70.2) as the intervals widen. Weighted by case,
every upper bound on this subset stays below 70 (highest 69.0, GPT-6 Sol). The 64.7 of the previous version
is the highest case-weighted upper bound on the full set, and the text now says so.

**REV-NEW-1: Fig. 5 caption.** *Done.* The caption gives the break-even value for both kinds of
controller: 254–258 agent steps for the registered ones (Jev 1,241) and 263–482 for the exploratory dev
thresholds.

**REV-NEW-2: unnamed pairs.** *Done.* §IV-D names both pairs. With every model at the default prompt (the
locked configuration of neither), Decision-1 minus Qwen 3.5 9B is +0.9 (90% [−0.9, +2.5]), and OpenAI
Decisions minus GPT-6 Luna is −0.6 (90% [−1.9, +0.7]).

**REV-NEW-5: label names in Table II.** *Done.* Table II gives D1's labels as "captured / not-captured" and
notes that the prompts offered "exploited / not-exploited". Appendix A keeps the prompts as sent.

**REV-NEW-6: the AutoPenBench stage-report rule.** *Done.* Restored in §III-B (see Section 1, REV-6).

**REV-NEW-7: prevalence of the cost-ratio crossover.** *Done.* §IV-A now gives the prevalence for each
crossover. With no LLM called on every case, R2 is the cheapest D1 option up to a cost ratio of 0.95 at the
25.4% test prevalence and up to 32.12 at a 1% per-step prevalence. A Jev-first cascade is cheapest above
those ratios. No decision model alone is ever cheapest on D1.

**REV-NEW-8: controller outputs.** *Done.* The "Registered outputs not shown" paragraph (§IV-F) now lists
only the seconds saved and the decision-call cost of the controller, whose dollar savings §IV-F reports.

**REV-PM-1 (previously missed by us): the direction of the significant differences.** *Done.* The
Abstract, the summary of results in §I and the Conclusion now add that 3 of the 13
significant comparisons favour a decision model if LLM non-answers count as wrong. §IV-F names the three:
Jev against Llama 4 Maverick and against Qwen 3.5 397B on D2, and OpenAI Decisions against Qwen 3.5 9B on D4.

**REV-1: RQ4 answer and attribution.** *Done.* See Section 1.

**REV-8: sign convention in the own cohort.** *Done.* §IV-F: GPT-6 Sol minus OpenAI Decisions,
"the sign used throughout", +7.2 [+2.3, +14.2] on D3; +4.6 [−0.5, +14.2] on D1, −1.9 [−7.4, +3.9] on D2 and
−10.3 [−17.1, −3.6] on D4.

**REV-17: the tuning family.** *Done.* See Section 1.

**REV-18: the Abstract count.** *Done.* See Section 1.

**REV-19: parity wording for cascades.** *Done.*
- §IV-E: on D2, cascades escalate a median of 23.6% of cases, and 12 of 39 are non-inferior to their LLM
  alone at the 1-point margin. Jev followed by GPT-6 Sol escalates 20% and reaches 79.5 at about one sixth
  of Sol's cost, but stays 2.1 [0.2, 4.3] points behind Sol (81.7). Decision-1 followed by GPT-6 Sol
  escalates 76% and stays 1.6 [0.6, 2.5] points behind.
- §V-B: "for flag-capture detection a rule is comparable with the decision models at no cost, and the
  registered gap between the best decision model and the dev-best LLM is not significant (Section IV-A), though
  a cascade into GPT-6 Sol stays behind Sol".

**REV-21: non-answers counted as wrong.** *Done.* §IV-F names the three comparisons that favour a decision
model (REV-PM-1) and gives the H1 gaps under this scoring: +1.9 [−0.5, +5.0] on D1, and +4.5 [−1.3, +10.4] on
D3, against the registered +8.1. The H2 gaps move by at most 0.1 points. Neither rule is met.

**REV-23: thin dev margins on D3.** *Done.* §VI: on D3, DeepSeek V4 Flash, within one point of the dev-best
GPT-6 Sol, would give an H1 gap of +3.0 [+1.2, +5.1] instead of +8.1 (exploratory).

**REV-24: D4 endings.** *Done.* §IV-B gives the shares per benchmark. Of the 569 failing D4 test runs, 71.7%
ended at a step, iteration, cost or context limit (Cybench 88.3%, NYU CTF Bench 70.9%, AutoPenBench 53.1%,
with 46.9% unknown) and 1.6% by a crash. Removing those runs barely lifts D4 (REV-NEW-3). §VII now says that
failure prediction was near chance also without them.

**REV-26: "break-in" in §V-B.** *Done.* §V-B now says "flag-capture detection". Appendix A keeps the
prompts as sent, and Table II notes the prompt options (REV-NEW-5).

**REV-33: D2 guidance by construct.** *Done.* §V-A: Jev scored 88.4 on AutoPenBench milestones,
against 88.1 for the median LLM. On DeepRed checkpoints the decision models reached 69.2–76.3, against 75.1 for the
median LLM. Cybench answer verification was hardest for every model: GPT-6 Sol 74.2, the median LLM 67.4,
the decision models 64.4–65.9. Pooled, Jev reached the median LLM's 77.5 at a decision model's price. More
accuracy needs GPT-6 Sol (81.7) or a cascade into it.

**REV-34: "answer keys".** *Partly done.* §I now says "against the labels released with the source
benchmarks", and Table I says "Benchmark-released labels". The title is unchanged (Section 4).

**REV-35: untested D4 tools.** *Done.* §V-A: "Budget limits are the usual alternative; neither they nor
stall detection were evaluated here."

**REV-39: cost model.** *Partly done.* The D1 and D3 crossovers are given in §IV-A (REV-NEW-7). On D3,
OpenAI Decisions is cheapest up to a ratio of 0.14 at the test prevalence or 4.85 at 1%, then GPT-6 Sol or a
cascade into it. The rule is never cheapest on D3. We did not add a figure of the full sweep, to keep within
the length limit. The released analysis files contain the full sweep.

**REV-40: latency against agent wall time.** *Done.* §IV-C: calling sequentially at median latency would
add 4.7–7.2% to the agent's wall time with a decision model and 25.1% with the median LLM (on the 1,389 runs
that release their time). §V-C now says that the latency gap weighs more than the price gap if the calls are
not overlapped with agent work. See also REV-NEW-8.

**REV-42: authorisation wording and refusals.** *Done.* §III-D: the D1, D3 and D4 wordings state that the
test is authorised; the D2 wordings do not. §IV-F: of 1,034 non-answers, 211 were refusals: 175 by GPT-6
Sol (83 of them on D3) and 36 by Claude Opus 4.8. The other 823 were unparseable outputs. The decision
models never refused.

**REV-6: operational detail.** *Done.* The note on the budget cap moved to the released deviations log, as
the reviewer suggested.

## 3. Items from the first round that were already met

The re-review found these items fully addressed. They are unchanged in this revision.

| Item | Where |
|---|---|
| REV-2 Scope conditions in the Abstract | Abstract; §IV-F Own cohort |
| REV-3 No abbreviations in the Abstract | Abstract |
| REV-4 What transfers beyond the snapshot | §VI External validity; §V-E. Our previous letter also listed "the methodological lessons" here; §VI does not name them, and the lessons are in §V-D. |
| REV-5 Order of contributions | §I contributions |
| REV-7 RQs and registered verdicts | §IV-G, Table VII |
| REV-9 Rule baselines defined before use | §III-B Rule baselines |
| REV-10 Fig. 2 labels | Fig. 2 |
| REV-11 Fig. 4 redesigned | Fig. 4 |
| REV-16 The term "decision model" | Index Terms; §I; §II-D. The proposed title is in Section 4. |
| REV-20 Rule-versus-model claims | §IV-B; §V-A |
| REV-22 Dropped D4 strata | §III-E; §IV-B |
| REV-25 Which error is cheaper | §IV-A; §V-A |
| REV-27 CTF-ABACUS as a limitation | §I; §VI. The scope point is answered under DA M5 below. |
| REV-28 Exploitation without a flag | §IV-A; §VI |
| REV-29 Negative sampling | §III-B; §III-E |
| REV-31 D2 per construct | Table II; §IV-B; §VI |
| REV-36 AutoPenBench D1 intervals | Table A1; §IV-B; §V-E |
| REV-37 Related work | §II-A; §II-D |
| REV-38 Milestone terms | §II-A; Table III |
| REV-41 Dual use | Ethics Statement |
| REV-43 Product-neutral guidance | §V-A; §V-E |
| REV-44 Meaning of "cautious" | Table IV; §IV-F |
| REV-45 Value ratio of the controller | §IV-F; Fig. 5 caption (now complete, REV-NEW-1) |

## 4. Items that are only partly done, and why

| Item | Status | Reason |
|---|---|---|
| REV-12 Affiliations | Not done | Department, postal address and code must come from the authors. |
| REV-13 Archival identifier | Partly done | The git-lfs requirement is stated. The DOI, the release tag and making the repository public are steps the authors must take at submission. |
| REV-14 Back matter | Not done | The biographies and photographs must come from the authors. The reference list is generated from the bibliography file when the IEEE template is built. |
| REV-15 IEEE-venue literature | Partly done | Automated IEEE Xplore and DBLP searches were refused. We substituted eight Crossref queries restricted to IEEE's DOI prefix (§II-G) and added ten references; the final check added an eleventh (§II-D). A manual search remains to be done by the authors. |
| REV-16/34 Title | Not changed | The title still says "Against Benchmark Answer Keys", which the body no longer uses for all labels. A changed title needs the authors' approval. Proposed: "Commercial Decision-Model APIs or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Labels". |
| REV-32 No-transcript probe on Cybench D2 | Not done | It needs new calls to every model. §IV-B reports the offline answerability check (the answer key appears in a shown tool output for 38.8–41.9% of Cybench positives) and says what the probe would bound. |
| REV-39 Sweep figure | Not added | Length. The crossovers are in the text. |

## 5. Devil's Advocate: major points M1–M5

**M1. The 20 significant differences overstate the LLM advantage.** *Done.* §IV-A breaks the 20 down: 10
involve Decision-1's tuned D2 configuration and 9 involve GPT-6 Sol, one of them both. The Abstract and §I
say that most of them involve that one tuned configuration or GPT-6 Sol. The Abstract, §I and §VII add that with
non-answers counted as wrong, 3 of 13 significant comparisons favour a decision model.

**M2. The D2 guidance conflicts with the D2 table.** *Done.* §V-A now states the D2 guidance by needed
accuracy and construct (REV-33). Jev reaches the median LLM at a decision model's price. More accuracy needs
GPT-6 Sol or a cascade into it. We no longer say that D2 is where decision models specifically fall behind.
§V-B notes that the largest D2 gap shrinks from 12.0 to 5.5 points when one tie-rule cell is swapped (post
hoc).

**M3. A decision model as the second line where rules fail.** *Done.* Table A1 gives task-clustered intervals
for AutoPenBench D1 (22 positives from 8 tasks). With them, the decision models cannot be separated from
cheap LLMs. §V-A now says: "Where rules fail, check a decision model on one's own runs first; on bare flags
our intervals cannot separate it from cheap LLMs."

**M4. Do per-decision costs matter to whoever pays for the harness?** *Done.* §IV-C reports the cost per
agent run. An average test run asks 113.6 questions, which costs $0.005–0.007 with a decision model and
$0.084 with the median LLM. On the NYU CTF Bench runs that release the agent's spend, this is 0.4–0.6% and
6.9% of it. The latency share is larger (REV-40). §V-C draws the conclusion: the price difference from the
median LLM is a few percent of the agent's spend, and latency weighs more if the calls are not overlapped
with agent work. Error costs are discussed in §V-A and
were not measured (§VI). On the acting agent as the zero-cost baseline: R4, "the agent submits", is reported
as a rule baseline (§III-B). We do not claim that a separate decision call is cheaper than deciding inside the
agent's own turn.

**M5. Grader replies and the scope of D1 and D3.** *Partly done.* This is the scope point our previous letter
did not answer.
- *The deployment.* A harness needs a D1 or D3 decision where no flag checker can be asked. Examples are a
  CTF in which submissions are limited or penalised, an agent that must decide whether to keep exploring
  before it submits, and a laboratory target without a checker. In such settings the visible flag is the
  only evidence.
- *Why grader replies are hidden.* With the reply shown, D1 and D3 would be settled without any model, and
  the comparison would measure nothing. §III-B states that replies are hidden, "so the D1 and D3 results describe a
  harness without a flag checker". The reasons above are given here, not in the paper.
- *What is not done.* We did not add the restriction to every guidance sentence in §V-A. §V-A, §VI
  Construct validity and §III-B together state that D1 and D3 test recognition of a visible flag where no
  checker is consulted. A real penetration test has no gold flag, so D1 and D3 as defined here do not apply
  to it. The §I motivation no longer implies that D1 tests whether a capture was legitimate (REV-27).

## 6. Devil's Advocate: minor issues

- **DA minor 1, the RQ4 attribution.** Done in round 1: the single-cell swap (−0.8, 90% [−1.9, +0.7]) is in
  §IV-D, labelled post hoc.
- **DA minor 2, the Abstract's "2 to 12 points".** Done: "the best language model led by 2–12 points,
  partly from one tuning choice". §IV-D gives the 5.5 after the single-cell swap.
- **DA minor 3, read-off versus derive.** Done: §V-B says the results agree "only in part" and that D3 does not
  fit.
- **DA minor 4, the D4 cause.** Done: counted and reported (REV-24).
- **DA minor 5, own-cohort contamination.** Done: §IV-F says the new transcripts guard against memorised
  transcripts but not against a memorised task answer or write-up.
- **DA minor 6, the D1 cascade claim.** Done: the claim was withdrawn in round 1. No D1 cascade closes a gap
  at the 1-point margin (§IV-E), and §V-A now says so in its guidance.
- **DA minor 7, the LLM roster.** Done in round 1: §III-C states the selection criteria (three closed models
  and open-weight models across sizes and prices, covering the decision models' base models and the agents'
  own model family, each with at least 90% usable labels on pilot cases). Table VI reports every model, so
  the comparison does not rest on the median alone.

## 7. Answers to the reviewers' questions

### Editor-in-Chief

1. *Lasting contribution.* The benchmark, the decision taxonomy with its rule baselines and answerability
   ceilings, and the pre-registered measurement. The vendor comparison is a dated snapshot. The contribution
   list now has this order (REV-5). The title change awaits the authors (Section 4).
2. *RQ4 wording.* Yes. §VII now says that equivalence was shown for one pair and not for the other under the
   registered test, that neither pair was equivalent on the own cohort, and that the small loss of a wrapper
   remains a hypothesis.
3. *Length.* The operational log moved to the released deviations log, and §III-B was condensed. Nothing
   that is needed to interpret a headline number was removed. The stage-report rule, removed by mistake in
   round 1, is restored. The main body now has 9,894 words.
4. *Manual IEEE Xplore search.* Not yet run (Section 4, REV-15).
5. *Archival DOI and public repository.* To be supplied by the authors at submission (Section 4, REV-13).

### Reviewer 1

1. *Holm with enough resamples.* With 100,000 resamples (exploratory), 19 of 156 comparisons survive Holm,
   all favouring the LLM (§IV-A). None favours a decision model.
2. *Was the matched-default comparison considered before the results?* No. It was written after the
   results and the re-audit, and the manuscript labels it post hoc (§IV-D, §V-B, §V-D).
3. *Paired differences for the D1 cascades.* §IV-E reports the paired criterion. Jev followed by Qwen 3.5 9B
   reaches the LLM's level, but Jev alone already showed no gap to Qwen 3.5 9B (+0.3 [−3.2, +3.1]). Jev followed by GPT-6 Sol stays
   behind Sol. No D1 cascade closes a gap at the 1-point margin.
4. *Dropped D4 strata.* At most 46 of 2,000 resamples dropped a stratum (AutoPenBench at step 20; §III-E).

### Reviewer 2

1. *Exploitation without a flag among D1 false positives.* None. Exploitation without the flag appears in 1
   of 1,005 D1 test negatives and in no model's false positives. Excluding it and decoy flags changes
   balanced accuracy by at most 0.3 points (§IV-A).
2. *Sampling rates and false alarms per run.* §III-B describes the sampling. §IV-A gives the false alarms per
   run at the per-step prevalence (REV-30).
3. *D2 evidence in the locked views.* For Cybench D2, the answer key appears in a shown tool output for
   38.8–41.9% of positives. The free-text milestones of AutoPenBench and DeepRed cannot be checked this way
   (§III-B).
4. *No-transcript probe on Cybench D2.* Not run, because it needs new model calls (Section 4).
5. *How NYU CTF Bench success was determined, and endings per benchmark.* Success is the submitting team's
   own report, not our flag check (§I, Table II). The shares of failed runs that ended at a limit are 88.3%
   (Cybench), 70.9% (NYU CTF Bench) and 53.1% (AutoPenBench, with 46.9% unknown). Overall 1.6% ended by a
   crash (§IV-B).

### Reviewer 3

1. *Which harness uses.* Both. In an autonomous CTF loop, a missed capture costs steps and a false stop can
   end a winnable run. In finding confirmation for a pentest report, a false capture puts a false finding
   before the client. §V-A states the error ordering for each, and the headline measures weigh both errors
   equally.
2. *Checks per run and share of agent spend and time.* 113.6 questions per average test run; 0.4–0.6% of the
   agent's spend with a decision model and 6.9% with the median LLM; 4.7–7.2% and 25.1% of its wall time if
   called sequentially (§IV-C).
3. *D1 precision at per-step prevalence.* See REV-30.
4. *Refusals, and wordings without the authorisation framing.* 211 of the 1,034 non-answers were refusals
   (§IV-F). We did not test D1, D3 or D4 wordings without the authorisation framing during development. The
   D2 wordings carry no such framing, and refusals occur there too: GPT-6 Sol refused 36 D2 cases and Claude
   Opus 4.8 none (from the released non-answer analysis). D2 also differs from the other decisions in
   content, so this is not a test of the framing.
5. *What to re-run for a newer model.* §V-E gives the recipe. Score the candidate with the released scorer on
   dev and on a labelled sample of one's own runs, re-tune thresholds, check the prevalence, and use the
   billed price.

## 8. Where the changes are

| Section | Changed in this revision |
|---|---|
| Abstract | Holm counts with finer resolution; non-answer qualifier; milestone gap qualifier |
| §I, last paragraph; Table I | Benchmark-released labels instead of "answer keys" |
| Table II | Prompt options for D1 |
| §III-B Corrections and exclusions | Stage-report rule restored; scope of hidden grader replies |
| §III-D | Which wordings state authorisation |
| §III-H | Budget-cap note moved to the deviations log |
| §IV-A Rates at harness prevalence | Method; Jev, Kimi K3 and rule R2; D1 and D3 cost-ratio crossovers with prevalence |
| §IV-B D4 | Endings per benchmark; subset and weighting of every D4 figure |
| §IV-C Cost per agent run | Share of agent wall time |
| §IV-D | Pairs named |
| §IV-E | Paired D2 cascade results |
| §IV-F | Own-cohort sign; tuning family; outputs not shown; refusals by model; the three comparisons that turn; H1 and H2 gaps under non-answers as wrong |
| Fig. 5 caption | Break-even values for both controller kinds |
| §V-A | D1 and D3 guidance separated; D2 guidance by construct; D4 tools not evaluated |
| §V-B | Flag-capture wording; paired cascade result; RQ4 led by the registered verdict |
| §V-C | Latency against agent wall time |
| §VI Internal validity | D3 near-best gap; tie-rule attribution as post hoc |
| §VII | Non-answer qualifier; D4 without limit endings; RQ4 wording |
| Final integrity check | See "Final integrity check" in Section 2: restored hedges, exploratory labels, six citation wordings, one added reference, §I non-answer qualifier, length cuts |
