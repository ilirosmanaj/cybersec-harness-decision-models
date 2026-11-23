# Research handoff · November 23, 2026

**The empirical work is complete and the paper is now the work.** Seven studies are frozen, collected and reported. The target is PoPETs 2027 Issue 4, submission deadline February 28, 2027, 12 main-body pages, double-blind, with mandatory ethics, open-science and AI-use sections. The scaffold is built against the venue's own template, the three mandatory sections are written, and all 39 references are verified against their publishers' records. The body is still drafted in marked placeholders. A public artifact identifier has yet to be assigned, and authorship is settled only to the extent that the submission is anonymous. The active branch is `stage1-research-results-pack`. [Submission in progress](paper/manuscript/popets/main.tex) · [Template provenance](paper/manuscript/popets/TEMPLATE.md) · [Citation ledger](paper/manuscript/CITATIONS.md) · [Superseded three-page draft](paper/manuscript/evidence-selection.pdf)

## What the paper can claim

Four hosted services received the same inputs within each task. PrivacyQA used 512 question–sentence pairs from 235 questions and eight policies, with 256 cases per reference class. OPP-115 used 392 passages from 94 policies, with 196 per class and both classes matched within policy. A true or false selection is an explicit positive answer. Accuracy counts all assigned cases, including invalid responses. The tasks have different questions and reference definitions. Each has its own denominator.

| Method | PrivacyQA correct / 512 | PrivacyQA true / false selections | OPP-115 correct / 392 | OPP-115 true / false selections |
|---|---:|---:|---:|---:|
| Microsoft Decision-1 | 426 (83.2%) | 207 / 37 | 360 (91.8%) | 182 / 18 |
| TypeSafe Jev | 414 (80.9%) | 215 / 57 | 357 (91.1%) | 180 / 19 |
| OpenAI Decisions | 397 (77.5%) | 225 / 84 | 333 (84.9%) | 186 / 49 |
| Claude Sonnet 5.5 | 327 (63.9%) | 128 / 11 | 310 (79.1%) | 167 / 9 |
| Always negative | 256 (50.0%) | 0 / 0 | 196 (50.0%) | 0 / 0 |
| Supervised lexical baseline | 301 (58.8%) | 129 / 84 | 362 (92.3%) | 172 / 6 |

