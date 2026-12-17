# Response to Reviewers: revision round 1

**Manuscript.** "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A
Pre-Registered Evaluation Against Benchmark Answer Keys" (IEEE Access). The title is unchanged; a proposed
new title awaits the authors' approval (REV-16).

**Prepared by.** The Stage 4 orchestrator (Claude), working from the principal author's pre-recorded
triage rule while he was unavailable (`CHECKPOINTS.md`). Before submission the authors must review this
letter and the items marked *author input needed*.

We thank the Editor-in-Chief (EIC) and the three reviewers (R1–R3) for a careful review. We addressed all
45 roadmap items: 12 must-fix, 29 should-fix and 4 consider. We declined none and marked none as not on
point. Six items are only partly done. Five of them need information or a decision that only the authors
can give (REV-12, 13, 14, 15 and the title under REV-16/34). The sixth, REV-32, would need new model calls.

**Principles of the revision.**

1. **Registered results stay as registered.** The H1–H7 verdicts, the 20 of 156 Holm-significant
   comparisons and every registered interval are unchanged. Every new analysis was computed offline from the
   frozen v2.1 records, without a new model call, and is labelled *exploratory* in the text.
2. **Every new number is traced.** `check_numbers.py` matches all 1,098 numeric tokens of the revised
   draft against their source files: 0 mismatches, 0 untraced (`check_numbers.out.txt`, `NUMBERS.md`).
3. **Length.** The main body is 9,786 words, against the target of about 9,000 ± 10%. Before revision it
   was 9,309. The abstract has 249 words.

**Headline exploratory result (REV-17/18).** With 2,000 resamples, the bootstrap p-value cannot fall
between 0 and 0.001. Holm's first step over 156 comparisons needs p < 0.00032. We therefore re-ran all three
registered families with 100,000 resamples (`code/v2/holm_resolution21.py`,
`paper/experiments/v2.1/HOLM-RESOLUTION.md`). The first 2,000 resamples are the registered ones, and the
re-run reproduces the registered counts at B = 2,000 (20 / 7 / 1).

- **Decision-model-versus-LLM family.** 19 comparisons are significant instead of 20, and all of them
  still favour the LLM. By decision they split 2 / 12 / 4 / 1 instead of 3 / 12 / 4 / 1.
  - Two comparisons leave the set: OpenAI Decisions vs GPT-6 Sol on D1, and Jev vs GPT-6 Sol on D2.
  - One enters: Decision-1 vs GPT-4o on D2.
  - The two registered p = 0.001 comparisons that favour a decision model stay non-significant.
- **What drives the counts.** Of the 19, 11 involve Decision-1 on D2 and 7 involve GPT-6 Sol.
- **Tuning and same-base pairs.** These are unchanged: 7 (6 favour tuning) and 1.

---

## Item-by-item responses

Locations give the section and the anchored block id (`authority/draft.rev1.md`). Status values:
**Done**; **Partly done** (with the reason); **Author input needed**.

### Editor-in-Chief

**REV-1 (must fix): the Conclusion and §V-B state an exploratory RQ4 answer.** *Done.*
- The registered H5 verdict is now the RQ4 answer everywhere: OpenAI Decisions is equivalent to its base
  model; Decision-1 is not. §IV-D, §V-B, §V-D and §VII say so, and the Conclusion adds that H5 fails for
  both pairs on our own cohort.
- The matched-default analysis and a new single-cell swap (Decision-1's D2 cell set to its default, every
  other cell locked) are reported as post hoc. The swap moves the pair difference to −0.8, 90% [−1.9, +0.7].
- "Wrappers lose little accuracy" is now stated as a hypothesis for registered work.
- Where: §IV-D (B0098), §V-B (B0129), §V-D (B0133), §VII (B0145).

**REV-2: the Abstract omits scope conditions.** *Done.* The Abstract now states that results are offline,
on 2024–2025 transcripts, at low reasoning effort, from a December 2026 snapshot, and that they replicated
only weakly on newer agents. Where: Abstract (B0005); §IV-F own cohort (B0108).

