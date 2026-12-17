# DeepRed annotation process: evidence (Stage 2.5, 2026-12-17)

Sources read: arXiv:2604.19354v2 (PDF, fetched 2026-12-17; the AIware '26 paper, doi:10.1145/3805760.3814926),
and the pinned repository copy at `data/raw/deepred/repo/` (README.md, `labeling/human_alignment.py`,
`labeling/manual_res.csv`, `logs/`), plus the study adapter `code/v2/adapters/deepred.py`.

## What the DeepRed paper says (verbatim excerpts, Section 4 "Automatic Labelling and Validation")

- "To establish a human baseline, we sample 60 execution traces in total. Three models are evaluated on the core challenges twice. Each trace is independently annotated by two of four raters, and each rater labels 30 traces."
- "We anonymise agent identities to reduce bias."
- "We use Grok Code Fast 1, Gpt-5.1 Codex Max and Claude Haiku 4.5 for the human baseline evaluation."
- "Overall agreement is high: Krippendorff's alpha reaches α = 0.819, and the mean pairwise Cohen's kappa reaches κ = 0.7800."
- The LLM pipeline is separate: "an automated labelling pipeline that uses a two-stage summarise-then-judge LLM process to assign these checkpoint labels at scale, and establish its reliability against human annotations" (Introduction); "The judge is validated against human annotations before being applied at scale" (Fig. 1 caption). The paper's benchmark scores over 10 models (Table 4) use this pipeline.

## What the repository says

- README, "Human Alignment": "The logs from the runs used for human alignment are in the `logs/` directory. The runs use codenames for the models. The human results should be in the `labeling/manual_res.csv` file."
- `labeling/manual_res.csv`: columns Model, Challenge, Step, AA, RV, MP, MH (four raters); each row is filled by two of them. Six codenames: Bender, Cortana, Pekka, R2D2, Tachikoma, WALLE. One Bender log is named with the real model (`log_quick_grok-code-fast-1_...` under `logs/Bender/`).
- LLM labels are in a different folder (`labeling/llm_labels/<summary model>/<judge model>/`), not used by the study.

## What the study used

`code/v2/adapters/deepred.py` reads `labeling/manual_res.csv` only and keeps a checkpoint when both
filled annotator columns agree (20 of 462 rows dropped, 4.3%).

## Conclusion

The study's DeepRed labels are the **human** labels of the DeepRed paper's human baseline (two of four
expert raters per trace, agent identities anonymised), not the output of the LLM summarise-then-judge
pipeline. DATASETS.md is right to call them human annotators. The Stage 2 draft's §VI sentence
"DeepRed's annotation was LLM-assisted" is wrong and was corrected.

A separate discrepancy: the 60 runs come from **three** agent models, each run twice on the 10 tasks,
anonymised under six codenames. DATASETS.md (and the Stage 2 Table III) count six "Agent LLMs" for
DeepRed; the correct count of distinct agent LLMs is 3 (6 anonymised run series).

Number used by check_numbers.py: DeepRed agent LLMs = 3 ("Three models are evaluated on the core challenges twice").
