## Citation Audit Report

Phase 5a (citation_compliance_agent), `full` mode, 2026-12-17.
Draft checked: `stage2/phase4_r0/draft.md` (citations are LaTeX `\cite{...}` keys; the numbered IEEE list is generated from BibTeX at Stage 5, so the draft has no reference list of its own).
Sources of truth: `stage1/BIBLIOGRAPHY.md` (per-key "What it says (for us)" and verification record), `stage1/references.bib` and `stage1/SYNTHESIS.md`, all verified against primary records on 2026-12-17. No new web lookups were made. DOI resolution and retraction status were not re-checked online, so both are described from the source pack only.

**Style: IEEE, report-only.** Under "Other Citation Styles: Report Only", nothing in the draft or the reference list was changed. The Corrected Draft is the Phase 4 draft unchanged. The format findings below are reported, not applied. Several checks in the agent file were written for APA 7th, so any finding for IEEE may be wrong; the author should check it against the IEEE reference guide.

### Summary
| Metric | Count |
|--------|-------|
| Style | IEEE |
| Total in-text citations | 133 `\cite` commands, 178 key occurrences, 108 distinct keys |
| Total reference list entries | 108 (the `stage2/references.bib` subset; Stage 1 holds 122) |
| Orphan in-text citations (no ref) | 0 |
| Orphan references (no in-text) | 0 in the Stage 2 subset (14 Stage 1 entries are uncited and so left out) |
| Attribution errors (claim-source) | 3 |
| Format errors (auto-corrected) | 0 (report-only style) |
| Format errors (flagged for review) | 1 (over-citation; see Format findings) |
| Missing DOIs | 0 |
| Self-citation ratio | 0% |
| Sources from last 5 years (2022–2026) | 85.2% (92 of 108) |

Claim-source check: there were 133 citation sites. 3 are attribution errors and 10 are flagged for review (items 1–10 below). The rest are confirmed against the BIBLIOGRAPHY annotation or the SYNTHESIS record. A citation that only identifies a benchmark, vendor or method was checked for identity alone.

### Attribution Errors (claim-source)