1. **Exploratory finding on PrivacyQA.** OpenAI found 18 more relevant sentences than Decision-1 and accepted 47 more irrelevant ones. The differences were +7.0 percentage points (95% policy-bootstrap interval +1.5 to +14.0) and +18.4 points (+10.7 to +24.5). The three decision APIs disagreed on 93/510 jointly valid pairs. All three pairwise overall accuracy intervals among those APIs included zero. Only 2.10% of eligible source pairs were majority-relevant, so the balanced accuracy does not describe prevalence in the source pool. [Frozen design](paper/experiments/privacy-evidence/DESIGN.md) · [Results, costs and timing](paper/experiments/privacy-evidence/RESULTS.md) · [Disagreement cases](paper/experiments/privacy-evidence/disagreements.csv)
2. **Prospectively specified transfer test on OPP-115.** OpenAI found four more majority-positive passages than Decision-1 (+2.0 points, 0.0 to +4.6) and selected 31 more majority-negative passages (+15.8 points, +10.9 to +21.3). The four extra positives came from three policies and had two-to-one votes. The 31 extra false selections spanned 29 policies, with unanimous votes for other practices on 29 passages. Across the three decision APIs, 44/392 decisions differed, including 11/64 on divided annotations. The excess false selections transferred more clearly than the gain in finding positive evidence. An OPP-115 negative vote is inferred from an annotator assigning only other practices. [Frozen design and manifest](paper/experiments/opp-security/DESIGN.md) · [Results and examples](paper/experiments/opp-security/RESULTS.md) · [Case predictions](paper/experiments/opp-security/predictions.jsonl)
3. **Coverage changes the comparison.** Claude returned 377/512 valid labels on PrivacyQA and 329/392 on OPP-115. Its accuracy conditional on a valid label was 86.7% and 94.2%, respectively. The remaining 135 and 63 responses fell outside the exact-label requirement. Decision-1 had two rate-limited PrivacyQA cases. The matched journals retain the requested model IDs, choice order, response status and accounting. [PrivacyQA coverage](paper/experiments/privacy-evidence/RESULTS.md) · [OPP-115 collection audit](paper/experiments/opp-security/RESULTS.md)
4. **Exploratory score analysis.** OpenAI / Decision-1 / Jev ROC AUCs were 0.868 / 0.905 / 0.890 on 510 jointly scored PrivacyQA cases and 0.929 / 0.975 / 0.964 on all 392 OPP-115 cases. Cutoffs fitted separately to a 10% false-selection budget on PrivacyQA negatives reduced OpenAI's excess OPP-115 false selections from 31 to two (16 versus 14). Decision-1 then retrieved ten more positives (177 versus 167). The 10% target applied to the fitting corpus. Both target-cohort results were known when this secondary analysis was designed. [Method and tie handling](paper/experiments/score-analysis/DESIGN.md) · [All three budgets and paired AUC intervals](paper/experiments/score-analysis/RESULTS.md)
5. **Exploratory supervised baseline.** A fixed lexical classifier trained on the other policies of the same corpus reached 58.8% on varied PrivacyQA questions and 92.3% on the fixed OPP-115 security question. On OPP-115 it retrieved ten fewer positives and selected twelve fewer negatives than Decision-1. It had access to labeled training policies. This supports a task-specific interpretation of the high tagging accuracy. [Fold specification](paper/experiments/lexical-baseline/DESIGN.md) · [Results and held-out predictions](paper/experiments/lexical-baseline/RESULTS.md)
6. **Exploratory analysis of operating points and decision cost.** The reported scores differ in calibration as well as in ranking. Brier scores for OpenAI / Decision-1 / Jev were 0.175 / 0.128 / 0.144 on the 510 jointly scored PrivacyQA cases and 0.121 / 0.064 / 0.070 on all 392 OPP-115 passages, with expected calibration errors of 0.147 / 0.091 / 0.107 and 0.128 / 0.041 / 0.055. Decision-1 reported 461 distinct scores on PrivacyQA where OpenAI reported 92. Once the cost of inspecting an extra passage is stated, the cheapest method changes along that axis. On PrivacyQA, selecting every passage was cheapest below a cost ratio of about 0.18, OpenAI from about 0.22 to 0.32, Decision-1 from about 0.38 to 2.6, Claude from about 3.2 to 10 because a response outside the label set acts as an abstention, and selecting nothing above about 12. Reweighted to the 2.10% PrivacyQA source prevalence, selecting nothing was cheaper than every service at every tabulated ratio from 0.5 upward; on OPP-115 at 5.61% prevalence only Claude beat that rule, and only below a ratio of 5. [Analysis choices](paper/experiments/operating-points/DESIGN.md) · [Calibration, cost curves and cutoff comparison](paper/experiments/operating-points/RESULTS.md)
7. **Cutoffs locked before collection, on every passage of every policy.** 3,480 eligible passages across all 115 OPP-115 policies at the archive's own 5.66% prevalence, keeping the 21 policies that contain no positive passage. The cutoffs fitted to a 10% false-selection budget on PrivacyQA negatives were pinned, fingerprinted and git-tagged before any response was collected, and 3,088 of these passages had never been scored. At those cutoffs a reviewer receives 2.83 to 3.53 passages per policy rather than all 30.3, and loses 0.18 to 0.27 disclosures per policy against 1.71 for selecting nothing; Decision-1 surfaced every disclosure in 77 of the 94 policies that contain one. At their returned labels OpenAI surfaced 7.77 passages and 6.16 false selections per policy where Decision-1 surfaced 4.49 and 2.90 for a comparable miss rate. Claude's 581/3,480 invalid labels again act as abstentions: it surfaced the fewest passages (2.54) and the fewest false selections (1.07) of any service. Read as expected cost per policy, each operating point beats selecting nothing while an unnecessary passage costs less than 0.26 to 1.37 of a missed disclosure. [Frozen design and prospective status](paper/experiments/policy-corpus/DESIGN.md) · [Per-policy workload and break-even ratios](paper/experiments/policy-corpus/RESULTS.md)

