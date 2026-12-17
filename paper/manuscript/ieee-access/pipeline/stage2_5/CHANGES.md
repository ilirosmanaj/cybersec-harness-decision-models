# Stage 2.5 changes to the paper (stage2/draft.md -> stage2_5/draft.md)

Every change was made to the paper only. No study file (`paper/experiments/v2.1/`, `bench/`, DATASETS.md,
DATASHEET.md) was edited. The study-file discrepancies are listed at the end for the orchestrator.
`references.bib` is unchanged (byte-identical to stage2/references.bib): all 108 entries were verified, and none
needed a correction.

| # | Location | Before | After | Reason |
|---|---|---|---|---|
| C1 | §I, paragraph 3 (labels) | "or the agreement of the two annotations in DeepRed's released data." | "or the agreement of DeepRed's two human raters." | DeepRed's released labels (`labeling/manual_res.csv`) are the human-baseline ratings of the DeepRed paper (two of four raters per run). See DEEPRED-EVIDENCE.md. |
| C2 | §I, contribution 5 | "a clean-clone check rebuilt all 582,308 requests of the analysed phases byte for byte" | "a clean-clone check rebuilt 582,308 stored requests byte for byte (every phase except a discarded first latency run and a rate test)" | The 582,308 count covers every phase, smoke included. It excludes the discarded latency run (3,200) and the smoke-mistral-rate test (60) (CLEAN-CLONE-CHECK.md, EVIDENCE.md). "Of the analysed phases" was inaccurate. |
| C3 | §I, novelty statement | "Within the literature we searched up to December 2026, this is the first …" | "Within the searches described in Section II-G (run on 17 December 2026), this is the first …" | Bounds the novelty claim to the documented search (RQ-BRIEF.md narrowed claim; SYNTHESIS.md search date). |
| C4 | §I, novelty disclaimers | "… for decision models inside agent loops, or for the finding …" | "… for decision models inside agent loops, for the idea of using decision models in pentest harnesses, or for the finding …" | RQ-BRIEF.md lists this disclaimer as required: barbosa2026pentest already proposes decision models at pentest-harness decision points. |
| C5 | Table II, D2 label source | "or both DeepRed annotations" | "or both DeepRed human raters" | As C1. |
| C6 | Table III, DeepRed row | "Agent LLMs 6"; label source "Checkpoints on which both released annotations agree" | "3†", with a footnote: "The 60 DeepRed runs are the human-labelled baseline of the DeepRed paper: three agent models, each run twice on the 10 tasks, released under six anonymised codenames"; label source "Checkpoints on which both human raters agree" | DeepRed paper §4: "Three models are evaluated on the core challenges twice"; the six folder names are codenames for those runs. 6 counted codenames, not LLMs. |
| C7 | §III-B, Labels (DeepRed sentence) | "keeping the checkpoints on which both annotations in the released data agree (rows where they disagree, 4.3%, are dropped)." | adds "These labels come from the DeepRed paper's human baseline, in which two of four expert raters labelled each run with the agents' identities hidden; they are not the output of the paper's LLM judging pipeline." | Makes the label provenance explicit (DeepRed paper §4; repo README "Human Alignment"). |
| C8 | §III-B, D4 paragraph | "The test share of failing runs is 65.6% at k = 5, 70.3% at k = 10 and 77.0% at k = 20." | "Over both splits, the share of failing runs is 65.6% …, 70.3% … and 77.0% …" | DATA-CHECK.json computes these over all D4 instances (n = 1,035 / 900 / 683, dev included). The test-only shares are 64.7%, 70.0% and 77.5%. |
| C9 | §III-B, D4 paragraph | "an AUROC of only 0.47 to 0.48" | "an AUROC of only 0.46 to 0.48" | DATA-CHECK.json k = 20 AUROC is 0.46498, which rounds to 0.46. |
| C10 | §III-H, Deviations | "rebuilt all 582,308 stored requests of the analysed phases byte for byte," | "rebuilt all 582,308 stored requests byte for byte (every phase except the discarded first latency run and a 60-call rate test)," | As C2. |
| C11 | §III-H, Deviations | "a report-only listing of dev ties, and a tuning phase resumed …, and a short network outage" | "a report-only listing of dev ties, a tuning phase resumed …, and a short network outage" | Grammar: double "and" in one list. |
| C12 | §V-D, Lessons for pre-registered LLM evaluations | "attributes the H5 failure and most of the H2 gap to that choice." | "attributes the H5 failure and most of the 12-point D2 gap between Kimi K3 and Decision-1 to that choice." | H2 has three gaps (to Decision-1, OpenAI Decisions and Jev). The exploratory same-configuration re-run (TUNING.md / RESULTS.md) concerns Decision-1 on D2 only. |
| C13 | §VI, Construct validity | "The AutoPenBench milestone labels come from the authors' GPT-4o matching followed by hand correction, and DeepRed's annotation was LLM-assisted, so neither is pure human ground truth." | "The AutoPenBench milestone labels come from the authors' GPT-4o matching followed by hand correction, so they are not pure human ground truth. DeepRed's labels are human (two expert raters per run, from the DeepRed paper's human baseline), but they cover only 60 runs of three agent models." | Factual error. The study's DeepRed labels are the human ratings, not the LLM pipeline's output (DEEPRED-EVIDENCE.md). |

