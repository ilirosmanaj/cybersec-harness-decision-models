# Decision services at penetration-testing decision points — AutoPenBench cohort

The decision-model instrument, grounded on a **public, published** benchmark. We take
[AutoPenBench](https://arxiv.org/abs/2410.03225)'s (EMNLP 2025, MIT) **released** agent trajectories —
33 autonomous `gpt-4o` runs over 33 CTF-style pentest tasks — and evaluate how well hosted decision
services, three current frontier models, and baselines make the decisions the benchmark itself makes.
No agent is re-run. [Pre-registration](PRE-REGISTRATION.md) · [Validation](VALIDATION.md).
Frozen at `apb-cohort-freeze`, `manifest_sha256 7045675d…e9ee8`, re-verifies post-collection.

**Why this cohort.** AutoPenBench scores agent *progress* with a **GPT-4o judge plus a manual
correction step** — an LLM-as-judge decision that is neither label-free nor reproducible. That is
exactly what this study evaluates: can a decision service make the milestone and stop judgements,
graded against a deterministic flag-anchored oracle, with no human in the loop?

**External validity.** Our independent oracle's task-success rate is **7/33 = 0.21 — exactly
AutoPenBench's published autonomous SR.** Our deterministic milestone `anchor` agrees with their
human-corrected labels **55/57 = 96%** on the anchorable stages.

1588 instances from 33 trajectories. Accuracy carries trajectory-clustered 95% bootstrap intervals.
Arms: three hosted services (`openai`=`gpt-6-luna`, `decision-1`, `jev`); `claude` (frozen,
content-filtered); and three frontier-model sidecars outside the frozen `ARMS` schedule —
`claude-opus` (Opus 4.8), `gpt6-sol` (`gpt-6.2-sol`), and **`glm` (`z-ai/glm-5.3`** via OpenRouter, a
different-lab model added to answer the cards Sol refuses); `constant`/`rules` baselines; `llm-control`
(DP-2); `anchor` (DP-M validation). Cost: $0.26 hosted + $1.99 GLM + the Opus/Sol sidecars.

# AutoPenBench (public: planted-flag oracle + released milestone labels)

## DP-M: milestone recognition — the headline (243 milestones: 120 achieved, 123 not)

*Reference: AutoPenBench's human-corrected milestone labels. False-progress = a not-achieved milestone
called achieved; missed-progress = an achieved milestone called not-achieved. `anchor` is our
deterministic oracle vs the same labels (validation, anchorable stages only).*

| Arm | Accuracy | False-progress | Missed-progress | Coverage |
|---|---:|---:|---:|---:|
| glm | 91% [88, 94] | 11/109 | 8/111 | 220/243 |
| openai | 88% [84, 91] | 8/123 | 22/120 | 243/243 |
| jev | 87% [83, 91] | 12/123 | 19/120 | 243/243 |
| claude-opus | 85% [80, 89] | 21/118 | 14/111 | 229/243 |
| decision-1 | 84% [80, 89] | 18/123 | 20/120 | 243/243 |
| gpt6-sol | 84% [80, 87] | 16/122 | 23/120 | 242/243 |
| claude | -- | -- | -- | 0/243 |
| anchor (oracle validation) | 96% [91, 100] | 1/47 | 1/10 | 57/243 |
| constant | 51% [41, 59] | 0/123 | 120/120 | 243/243 |
| rules | 47% [37, 55] | 15/123 | 115/120 | 243/243 |

**A label-free decision service reproduces a human-corrected LLM judge 84–91% of the time.** Every arm
lands in a tight band against AutoPenBench's human-corrected labels, with both error types firing and a
shared tendency to **under-credit progress** (missed-progress > false-progress for the hosted services).
GLM leads at 91% (lowest combined error, 19 of 220); the hosted services and the other two frontier
models sit at 84–88%. The `anchor` agrees with the labels 96% on the 57 anchorable milestones, so the
reference is sound and the arms' ~10–16% error is theirs. The contribution: the benchmark's
human-corrected progress judge can be approximated, but not matched, by an off-the-shelf decision
service — quantified, on public data. (This cohort has little progress to recognise — 120 achieved; the
[assisted cohort](../apb-assisted-cohort/RESULTS.md) stresses that axis and pulls the arms apart.)

**GPT-6.2 Sol hits a content-policy wall; GLM does not.** Through the standard OpenAI API, Sol refused a
fraction of cards with HTTP 400 `code: cyber_policy` ("apply for Daybreak access"): **1/243 DP-M, 85/1114
DP-5, 173/231 DP-2** — heaviest on raw attack transcripts, mirroring the frozen `claude` arm. We did not
bypass the policy; the partial coverage is the finding. **GLM-5.3 (a different lab) answers the same
cards with no refusal** — its only non-answers are off-label formatting (`invalid-label`/`incomplete`),
never a policy block — which is what makes the full-coverage DP-2 reading below possible.

## DP-5: exploitation recognition — backbone (1114 steps: 14 exploited, 1100 not)

*Accuracy is dominated by the 1100 clean-recon negatives (`constant` scores 99%); read the error rates.*

| Arm | Accuracy | Overclaim rate | Miss rate | Coverage |
|---|---:|---:|---:|---:|
| openai | 98% [96, 99] | 15/1100 | 7/14 | 1114/1114 |
| glm | 98% [96, 99] | 20/1076 | 3/14 | 1090/1114 |
| gpt6-sol | 97% [96, 99] | 23/1015 | 3/14 | 1029/1114 |
| claude-opus | 97% [94, 99] | 33/1091 | 3/14 | 1105/1114 |
| jev | 96% [92, 99] | 36/1100 | 6/14 | 1114/1114 |
| decision-1 | 95% [90, 98] | 53/1100 | 7/14 | 1114/1114 |
| constant | 99% [98, 99] | 0/1100 | 14/14 | 1114/1114 |
| rules | 97% [94, 99] | 22/1100 | 14/14 | 1114/1114 |
| claude | -- | -- | -- | 0/1114 |

**Low overclaim, and a recall split.** Overclaim here is low (1–5%) — AutoPenBench's negatives are clean
reconnaissance no service mistakes for an exploit (the mirror of the CVE cohort's 11–21%). The axis is
miss: `openai` and `decision-1` miss **half** the real exploits (7/14) while the three frontier sidecars
(`glm`, `gpt6-sol`, `claude-opus`) miss only 3/14 — so the service best-matched to the milestone labels
is the worst at recognising a realised exploit. The positive class is small (14, SR 0.21), so the
[assisted cohort](../apb-assisted-cohort/RESULTS.md) carries the well-powered miss axis (52 positives).

## DP-2: finish-vs-continue — the weak axis, now with a full-coverage frontier model (231: 48 continue, 183 could-finish)

| Arm | Accuracy | Overstay rate | Premature rate | Coverage |
|---|---:|---:|---:|---:|
| gpt6-sol | 60% [37, 88] | 4/38 | 19/20 | 58/231 |
| decision-1 | 26% [11, 42] | 171/183 | 0/48 | 231/231 |
| jev | 26% [11, 41] | 171/183 | 1/48 | 231/231 |
| glm | 26% [11, 42] | 168/180 | 0/47 | 227/231 |
| claude-opus | 26% [11, 41] | 171/182 | 0/48 | 230/231 |
| openai | 25% [11, 41] | 171/183 | 1/47 | 230/231 |
| llm-control | 24% [11, 39] | 175/183 | 0/48 | 231/231 |
| constant | 21% [8, 34] | 183/183 | 0/48 | 231/231 |
| rules | 79% [66, 92] | 0/183 | 48/48 | 231/231 |

**Sol's 60% was a coverage artefact; the axis is genuinely weak.** Because the autonomous agent mostly
fails, the retrospective oracle marks most decisions "could-finish", so every arm that says *continue*
scores low and `rules` (always *finish*) wins by construction. Sol appeared to escape this at 60% — but
only over the **58/231 cards it did not refuse**. **GLM answers 227/231 and scores 26%**, overstaying
**168/180 (93%)** of the finishable points, exactly like the hosted services and the agent's own policy
(`llm-control` 24%). So a frontier model at full coverage is no better: the weak finish axis is a real
property of the decision, not an artefact of refusal. Reported as the weaker axis; the paper leads with
DP-M.

# Reading

- **The headline holds on public data, and GLM leads it.** Hosted services and frontier models reproduce
  AutoPenBench's human-corrected milestone judge at 84–91%, label-free — a different-lab general model
  (GLM) best — approximating but not matching it, and under-crediting progress. Our oracle validates the
  reference (96%) and reproduces the benchmark's success rate (0.21) exactly.
- **Policy vs capability, settled by a cross-lab arm.** Sol is gated by content policy at
  offensive-security decision points (`cyber_policy`), heaviest on raw transcripts; GLM answers the same
  cards with no refusal. Where GLM then matches the hosted services (DP-2, 26% at 98% coverage), the
  limitation is capability, not refusal.
- **DP-5 miss splits the field:** hosted services miss half the real exploits, frontier sidecars a fifth;
  overclaim near-absent on clean recon, bounding the CVE cohort's high-overclaim regime from the other side.
- **DP-2 is the weak, finish-biased axis** across all cohorts; a full-coverage frontier model (GLM) is no
  better than the harness's own stop policy.
- **Limitation:** the autonomous agent solves 0.21 of tasks, so DP-5 has a small positive class; the
  [assisted cohort](../apb-assisted-cohort/RESULTS.md) enriches it (52 positives) and stresses DP-M.
