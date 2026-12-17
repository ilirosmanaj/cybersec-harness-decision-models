# Stage 4.5 changes (final integrity check)

The inputs are `stage4r/draft.md`, `stage4r/references.bib` and `stage4r/RESPONSE-TO-REVIEWERS.md`. Untouched copies are in `input/`. No registered result, verdict or number changed. Edits were made by the scripts in `checks/` (`apply_round1.py`, `apply_round1b.py`, `apply_round1c.py`, `apply_round2.py`), and each edit must match exactly once.

**Length:** the body went from 9,896 to 9,894 words (limit 9,900). The abstract stayed at 250 (limit 250).

## draft.md

### Claim-strength drift (E6): wording restored

The standing choice was `restore` unless the new wording was fully supported. Every row is in `checks/e6_dispositions.json`.

| Finding | Where | Before | After |
|---|---|---|---|
| ADV-E6-3 | Abstract | "(registered bar: ten)" | "below the registered tenfold bar" |
| ADV-E6-6 | Abstract | "Cascades helped mainly on milestone checks" | "Cascades closed real gaps mainly on milestone checks" |
| ADV-E6-14 | §I Contribution 5 | "Paired tests show" | "Exploratory paired tests show" |
| ADV-E6-16 | §II-A | preprint status dropped | "website hacking and post-breach attacks \cite{fang, xu} (preprints)" |
| ADV-E6-18 | §II-G | arXiv coverage date dropped | "covering arXiv postings up to 12 December 2026" |
| ADV-E6-21 | §III-B | unevidenced rationale ("needed exactly where…") | "are hidden, so the D1 and D3 results describe a harness without a flag checker" |
| ADV-E6-22 | §III-B | "never show the flag" | "never show the flag in a tool output" (as in §VI) |
| ADV-E6-23 | Data availability | "with full request and response" | "…except NYU text, which is replaced by hashes" |
| ADV-E6-33 | §IV-E | "Jev alone was already level with Qwen 3.5 9B" | "Jev alone already showed no gap to Qwen 3.5 9B" |
| ADV-E6-35 | §IV-F Own cohort | width statement and D2 null dropped | "(−1.4 to −1.9 against every decision model, all spanning zero)… the intervals are wide" |
| ADV-E6-41 | §V-A | "level with the decision models" | "comparable with the decision models within paired intervals" |
| ADV-E6-42 | §V-A | "or stop only on a confirmed capture" (untested) | removed; adds "though still too early in 19.6% of runs" for GPT-6 Sol |
| ADV-E6-43 | §V-A | D1 cascade null dropped | "No cascade closed a D1 gap at the 1-point margin." |
| ADV-E6-48 | §V-A | "Jev matched the median LLM" | "Jev scored 88.4 … against the median LLM's 88.1" |
| ADV-E6-49 | §V-A | "half the gap closed at one sixth" | "recovering about half the gap at about one sixth" |
| ADV-E6-52 | §V-B | hedge dropped | ", although our setting differs" |
| ADV-E6-55 | §V-C | "a few percent of the agent's spend at most" (false for GPT-6 Sol, 16.5%) | "the price difference from the median LLM is a few percent of the agent's spend" |
| ADV-E6-62 | §VII | tuning-choice clause dropped | "(exploratory analyses point to one tuning choice)" |
| ADV-E6-64 | §VII | D1 cascade null dropped | "…, and none on break-in detection (RQ5)" |
| ADV-E6-70 | §V-B | "the best LLM stays ahead of both [rule, decision models]" | "the registered gap between the best decision model and the dev-best LLM is not significant (Section IV-A), though a cascade into GPT-6 Sol stays behind Sol (Section IV-E)" |

Ten unauthorised rows were kept with a reason: E6-8, 11, 13, 15, 17, 20, 27, 47, 53 and 71. Each is a cautious change that the study outputs fully support, and another roadmap item covers it.

### Gate items and labels

- **NEW-4 / REV-PM-1 (§I):** added "and if LLM non-answers count as wrong, 3 of 13 favour a decision model (exploratory)".
- **Exploratory labels:**
  - the AutoPenBench D1 intervals (§IV-B);
  - the Table A1 note;
  - the D4 check without limit endings (§VII);
  - Contribution 5.
- **§IV-F:** "Counting non-answers as wrong" is now labelled a registered sensitivity analysis. Only its Holm re-run is labelled exploratory.

### Citation context (Phase B)

| Key | Change |
|---|---|
| zheng2023judging | "Strong LLM judges such as GPT-4 reach over 80% agreement" |
| esfandyari2026disentangling | "Pooled AUROCs, reported at 0.85–0.94, are dominated by comparisons across tasks" (was "come mostly from task difficulty") |
| li2026laststep | "No evaluated uncertainty signal exceeds a mean AUROC of 0.60 halfway through deep-research runs" |
| tang2026audit | "found that the typed readout has not yet shown an accuracy advantage" (was "found no independent accuracy advantage") |
| card2020power | "rather than inferred from non-significance, which low power makes uninformative" |
| pineau2021improving / biderman2024lessons | Split: code \cite{pineau}; for language models, prompts \cite{biderman} |
| typesafe2026jev | Removed from the §III-C "probability per option" site. The source does not document per-option probabilities. Jev's per-option probabilities are observed in the study records (`code/v2/arms.py`). |
| barbosa2026pentest | Table I: "Decisions not evaluated against labels (only coverage of 13 seeded vulnerabilities)" (was "No labelled evaluation") |
| orsdemir2026netdiscovery | New (§II-D). Found at Stage 4.5, missed by Stage 1. |

### Other changes

- **Figures and wording:**
  - The Fig. 1 caption now says that R2 is dashed and R3 dotted. Before, it said every line was dashed.
  - §VI: "only as good as the answer keys" became "only as good as the benchmarks' grading".
- **Length cuts** (no claim, number or hedge removed):
  - the §I section roadmap;
  - two rhetorical sentences in §I and §II-A;
  - the Incalmo motivation clause;
  - the TabAgent contrast sentence, which repeated Table I;
  - "D2 corresponds to this kind of subgoal-based progress estimation";
  - the §III-E sentence on confirmatory and exploratory analysis, which repeated §II-F;
  - the §IV-D sentence that repeated the H5 verdict of the preceding paragraph.

## references.bib

- **hoffmann2015simulated:** the title's opening quotation marks were restored.
- **dan2026lenient:** the author list was "Soham Dan and others" and now gives all four authors (checked on arXiv 2612.12159).
- **orsdemir2026netdiscovery:** added (arXiv 2611.23947, checked).

The bib now has 118 entries, all cited, with no dangling key.

## RESPONSE-TO-REVIEWERS.md

- **Word counts:** updated to 9,894 / 250 (Section 2 and EIC Q3).
- **New paragraph:** "Final integrity check" in Section 2, covering this file's changes.
- **REV-PM-1:** now Done in §I. The Section 4 row was removed.
- **Quotes brought in line with the final text:**
  - REV-19 (§V-B quote);
  - REV-30 (D3 advice);
  - REV-33 ("scored", not "matched");
  - M4 (no "at most"; the latency condition added);
  - M5 (the §III-B quote);
  - DA minor 2 ("2–12");
  - DA minor 6 (§V-A);
  - R1 Q3 ("showed no gap", not "level with").
- **REV-15:** "an eleventh" reference added.
- **M1:** "The Abstract, §I and §VII".
- **Section 8:** new row for the final check.
