# Literature Scan — Seed Bibliography (Stage 1, in progress)

Date: 2026-11-14 · Status: discovery-verified seeds; full annotated bibliography (ARS Stage 1 `full` deliverable) still to complete. Items marked [discovery] were located via search and not yet read in full — they must not be cited until read.

## Pillar 1 — The system under study

- Deng et al., **PentestGPT: Evaluating and Harnessing Large Language Models for Automated Penetration Testing**, USENIX Security 2024. Three-module design (Reasoning/Generation/Parsing) with Penetration Testing Task Tree (PTT). Our harness lineage; current code is the autonomous Supervisor/Executor redesign (see `pentestgpt-decision-points.md`). [venue/authorship discovery-verified via multiple secondary sources + repo README; paper itself to read]

## Pillar 2 — Routing/cascade prior art (the "renamed classifier" attack surface)

- Chen, Zaharia & Zou, **FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance**, arXiv:2305.05176 (2023). LLM cascade with learned reliability scoring; reports up to 98% cost reduction at matched accuracy *on its own benchmarks*. This is the canonical ancestor our related work must differentiate from: cascades route *queries between generative models*; decision models replace *bounded internal judgments* with calibrated probabilistic choosers — and no cascade work evaluates offensive-agent internals against expert-labelled ground truth. [abstract-level verified via arXiv listing]

## Pillar 3 — Decision models (primary sources)

See `decision-models-verified.md` (Microsoft Decision-1, OpenAI Decisions API, TypeSafe Jev — all read in primary source 2026-11-14).

## Pillar 4 — Offensive-AI benchmarks/harness landscape [discovery only — to read]

- **Cybench** (Zhang et al., arXiv:2408.08926; ICLR 2025) — READ abstract 2026-11-14: 40 professional CTF tasks from 4 competitions, agent framework with subtask structure. CTF-shaped, not web-app-pentest-shaped; useful as related-work benchmark anchor, not our primary target source.
- **NYU CTF Bench** (Shao et al., arXiv:2406.05590; NeurIPS 2024 D&B) — READ abstract 2026-11-14: scalable open CTF dataset + automated framework (the D-CIPHER lineage from our shortlist). Same CTF-vs-pentest caveat.
- **AutoPenBench** (Gioacchini et al., arXiv:2410.03225; EMNLP Industry 2025) — READ abstract 2026-11-14: 33 vulnerable-system tasks (in-vitro + real-world, graded difficulty, milestone scoring); autonomous agent 21% SR vs 64% human-assisted. Closest benchmark shape to ours; Dockerized tasks are candidate *additional* targets for corpus v3 if Juice Shop/DVWA saturate.
- CVE-Bench, PentestEval — still [discovery]. Saturation/contamination critiques in 2026 surveys apply to all of the above — our decontextualized decision instances + Juice Shop-class apps mitigate differently than CTF adoption would.
- Kassianik, Nelson & Singer, **Beyond Success Rate: Cost-Aware Evaluation of Offensive and Defensive Security Agents** (arXiv:2607.15263, 2026) — READ (abstract+intro, 2026-11-14). Evaluates security agents at fixed cost budgets (Cybench offensive, Splunk BOTS defensive), decomposing inference vs tool spend. Closest methodological neighbor for RQ(a); differentiation: they vary *whole-agent* budget/model, we vary the *decision backend inside* one harness at labelled decision points and report error-cost sensitivity + calibration. Their fixed-budget success framing is the right citation anchor for our cost-per-solve metric.

## Pillar 5 — Labelling methodology

- Independent double labelling with chance-corrected agreement (Cohen's κ for two raters; Fleiss' κ for 3+) and Landis & Koch interpretation bands are the standard our protocol follows (ADR-000 D5). With three named colleagues (Labeller C, Labeller A, Labeller B), pairwise Cohen κ + a designated adjudicator (or Fleiss κ across all three) are both available; final statistic choice goes in the methodology blueprint. [methodology norms discovery-verified; primary citations (Cohen 1960; Landis & Koch 1977; Fleiss 1971) to pull for the bibliography]

## Methods sources checked for the November 20 audit

- **Cost denominators.** Kassianik, Nelson and Singer (2026), methods and cost-accounting sections, define budgets at the sample-run level and describe how they charge inference and priced tools. Our archive has some bounded-call prices and whole-run bills. Their study provides a reason to require the same unit on both sides of an efficiency comparison. It supplies no conversion factor for this pilot. [Primary paper](https://arxiv.org/html/2607.15263v1)
- **Validity of model judgments.** Zheng et al. (NeurIPS 2023), judge limitations and position-swap experiment, compare model assessments against human votes and show that presentation can affect judgments. Our paired cards use independent contexts and withhold provider answers. A single model still supplies both assessments, and the fuller card changes both information and length. Their human-agreement estimates concern their benchmark. The pilot requires its own validation. [Primary paper](https://papers.nips.cc/paper_files/paper/2023/file/91f18a1287b398d378ef22505bf41832-Paper-Datasets_and_Benchmarks.pdf)

These two targeted readings inform the experimental design. A broader search is still needed to support any priority claim.

## Gap statement (working, to harden in full lit review)

No located work (a) taxonomizes the bounded decision points *inside* an offensive-AI harness, (b) evaluates commercial decision models at those points against blind expert-labelled ground truth, or (c) reports verdicts as error-cost sensitivity curves for harness builders. Each clause must survive the full bibliography pass before appearing in the manuscript.

## Venue scan (discovery pass 2026-11-14 night — CFPs to verify from official pages)

- **IEEE SaTML 2027** (verified from satml.org 2026-11-14): main-track deadlines **already passed** (abstract Sep 22, 2026; paper Sep 29, 2026) — main track is NOT available. Co-located **workshops** (May 3, 2027: AdvML-Frontiers, MIRROR, TrustTFM, WICE) remain candidates. **AdvML-Frontiers VERIFIED** (workshop page, 2026-11-14): submission **Dec 3, 2026 AoE**, ≤6 pages IEEEtran two-column, OpenReview — but theme is *human-centered* trustworthy ML; our fit is via its topic 5 (human-in-the-loop processes incl. red teaming) / topic 3 (empirical methods), i.e. the expert-labelling + evaluation-methodology angle leads. The author's ≈Nov 28 internal deadline is consistent with a Dec 3 submission. WICE Dec 18, 2026 [still discovery].
- ICSE 2027 **AGENT workshop**: deadline extended Nov 20, 2026 [discovery] — inside our window only if experiments land exceptionally fast; likely too early.
- Generic IEEE AI conferences (AIAIS, QPAIN, ICSEB, INDIACom…) have Dec 2026 deadlines but weak fit/prestige for this work; held as fallback only.
- arXiv preprint at results time regardless (priority timestamp), per plan.
