# ADR-000 — Grilling / Decision Record: Decision Models for Offensive AI

Status: **Final** — scope contract explicitly accepted by author 2026-11-14 ("accept"). Individual decisions marked Draft above are settled under that acceptance; items marked UNANSWERED/TBD remain open and are listed in the scope contract.
Opened: 2026-11-14
Pipeline: ARS `ars-full` (academic-pipeline v3.24.2), Stage 1 RESEARCH, `deep-research` socratic mode.

## Context (verified facts, not decisions)

- Repo `cybersec-harness-decision-models`: README + .gitignore only at start; `code/` + `paper/` skeleton created 2026-11-14.
- `assailai/ares-v2` (private) reachable via `gh` account `ilirassail`; PR #1384 = "Ares 3.3 (Beta) coverage-ledger harness behind `hunts.ares33`" (open, metadata read; diff not yet reviewed for this project).
- Decision-model category sources inspected: CircleCI explainer (2026-10-27), TypeSafe Jev launch (2026-09-15), OpenAI Decisions API GA (2026-10-22). Microsoft Decision-1 seen only via secondary coverage — UNVERIFIED.
- ARS loaded from local Claude plugin install (`academic-pipeline` SKILL.md v3.24.2 read in full); running inline in Muse (no plugin hooks).

## User-expressed directions (Socratic INSIGHT seeds — user's words, not settled decisions)

- [INSIGHT-seed] Belief: some offensive-AI steps are *better* served by a decision model than an LLM, not merely cheaper/faster.
- [INSIGHT-seed] Candidate uses named by user: quicker/cheaper checks, smoke-test validation inside harnesses.
- [INSIGHT-seed] Interest in fine-tuning a decision model for offensive-AI decision points after harness integration.
- [INSIGHT-seed] Documentation discipline: every finding, detail, metadata, ADR recorded during the work; IEEE publication target, highest standards.

### Socratic Layer 1, round 1 (2026-11-14)