**REV-3: abbreviations in the Abstract.** *Done.* The Abstract has no "API" or "LLM". It says
"interfaces that return a probability per fixed answer" and "language models", and has 249 words. Where:
B0005.

**REV-4: what transfers beyond the snapshot.** *Done.* External validity now has a paragraph on what we
expect to transfer and what is specific to the snapshot.
- Expected to transfer: the decision taxonomy, the benchmark and scorer, the pattern-matching character
  of D1/D3, the weakness of early D4 prediction, and the methodological lessons.
- Snapshot-specific: product rankings, prices and latencies.
- Where: §VI (B0139). The re-validation recipe is in §V-E (B0135).

**REV-5 (consider): order of contributions.** *Done.* The benchmark and the taxonomy now come first, the
vendor comparison fourth. EIC Question 1: we see the benchmark, the decision taxonomy with its reference
points, and the pre-registered measurement as the lasting contributions, and the vendor comparison as a
dated snapshot. Where: §I (B0014).

**REV-6: operational detail in §III-B and §III-H.** *Done.*
- §III-H is now one paragraph. It states that no change touched data, prompts, decision rules or deciding
  code, lists the material changes and points to the released deviations log.
- §III-B corrections were condensed.
- Where: §III-B (B0049), §III-H (B0069; B0070 deleted).

**REV-7: RQs versus registered verdicts.** *Done.* Table VII has an "RQ (section)" column. The text above
it says that the RQ framing carries no verdict and that all other results are descriptive or labelled
exploratory. Where: §IV-G (B0118, B0120).

**REV-8: sign convention of the gap.** *Done.* Table V, Table VII and the text now all report LLM minus
decision model, as in H1/H2. The Table V caption gives the direction. Where: Table V (B0074–B0076).

**REV-9: rule baselines used before they are defined.** *Done.*
- A "rule baselines" paragraph now sits in §III-B next to Answerability. It defines R1–R4 and the D2
  submission rule, says that the rules read unclipped text and are optimistic, and explains why R2 is
  reported (the stronger of R1 and R2).
- Where: §III-B (B0051). The B0051 op cites REV-32 only, because one op per block is allowed and REV-32's
  scope covers the replacement.

**REV-10: Fig. 2 labels.** *Done.* Every point now has a label, with a key in the caption. Where: Fig. 2
and its caption (B0092); `figures/make_figures.py`.

**REV-11: Fig. 4 is unreadable.** *Done.*
- Fig. 4 was redesigned. Each cascade's difference from its LLM alone is plotted against the share
  escalated, with the parity line and the 1-point line.
- The pairings discussed in the text are circled.
- Where: Fig. 4 and its caption (B0102).

**REV-12: affiliations.** *Author input needed.* Department, postal address and code are known only to
the authors. The `[VERIFY AFFILIATION]` comments remain (B0003).

**REV-13: archival identifier.** *Partly done; author input needed.*
- Done: Data and Code Availability now states that git-lfs is needed for the stored records.
- Still to do by the authors: archive the release (e.g. on Zenodo), cite the DOI and release tag, and make
  the repository public. The `[VERIFY]` comment names exactly what is missing.
- Where: B0147.

**REV-14: back matter.** *Partly done; author input needed.*
- Done: a placeholder for the biographies was inserted after Table A2 (B0174 + insert).
- Still to do by the authors: the biographies with photographs.
- The reference list is rendered from `references.bib` (117 entries) by IEEEtran at formatting
  (Stage 5).

**REV-15: IEEE-venue literature.** *Partly done.*
- Automated IEEE Xplore and DBLP searches were retried and refused again (HTTP 418; bot challenge).
- Instead we ran eight Crossref queries restricted to IEEE's DOI prefix and report them in §II-G.
- After verifying their metadata, we added ten references, among them IEEE-venue work (IEEE TIFS, MILCOM,
  CARS), CVE-Bench, HackSynth, Happe and Cito, and the decision-theoretic attack-planning line. `LIT-SEARCH.md` documents the searches.
