"""Stage 4.5 round-1 fixes: exact, unique-match replacements on stage4_5/draft.md (each tagged with its finding)."""
import sys
from pathlib import Path
P = Path(sys.argv[1]); t = P.read_text()
E = [
 # Abstract: E6-3 restore explicit H4 miss; E6-6 restore defined criterion; word-neutral range dashes
 ("ADV-E6-3", "median language model (registered bar: ten) and 3.5 to 5.3 times faster", "median language model, below the registered tenfold bar, and 3.5–5.3 times faster"),
 ("ADV-E6-6", "Cascades helped mainly on milestone checks.", "Cascades closed real gaps mainly on milestone checks."),
 ("abstract budget", "led by 2 to 12 points", "led by 2–12 points"),
 # §I NEW-4 / REV-PM-1
 ("NEW-4", "an exploratory re-run with finer p-values finds 19.", "an exploratory re-run with finer p-values finds 19, and if LLM non-answers count as wrong, 3 of 13 favour a decision model (exploratory)."),
 ("ADV-E6-14", "5. **Where a cascade pays.** Paired tests show", "5. **Where a cascade pays.** Exploratory paired tests show"),
 # §II-A E6-16 restore preprint status
 ("ADV-E6-16", "vulnerability hunting \\cite{happe2023pwnd}, website hacking \\cite{fang2024llm}, post-breach attacks \\cite{xu2024autoattacker} and CTF solving \\cite{bakker2025autonomous}.",
  "vulnerability hunting \\cite{happe2023pwnd}, CTF solving \\cite{bakker2025autonomous}, and website hacking and post-breach attacks \\cite{fang2024llm, xu2024autoattacker} (preprints)."),
 ("PhB zheng", "Using an LLM as a judge reaches over 80% agreement", "Strong LLM judges such as GPT-4 reach over 80% agreement"),
 ("PhB esfandyari", "(AUROCs) of 0.85–0.94 come mostly from task difficulty:", "(AUROCs), reported at 0.85–0.94, are dominated by comparisons across tasks:"),
 ("PhB li2026laststep", "No uncertainty signal exceeds an AUROC of 0.60 halfway through a deep-research run", "No evaluated uncertainty signal exceeds a mean AUROC of 0.60 halfway through deep-research runs"),
 ("PhB typesafe", "probability per option \\cite{openai2026decisionsguide, microsoft2026decision1, typesafe2026jev, openrouter2026decision1}", "probability per option \\cite{openai2026decisionsguide, microsoft2026decision1, openrouter2026decision1}"),
 ("PhB tang", "An early audit found no independent accuracy advantage of the typed readout over label-probability readouts", "An early audit found that the typed readout has not yet shown an accuracy advantage over label-probability readouts"),
 ("ADV-E5 orsdemir", "helps some host LLMs and hurts others \\cite{wu2026jevhelps}.", "helps some host LLMs and hurts others \\cite{wu2026jevhelps}. In simulated pentest network discovery, gating an LLM's commands with a decision model raised a local model's port recall on small networks but added latency for frontier models \\cite{orsdemir2026netdiscovery} (preprint)."),
 ("PhB pineau", "Reproducible language-model evaluation needs the exact prompts and code \\cite{biderman2024lessons, pineau2021improving}", "Reproducible evaluation needs the exact code \\cite{pineau2021improving} and, for language models, the exact prompts \\cite{biderman2024lessons}"),
 ("ADV-E6-18", "JMLR, zbMATH and vendor pages. DBLP", "JMLR, zbMATH and vendor pages, covering arXiv postings up to 12 December 2026. DBLP"),
 ("PhB barbosa", "| No labelled evaluation; one exploratory run pair; different decision points |", "| Decisions not evaluated against labels (only coverage of 13 seeded vulnerabilities); one exploratory run pair; different decision points |"),
 ("PhB card", "rather than inferred from non-significance \\cite{card2020power}.", "rather than inferred from non-significance, which low power makes uninformative \\cite{card2020power}."),
 ("C3 Fig1", "R2 flag shape or flag file and R3 known format;", "R2 flag shape or flag file, dashed; R3 known format, dotted;"),
 ("label APB", "but with 22 positives from 8 tasks the intervals are wide:", "but with 22 positives from 8 tasks the (exploratory) intervals are wide:"),
 ("label A1", "The D1 AutoPenBench column gives the task-clustered 95% interval:", "The D1 AutoPenBench column gives the task-clustered 95% interval (exploratory):"),
 ("ADV-E6-33", "but Jev alone was already level with Qwen 3.5 9B (+0.3 [−3.2, +3.1])", "but Jev alone already showed no gap to Qwen 3.5 9B (+0.3 [−3.2, +3.1])"),
 ("ADV-E6-35", "−1.9 [−7.4, +3.9] on D2 and −10.3 [−17.1, −3.6] on D4.", "−1.9 [−7.4, +3.9] on D2 (−1.4 to −1.9 against every decision model, all spanning zero) and −10.3 [−17.1, −3.6] on D4; the intervals are wide."),
 ("label nonans", "Counting non-answers as wrong (exploratory) lowers some LLMs' scores, changes the decision models' by at most 0.1 points and leaves 13 of the 156 comparisons Holm-significant.",
  "Counting non-answers as wrong (a registered sensitivity analysis) lowers some LLMs' scores and changes the decision models' by at most 0.1 points; an exploratory Holm re-run leaves 13 of the 156 comparisons significant."),
 ("ADV-E6-41", "For D3 a rule is not enough: level with the decision models on the sampled cases (91.9),", "For D3 a rule is not enough: comparable with the decision models within paired intervals on the sampled cases (91.9),"),
 ("ADV-E6-42", "should use a strong LLM (GPT-6 Sol: 98.3) or stop only on a confirmed capture.", "should use a strong LLM (GPT-6 Sol: 98.3, though still too early in 19.6% of runs)."),
 ("ADV-E6-43", "Where rules fail, check a decision model on one's own runs first;", "No cascade closed a D1 gap at the 1-point margin. Where rules fail, check a decision model on one's own runs first;"),
 ("ADV-E6-48", "Jev matched the median LLM on AutoPenBench milestones (88.4 against 88.1)", "Jev scored 88.4 on AutoPenBench milestones against the median LLM's 88.1"),
 ("ADV-E6-49", "(half the gap closed at one sixth of Sol's cost; Section IV-E)", "(recovering about half the gap at about one sixth of Sol's cost; Section IV-E)"),
 ("ADV-E6-70", "but the best LLM stays ahead of both and of a cascade into it (Section IV-E);", "and the registered gap to the dev-best LLM is not significant, though a cascade into GPT-6 Sol stays behind Sol (Sections IV-B and IV-E);"),
 ("ADV-E6-52", "parallels the leniency reported for decision-model judges \\cite{dan2026lenient}.", "parallels the leniency reported for decision-model judges \\cite{dan2026lenient}, although our setting differs."),
 ("ADV-E6-55", "the price difference is a few percent of the agent's spend at most;", "the price difference from the median LLM is a few percent of the agent's spend;"),
 ("wording", "The labels are only as good as the answer keys.", "The labels are only as good as the benchmarks' grading."),
 ("ADV-E6-62", "and Decision-1 was not, and on the own cohort neither pair was;", "and Decision-1 was not (exploratory analyses point to one tuning choice), and on the own cohort neither pair was;"),
 ("label VII", "near chance for every model, also without runs that end at a limit or by a crash (RQ2)", "near chance for every model, also, in an exploratory check, without runs that end at a limit or by a crash (RQ2)"),
 ("ADV-E6-64", "closed real gaps mainly on milestone checks, with substantial escalation (RQ5)", "closed real gaps mainly on milestone checks, with substantial escalation, and none on break-in detection (RQ5)"),
 ("ADV-E6-23", "one per call, with full request and response, stored", "one per call, with full request and response except NYU text, which is replaced by hashes, stored"),
]
for tag, old, new in E:
    n = t.count(old)
    if n != 1: sys.exit(f"{tag}: {n} matches for {old[:70]!r}")
    t = t.replace(old, new)
P.write_text(t); print(len(E), "edits applied")