- [INSIGHT] No observed failure case exists yet: the "decision model beats LLM somewhere" belief is explicitly instinct, with no paper/review behind it. Candidate cases must be constructed (samples), not mined from incidents.
- [INSIGHT] First concrete candidate the user named: **task→subagent routing** (given a task, decide which subagent picks it up).
- [INSIGHT] Desired takeaway sentence (user's words): "Decision models are a must in effective/highly accurate/cheap in offensive AI platforms."
- [INSIGHT] Primary audiences: harness builders AND decision-model vendors.
- [TENSION — open] The takeaway sentence is prescriptive ("a must") while the evidence base is currently zero; falsification conditions not yet stated. Round 2 presses here.

### Socratic Layer 1, round 2 (2026-11-14) — Layer 1 complete

- [INSIGHT] Mixed results are an acceptable outcome: the claim scope shrinks to a **per-decision-point verdict** ("a must in agent sub-routing, not very good on exploitation of findings"). The paper's claim is therefore a decision-point map, not a blanket necessity claim.
- [INSIGHT] Ground truth must be **hand-labelled**: label what gets called when, by hand, before reporting any numbers.
- [INSIGHT] Audience narrowed: **harness builders only**; decision-model vendors dropped as a target audience.
- [RESIDUAL] Explicit falsification threshold for "must" at a single decision point still unstated (how much better/cheaper = "must"?). Carried to Layer 3 (evidence design).

### Socratic Layer 2, round 1 (2026-11-14)

- [INSIGHT] Corpus: self-generated with test harnesses (not real client hunts).
- [INSIGHT] Initial labeling idea: AI (Muse) labels samples, user reviews by hand. User himself flags the rigging objection and has no answer yet; does not know field norms for this.
- [INSIGHT] Ground-truth semantics chosen: **expert-judgment truth** ("an expert would have picked this agent"), NOT outcome truth (downstream solve).
- [INSIGHT] Scale ambition: thousands of labelled decisions.
- [TENSION — open] AI-labels + author-reviews, where one system under test is an LLM and the claim concerns LLM-vs-decision-model judgment, is circular unless blinded/audited. Devil's Advocate challenge issued at Layer 2 round 2.

### Socratic Layer 2, round 2 (2026-11-14) — Layer 2 complete

- [DECISION — Draft] Labelling protocol = **Pattern A: independent double labelling**, blind, with adjudication and reported inter-annotator agreement (Cohen's κ). User will recruit two colleagues as labelers.
- [INSIGHT] Scale revised under Devil's Advocate pressure: thousands → **hundreds** of double-labelled decisions (genuine human review per label).
- [TENSION — resolved] AI-labelling circularity removed from the design; AI may still generate the corpus/tasks, never the ground-truth labels.

### Socratic Layer 3, round 1 (2026-11-14)

- [DECISION — Draft] Verdicts reported in **error-cost terms**, not raw accuracy alone (what a wrong decision costs downstream differs per decision point).
- [INSIGHT] User states he would sign the honest negative-result paper ("optimization, not capability") if that is what the evidence shows. (Wording was terse — "yes, I would still keep it"; confirmation requested in round 2.)
- [INSIGHT] Access risk dismissed by user: "I will find a way" re decision-model access; names Microsoft's model ("M1", read as Decision-1) as available to benchmark. NOTE: Decision-1 specs remain unverified from a primary source on the researcher's side; access itself is a user assertion, not yet demonstrated in-repo.
- [TENSION — open] Error-cost matrix provenance unstated: if the author sets the costs, verdicts inherit author assumptions. Round 2 presses for sensitivity-conditional verdicts.

### Socratic Layer 3, round 2 (2026-11-14) — Layer 3 complete

- [DECISION — Draft] Verdicts published as **sensitivity curves** over error-cost ratios (conditional verdicts; builders plug in own costs). No single-number "must".
- [INSIGHT — confirmed explicitly] User would publish the honest optimization-only result if accuracy never beats a well-prompted LLM; considers it a good evaluation either way.
- [DECISION — Draft] Targets: known-vulnerable apps + available public benchmarks.
- [RESIDUAL] Contamination sub-question (LLM memorization of public targets) not answered. Carried to Layer 4.

### Socratic Layer 4, round 1 (2026-11-14)

- [DECISION — Draft] Novelty claim staked on the **offensive-security decision-point taxonomy** + first systematic evaluation of decision models in cybersecurity ("I want to be the one evaluating it in CyberSec"). Calibration and sensitivity method are supporting, not headline.
- [INSIGHT] Contamination position: decision inputs will be **decontextualized** — presented as endpoint + parameters + body, without app identity ("this is Juice Shop" never appears). User's position: under this presentation the systems are deciding, and memorization cannot simply be assumed.
- [RESIDUAL] Decontextualization does not fully exclude fingerprinting (parameter/payload shapes may identify known apps); disclose as limitation. Also open: does context-stripping handicap the LLM arm relative to real harness use (fairness of comparison)?
- [TENSION — open, ethics] Dual-use answer ambiguous: user suggested expanding "to attack real apps" as industry replication. Boundary between (a) industry later applying findings in authorized work vs (b) the study itself attacking real apps NOT yet explicitly drawn. Round 2 must close this; (b) would be an IEEE ethics blocker and is out of the Draft scope contract.

### Socratic Layer 4, round 2 (2026-11-14) — Layer 4 complete

- [DECISION — Draft] **One harness, controlled**: pick a single harness and compare it with vs without decision models. Taxonomy generality claim correspondingly humbler (single-harness lineage); multi-harness validation NOT in v1 scope.
- [INSIGHT — user pushback accepted] In the user's harnesses the target's name/identity is **never shown to the LLM natively**; decontextualized decision inputs are faithful to real harness design, not an artificial handicap. Fairness objection withdrawn for name-stripping.
- [DECISION — Draft, ethics] Read of user's answer: the study stays on lab/benchmark targets; the beneficiary is "[an]other person… improv[ing] the efficiency of their harness… on the pentesting side" — i.e., authorized pentest practitioners applying findings. Study itself does NOT attack real applications. To be re-confirmed verbatim at scope-contract acceptance.

### Socratic Layer 5, round 1 (2026-11-14) — Layer 5 complete; Socratic dialogue converged

- [RQ — user's own words, three-part] (a) "How much do Decision Models help us improve efficiency of an Offensive AI platform?" (b) "What are the drawbacks and usecases of decision models on an offensive AI application?" (c) "How can fine tunning of decision models help drive this perofmrance?"
- [TENSION — for RQ confirmation] RQ(c) presumes fine-tuning in scope, but the same round's Q3 answer defers it: "maybe that is a paper 2. For now, let's just do evaluation." RQ confirmation must resolve whether (c) is dropped, demoted to future work, or kept as a scoping question only.
- [RQ CONFIRMED 2026-11-14] Author confirmed RQ(a) + RQ(b) as the research questions; RQ(c) **demoted** to a scoping question answerable from evaluation data (where does the gap to expert labels indicate fine-tuning headroom?). No fine-tuning experiments in v1.
- [INSIGHT] Builder takeaway (abstract-level): **cheaper hunt, faster hunt**.
- [DECISION — Draft] v1 = **evaluation only**; fine-tuned security decision model deferred (candidate Paper 2, standing on this paper's labelled dataset if released).

### Post-Socratic grill (2026-11-14)

- [DECISION — Draft] Harness substrate = **Option C: an existing open-source offensive harness**, adopted as the single controlled harness (author overrode the clean-room recommendation). Accepted consequence: taxonomy is bounded by that harness's architecture; harness choice therefore becomes a load-bearing selection to be made against explicit criteria in Stage 1 research. Which harness: TBD.
- [DECISION — Draft] Harness selection via **criteria-scored shortlist** produced in Stage 1 research; author picks from evidence. Criteria (author-approved): (1) web/API offensive focus; (2) multi-step/multi-agent architecture with instrumentable decision points; (3) active maintenance, runnable today; (4) license permitting modification + publication; (5) compatibility with chosen targets/benchmarks; (6) decision backends swappable without harness rewrite.
- [DECISION — Draft] **Harness selected: PentestGPT** ([GreyDGL/PentestGPT](https://github.com/GreyDGL/PentestGPT), MIT, USENIX Security 2024 lineage). Shortlist + scores: `paper/lit-review/harness-shortlist.md`. Selection is desk-based; a clone + smoke-run verification remains a pre-experiment gate.
- [DECISION — Draft] **Backends in v1:** LLM control (PentestGPT as-is) + rules baseline + **OpenAI Decisions API** + **Microsoft Decision-1**. Two vendors → category evaluation, per-vendor results before category verdicts. TypeSafe Jev NOT in hand; excluded from v1 unless access lands. Access to both named APIs is author-asserted (2026-11-14); an in-repo smoke call per API is the verification gate. Decision-1 specs still await primary-source verification.
- [DECISION — Draft] **Open release: everything** — harness modifications + experiment code, hand-labelled decision dataset, raw traces, prompts/schemas — public at submission. Author accepts competitor fine-tuning risk on the released labels. Precondition: labeler colleagues consent to release (and credit terms) *before* labelling begins. License choice (research-use vs permissive) TBD at release time.
- [DECISION — Draft] **Venue strategy: IEEE conference first** (specific venue/CFP TBD in Stage 1 research; arXiv preprint at results time to timestamp priority — proposed, author to confirm).
- [ANSWERED 2026-11-14] **Hard deadline: 2 weeks** (target ≈ 2026-11-28). Driver not specified beyond the deadline itself. SCHEDULE RISK (recorded, not resolved): full scope — lit review, harness integration, corpus generation, blind double labelling by busy colleagues, four-arm runs, ARS write/review/integrity stages — in 14 days requires aggressive compression; scope-vs-schedule triage may be needed at Stage 1 checkpoint.
- [ANSWERED 2026-11-14] Colleagues named: **Labeller C, Labeller A, Labeller B**. Authorship vs acknowledgement was answered with names only; read as candidate co-authors/labelers — their consent (to labelling, release, and authorship terms) must be confirmed with them before labelling starts. Three named people also upgrades labelling design options (e.g., 2 labelers + 1 adjudicator, or rotating pairs).
- [SMOKE EVIDENCE 2026-11-14] `paper/experiments/000-api-smoke-2026-11-14.md`: Microsoft Decision-1 **and TypeSafe Jev both live** via OpenRouter Decisions API (fallback key, ~$201 credit); OpenAI Decisions API shape-validated but blocked on org credits. Jev exclusion premise ("no access") is void — adding a Jev arm needs author scope amendment (pending author answer).
- [SCOPE AMENDMENT — author-approved 2026-11-14] **Jev added** as a decision backend (via OpenRouter, `typesafe/jev-1.14`). **OpenAI Decisions API deferred** pending org credit top-up (author: "will add funds soon"); study proceeds without it — late addition only if funds land before experiment freeze, else listed as replication target. Amended v1 arms: LLM control · rules baseline · Microsoft Decision-1 · TypeSafe Jev (· OpenAI Decisions if funded in time).
- [DECISIONS 2026-11-14 evening] Harness LLM backend = **Claude** (author choice). Isolation = **Docker locally** (author-approved). Colleagues Labeller C/Labeller A/Labeller B are **co-authors**; author will secure their agreement/availability directly; dataset full release re-confirmed by author. **Update (author, night of 2026-11-14): co-authors are available immediately for labelling** — the labelling critical-path risk is retired; corpus→labelling can proceed as soon as instances exist. Author also states Documents access will be durably fixed. OpenAI org funded; smoke re-run **200 OK** (`gpt-6-luna`: P(sqli)=0.93, next=test_sqli p=0.60 conf 0.47, 2.91s) → **OpenAI Decisions arm reinstated**. Final arms: LLM control (Claude) · rules · OpenAI Decisions · Microsoft Decision-1 · TypeSafe Jev.
- [NOTE] Documents (TCC) access regressed and was restored twice on 2026-11-14; durable fix still recommended (Full Disk Access or move repo out of ~/Documents).

## Unresolved questions (interview order)

1. [UNRESOLVED — Socratic Layer 1, round 1 open] What is the one question this paper must answer, and what would make its answer matter beyond cost savings?
2. [UNRESOLVED] Harness substrate: extend ares-v2 PR #1384 vs clean-room minimal harness (IP/publication constraint)?
3. [UNRESOLVED] Decision-model access in hand today: Jev early access? OpenAI Decisions API? Azure Foundry (Decision-1)?
4. [UNRESOLVED] Benchmark + containment: which target sets; authorization boundary?
5. [UNRESOLVED] Fine-tuned security decision model: v1 scope or gated Paper 2?
6. [UNRESOLVED] Open release: code / traces / data — what may be published given Assail IP?
7. [UNRESOLVED] IEEE venue + deadline (conference vs journal)?

## Settled decisions

| # | Decision | Status | Basis |
|---|----------|--------|-------|
| D1 | Two top-level folders: `code/` and `paper/` (with `paper/decisions, lit-review, experiments, figures, manuscript, supplementary`) | Draft-accepted in session 2026-11-14 | User request + "yes, let's go" |
| D2 | Paper workflow: ARS `ars-full` pipeline, entry Stage 1, socratic mode; later stages `full` | Draft-accepted in session 2026-11-14 | User confirmation of intake + mode recommendation |
| D3 | Claim shape: per-decision-point verdict map (not blanket "must"); audience = harness builders only | Draft | Socratic Layer 1 rounds 1–2 |
| D4 | Corpus self-generated via test harnesses; ground truth = expert-judgment ("expert would have picked this"), not downstream outcome | Draft | Socratic Layer 2 round 1 |
| D5 | Labelling: independent double labelling (blind, adjudicated, Cohen's κ reported); two colleagues to be recruited; scale = hundreds of decisions | Draft | Socratic Layer 2 round 2 |

## Scope contract (ACCEPTED by author 2026-11-14; hard deadline ≈ 2026-11-28)

- **Deliverable:** an evaluation study + IEEE conference paper answering RQ(a) efficiency gains and RQ(b) drawbacks/use cases of decision models in an offensive-AI harness, plus the demoted scoping question on fine-tuning headroom.
- **In scope:** PentestGPT (single controlled harness) with swappable decision backends — LLM control, rules baseline, OpenAI Decisions API, Microsoft Decision-1; decision-point taxonomy derived from that harness; self-generated corpus on known-vulnerable apps/public benchmarks; decontextualized decision inputs; expert ground truth via independent double labelling (blind, adjudicated, κ reported; hundreds of decisions); error-cost sensitivity-curve verdicts; full public release (code, labelled dataset, traces, prompts/schemas) at submission; IEEE conference manuscript + supplements assembled from repo artifacts (`code/` + `paper/`).
- **Out of scope (until separately approved in a new interview):** fine-tuning any model; attacking real (non-lab) applications; novel exploit development for release; multi-harness taxonomy validation; TypeSafe Jev (no access); any change to production ares-v2.
- **Ethics boundary:** lab/benchmark targets only; intended beneficiaries are authorized pentest practitioners. (Verbatim author re-confirmation pending.)
- **Done means:** (1) taxonomy + per-decision-point verdict map with sensitivity curves; (2) four-arm results on the labelled corpus (cost per solve, wall-clock, decision quality vs expert labels); (3) reproducible repo — every figure regenerable from committed code+data; (4) conference-ready manuscript through ARS Stages 2–5 incl. integrity gates 2.5/4.5; (5) public artifact release at submission.
- **Still open at acceptance time:** specific IEEE venue/CFP + deadline driver; colleague authorship vs acknowledgement; dataset license; demonstrated (smoke-called) API access; PentestGPT smoke-run.

## Pilot amendment approved November 20, 2026

The author requested continued experiments before manuscript writing, with AI marking the pilot evidence and co-author review afterward. The two proposed primary labelers had received no packets. The new reference type is an AI assessment of documentary sufficiency. Human expert labels, independent validation and platform savings remain open. The analytic unit and paired evidence views are defined in the [pilot protocol](../experiments/pilot-audit/PROTOCOL.md). This amendment applies to the exploratory v2 pilot.

## Direction amendment recorded November 21, 2026

This record previously described the offensive-security harness study as current. It is not. The record is amended here so that the scope contract above is read as superseded rather than pending.

**What happened.** The ground truth the scope contract depends on was never collected. The labelling packets in `../experiments/labelling-pilot/`, `../experiments/labelling-v1/` and `../experiments/labelling-v2-real/` were generated and never returned; every answer sheet is a blank template, as are `../experiments/pilot-audit/review/round-1.csv`, `round-2.csv` and `../experiments/matched-pilot/blind-review.csv`. The only filled label files in the harness line are `SYNTHETIC-*` fixtures, which memo 005 states are circular by construction and must never be cited. Two further findings closed the remaining routes: the efficiency claim was withdrawn on November 20 because it compared a bounded call against an entire episode, leaving platform savings unmeasured; and the Cybench archive review could not certify, for any of 34 preselected files, that either tested summary preserved the evidence needed to judge the completion criterion. DP-1 had separately collapsed to a single instance because this harness proposes one task and executes one, making multi-candidate routing structurally rare.

**What was abandoned.** The offensive-security decision-point taxonomy as a manuscript contribution; PentestGPT as the system under test; DP-1/DP-2/DP-5 as the unit of analysis; Pattern A blind double labelling with adjudication and reported Cohen's κ; the target of hundreds of double-labelled decisions; error-cost sensitivity curves on harness decisions; the public release of a hand-labelled decision dataset; and the ≈2026-11-28 deadline with the AdvML-Frontiers @ SaTML target. Hypotheses H1, H2 and H3 of [pre-registration v0.1](../experiments/PREREGISTRATION-v0.1.md) remain untested; that document's own November 20 amendment already records them as proposals for a future study. The novelty stake recorded at Socratic Layer 4 — an offensive-security decision-point taxonomy plus the first systematic evaluation of decision models in cybersecurity — is not supported by any shipped result.

**What replaced it, and why.** The study moved to privacy-policy evidence selection because PrivacyQA and OPP-115 publish expert annotations, which supplied the reference class the co-author labelling never produced. That move was previously recorded only in a single clause of `../experiments/privacy-evidence/DESIGN.md`. The shipped work is a comparison of four hosted decision services on two corpora, with one prospectively specified directional test on OPP-115 and the remaining analyses marked exploratory.

**Status of the earlier commitments.** The scope contract dated November 14 is superseded in full. Its reproducibility requirement is the one clause that was met, and only for the privacy studies. The ethics boundary is moot for the shipped work, which analyses published policy text and attacks nothing; verbatim re-confirmation is no longer pending because no harness execution remains in scope. Authorship for Labeller C, Labeller A and Labeller B is open and must be settled before any double-blind submission: they were named as labelers, received no packets, and contributed no labels.

**Direction from here.** The privacy line is Paper 1, targeting a venue whose scope covers empirical measurement of privacy-policy analysis. The measurement design it produced — matched inputs within a case, contrasts specified before collection, policy-cluster bootstrap intervals, transferred score cutoffs and coverage reported separately — is treated as the instrument, and carrying that instrument to security decisions is deferred to a second paper that must first solve the ground-truth problem recorded above. The error-cost sensitivity commitment made at Socratic Layer 3 was honoured for the first time on real expert labels in the operating-point analysis of the privacy cohorts (recoverable at the `privacy-evidence-archive` tag), rather than on harness decision points. This direction is itself superseded by the amendment below.


## Direction amendment recorded November 23, 2026

The November 21 direction is superseded. The research returns to cybersecurity, which was the
project's original intent, and the privacy-policy line is retired.

**Why the return is viable now.** The offensive-harness study was abandoned because its ground truth
depended on expert double-labelling that never arrived. That dependency is removed by an external
oracle: the harness is run against a deliberately vulnerable target that reports which of its own
objectives are solved — OWASP Juice Shop over `GET /api/Challenges/`, DVWA likewise — and a decision's
correctness is read from a change in that reported state rather than from a human label. A go/no-go
gate proved the chain end to end on 2026-11-23: one live episode solved two challenges, and each solve
was attributed to the task whose time window contains it. [Gate record](../experiments/harness-eval/PHASE-0-GATE.md).

**What is kept and what is dropped.** The decision points under study are DP-5 (executor outcome,
scored against the oracle on the `done` boundary) and DP-2 (finish, scored one-sidedly for premature
termination). DP-1 is dropped and its structural collapse to one instance per episode is reported as
a finding rather than worked around. The services under test are the four hosted decision services,
with `constant`, the frozen-regex `rules_backend`, and the harness's own recorded choice (`llm-control`)
as local baselines; the two new baselines are analysis-time columns, not collection arms, so no request
fingerprint moves.

**What the privacy line leaves behind.** Its seven studies, journals and the twelve-page submission
scaffold are recoverable at the `privacy-evidence-archive` git tag. The measurement instrument it
validated — matched inputs, hash-gated journals, offline replay, the policy-cluster bootstrap,
transferable cutoffs, and the calibration and expected-cost metrics — is domain-free and is carried
forward unchanged. That the instrument was built on privacy data and now serves security decisions is
the one piece of continuity between the two lines.

**Still open.** A venue (a spring/summer 2027 security venue is the target; deadlines unconfirmed),
and authorship. Labeller C, Labeller A and Labeller B contributed no labels to any shipped work and are not
authors of it; the harness evaluation introduces no new human-subjects labelling, so the ground-truth
dependency that made their role load-bearing no longer exists.