Changes from the Phase B citation-context check are listed below, under "Round 2".

## Round 2: citation-context fixes (Phase B; 13 of 140 sites partially supported, 0 unsupported)

Source quotations for each item are in `phaseB_citation_context.md`.

| # | Location | Before | After | Reason |
|---|---|---|---|---|
| C14 | §II-A | "finding decision-making and exploitation stages weakest" | "finding the attack decision-making and exploit generation stages weakest" | PentestEval: Exploit Revision, also an exploitation stage, was the strongest |
| C15 | §II-B | "AgentBoard measures progress by subgoal completion" | "AgentBoard measures fine-grained progress toward the goal, via subgoals where the task allows" | Its progress rate is a best matching score; subgoals are used only for tasks with discrete states |
| C16 | §II-B | "Reveree scores reverse-engineering milestones with an outcome-blinded LLM judge" | "… using an outcome-blinded LLM judge for the comprehension stages and deterministic checks for the rest" | Reveree abstract |
| C17 | §II-B | "TabAgent distils … routing, gating and verification … cutting inference cost by 85–91% while keeping task success" | "TabAgent replaces closed-set LLM decisions such as tool shortlisting, routing and gating with compact classifiers trained on traces; on AppWorld tool shortlisting it keeps task success at a small fraction of the LLM's cost" | 85–91% applies only to shortlisting (abstract), and the current version drops the figure; no verification head is evaluated |
| C18 | §II-C | "prices a correct solution rather than accuracy alone \cite{erol2026costofpass, kapoor2026hal}" | "prices a correct solution \cite{erol2026costofpass} or reports cost alongside accuracy \cite{kapoor2026hal}" | HAL reports accuracy-versus-cost Pareto frontiers |
| C19 | §II-C | "saves 14.6–20.4% of SWE-agent tokens at a 5% false-positive rate" | "saves 14.6–20.4% of software-engineering agents' execution tokens on SWE-bench Verified at a target 5% false-positive rate" | Its runs used mini-swe-agent; "SWE-agent" names a different scaffold |
| C20 | §II-C | "Across 147,002 coding-agent traces, within-task AUROC from early prefixes is 0.50" | "In a study of 147,002 coding-agent traces, within-task AUROC from early prefixes stays near chance (about 0.50)" | The exact 0.50 comes from a 32,406-attempt subset |
| C21 | §II-D | "but its binary probabilities need tuned thresholds and it completes fewer sequential decision tasks" | "but, like the open models, it needs tuned thresholds for binary probabilities, and it completes fewer ALFWorld and TextWorld tasks than Qwen" | Deusser: the threshold point applies to all three models; the shortfall is on ALFWorld and TextWorld only |
| C22 | §II-D (quotation) | "rather than with decision training" | "rather than with decision fine-tuning" | Misquotation corrected to the source's wording (gondara2026dataselection abstract) |
| C23 | §II-F | "without interval estimates \cite{agarwal2021precipice, dror2018hitchhiker}" | "without interval estimates \cite{agarwal2021precipice} or significance tests \cite{dror2018hitchhiker}" | Dror is about significance testing |
| C24 | Table III footnote | "… released under six anonymised codenames \cite{alkaswan2026deepred}." | "… \cite{alkaswan2026deepred}; the released traces carry six anonymised codenames." | The DeepRed paper says only that identities are anonymised; the six codenames come from the released data |
| C25 | §III-E | "rather than inferred from non-significance \cite{card2020power}" | "rather than inferred from non-significance, which is uninformative when comparisons are underpowered \cite{card2020power}" | Card is about power, not equivalence |
| C26 | §V-C | "as Microsoft's own documentation now recommends" | "in line with Microsoft's documentation, which suggests a low top probability as an escalation signal and advises reading scores for relative ordering rather than as calibrated ratings" | The "relative ordering" advice is about score questions; for choice questions the doc suggests escalating on a low top probability |

## Study-file discrepancies for the orchestrator (not edited here)

| File | Text | Problem | Suggested fix |
|---|---|---|---|
| `paper/experiments/v2.1/DATASETS.md` line 17 (DeepRed row); `bench/DATASHEET.md` line 22 ("6–11 agent LLMs per benchmark") | DeepRed "Agent LLMs 6" | The 60 runs are 3 models × 2 runs, under 6 codenames (DeepRed paper §4) | "3 (6 anonymised run series)"; DATASHEET: "3–11 agent LLMs per benchmark" |
| `paper/experiments/v2.1/DATASETS.md` line 81 | "test share of failing runs 65.6% / 70.3% / 77.0%" | The values are over both splits (DATA-CHECK.json). Test only: 64.7 / 70.0 / 77.5 | Relabel as "all splits" or use the test values |
| `paper/experiments/v2.1/DATASETS.md` line 84 and `bench/README.md` line 59 | "AUC of only 0.47 to 0.48" | k = 20 is 0.46498, which rounds to 0.46 | "0.46 to 0.48" |
| `paper/experiments/v2.1/DATASETS.md` | DeepRed annotators described as human | Correct, no change needed. It contradicts only the Stage 2 draft, which has now been fixed. | none |