| # | Location | Kind | Issue | Current text | Exact replacement |
|---|----------|------|-------|--------------|-------------------|
| 1 | §II-C, para 1, sentence 2 | Paraphrase drift (overstatement) | The annotation for `brown2024monkeys` says coverage grows log-linearly with the number of samples. It also says that without automatic verifiers the common selection methods (majority vote, reward models) plateau. The paper does not say repeated sampling helps *only* with a verifier, because coverage rises either way. | "Repeated sampling helps only with a reliable verifier \cite{brown2024monkeys}," | "Repeated sampling raises coverage, but without a reliable verifier common selection methods plateau \cite{brown2024monkeys}," |
| 2 | §II-C, para 1, sentence 6 | Paraphrase drift (scope) | The annotation for `esfandyari2026disentangling` says a *difficulty oracle* reaches AUROC 0.945 yet sits at chance within a task. Of real predictors (predictors, released monitors, hidden-state probes) it says only that early run-level discrimination is "consistently weak". The draft says all within-task discrimination is at chance. | "Pooled areas under the receiver operating characteristic curve (AUROCs) of 0.85–0.94 come mostly from task difficulty, and within-task discrimination is at chance \cite{esfandyari2026disentangling}." | "Pooled areas under the receiver operating characteristic curve (AUROCs) of 0.85–0.94 come mostly from task difficulty: a difficulty oracle reaches 0.945 yet sits at chance within a task, and early run-level discrimination is consistently weak \cite{esfandyari2026disentangling}." |
| 3 | §V-B, para 1, second-to-last sentence | Paraphrase drift (scope) | The sentence calls all three sources "near-chance within-task results". `li2026laststep` does not analyse within-task discrimination. It reports that no uncertainty signal exceeds AUROC 0.60 at 50% progress in deep-research runs. `esfandyari2026disentangling` says "consistently weak" (see #2). Only `srinivasan2026continue` reports within-task AUC near 0.50. | "Finally, our D4 result for offensive-security agents is consistent with the near-chance within-task results for other agents \cite{esfandyari2026disentangling, srinivasan2026continue, li2026laststep}." | "Finally, our D4 result for offensive-security agents is consistent with the weak or near-chance within-task discrimination reported for other agents \cite{esfandyari2026disentangling, srinivasan2026continue} and with the weak mid-run uncertainty signals of deep-research agents \cite{li2026laststep}." |

None of these is a wrong source or a claim missing from its source. All three are drift in strength or scope, and none is a potential fabrication.

### Items Flagged for Review

| # | Location | Issue | Suggested Action |
|---|----------|-------|-----------------|
| 1 | §II-D, para 2 ("A pre-stated cascade from a decision model to a frontier LLM matches the frontier judge on LLMBar while escalating 17% of cases \cite{subramanian2026tojev}") and Table I, row "Li et al., Subramanian" ("confidence cascades with frozen thresholds") | Could not confirm. The annotation says the 14 decision models were "selected by a pre-stated protocol". It does not say the cascade or its threshold was pre-stated or frozen. SYNTHESIS has only "some pre-stated protocols or frozen thresholds [subramanian, li]". The frozen threshold is confirmed for `li2026jevjudge` only. | Check the Subramanian paper. If the threshold was not fixed in advance, write: "In a study whose decision models were selected by a pre-stated protocol, a well-calibrated decision-model first stage matches Claude Opus on LLMBar while escalating 17% of items \cite{subramanian2026tojev}". In Table I, write "...cascades (frozen threshold in Li et al.)". |
| 2 | §I, para 4 ("the agreement of DeepRed's two annotators"); §III-B "Labels"; Table II; Table III, DeepRed row | Could not confirm from the annotation. The `alkaswan2026deepred` annotation says checkpoints are "labelled by an automated summarise-then-judge pipeline over the logs" and does not mention two annotators. §VI's "DeepRed's annotation was LLM-assisted" is consistent with the annotation. | If the two annotator columns come from the released data rather than the paper, say so, e.g. "the agreement of the two annotation columns in DeepRed's released data". Otherwise cite the part of the paper that describes them. |
| 3 | §II-A, para 1 ("Earlier preprints had shown GPT-4 agents hacking websites \cite{fang2024llm} and automating post-breach attacks \cite{xu2024autoattacker}") | Partly unconfirmed. The GPT-4 attribution for AutoAttacker rests on a secondary source, because the arXiv abstract is truncated on this point (BIBLIOGRAPHY). The `fang2024llm` part is confirmed. | Confirm in the AutoAttacker full text, or write "...GPT-4 agents hacking websites \cite{fang2024llm} and LLM-guided systems automating post-breach attacks \cite{xu2024autoattacker}". |
| 4 | §II-C, para 1 ("StopLoss ... beats six LLM judges at one to two orders of magnitude lower cost per check \cite{liang2026stoploss}") | Metric unclear. The annotation says StopLoss's *cost per retained solve* beats every judge policy, and that outcome supervision makes failure prediction useful at 1–2 orders of magnitude lower cost per check. It does not say StopLoss beats the judges on prediction accuracy, which a reader may assume. | Name the metric: "...and its cost per retained solve beats all six LLM judges, at one to two orders of magnitude lower cost per check \cite{liang2026stoploss}." |
| 5 | §II-D, para 2 ("Hosted decision probabilities can do worse than the base rate and can change between runs \cite{yao2026silently}") and §VI "Other" ("Hosted decision probabilities can change between runs under the same model name \cite{yao2026silently}") | Close but looser than the source. The annotation says 3 of 13 systems (one of them hosted) are wrong more often than the base rate. For one hosted service, *which question type is more accurate* reverses between runs under the same model name. | Consider: "...can do worse than the base rate, and for one hosted service the more accurate question type reversed between runs under the same model name \cite{yao2026silently}". |
| 6 | §V-B ("The same-base comparison agrees with the early audits \cite{tang2026audit, gondara2026dataselection}") | Source mislabelled. `tang2026audit` is an evidence audit (a review of 28 papers). `gondara2026dataselection` is an empirical data-selection study, not an audit. The direction of the finding matches both. | "...agrees with an early evidence audit \cite{tang2026audit} and a data-selection study \cite{gondara2026dataselection}." |
| 7 | §III-C ("Each was asked a two-option `choice` question ... and returns a probability per option \cite{openai2026decisionsguide, openrouter2026decision1}") | Partial support. The OpenAI guide confirms `choice` with per-option probabilities. The OpenRouter listing confirms only the endpoint, host, price and the "text->decisions" modality. Per-option probabilities for Decision-1 are documented in `microsoft2026decision1` and `microsoft2026decisionlearn`, and for Jev in `typesafe2026jev`. Jev has no citation in this sentence. | Add `microsoft2026decision1, typesafe2026jev` to this `\cite`. Keep `openrouter2026decision1` for the endpoint and host. |
| 8 | Preprint marking (§I para 2; §II-A; §II-C; §V-B) | Inconsistent. `milner2026abacus`, `naagarajan2026structural`, `levy2026tabagent` and the Table I rows are marked as preprints. Other preprints that carry an argument are not: `yu2026assistant` (§I, supports "a break-in decision cannot rest on the agent's own claim"), `kassianik2026beyond` (§I, fixed-cost comparison), and `esfandyari2026disentangling`, `srinivasan2026continue`, `li2026laststep` (§II-C and §V-B, the context for the D4 result). §II-D's blanket statement covers the T6b studies, and "Recent preprints report..." in §II-C covers `wang2026failfast`, `ruan2026doomed` and `liang2026stoploss`. SYNTHESIS concern 2 asks that preprints be marked. | Add "(preprint)" or "a preprint reports" at the first use of each of the five, or add one sentence in §II saying that the 2026 failure-prediction and security-agent analyses cited are arXiv preprints. Note also that `li2026laststep` reports EMNLP 2026 acceptance on arXiv, which is unconfirmed. Re-check its venue before submission. |
| 9 | Verification depth (§II-E `chow1970optimum`; §III-E `brodersen2010balanced`) | Content summary not verified against the full text. Only the metadata of Chow 1970 was verified. The Brodersen summary rests on the IEEE abstract as quoted in search results. Both are standard attributions, used here only for their standard content. | No change needed. Keep in mind for the final integrity check. |
| 10 | §VI "Other" and §III-F (claims about vendor pages as of the call dates) | Vendor pages change. The TypeSafe page metadata shows Dec 16, 2026, after the calls. The Microsoft Learn page now documents Decision-1.1. The draft already says so. | Keep the "accessed Dec. 17, 2026" dates in the bib. Consider archiving the vendor pages (e.g., Wayback) and citing the snapshots. |

Quoted phrases checked (all confirmed): "often rely on those same models to confirm findings, grade severity, and select agents" (`barbosa2026pentest`, quoted from the arXiv abstract in SYNTHESIS §T1); "soliloquizing" (`abramovich2025enigma`); "a middle ground between hard-coded application logic and general-purpose LLMs" (`circleci2026decisionmodels`); "calibrated" (vendors); "a calibrated probability score for each option" (`microsoft2026decision1`); "for relative ordering and thresholds rather than as absolute, calibrated ratings" (`microsoft2026decisionlearn`); "built with GPT-6 Luna" (`openai2026decisions`); "can be read off the text" and "must be derived" (`li2026jevjudge`; "must be derived" appears in quotation marks in SYNTHESIS §T6b and in plain text in the BIBLIOGRAPHY); "fast but lenient" (`dan2026lenient`, from the title); "often works remarkably well" (`jitkrittum2023confidence`); "is consistent with single-pass scoring rather than with decision training" (`gondara2026dataselection`).

Vendor claims: the claims are presented as vendor claims. §I says "we treat these as vendor claims to be tested". §II-D says "All speed, price and calibration statements in this paragraph are vendor claims". §IV-C attributes the 10× (`openai2026decisions`, "up to 10x faster than GPT-6 Luna through the Responses API") and ~35× (`microsoft2026decision1`, P50 vs GPT-6 Sol) speed-ups to the vendors, with their different baselines. §V-C keeps "calibrated" as a vendor claim. The prices ($0.042/M for Decision-1 and Jev; $0.10/M uncached for OpenAI, output free) match the annotations.

Numbers from prior work: all of them match the annotations. Checked: 62–87% (`milner`); 360/132/69 (`yu2026assistant`); 33 tasks, 0.21/0.64 (`gioacchini`); 40 tasks (`zhang2025cybench`); 200 challenges (`shao2024nyu`); 35% (`alkaswan`); 100 tasks (InterCode-CTF); over 80% (`zheng`); 85–91% (`levy`); 14.6–20.4% at 5% FPR (`wang2026failfast`); 0.85–0.94 (`esfandyari`); 147,002 traces, 0.50 (`srinivasan`); 0.60 (`li2026laststep`); 30 models, 92k questions, 138 environments (`chen2026system1arena`); 27 of 37 datasets (`deusser`); three points (`li2026jevjudge`); 17% (`subramanian`).

Novelty check against the SYNTHESIS "Not novel" list: no violation. §I's novelty sentence uses the recommended wording with the qualifier "within the literature we searched up to December 2026". It explicitly disclaims comparing decision models with LLMs in general, confidence cascades, decision models inside agent loops, and weak mid-run failure prediction. The idea of decision models in pentest harnesses is credited to `barbosa2026pentest` (§I, Table I). The finding that a wrapper adds little over its base is presented as agreeing with `tang2026audit` and `gondara2026dataselection` (§V-B), not as new. Contribution 3 ("Mid-run failure prediction for security agents") is limited to the security setting and so stays within the list.

### Format findings (IEEE; report only, nothing applied)

| # | Location | Finding | Suggestion for the author |
|---|----------|---------|---------------------------|
| F1 | §I para 1 (7 keys in one `\cite`); §II-E para 1 (6 keys) | More than 5 citations in one sentence (agent density rule). This is common in IEEE related-work sentences and does not break IEEE style. | Optional: split each list across clauses, e.g. planner/executor [..], retrieval [..], multi-host [..]. |
| — | Whole draft | The `\cite{...}` form is used throughout, with no mixed `\citep`/`\citet` or hand-typed numbers. Every citation sits before its punctuation. The only match for "punctuation before `\cite`" is the "et al." in Table I. Narrative use ("described in \cite{...}", "Barbosa \cite{...}") is acceptable in IEEE. | None. |
| — | Reference list | The list is generated from BibTeX with `IEEEtran.bst`, so IEEE numbering in order of first appearance, initials, quoted titles and "[Online]. Available:" come from the style file. The Stage 1 test run compiled with 0 BibTeX warnings. | Re-run BibTeX at Stage 5 on `stage2/references.bib`. |

**DOI completeness (report only).** All 31 cited entries whose BIBLIOGRAPHY record lists a publisher DOI carry a `doi` field in `references.bib`. Entries without a DOI have none to give: USENIX, PMLR, OpenReview/ICLR/COLM/TMLR, JMLR, the NeurIPS 2017/2021 proceedings, Holm 1979 (JSTOR/zbMATH), vendor pages and arXiv preprints. One optional point: `xu2024autoattacker` has an arXiv DataCite DOI (10.48550/arXiv.2403.01038) in the BIBLIOGRAPHY that the bib entry leaves out. No other arXiv entry carries one, so leaving it out is consistent. DOI resolution was not re-checked online in this phase; the Stage 1 Crossref checks stand.

### Additional checks

- **Self-citation ratio: 0%.** No cited entry has Osmanaj, Krasniqi, Fetahaj or Rexha as an author.
- **Source currency.** 92 of 108 cited works (85.2%) are from 2022–2026, and 44 (40.7%) are from 2026. Five are older than 10 years, and all are foundational: Chow 1970 (reject option), Efron 1979 (bootstrap), Holm 1979 (multiple testing), Schuirmann 1987 (TOST) and Brodersen 2010 (balanced accuracy). None needs replacing.
- **Preprint share.** 51 of the 108 cited entries are `@misc` (arXiv preprints and vendor pages). Most of the closest works are unreviewed preprints from Sep.–Dec. 2026. §II-G says so, and some may have reached a venue since. Re-check them before submission (SYNTHESIS concern 2).
- **Citation density.** §III–IV paragraphs without citations are the paper's own method and results, which is expected. §VI's construct, internal, label-quality and statistical-scope paragraphs carry no citations; this is acceptable, since they concern the study's own design.
- **Retraction screening.** Not run online. No cited work is marked as retracted or under an expression of concern in the Stage 1 records.
- **Uncited Stage 1 entries (14, left out of the Stage 2 bib).** These are not errors, because the IEEE list includes only cited works: happe2026llms, alam2024ctibench, zhu2025cvebench, cobbe2021training, pan2024autonomous, li2024escape, zhang2025which, lin2026bagen, belcak2025slm, brier1950verification, hendrycks2017baseline, roitman2026hitchhiker, golchin2024timetravel, deng2024investigating.

### Reference List (unchanged; see Attribution Errors and Items Flagged for Review)

`stage2/references.bib` holds exactly the 108 cited entries. They are copied verbatim from `stage1/references.bib`, in the order they appear there, with no edits. The topic comment lines between groups were left out. The numbered IEEE list is built from this file at Stage 5. The draft is passed on unchanged as the Corrected Draft.

---

## Corrected Draft (applied by the orchestrator, 2026-12-17)

IEEE is report-only for format, so no format change was made. The writer applied the three attribution corrections and the content suggestions for flagged items 1–8, using the report's own replacement wording. The result is the Phase 5a Corrected Draft in `phase5a/draft.md`, which goes to Phase 6b.

| Item | Applied |
|---|---|
| AE1 `brown2024monkeys` | Replacement wording used as given |
| AE2 `esfandyari2026disentangling` | Replacement wording used as given, plus "(a preprint)" |
| AE3 `li2026laststep` (§V-B) | Split citation, as given |
| FR1 Subramanian | "in a study whose models were selected by a pre-stated protocol"; Table I now reads "(frozen thresholds in Li et al.)" |
| FR2 DeepRed annotators | Now "the two annotations in DeepRed's released data", in §I, Table II, Table III and §III-B. §VI keeps "LLM-assisted". `bench/DATASETS.md` lists 2 annotators per checkpoint, and the paper describes an LLM-assisted pipeline, so the neutral wording fits both. |
| FR3 AutoAttacker | "LLM-guided systems automating post-breach attacks" |
| FR4 StopLoss | Metric named: "on cost per retained solve" |
| FR5 `yao2026silently` | Wording narrowed in §II-D and §VI |
| FR6 audits | "an early evidence audit … and a data-selection study" |
| FR7 per-option probabilities | `microsoft2026decision1` and `typesafe2026jev` added |
| FR8 preprint marking | `yu2026assistant`, `kassianik2026beyond`, `esfandyari2026disentangling`, `srinivasan2026continue` and `li2026laststep` are now marked as preprints where they carry an argument |
| FR9, FR10 | No change; to be checked again at the final integrity check (pipeline Stage 4.5) |

The citation set is unchanged (108 keys). `references.bib` therefore still matches the draft.