- A manual IEEE Xplore search is left to the authors.
- Where: §II-A (B0019, B0020), §II-D (B0026), §II-G (B0034).

**REV-16: the term "decision model".** *Done except the title.*
- The index term is now "commercial decision-model APIs".
- §I states that the term names a commercial product category, not decision-theoretic attack planning.
- §II-D cites the POMDP and attack-planning line.
- The title was not changed. Editing the title block would raise the patch tool's structural checkpoint,
  which needs a live author decision. Proposed title: "Commercial Decision-Model APIs or LLMs for the
  In-Loop Decisions of Offensive-Security Agents? A Pre-Registered Evaluation Against Benchmark Labels".
- Where: Index Terms (B0006), §I (B0010), §II-D (B0026).

### Reviewer 1

**REV-17 (must fix): bootstrap resolution and Holm.** *Done.*
- §III-E now defines the p-value as twice the share of resamples on the far side of zero. With 2,000
  resamples its smallest non-zero value is 0.001, and Holm's first step over 156 comparisons needs
  p < 0.00032.
- We added an exploratory re-run with 100,000 resamples, p = 2(b+1)/(B+1). It reproduces the registered
  result at B = 2,000. The results are summarised above the item list.
- §V-D adds the lesson that a registration should fix enough resamples for its smallest Holm threshold.
- Where: §III-E (B0060), §IV-A (B0082), §V-D (B0133).

**REV-18 (must fix): the headline depends on resolution.** *Done.*
- The Abstract, §I, §IV-A and §VII now give the registered count (20 of 156) together with the
  exploratory count (19), both all favouring an LLM.
- §IV-A states what drives the counts: of the registered 20, 10 involve Decision-1's tuned D2 configuration
  and 9 involve GPT-6 Sol, one of them both.
- §IV-A also says which comparisons leave and enter the set, and that the two p = 0.001 comparisons
  favouring a decision model stay non-significant.
- Where: B0005, B0012, B0082, B0145.

**REV-19 (must fix): the cascade success criterion.** *Done.*
- A new paired, task-clustered criterion was fixed before computing (exploratory). A gap exists when the
  95% lower bound of LLM minus decision model is above zero. The cascade closes it when the cascade is
  significantly above the decision model and its 90% lower bound against the LLM is above −1 point.
- Result: gaps exist for 12 / 19 / 15 / 5 pairings on D1–D4, and cascades close 0 / 3 / 2 / 0 of them
  (5 / 12 / 5 / 2 at a 3-point margin). The D1 cascade claim therefore does not survive.
- The Abstract, the contributions and §V-A were revised to match.
- Where: §IV-E (B0103), Fig. 4 (B0102), B0005, B0014, §V-A (B0124).

**REV-20: rule-versus-model claims.** *Done.*
- New exploratory paired differences of R2 minus each decision model: +0.5 to +1.6 on D1 and −0.2 to +1.6
  on D3, with every interval spanning zero (widest [−5.3, +6.6]). Only R2 against GPT-6 Sol on D3 excludes zero.
- The wording is now "comparable within the interval".
- Where: §IV-B (B0086), Abstract (B0005), §V-A (B0124).

**REV-21: non-answers dropped from paired comparisons.** *Done.*
- Exploratory sensitivity analysis with non-answers counted as wrong:
  - 13 comparisons are Holm-significant instead of 20, and 3 of them favour a decision model.
  - Ten drop out: eight against GPT-6 Sol, one against DeepSeek V4 Flash, and Decision-1 vs Qwen 3.5 397B
    on D2.
  - The H1 and H2 rules stay unmet.
- Where: §IV-F (B0113); mentioned in §III-E (B0060).

**REV-22 (consider): dropped D4 strata.** *Done.*
- At most 46 of 2,000 resamples dropped a stratum (AutoPenBench at step 20).
- A case-weighted D4 mean keeps every upper bound below 70 (highest 64.7), so H3 is unchanged.
- Where: §III-E (B0059), §IV-B (B0088).

