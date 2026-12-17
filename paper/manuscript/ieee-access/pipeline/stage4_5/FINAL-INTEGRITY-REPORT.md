# Stage 4.5 Final Integrity Report (Mode 2: final-check)

**Paper:** "Decision Models or LLMs for the In-Loop Decisions of Offensive-Security Agents? A Pre-Registered
Evaluation Against Benchmark Answer Keys" (IEEE Access).

**Verdict: PASS** after 2 rounds of fixes. Every declared check now passes on the final draft. The items that
are left (Section 9) are author inputs. None of them is an integrity failure.

**Gate status:** all 7 failure modes are CLEAR, so nothing blocks Stage 5. The Stage 5 entry checkpoint is
MANDATORY and needs Ilir's explicit confirmation.

| Artifact | sha256 (first 12) |
|---|---|
| Input draft (`input/draft.md`, = stage4r) | 4a8d3801489f |
| Final draft (`draft.md`) | b4149a1fa8ae |
| Input bib → final bib | 1a657849126b → 0d86a848bd73 |
| Input letter → final letter | d564f0316c22 → b87efd559627 |

This was a fresh pass. Stage 2.5 conclusions were not reused. Its scripts were read first and then used as
tools. Everything is in `checks/`; the outputs referred to below are the `*.out.txt` and `*.json` files there.

## 1. Results by phase

| Phase | What was checked | Denominator | Result |
|---|---|---|---|
| A0/A1 Existence and bibliographic accuracy | Every bib entry | 118 of 118 (117 + 1 added) | PASS after fixes. Two mismatches fixed: hoffmann2015simulated (title quotation marks) and dan2026lenient ("and others" for a 4-author paper). The new entry orsdemir2026netdiscovery was fully verified. |
| A2/A3 Ghost and dangling citations | Cite keys against bib keys | 118 cited, 118 in bib | PASS: 0 dangling, 0 orphans, 0 duplicates (`check_cites.final.out.txt`) |
| B Citation context | Every cite site, at least against the abstract | 194 key-uses before the fixes, 192 after | PASS after fixes. 186 SUPPORTED and 8 PARTIALLY_SUPPORTED, all 8 reworded. Three key-uses dropped. The four new or changed sites were re-verified. |
| C1/C2 Numbers | Every numeric token, traced to its source file and rounded once (ROUND_HALF_UP) | 1,159 numeric tokens and 121 number words | PASS: 1,159 MATCH, 0 MISMATCH, 0 UNTRACED (`check_numbers.final.out.txt`). Number words: 46 match, 75 non-data. |
| C1/C2 Independent second trace | Table cells, verdicts, Holm sets and derived values, recomputed without the registry | 578 checks | PASS: 578 MATCH, 0 MISMATCH (`independent_numbers.final.out.txt`) |
| C3 Figures and captions | Each figure regenerated from the data, compared by text layer and by pixels, then checked against its caption | 5 figures | PASS. All 5 are pixel-identical to the committed PDFs. The Fig. 1 caption was fixed (R3 is dotted). |
| C4 Provenance | Analyses re-run in place, then `git diff` | 23 scripts | PASS: every committed output was reproduced. The only diff was the runtime line of HOLM-RESOLUTION (1356 s → 1470 s), which was restored. |
| D Originality | 8-gram overlap with 79 source abstracts | 99 of 99 paragraphs (64 new or modified) | PASS. The 3 overlaps are a quotation (Barbosa, cited), a cited phrase (Gondara) and a generic phrase (StopLoss). 6 exact-phrase web searches found nothing. |
| E1 Claims | Claim registry `claim-registry/1.0`, tier ALL, replayed with `claim_registry_coverage.py` | 623 registered claims; 190 detector candidates | PASS. 187 of 190 candidates are registered. The other 3 are table header rows, excluded by the population rule. The replay passes. |
| E2/E3 Verdicts and labels | H1–H7, the RQ status, exploratory labels | 7 verdicts; all exploratory analyses | PASS after fixes (Section 3) |
| E4/E5 Scope and novelty | §I and §II-G against `stage1/RQ-BRIEF.md` | 4 bounded claims and 5 disclaimers | PASS, with an advisory (Section 4) |
| E6 Claim-strength drift | Every Stage 4/4' patch op against its prior text | 81 ops: 57 in round 1, 24 in round 2 | 73 movements: 43 authorised, 20 restored, 10 kept with a reason (`e6_dispositions.json`) |
| F Required statements | Data availability, ethics, CRediT, funding, conflicts, AI use, limitations | 7 statements | PASS: all present (§VI is the limitations section) |
| Gate inputs | Stage 3' sidecar (NEW-1 to NEW-8) and `CHECKPOINTS.md` | 8 records | PASS after fixes. NEW-4 (the §I non-answer qualifier) was unresolved in the input and is now added. |
| Response letter | Every "Done" or "now says" statement checked against the final draft | All items | PASS after fixes (Section 6) |