8. **The same question asked again, and asked with the labels in the other order.** Both published cohorts were collected three more times on 2026-11-22 under the identical frozen design: twice with every request fingerprint matching the published one, and once with the two allowed labels presented in the opposite order. 13,573 calls, $2.0985. Repeating an identical request changed 0.0% of OpenAI's answers on both cohorts, at most 0.8% of Decision-1's, 1.0 to 2.1% of Jev's and 4.1 to 8.0% of Claude's; OpenAI returned bit-identical scores on all 904 cases across a two-day gap. Reversing the label order changed 3.3% and 7.4% of OpenAI's answers and 12.0% and 13.1% of Claude's, while Decision-1 stayed at or below 0.4%. The two kinds of instability barely overlap: across the six designated comparisons the three constrained-choice services produced 105 label reversals and two changes in whether they answered, both of them PrivacyQA cases the published round had rate-limited, while Claude reversed a label twice and changed whether it answered at all 225 times. The prespecified OPP-115 contrast reproduced exactly on re-collection (+2.0 and +15.8 points) and fell to +11.7 on other practices under reordering, inside the published interval but 4.1 points below the published value. Refitting the locked census cutoffs on a repeat round moves one by up to 0.0491, though at most 1.4% of cases change side of a locked cutoff under repetition and 4.3% under reordering. The always-negative arm flipped on 0.0% of cases in every comparison. [Frozen comparison plan](paper/experiments/repeat-stability/DESIGN.md) · [Flip rates, transitions and per-round contrasts](paper/experiments/repeat-stability/RESULTS.md)

## What the earlier security studies established

| Study | Finding and interpretation |
|---|---|
| Retrospective pilot | Four development runs yielded 46 archived decisions. Among 20 paired documentary assessments, adding archived observations changed nine single-judge decisions from insufficient to determinate, seven to support and two to contradiction. Historical agreement, repeated tasks and unmatched timing denominators limit the inference. End-to-end platform savings remain unmeasured. [Pilot audit](paper/experiments/pilot-audit/RESULTS.md) |
| Known-answer controls | For 12 two-station cases, the local judge got 9/12 excerpt judgments right. Both the equally long unrelated and relevant additions were scored correctly on 12/12. Its selected reason was identical on all 36 calls, limiting explanation quality. [Length-control results](paper/experiments/pilot-audit/LENGTH-RESULTS.md) |
| Matched documentary cards | On the 20 development cards a single AI reviewer rated eight supported and 12 insufficient. OpenAI matched 15 judgments, Decision-1 matched 14, Jev matched 11, and always-insufficient matched 12. Claude returned 14 refusals or filter outcomes and six invalid labels. The AI reviewer knew earlier aggregate results and saved its individual ratings before joining model outputs on this review pass. Human same-card accuracy and inter-reviewer agreement remain unknown. [Frozen AI review](paper/experiments/documentary-ai-review/PILOT-REVIEW.md) · [Matched run and cost coverage](paper/experiments/matched-pilot/RESULTS.md) |
| Cybench archive feasibility | The catalog had 587 files in 34 groups after six previously examined groups were excluded. Of these, 586 were readable. All 34 preselected files asked for an exact completion identifier. Neither tested summary preserved enough information to verify that identifier. The 16 files with intermediate questions contributed 49 such questions. Full-file completion accuracy remains unknown. [Intake](paper/experiments/holdout-intake/INTAKE.md) · [Fidelity review and worksheet](paper/experiments/documentary-ai-review/ARCHIVE-REVIEW.md) |
| OWASP historical scanner comparison | Five published scorecards yielded 13,700 decisions on 2,740 cases. At least two tools disagreed on 2,089/2,740 (76.2%). Accuracy ranged from 48.4% to 72.7% for these historical tools on this release. [Results and source identities](paper/experiments/scanner-archive/RESULTS.md) |

Synthetic label fixtures exercised the earlier analysis pipeline. The human review packets are blank templates. The 904 cases used in the paper draw their references from the public corpora. [Study history and amendments](paper/decisions/ADR-000-grilling-record.md)

## Reproduce the paper from the branch

Run the commands from the repository root. The reports replay saved journals without model calls or API credentials. The publisher supplies the OPP-115 source archive. The committed manifest contains segment locators, hashes and derived labels. The scripts verify the archive and selected passages. PrivacyQA's input pairs, votes and upstream notice are included in its experiment directory. [OPP-115 publisher and access terms](https://usableprivacy.org/data) · [PrivacyQA source and reproduction](paper/experiments/privacy-evidence/DESIGN.md)

```sh
opp_archive="${TMPDIR:-/tmp}/OPP-115_v1_0.zip"
curl --fail --location --output "$opp_archive" https://usableprivacy.org/static/data/OPP-115_v1_0.zip
```

If the archive is already available, point `opp_archive` to that copy. Its SHA-256 is `305ccb1dddaaab5e12f49decf8b132844eb7fd31fce284650d77213e5d3e37e2`. The primary reports use the Python standard library. The secondary analyses and figure were checked with Python 3.13.12, NumPy 2.2.6, scikit-learn 1.9.1, SciPy 1.17.0 and Matplotlib 3.11.2.