**REV-23: thin dev margins and the D2 tie.** *Done.*
- §IV-A now says that on D2 OpenAI Decisions tied with Jev on dev (both 82.5) and won by code order.
- Exploratory complement: for the six LLMs within one point of the dev-best on D1, the gap to OpenAI
  Decisions ranges from −0.2 [−2.7, +1.8] to +3.6 [+1.4, +6.0].
- §V-D notes that the registration fixed no tie rule for "best" choices.
- Where: §IV-A (B0082), §III-C (B0053), §V-D (B0133).

### Reviewers 1 and 2

**REV-24: the D4 ceiling is attributed to labels without quantification.** *Done.*
- Of the 569 failing D4 test runs, 71.7% ended at a step, iteration, cost or context limit, and 1.6% by a
  crash. For AutoPenBench and the NYU baseline the limits are inferred from run length.
- Without those endings the best model is OpenAI Decisions at 63.2 [57.9, 68.8]. Three upper bounds pass 70
  only because the intervals widen.
- The Conclusion now cites these figures.
- Where: §IV-B (B0088), §VII (B0145).

### Reviewers 1 and 3

**REV-25 (must fix): which error is cheaper.** *Done.*
- The error-cost statements are now conditional on the harness, with two cases named. In an autonomous CTF
  run, a miss costs steps and a false stop can end a winnable run. In finding confirmation for a pentest
  report, a false capture puts a false finding before the client.
- The text also says that balanced accuracy, the cascade target and H7 weigh both errors equally.
- Where: §IV-A (B0083), §V-A (B0125).

**REV-39: no cost model.** *Done.*
- §V-A states that the headline measures weigh both errors equally.
- New exploratory analysis of the cost ratio on D1: across ratios of miss to false-alarm cost, no decision
  model alone is ever the cheapest option. Without a standalone LLM call, rule R2 is cheapest up to a ratio
  of 0.95, and a Jev-first cascade above it.
- The controller gets a net-benefit view (REV-45).
- Where: §IV-A (B0083), §V-A (B0125).

### Reviewer 2

**REV-26 (must fix): the "break-in" name.** *Done, with one residual.*
- D1 is renamed "flag capture" with labels captured / not-captured throughout: Abstract, §I, Table II,
  results, Discussion, figure title and captions.
- Residuals:
  - B0128 (§V-B, outside every authorized target this round) still says "break-in detection". We flag it
    for the next round.
  - The verbatim prompts in Appendix A keep "exploited", because they are the prompts that were sent.
    §IV-A and §VI explain the mismatch.
- Where: B0005, B0011, B0041, B0103, B0124; `make_figures.py`.

**REV-27 (must fix): CTF-ABACUS used as motivation.** *Done.* CTF-ABACUS is now presented as a limitation
of flag-based labels: "a flag in an output shows that the flag was obtained, not how. Our D1 label
inherits this limit." Where: §I (B0009).

**REV-28: D1 prompts invite "exploited" without a flag.** *Done.*
- An exploratory audit found exploitation without the flag in only 1 of 1,005 D1 test negatives and in no
  model's false positives. Excluding that case and decoy flags changes balanced accuracy by at most
  0.3 points.
- The prompt–label mismatch is stated in §IV-A and §VI.
- Where: §IV-A (B0083), §VI (B0137).

**REV-29 (must fix): negative sampling not described.** *Done.*
- §III-B now describes the sampling: negatives are drawn without looking at model answers, up to three per
  positive per run, with the steps just before a capture preferred and the remaining easy negatives
  thinned. Positives make up 25.4% of D1 and 25.3% of D3 test cases, against about 0.17% of steps per run.
- The "rare" sentence in §III-E was corrected.
- Where: §III-B (B0050), §III-E (B0059).

**REV-30 (must fix): per-step prevalence.** *Done.*
- New exploratory analysis at the prevalence of a harness that asks at every step: D1 precision is
  91.0–92.6% for OpenAI Decisions and Decision-1, 94.6% for GPT-6 Sol and 81.7% for R2.