**Counts behind the A, B and D rows:**
- **Reference existence, own checks (well above the 25 required).** I verified 104 of 118 myself with
  automated tools: 67 through Crossref, URL or arXiv in the first pass, and 37 more in a slow arXiv retry
  after rate limiting (`references_retry.json`). I checked 3 more by hand: dan2026lenient,
  orsdemir2026netdiscovery and deusser2026evaluating (a `{\ss}` encoding false alarm).
- **Reference existence, agent checks.** The other 13 are OpenReview, JSTOR or ICLR pages that block
  automated access. The Phase A agents confirmed them from proceedings or poster pages, the arXiv
  record, or TMLR's own listing.
- **Phase B.** Three agents covered 39 keys each: groups 1, 2 and 3 checked 65, 66 and 63 sites.
- **Phase D.** The new reference's abstract could not be fetched as text, so its sentence was compared
  with the source by reading.

## 2. Fixes by round

**Round 1** (`apply_round1.py`, `apply_round1b.py`, `apply_round1c.py`; full list in `CHANGES.md`):
- 20 E6 restores.
- 9 citation-context fixes.
- 1 reference added.
- The NEW-4 qualifier in §I.
- 5 label fixes.
- The Fig. 1 caption.
- §VI "answer keys" changed to "the benchmarks' grading".
- Bib: 2 corrections.
- Length cuts with no loss of content.

**Round 2** (re-verification):
- All three checkers, the word count, the claim registry and originality were re-run on the edited text.
- A fresh read of every changed sentence found one problem in the round-1 text: §V-B cited Section IV-B for
  the H1 gap, which §IV-A reports, and did not say which models the gap compares. Fixed in
  `apply_round2.py` and re-verified: the H1 D1 gap is +2.0 [−0.4, +5.1], p = 0.132.
- The letter was brought in line with the draft.

**Round 3:** not needed.

**Length:**
- The body is 9,894 words (limit 9,900). The abstract is 250 (limit 250).
- The roughly 135 words added by the fixes were offset by removing:
  - the §I roadmap paragraph;
  - two rhetorical sentences;
  - one contrast sentence that repeated Table I;
  - one aside;
  - one motivation clause;
  - two sentences that repeated other text (§III-E and §IV-D).
- No hedge, number or caveat was removed (`CHANGES.md`).

## 3. Claims (E1–E3, E6)

**Registered verdicts.** Every statement matches `results.json` and Table VII:
- **Supported:** H3 and H6.
- **Not supported:** H1, H2, H4, H5 and H7. H5 holds per pair for OpenAI Decisions and not for Decision-1.
- The Abstract, §IV-G and §VII say "two of seven". The independent checker recomputes every rule from
  the source evidence, including the H6 sign test and the H7 count.

**RQs.** §III-E states that RQ1–RQ6 "were written after the results were known … add no tests", and §IV-G
repeats it.

**Exploratory labels.** These are all labelled exploratory or post hoc:
- the sensitivity analyses: provider routing, the matched default prompt, the single-cell swap and the seeds;
- the Holm re-run at B = 100,000 (§III-E, §IV-A, §IV-F);
- every Stage 4 and 4' analysis: rule_paired, cascade_paired, sampling and prevalence, cost per run,
  d2_constructs, d4_endings and d4_strata, nonanswer_family, controller net benefit, near_best, and the
  D1 false-positive audit.

Four labels were missing and have been added: the AutoPenBench D1 intervals, the Table A1 note, §VII "without
runs that end at a limit", and Contribution 5. One label was wrong: "non-answers as wrong" is a registered
sensitivity analysis (PRE-REGISTRATION.md), and only its Holm re-run is exploratory. It is now labelled that way.

**E6 drift.** One agent re-read all 81 patch ops against their prior text, with the prior text taken from
`stage4/authority/base/draft.anchored.md` (round 1) and `stage4/authority/draft.rev1.md` (round 2). It found 73
claim-strength movements, 30 of them not claimed by any roadmap item.
- Following the standing choice, **20 were restored**. Among them are five that made a claim stronger than
  the evidence:
  - "stays ahead";
  - two "level with" parity claims;
  - "matched";
  - the untested advice to "stop only on a confirmed capture".