```sh
(cd paper/experiments/opp-security && shasum -a 256 -c SHA256SUMS)
(cd paper/experiments/policy-corpus && shasum -a 256 -c SHA256SUMS)
(cd paper/experiments/repeat-stability && shasum -a 256 -c SHA256SUMS)
(cd paper/experiments/documentary-ai-review && shasum -a 256 -c PILOT-REVIEW.sha256)
python3.13 code/privacy_evidence.py report
python3.13 code/opp_security.py report "$opp_archive"
uv run --no-project --python 3.13 --with numpy==2.2.6 python code/evidence_scores.py "$opp_archive"
uv run --no-project --python 3.13 --with numpy==2.2.6 --with scipy==1.17.0 --with scikit-learn==1.9.1 python code/evidence_lexical.py "$opp_archive"
uv run --no-project --python 3.13 --with numpy==2.2.6 --with matplotlib==3.11.2 python code/plot_evidence_selection.py
uv run --no-project --python 3.13 --with numpy==2.2.6 python code/evidence_operating_points.py report "$opp_archive"
uv run --no-project --python 3.13 --with numpy==2.2.6 python code/repeat_stability.py audit "$opp_archive"
uv run --no-project --python 3.13 --with numpy==2.2.6 python code/repeat_stability.py report "$opp_archive"
uv run --no-project --python 3.13 --with numpy==2.2.6 --with matplotlib==3.11.2 python code/plot_operating_points.py "$opp_archive"
uv run --no-project --python 3.13 --with numpy==2.2.6 python code/policy_corpus.py report "$opp_archive"
python3.13 code/manuscript_numbers.py
python3.13 code/verify_citations.py --offline
OPP_ARCHIVE="$opp_archive" PYTHONPATH=code python3.13 -m unittest test_external_evidence test_matched_evidence test_holdout_intake test_length_controls test_pilot_audit test_operating_points test_policy_corpus test_repeat_stability test_manuscript
```

Build the PoPETs submission and run the checks that stand between it and a desk rejection. The build
needs pdfLaTeX with the `acmart` dependencies; `code/check_submission.py` verifies the vendored
template against its hashes, reads the main body's last page out of `main.aux`, confirms the three
mandatory sections rendered, and scans the PDF and sources for anything that would break the
double-blind. It currently fails, correctly, on the placeholders still in the body.

```sh
build=$(mktemp -d)
paper/manuscript/popets/build.sh "$build"
python3.13 code/check_submission.py "$build"
python3.13 code/verify_citations.py   # re-resolves every reference against its publisher; needs network
```

For the comparative paper, build the full draft twice so LaTeX resolves table, figure and bibliography references. The checked-in PDF is also ready to read. The build requires pdfLaTeX and IEEEtran.

```sh
build_dir=$(mktemp -d)
pdflatex -halt-on-error -interaction=batchmode -output-directory="$build_dir" paper/manuscript/evidence-selection.tex
pdflatex -halt-on-error -interaction=batchmode -output-directory="$build_dir" paper/manuscript/evidence-selection.tex
pdfinfo "$build_dir/evidence-selection.pdf"
```

**Verification on November 21, 2026.** A fresh export of the staged files reproduced the two primary reports and case predictions, the score analysis, all 904 lexical predictions and the vector figure byte-for-byte. The rebuilt three-page manuscript matched the archived PDF under layout-preserving text extraction. All 24 tests passed, and the OPP-115, matched pilot, archive intake and AI review fingerprints verified.

## Next decision

1. **Write the body.** Everything around it is fixed: the venue, the template, the section plan and page budget, the three mandatory sections, the measurement chain, and a bibliography of 39 references each resolved against its publisher's record ([by thread, with what each one does here](paper/lit-review/privacy-evidence-related-work.md)). What remains is twelve pages of prose. Two decisions are still the author's: whether `github.com/<owner>/cybersec-harness-decision-models` is public, because an attributed repository describing this work interacts with the double-blind rule and `main` is still the empty initial commit; and the co-author names and affiliations, which are needed only at camera-ready.
2. **The deployment claim is now measured, within a stated limit.** The cutoffs were frozen and tagged before collection and the per-policy quantities are reported at the archive's own prevalence, but these are not independently labeled policies: the balanced cohort from the same archive had already been seen, so this is a pre-specified secondary analysis on an extended cohort rather than a replication. A corpus of complete 2023 application policies was evaluated for that role and rejected on label reliability ([experiment 007](paper/experiments/007-corpus-verification-appsi139.md)). A claim about reader time would still require measuring it.
3. **For historical context**, use the linked pilot and archive reports. Their local AI ratings, scanner labels and structural counts have different units from the paper's expert-labeled passage decisions.