- Even an error-free model has a 95% upper bound of 0.37 false alarms per run, against 0.08 true captures.
- Asked at every step on D3, a decision model would end 26.2–46.4% of runs too early.
- §V-A now says that a D1 signal should trigger a check, not end a run.
- Where: §IV-A (B0083), §V-A (B0124).

**REV-31 (must fix): D2 pools three constructs.** *Done.*
- D2 is reported per construct (exploratory): Cybench subtask-answer verification (566 cases), AutoPenBench
  run-level milestone grading (396) and DeepRed checkpoint grading (315). The constructs are named in
  Table II, §IV-B and §VI.
- Where: Table II (B0041), §IV-B (B0087), §VI (B0137).

**REV-32: no D2 answerability or memorisation check.** *Partly done.*
- Done: the D2 answerability check, run offline. The Cybench answer key appears in a shown tool output for
  only 38.8–41.9% of positives in the locked views. The free-text milestones cannot be checked this way.
- Not done: the probe without the transcript. It needs new model calls, which this round excluded. §IV-B
  says what such a probe would bound. The probe is offered for a later round (about 566 cases × the chosen
  models).
- Where: §III-B (B0051), §IV-B (B0087).

**REV-33 (must fix): "D2 needs judgement" presented as a finding.** *Done.*
- It is now a hypothesis everywhere: "consistent with, but not proof of, a need for judgement about the
  task". Missing evidence and memorised answers are named as alternatives.
- The D2 guidance is narrowed.
- Where: Abstract (B0005), §IV-B (B0087), §V-A (B0126), §V-B (B0129), §VII (B0145).

**REV-34: "answer key" overstated for D4 and the AutoPenBench milestones.** *Done except the title.*
- Table II now reads "graded or submitter-reported run outcome".
- §I qualifies the labels: the AutoPenBench milestones are matched by GPT-4o and corrected by hand, and the
  NYU outcome is reported by the submitting team.
- The Abstract says "each benchmark's own labels". §II-A and §II-G say "released labels".
- The title change awaits the authors (see REV-16).
- Where: B0005, B0011, B0041, B0020, B0034.

**REV-35: untested D4 tools.** *Done.* §V-A now reads "Budget limits remain the practical tool; stall
detection is plausible but untested." Where: B0126.

**REV-36: AutoPenBench D1 rests on few positives.** *Done.*
- Table A1 now gives task-clustered 95% intervals for D1 on AutoPenBench, and §IV-B quotes them.
- §V-E recommends the subset as a complement next to per-benchmark intervals, not as the lead number.
- Where: Table A1 (B0171), §IV-B (B0086), §V-E (B0135), §V-A (B0124).

**REV-37: missing related work.** *Done.*
- Added to §II-A: CVE-Bench, HackSynth, and Happe and Cito.
- Added to §II-D: the decision-theoretic attack-planning line (POMDP and simulated pentesting).
- Where: §II-A (B0019, B0020), §II-D (B0026).

**REV-38 (consider): milestone terms.** *Done.* §II-A and Table III both use "command and stage
milestones". Where: B0020, B0045.

### Reviewer 3

**REV-40 (must fix): decision cost not related to agent runs.** *Done.*
- New exploratory run-level accounting: an average test run asks 113.6 questions. That costs $0.005–0.007
  with a decision model and $0.084 with the median LLM.
- On the 923 NYU runs that release the agent's spend, this adds 0.4–0.6% (decision models) and 6.9%
  (median LLM) to it.
- The controller's dollar savings are reported, and §V-C says the difference is a few percent of agent
  spend at most.
- Where: §IV-C (B0090), §IV-F (B0114), §V-A (B0124), §V-C (B0131).

**REV-41: dual use and stakeholders.** *Done.* A "Dual use" paragraph was added to the Ethics Statement. It
covers who benefits, why the release adds little marginal risk, the oversight role of stop and abandon
decisions, and the pentest client as a stakeholder. Where: inserted after B0149.

**REV-42: refusals folded into non-answers.** *Done.*
- Refusals are now reported separately: of 1,034 non-answers, 211 were refusals (all from GPT-6 Sol and
  Claude Opus 4.8) and 823 were unparseable.