- The false bound "a few percent … at most" was also among the 20. It is wrong against GPT-6 Sol, whose
  share is 16.5% of agent spend.
- **10 were kept with a reason:** each was cautious, fully supported by the study outputs, and covered in
  substance by another roadmap item.

For the four movements the dispatch asked about specifically:
- **(a)** The latency sentence in §V-C is supported by `run_cost.md` under its stated condition. It is kept.
- **(b)** The reversed D3 advice is authorised by REV-30-R2 and supported (76.9% premature stops). The three
  changes that came with it were restored.
- **(c)** "Cascades helped" was restored to "closed real gaps".
- **(d)** Of the removed texts, two were authorised and two were harmless. The fifth, the tuning-choice clause
  in §VII, was restored.
- **(e)** All four caveats said to be restored are present.

## 4. Advisories (E4/E5, non-blocking)

**ADV-E5 (novelty).** The bounded claim in §I and claims (i)–(iv) in §II-G match `stage1/RQ-BRIEF.md`, and all
five novelty disclaimers are present.
- **Newly found prior work.** Örsdemir et al. (arXiv 2611.23947, 18 November 2026) was missed by the Stage 1
  search, although it falls inside the stated arXiv coverage. It gates LLM commands with a decision model in
  simulated pentest network discovery.
- **Why the claims still hold.** It evaluates only Laya, a ModernBERT model, with end-to-end metrics (port
  recall) and nothing pre-registered. It therefore breaks none of claims (i)–(iv), and it falls under the
  existing disclaimer "for the idea of using decision models in pentest harnesses".
- **Action.** It is now cited in §II-D as the nearest in-domain prior work.
- **Residual risk.** The manual IEEE Xplore/DBLP search is still to be done (Section 9).

**ADV-E4 (scope).** The scope conditions are stated in the Abstract and §VI:
- offline 2024–2025 transcripts;
- low reasoning effort;
- a December 2026 snapshot;
- the own cohort as a weak replication;
- D1 and D3 without a flag checker (now §III-B).

No sentence generalises beyond them. The §VI transfer statement is hedged ("We expect").

## 5. AI research failure-mode checklist (7 modes)

