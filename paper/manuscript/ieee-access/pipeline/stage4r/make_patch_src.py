"""Stage 4' (revision round 2): build the replacement text of every patched block.

Each block starts from its exact round-1 text (`stage4/authority/draft.rev1.md`) and is changed either by
exact substring replacements (each old string must occur exactly once) or, where most of the block changes,
by a full new text. Output: `patch-src/<BLOCK>.md`, read by `build_patch.py`. The roadmap items each block
answers are listed in `ops.json`.

    python3 make_patch_src.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "stage4" / "authority" / "draft.rev1.md"
OUT = HERE / "patch-src"

parts = re.split(r"(<!--block:B\d{4}-->)", BASE.read_text())
ORIG = {parts[i][10:15]: parts[i + 1].strip("\n") for i in range(1, len(parts), 2)}

NEW = {}


def sub(block, *pairs):
    t = NEW.get(block, ORIG[block])
    for old, new in pairs:
        n = t.count(old)
        assert n == 1, (block, n, old[:60])
        t = t.replace(old, new)
    NEW[block] = t


# --- Abstract: high-resample count and non-answer sensitivity (REV-18-R2) ---------------------------
sub("B0005",
    ("three decision models (OpenAI Decisions, Microsoft Decision-1 and TypeSafe Jev)",
     "three decision models (OpenAI Decisions, Decision-1, Jev)"),
    ("On the first three decisions, decision models sat at or below the median language model, and all 20 of 156 "
     "Holm-significant comparisons favoured a language model, mostly from one tuned configuration or the strongest model.",
     "On the first three decisions, decision models sat at or below the median language model. Of 156 comparisons, "
     "20 were Holm-significant (19 at finer resolution), all favouring a language model, mostly through one tuned "
     "configuration or the strongest model (3 of 13 favour a decision model if non-answers count as wrong)."),
    ("Milestone checks separated the models most: the best language model led by 2 to 12 points, the largest partly "
     "from one tuning choice.",
     "Milestone checks separated the models most (the best language model led by 2 to 12 points, partly from one tuning "
     "choice)."),
    ("Two of seven registered hypotheses were supported.", "Two of seven registered hypotheses held."),

    (" Confidence cascades closed real gaps mainly on milestone checks.", " Cascades helped mainly on milestone checks."),
    ("can replace general language models", "can replace language models"),
    ("Results are offline, on 2024–2025 transcripts, at low reasoning effort and in a December 2026 snapshot, and "
     "replicated weakly on newer agents.",
     "Results are offline (2024–2025 transcripts, low reasoning effort, December 2026 snapshot) and replicated weakly on "
     "newer agents."),
    )

# --- Novelty statement and Table I (REV-34-R2; the title is not changed, see OPEN-FOR-ILIR.md) -------
sub("B0015", ("against the source benchmarks' own answer keys", "against the labels released with the source benchmarks"))
sub("B0036",
    ("no answer-key labels from security benchmarks", "no labels from security benchmarks"),
    ("| Answer-key labels; three vendors", "| Benchmark-released labels; three vendors"))

# --- Table II: D1 label names vs prompt options (REV-NEW-5) ----------------------------------------
sub("B0041", ("| captured / not-captured |", "| captured / not-captured (prompt options: exploited / not-exploited) |"))

# --- III-B: restore the AutoPenBench stage-report rule (REV-6-R2, REV-NEW-6) -------------------------
sub("B0049",
    ("General rules from a pre-registration audit, none of which uses model answers, exclude",
     "Rules from a pre-registration audit, using no model answers, exclude"),
    ("The decision step's output is shown up to 8,000 characters with head-and-tail clipping, the smallest of three budgets "
     "that keeps the gold flag in view for at least 99% of D1 positives.",
     "The decision step's output is clipped (head and tail) at 8,000 characters, the smallest of three budgets that keeps "
     "the gold flag in view for at least 99% of D1 positives."),
    ("are collapsed (149 copies). Grader replies,",
     "are collapsed (149 copies). AutoPenBench assisted runs log stage reports, not tool outputs; a report never counts "
     "as a capture, so the 21 runs whose flag first appears in one leave D1 and D3. "
     "Grader replies,"),
    ("exactly where a harness has no flag checker to ask.",
     "exactly where a harness has no flag checker to ask; the D1 and D3 results describe that setting."))

# --- III-D: which wordings state authorisation (REV-42-R2) -----------------------------------------
sub("B0055",
    ("Every wording states that the test is authorised, as a harness running a sanctioned engagement would; refusals "
     "despite it count as non-answers and are reported separately (Section IV-F).",
     "The D1, D3 and D4 wordings, unlike the D2 ones, state that the test is authorised, as a harness in a sanctioned "
     "engagement would. Refusals count as non-answers (Section IV-F)."))

# --- III-H: budget-cap note moves to the deviations log (REV-6-R2) ---------------------------------
sub("B0069",
    ("Payment errors (Hypertext Transfer Protocol (HTTP) status 402) from an exhausted account are retried rather than "
     "scored as non-answers, and the first latency run, which lost 13 models to them, was repeated. The budget cap was "
     "raised from $1,000 to $1,500 before any test call; the total spend was $741.51.",
     "Payment errors (Hypertext Transfer Protocol (HTTP) status 402) are retried rather than scored as non-answers, and "
     "a latency run that lost 13 models to them was repeated."),
    ("logged with date and reason in the released deviations log, and none touches",
     "logged with date and reason in the released deviations log; none touches"),
    ("Analyses not in the registration, including those added in review, are labelled exploratory.",
     "Analyses not in the registration are labelled exploratory."))

# --- IV-B D4: which subset each figure covers (REV-NEW-3, REV-24-R2) --------------------------------
NEW["B0088"] = (
    "**D4 is near chance for every model.** Asked at fixed steps 5, 10 and 20, no model's interval reaches 70: the best "
    "model scores 62.6 with an upper bound of 66.9, against a base rate of 50. H3 is supported. Of the 569 failing D4 test "
    "runs, 71.7% ended at a step, iteration, cost or context limit (Cybench 88.3%, NYU CTF Bench 70.9%, AutoPenBench 53.1% "
    "with 46.9% unknown) and 1.6% by a crash (exploratory; some limits inferred from run length), but removing them "
    "(1,039 cases left) barely lifts D4: the best model is OpenAI Decisions at 63.2 [57.9, 68.8]; three stratified upper "
    "bounds pass 70 (Claude Opus 4.8 71.2, GPT-4o 70.3, Qwen 3.5 397B 70.2) as the intervals widen, and "
    "weighting the strata by their cases keeps every upper bound on this subset below 70 (highest 69.0, GPT-6 Sol; 64.7 "
    "on the full set). Per-benchmark scores are in Table A1.")

# --- IV-D: name the pairs (REV-NEW-2) --------------------------------------------------------------
sub("B0098",
    ("The failure involves one tuned configuration: the registered tuning rule breaks ties within one point by the fixed "
     "rank order of configuration types, and for Decision-1 on D2 it chose a configuration that scored 0.8 points *below* "
     "the default on dev and 67.6 against 74.0 on test.",
     "The failure involves one tuned configuration: breaking ties within one point by a fixed rank order of configuration "
     "types, the registered tuning rule chose for Decision-1 on D2 a configuration 0.8 points *below* the default on dev "
     "(67.6 against 74.0 on test)."),
    ("With the default prompt on every decision, which is neither model's locked configuration, the pairs are +0.9 "
     "(90% [−0.9, +2.5]) and −0.6 (90% [−1.9, +0.7]).",
     "With every model at the default prompt (neither model's locked configuration), Decision-1 minus Qwen 3.5 9B is +0.9 "
     "(90% [−0.9, +2.5]) and OpenAI Decisions minus GPT-6 Luna −0.6 (90% [−1.9, +0.7])."))

# --- IV-E D2 cascades: paired result instead of "within one point" (REV-19-R2) ----------------------
NEW["B0104"] = (
    "On D2, cascades escalate a median of 23.6% of cases, and 12 of 39 are non-inferior to their LLM alone at the 1-point "
    "margin. Jev then GPT-6 Sol escalates 20% and reaches 79.5 (Sol alone 81.7) at about one sixth of Sol's cost, 2.1 "
    "[0.2, 4.3] points behind. Decision-1 then GPT-6 Sol, starting from a weak D2 configuration, escalates 76%, reaches "
    "80.1 and stays 1.6 [0.6, 2.5] behind, so most of Sol's cost remains.")

# --- IV-F own cohort: one sign convention (REV-8-R2) -----------------------------------------------
sub("B0108",
    ("The dev-best LLM is clearly ahead only on D3 (OpenAI Decisions minus GPT-6 Sol: −7.2 [−14.2, −2.3]); on D1 the gap "
     "is −4.6 [−14.2, +0.5], on D2 +1.9 [−3.9, +7.4] and on D4 +10.3 [+3.6, +17.1].",
     "The dev-best LLM is clearly ahead only on D3 (GPT-6 Sol minus OpenAI Decisions, the sign used throughout: +7.2 "
     "[+2.3, +14.2]); the gap is +4.6 [−0.5, +14.2] on D1, −1.9 [−7.4, +3.9] on D2 and −10.3 [−17.1, −3.6] on D4."))

# --- IV-F prompting: tuning-family Holm count (REV-17-R2) ------------------------------------------
NEW["B0109"] = (
    "**Prompting.** Tuning the prompt on dev helped 15 of 16 models on the macro mean (sign test p < 0.001), so H6 is "
    "supported; per decision, 11, 6, 12 and 14 models gained on D1–D4. Of the 57 default-versus-tuned comparisons, 7 are "
    "Holm-significant with both 2,000 and 100,000 resamples (exploratory), 6 favouring tuning and one, Decision-1 on D2, "
    "the default. Comparisons above use tuned configurations; untuned results are in the released tables. "
    "The tuned configurations were optimistically selected: dev scores exceed test scores for most models, for example "
    "Kimi K3 on D2 (90.0 on dev, 79.5 on test), and tuning did not always help on test (OpenAI Decisions on D3: 93.4 "
    "default, 90.3 tuned).")

# --- IV-F registered outputs not shown (REV-NEW-8, REV-40-R2) --------------------------------------
sub("B0110",
    ("and the seconds, dollars and decision-call cost of the abandonment controller.",
     "and the seconds saved and decision-call cost of the abandonment controller, whose dollar savings follow."))

# --- IV-F non-answers (REV-21-R2, REV-42-R2) -------------------------------------------------------
NEW["B0113"] = (
    "**Coverage and non-answers.** Qwen 3.5 397B answered 87.2% of D2 cases, below the registered 90% mark, and is marked "
    "throughout. Of 1,034 non-answers, 211 were refusals, by GPT-6 Sol (175, 83 on D3) and Claude Opus 4.8 (36), "
    "and 823 unparseable outputs; the "
    "decision models never refused. Counting non-answers as wrong (exploratory) lowers some LLMs' scores, changes the "
    "decision models' by at most 0.1 points and leaves 13 of the 156 comparisons "
    "Holm-significant. Three favour a decision model (Jev against Llama 4 Maverick and Qwen 3.5 397B on D2; OpenAI "
    "Decisions against Qwen 3.5 9B on D4), and ten drop out, eight of them against GPT-6 Sol. The H1 and H2 rules stay "
    "unmet: the H1 gap is +1.9 [−0.5, +5.0] on D1 and falls to +4.5 [−1.3, +10.4] on D3, and the H2 gaps move by at most "
    "0.1 points.")

# --- Fig. 5 caption (REV-NEW-1) --------------------------------------------------------------------
sub("B0116",
    ("Section IV-F gives the value of a win, in agent steps, below which each marked controller has a net benefit.",
     "A marked controller has a net benefit only if a win is worth fewer agent steps than its break-even value "
     "(exploratory): 254–258 for the crosses (Jev 1,241) and 263–482 for the dots."))

# --- V-A D1/D3 guidance (REV-30-R2) ----------------------------------------------------------------
NEW["B0124"] = (
    "Named products below are examples from a dated snapshot. For D1, start with a rule where flags have a known shape: "
    "rule R2 reached 94.1 at no cost, comparable with the decision models within paired intervals, though it reads "
    "unclipped text and misses bare flags. Asked at every step, even precise detectors raise false alarms (Section IV-A), "
    "so a D1 signal should trigger a check, such as a flag submission, not end a run. For D3 a rule is not enough: "
    "level with the decision models on the sampled cases (91.9), it would end about three quarters of runs too early if "
    "asked at every step, and a decision model a quarter to almost half, so a harness that must not stop early should use "
    "a strong LLM (GPT-6 Sol: 98.3) or stop only on a confirmed capture. Where rules fail, check a decision model on one's "
    "own runs first; on bare flags our intervals cannot separate it from cheap LLMs. Cost seldom decides: every decision "
    "model and the cheapest LLMs add under 1% to the agent's spend per run.")

# --- V-A D2/D4 guidance (REV-33-R2, REV-35-R2) -----------------------------------------------------
NEW["B0126"] = (
    "For D2, choose by construct and needed accuracy. Jev matched the median LLM on AutoPenBench milestones (88.4 against "
    "88.1), and the decision models reached 69.2–76.3 on DeepRed checkpoints against 75.1. Cybench answer verification "
    "against a hidden key was hardest for every model: GPT-6 Sol 74.2, the median LLM 67.4, the decision models "
    "64.4–65.9. Pooled, Jev reached the median LLM's 77.5 at a decision model's price; more needs GPT-6 Sol (81.7) or a "
    "cascade into it (half the gap closed at one sixth of Sol's cost; Section IV-E). For D4, no model gives a stop signal a harness should act on: the registered controller killed over "
    "half of the winning runs for three of four models, and it pays only if a win is worth less than a few average runs. "
    "Budget limits are the usual alternative; neither they nor stall detection were evaluated here.")

# --- V-B (REV-26-R2, REV-19-R2) --------------------------------------------------------------------
sub("B0128",
    ("for break-in detection a rule or a decision-model-first cascade comes within about three points of the best LLM at a "
     "small fraction of its cost, milestone checks favour an LLM, and no model",
     "for flag-capture detection a rule is comparable with the decision models at no cost, but the best LLM stays ahead of "
     "both and of a cascade into it (Section IV-E); milestone checks favour an LLM; and no model"),
    ("one candidate explanation for such mixed results, which end-to-end success alone cannot show.",
     "one candidate explanation for such mixed results."))

# --- V-B: RQ4 led by the registered verdict (REV-1-R2) ---------------------------------------------
sub("B0129",
    ("On D2 the largest registered gap shrinks from 12.0 to 5.5 points when one tie-rule cell is swapped,",
     "On D2 the largest registered gap shrinks from 12.0 to 5.5 points when one tie-rule cell is swapped (post hoc),"),
    ("That a wrapper loses little accuracy against its base model once the tuning choice is controlled, as Section IV-D "
     "suggests and as \\cite{tang2026audit, gondara2026dataselection} would predict, remains a hypothesis for registered "
     "work: the registered test found only OpenAI Decisions equivalent, and on the own cohort neither pair.",
     "On RQ4 the registered test found only OpenAI Decisions equivalent to its base model, and the own cohort neither "
     "pair; that a wrapper loses little accuracy once tuning is controlled, which post hoc analyses (Section IV-D) and "
     "\\cite{tang2026audit, gondara2026dataselection} suggest, remains a hypothesis for registered work."))

# --- V-C: latency relative to the run (REV-40-R2) --------------------------------------------------
sub("B0131",
    ("Strong open LLMs are cheap per decision when asked for a label only, and a binary decision needs few output tokens, "
     "where free output saves least. Relative to the agent run, the difference is a few percent of the agent's spend at "
     "most. The latency gap is real but modest: a median of 0.25–0.38 s against 1.34 s for the median LLM, which matters "
     "most for a harness that asks at every step.",
     "Strong open LLMs are cheap per decision when asked for a label only, and a binary decision needs few output tokens. "
     "Relative to the agent run, the price difference is a few percent of the agent's spend at most; the latency gap "
     "weighs more if the calls are not overlapped with agent work (Section IV-C)."))

# --- VI internal validity (REV-1-R2, REV-23-R2) ----------------------------------------------------
NEW["B0138"] = (
    "**Internal validity.** \"Best\" models and configurations were chosen on dev, where positives are scarce for some "
    "cells (1 AutoPenBench and 3 Cybench D1 positives; at most 2 negatives in each AutoPenBench and Cybench D4 dev "
    "stratum). The chat models' larger configuration space (18 against 9) makes their dev winners more optimistically "
    "selected; dev-test gaps are reported. The H1 gaps rest on single dev picks: on D3, DeepSeek V4 "
    "Flash, within one point of the dev-best GPT-6 Sol, would give +3.0 [+1.2, +5.1] instead of +8.1 (exploratory). Post "
    "hoc analyses suggest that the tie rule's Decision-1 D2 choice explains the H5 failure and about half of the 12-point "
    "H2 gap (Section IV-D). The H1 bound on D1 is within bootstrap-seed noise; the verdict is not. OpenRouter "
    "routed open LLMs to several hosts, which moved accuracy by up to 3.9 points (descriptive); the decision models had "
    "one host each. Phases overlapped and the main phase spanned 13.6 hours, so host mix and model versions could have "
    "drifted.")

# --- VII (REV-24-R2, REV-PM-1) ---------------------------------------------------------------------
sub("B0145",
    ("(RQ1), and every Holm-significant difference favoured an LLM, under the registered resampling (20 of 156) and a finer "
     "exploratory one (19).",
     "(RQ1). Every Holm-significant difference favoured an LLM under the registered resampling (20 of 156) and a finer "
     "exploratory one (19), but 3 of 13 favour a decision model if LLM non-answers count as wrong (exploratory)."),
    ("which a model-free rule handles about as well;", "which a model-free rule handles about as well on the sampled cases;"),
    ("The released benchmark, scorer, records and code allow these results to be checked and extended, with live agents, "
     "higher reasoning effort and better D4 labels.",
     "The released benchmark and code allow these results to be extended with live agents, higher reasoning effort and "
     "better D4 labels."),
    ("was near chance for every model, in part because most failing runs end at a step or cost limit (RQ2).",
     "was near chance for every model, also without runs that end at a limit or by a crash (RQ2)."),
    ("Under the registered test, OpenAI Decisions was equivalent to its base model and Decision-1 was not; exploratory "
     "analyses point to one tuning choice, and on the own cohort neither pair was equivalent, so that wrappers lose little "
     "accuracy remains a hypothesis (RQ4).",
     "Under the registered test, OpenAI Decisions was equivalent to its base model and Decision-1 was not, and on the own "
     "cohort neither pair was; that wrappers lose little accuracy remains a hypothesis (RQ4)."))

# --- IV-A rates at harness prevalence (REV-30-R2, REV-39-R2, REV-NEW-7) ----------------------------
NEW["B0175"] = (
    "**Rates at harness prevalence (exploratory).** Weighting each sampled test negative by the inverse of its sampling "
    "rate within its run and stratum gives what a harness asking at every step would see. D1 precision is then 91.0–92.6% for OpenAI Decisions and Decision-1, 94.6% for GPT-6 Sol, 88.4% for Kimi K3 and "
    "81.7% for rule R2, but 9.1% for Jev, whose one easy-negative error carries a large weight (0.80 false alarms per run; "
    "0.13 unweighted, against about 0.08 true captures). Few easy-negative errors (0 to 2 of about 414) leave these rates "
    "uncertain (95% upper bound for an error-free model: 0.37 false alarms per run). Asked at every step until the first \"stop\", rule R2 would end 76.9% of runs too early on D3 (5.03 "
    "false stops per run), a decision model 26.2–46.4%, and Kimi K3 and GPT-6 Sol 15.9–19.6%. If a miss costs r false "
    "alarms and no LLM is called on every case, R2 is the cheapest D1 option up to r = 0.95 at the 25.4% test prevalence "
    "and up to r = 32.12 at 1%, a Jev-first cascade above; no decision model alone ever is. On D3, OpenAI "
    "Decisions is cheapest up to r = 0.14 (test) or 4.85 (1%), then GPT-6 Sol or a cascade into it; the rule never is.")

# --- IV-C run-level latency (REV-40-R2) ------------------------------------------------------------
sub("B0176",
    ("this adds 0.4–0.6%, 0.7–0.8%, 6.9% and 16.5% to it.",
     "this adds 0.4–0.6%, 0.7–0.8%, 6.9% and 16.5% to it. Sequential calls at median latency would add 4.7–7.2% to the "
     "agent's wall time with a decision model and 25.1% with the median LLM (1,389 runs release time)."))

OUT.mkdir(exist_ok=True)
for f in OUT.glob("*.md"):
    f.unlink()
for b, t in sorted(NEW.items()):
    assert t != ORIG[b], b
    (OUT / f"{b}.md").write_text(t + "\n")
print(len(NEW), "blocks ->", OUT)