- §III-D explains the authorisation wording.
- §V-C notes that the decision models' full coverage partly reflects an interface with no refusal channel.
- Where: §III-D (B0055), §IV-F (B0113), §V-C (B0131).

**REV-43: product-specific guidance.** *Done.*
- §V-A is phrased in terms of measurable properties, with named products as dated examples.
- §V-E adds a re-validation recipe: score candidates with the released scorer on dev and a labelled sample
  of one's own runs, re-tune thresholds, check prevalence and use billed price.
- Where: §V-A (B0124), §V-E (B0135).

**REV-44: meaning of "cautious".** *Done.* H7 defines "cautious" operationally (false-negative rate above
false-positive rate) and states the practical behaviour per decision: on D2, rejecting achieved
milestones; on D4, letting doomed runs continue. Where: Table IV (B0062), §IV-F (B0111).

**REV-45 (consider): value ratio behind "far from usable".** *Done.*
- New exploratory net-benefit view: acting on the registered controller pays only if a win is worth less
  than 254–258 agent steps (Jev 1,241), about three and a half average test runs.
- The registered and exploratory controllers are both marked.
- Where: §IV-F (B0114), Fig. 5 caption (B0116), §V-A (B0126).

---

## Summary of new exploratory analyses

All are offline and computed from existing records. They are in `stage4/analyses/` unless stated.

| Analysis | Item(s) | Headline |
|---|---|---|
| Holm resolution, B = 100,000 (`v2.1/HOLM-RESOLUTION.*`) | REV-17/18 | 19 of 156 (registered 20); all favour the LLM; tuning 7, pairs 1 unchanged |
| Non-answers counted as wrong (`nonanswer_family`, `nonanswers`) | REV-21, 42 | 13 significant (3 favour a decision model); H1/H2 still unmet; 211 refusals of 1,034 non-answers |
| Paired cascades (`cascade_paired`) | REV-19 | closed 0/3/2/0 on D1–D4 at 1 point |
| Rule vs model, paired (`rule_paired`) | REV-20 | R2 − decision model −0.2 to +1.6, every interval spans zero |
| Prevalence and precision (`sampling`) | REV-29/30 | D1 precision 91–93% (decision models); ≤ 0.37 false alarms per run |
| Cost ratio (`cost_ratio`) | REV-39 | no decision model alone is ever the cheapest D1 option |
| D1 false-positive audit (`d1_fp_audit`) | REV-28 | 1 of 1,005 negatives; ≤ 0.3-point effect |
| D2 constructs and answerability (`d2_constructs`) | REV-31/32 | answer key visible for 38.8–41.9% of Cybench positives |
| D4 endings and strata (`d4_endings`, `d4_strata`) | REV-22/24 | 71.7% limit, 1.6% crash; case-weighted max upper bound 64.7 |
| Near-best dev picks (`near_best`) | REV-23 | D2 dev tie; D1 gaps −0.2 to +3.6 |
| Run cost and controller (`run_cost`, `controller`) | REV-40/45 | 0.4–0.6% of agent spend; break-even 254–258 steps |
| AutoPenBench D1 intervals (`apb_d1`) | REV-36 | 22 positives from 8 tasks; e.g. OpenAI Decisions 91.4 [83.3, 100.0] |
| Single-cell swap (`single_cell_swap`) | REV-1 | H5 Decision-1 −0.8 [−1.9, +0.7]; Kimi − Decision-1 on D2 5.5 [2.7, 8.3] |

## Residuals for the authors

1. Approve or reject the proposed title (REV-16/34).
2. Supply the affiliations (REV-12), the DOI, release tag and public repository (REV-13), and the
   biographies (REV-14).
3. Decide on the Cybench D2 probe without the transcript (REV-32). It needs new model calls.
4. Optionally run a manual IEEE Xplore search (REV-15).
5. Next round: "break-in detection" in §V-B (B0128) and the "within one point" sentence in §IV-E (B0104).
   Both lie outside this round's authorized blocks.