| Mode | Status | Evidence |
|---|---|---|
| 1 Implementation bug | CLEAR | Every analysis that feeds the paper was re-run in place (`rerun_analyses.sh`): every step exited 0, and `git diff` showed only the Holm runtime line. The independent recompute matches all values but one, the documented D2 tie (4,073 of 4,074). The B = 2,000 reproduction check passes (20 / 7 / 1). The confidence intervals vary across conditions, and no constant leaks through. |
| 2 Hallucinated citation | CLEAR | 118 of 118 references exist and the bibliographic fixes are applied. All 192 key-uses are supported after the rewording (Section 1). |
| 3 Hallucinated result | CLEAR | Every number in the draft (1,159 tokens) traces to a committed output file, and 578 values were recomputed independently. Negative control: a draft with 6 injected mutations was caught 6 out of 6 by the two checkers together. The figures regenerate pixel-identically. |
| 4 Shortcut reliance (blocking at 4.5) | CLEAR | The paper tests the obvious shortcuts itself: rule baselines R1–R4 next to every model, answerability ceilings, and the D4 design changed so that step index and state length carry no outcome signal (AUROC 0.46–0.48; the v2 design's 0.745 shortcut was removed before any v2.1 call). Also: typed-flag exclusion; exploitation without a flag audited (1 of 1,005); decoy flags excluded; the bare-flag AutoPenBench subset. The one shortcut it cannot rule out, Cybench D2 memorisation, is stated as a limitation and as a hypothesis. The probe (REV-32) is listed as not done. |
| 5 Bug reframed as insight | CLEAR | No "surprisingly" or "unexpectedly" framing. The only hit, "remarkably well", quotes a cited source. The one anomaly that was a pipeline effect, the Decision-1 D2 tie rule, is reported as a mechanism of the registered rule, labelled post hoc, and not presented as a finding. The independent recompute's single mismatch is that same D2 tie, which decides no verdict. |
| 6 Methodology fabrication | CLEAR | The Methods numbers are traced to DATASETS.md, PRE-REGISTRATION.md, the price and card files and EVIDENCE.md. Git confirms the registration timestamps: `v2.1-freeze` = 64d025d at 19:55:14 UTC on 15 December; `v2.1-locked` = 548e28d at 23:57:38 UTC; the first main call followed 233 s later ("four minutes"). CLEAN-CLONE-CHECK.md: 582,308 requests rebuilt byte for byte. `code/v2/arms.py` confirms the `choice` question and the per-option probabilities. |
| 7 Frame-lock | CLEAR | The frame was revised more than once rather than locked in: v2 was re-run as v2.1 after an audit; D4 was redesigned once the step-index shortcut was found; the RQs are declared post hoc; the guidance was reversed for D3 when the evidence required it. No "in hindsight" tells. |

No mode is SUSPECTED or INSUFFICIENT EVIDENCE, so the checklist does not block.

## 6. Response letter

Every "Done" or "now says" statement was checked against the final draft.

**Statements that were not true of the draft and have been fixed:**
- M4 omitted the latency condition and kept "at most".
- REV-PM-1 and its Section 4 row said §I was unchanged.
- REV-19, REV-30, REV-33, M5, DA minor 2, DA minor 6 and R1 Q3 quoted wording that the Stage 4.5 restores
  changed.
- REV-15 said "ten references".
- The word counts were out of date.

**Added:** a "Final integrity check" paragraph in Section 2, and a row in Section 8.

**Checked against the data:** the letter-only facts (GPT-6 Sol refused 36 D2 cases and Claude Opus 4.8
refused none) match `nonanswers.json`.

## 7. Placeholders and the title conflict

**Remaining placeholders** (all of an allowed kind):
- `[VERIFY AFFILIATION]` ×2 (lines 10–11);
- `[VERIFY: repository public at submission; add archival DOI … release tag]` (Data availability);
- `<!-- Generated from references.bib (IEEE style) at Stage 5. -->`;
- `[AUTHOR INPUT NEEDED, REV-14]` (biographies).

There is no TODO, TBD or XXX.

**Title conflict.** The title (YAML and H1) says "Against Benchmark Answer Keys". The body says "labels released
with the benchmarks", because the labels include run outcomes reported by the submitting teams and DeepRed's
human raters, not only answer keys. The remaining "answer key" uses in the body refer to actual keys (the
Cybench subtask key, the NYU flag key and the R3 prefix), so they are correct. Changing the title needs the
author.
- **Proposed title:** "Commercial Decision-Model APIs or LLMs for the In-Loop Decisions of Offensive-Security
  Agents? A Pre-Registered Evaluation Against Benchmark Labels".
- **Effect if changed:** the letter's first line and REV-16/34 must be updated with it.

## 8. Re-run (C4)

`checks/rerun_analyses.sh` re-ran these analyses in place, in this order:
- `results21` (main and own cohort);
- `cascade`;
- `abandon`;
- `sensitivity21`;
- `datacheck`;
- the independent recompute (`score_independent_v21` + `compare_v21`: 1 mismatch, the documented D2 tie);
- the 18 Stage 4 and 4' analysis scripts;
- `holm_resolution21` at B = 100,000 (its B = 2,000 reproduction check passed).

No step failed. Afterwards `git status` showed exactly two modified files, `HOLM-RESOLUTION.json` and `.md`, and in each the only change was the runtime (1356 s → 1470 s). Both were restored with `git checkout`, so the working tree is clean. `xref.py` and `xref_ieee.py` changed nothing in `lit/`.

After the re-run, all checkers were run again against the regenerated data and the final draft (`*.final.out.txt`):
- 1,159 of 1,159 numeric tokens match;
- 578 of 578 independent checks match;
- 118 keys: 0 dangling, 0 orphans;
- word count: body 9,894, abstract 250;
- the claim registry replay passes (623 claims).

Console logs are in the session scratchpad. The summary is in `checks/rerun_analyses.out.txt`.

## 9. Open items for Ilir (none blocks integrity)

1. **Title.** Approve or decline the proposed title (Section 7).
2. **Affiliations.** Department and postal details (REV-12).
3. **Repository.** Make it public, then add the archival DOI and release tag (REV-13).
4. **Biographies and photographs** (REV-14).
5. **Manual IEEE Xplore/DBLP search** (REV-15). The automated search was refused. The Stage 4.5 search found one
   missed arXiv preprint, so a manual pass is worthwhile.
6. **Unconfirmed venues.** OpenReview forum pages could not be read (bot check). The venues of ReAct, Let's
   Verify, FrugalGPT, LM Cascades, AgentRewardBench (COLM 2025, confirmed only by a third-party list) and Cost
   of Pass were confirmed through proceedings pages or listings instead.
7. **REV-32 no-transcript probe** (needs new model calls). It remains a stated limitation.
8. **Acknowledge the Stage 4.5 restores** (`CHANGES.md`, `checks/e6_dispositions.json`). They were applied under
   the standing authority with the pre-recorded `restore` choice. "Continue under standing authority, listed
   for Ilir's acknowledgement."

Nothing was committed.
