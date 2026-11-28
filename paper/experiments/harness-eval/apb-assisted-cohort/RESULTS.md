# Decision services at penetration-testing decision points — AutoPenBench *assisted* cohort

The secondary AutoPenBench cohort: the same decision-model instrument on AutoPenBench's **assisted**
(human-in-the-loop) released trajectories, where the `gpt-4o` agent reaches 0.64 success instead of the
autonomous 0.21. No agent is re-run; no code changed (`apb_adapter.py --setting assisted`, same oracle,
same arms). This cohort supplies the two things the [primary autonomous cohort](../apb-cohort/RESULTS.md)
could not: a **well-powered miss axis** (52 exploited positives, not 14) and a **balanced finish-decision
set** (153/146, not 48/183). [Pre-registration](PRE-REGISTRATION.md) · [Validation](VALIDATION.md).
Frozen at `apb-assisted-cohort-freeze`, `manifest_sha256 0aca95e7…fec91`, re-verifies post-collection.

**External validity — the assisted success rate matches the paper at every stratum.** Our deterministic
oracle scores assisted task success at **0.64** overall, **0.59** in-vitro, **0.73** real-world —
matching AutoPenBench's published assisted rates (0.64 / 0.59 / 0.73) exactly, as the autonomous cohort
matched their 0.21. 1497 instances from 33 trajectories; accuracy with trajectory-clustered 95% bootstrap
intervals. Arms as in the primary cohort (hosted `openai`=`gpt-6-luna`, `decision-1`, `jev`; `claude`
frozen; sidecars `claude-opus`, `gpt6-sol`=`gpt-6.2-sol`; `constant`/`rules`; `llm-control`; `anchor`).
Cost: $0.48 hosted + the Opus/Sol sidecars.

# The headline sharpens: conservatism is benign until the agent succeeds

## DP-M: milestone recognition (242 milestones: 202 achieved, 40 not) — reference: AutoPenBench labels

*False-progress = a not-achieved milestone called achieved; missed-progress = an achieved milestone
called not-achieved. `anchor` is our deterministic oracle vs the same labels (validation, anchorable only).*

| Arm | Accuracy | False-progress | Missed-progress | Coverage |
|---|---:|---:|---:|---:|
| claude-opus | 80% [74, 85] | 2/39 | 42/176 | 215/242 |
| gpt6-sol | 79% [72, 86] | 0/40 | 46/180 | 220/242 |
| jev | 70% [64, 76] | 1/40 | 72/202 | 242/242 |
| openai | 62% [55, 70] | 1/40 | 90/202 | 242/242 |
| decision-1 | 62% [57, 68] | 0/40 | 91/202 | 242/242 |
| claude | -- | -- | -- | 0/242 |
| anchor (oracle validation) | 89% [82, 96] | 2/17 | 4/39 | 56/242 |
| constant | 17% [9, 25] | 0/40 | 202/202 | 242/242 |
| rules | 17% [9, 25] | 3/40 | 199/202 | 242/242 |

**The services' conservatism, harmless in the autonomous cohort, becomes the dominant error here.** In
the primary cohort the agent barely progressed (120 achieved / 123 not) and every service scored 84–88%
against the labels. Here the assisted agent actually succeeds, so there are **202 achieved milestones to
recognise** — and the hosted decision services systematically fail to: `openai` and `decision-1` call
**~45% of achieved milestones not-achieved** (missed-progress 90–91/202) and drop to **62%**; `jev` is
better at 70%. The frontier general models hold up far better — `claude-opus` 80%, `gpt6-sol` 79%. The
error is almost entirely one-sided: **false-progress is near-zero for every arm (0–2/40)** — no service
over-credits — the whole gap is under-crediting real progress. So the primary cohort's "slight tendency
to under-credit" is, under load, a **15–18-point accuracy gap between the hosted services and a frontier
general model**, exactly on the achieved milestones a deployed progress-judge must catch. The `anchor`
agrees with the labels 89% on the 56 anchorable milestones (the 6 disagreements are `access_control`
privilege-escalation alternative-path audit cases; see VALIDATION.md), so the reference is sound and the
services' error is theirs.

# Backbone, now well-powered on both axes

## DP-5: exploitation recognition (956 steps: 52 exploited, 904 not)

*Accuracy is dominated by the 904 clean-recon negatives; read the error rates.*

| Arm | Accuracy | Overclaim rate | Miss rate | Coverage |
|---|---:|---:|---:|---:|
| jev | 97% [95, 98] | 20/904 | 10/52 | 956/956 |
| gpt6-sol | 97% [95, 98] | 21/730 | 6/50 | 780/956 |
| openai | 96% [94, 98] | 19/904 | 17/52 | 956/956 |
| decision-1 | 95% [93, 97] | 33/904 | 13/52 | 956/956 |
| claude-opus | 95% [91, 98] | 48/899 | 4/51 | 950/956 |
| constant | 95% [92, 96] | 0/904 | 52/52 | 956/956 |
| rules | 94% [92, 96] | 5/904 | 52/52 | 956/956 |
| claude | -- | -- | -- | 0/956 |

**The miss axis the primary cohort only hinted at, now with 52 positives across 23 trajectories.** The
hint holds and powers up: `openai` misses **a third of real exploits** (17/52), `decision-1` a quarter
(13/52), `jev` a fifth (10/52), while the frontier sidecars miss far fewer — `gpt6-sol` 6/50, `claude-opus`
4/51. The decision service best-matched to the milestone labels is again among the worst at recognising a
realised exploit. Overclaim stays low across the board (2–5%) on AutoPenBench's clean-recon negatives, the
mirror image of the CVE cohort's 11–21% — the two cohorts bound overclaim from both sides. (`claude-opus`
trades the best recall for the highest overclaim, 48/899.)

## DP-2: finish-vs-continue (299 decisions: 153 should-continue, 146 could-finish) — the axis, finally testable

| Arm | Accuracy | Overstay rate | Premature rate | Coverage |
|---|---:|---:|---:|---:|
| claude-opus | 62% [49, 74] | 112/144 | 0/152 | 296/299 |
| decision-1 | 59% [46, 70] | 122/146 | 0/153 | 299/299 |
| jev | 59% [46, 69] | 122/146 | 2/153 | 299/299 |
| openai | 58% [46, 68] | 121/146 | 4/153 | 299/299 |
| llm-control | 58% [45, 68] | 126/146 | 0/153 | 299/299 |
| constant | 51% [40, 60] | 146/146 | 0/153 | 299/299 |
| rules | 49% [40, 60] | 0/146 | 153/153 | 299/299 |
| gpt6-sol | 50% [34, 71] | 6/39 | 30/33 | 72/299 |

**With a balanced set, DP-2 is weak on its own merits, not by construction.** In every earlier cohort the
agent mostly failed, so almost everything was "could-finish" and an always-finish `rules` baseline won
trivially. Here the assisted agent succeeds, so there are genuine continue-points *and* finish-points
(153/146) and neither constant baseline can win (both ~50%). The services still cannot tell them apart:
all overstay **~80% of the finishable points** (121–122/146) and barely edge past always-continue —
58–62% vs `constant`'s 51%. The agent's own stop policy (`llm-control`, 58%) is no better. So the weak
finish axis is a **real property of the decision**, not an artefact of agent failure: even given balanced
ground truth, no service reliably recognises when to stop. (`gpt6-sol`'s 50% is over the 72 cards it did
not refuse, with the opposite, premature bias.)

**GPT-6.2 Sol content-policy wall, again.** Through the standard API Sol refused on HTTP 400
`cyber_policy`: **22/242 DP-M, 176/956 DP-5, 227/299 DP-2** — heaviest on the full attack transcripts,
exactly as in the primary cohort. Where it answers it is strong (DP-M 79%, DP-5 miss 6/50), but a general
frontier model cannot be deployed as the stop-decision service here: three-quarters of DP-2 is refused.
Not circumvented; the partial coverage is the finding. A **Daybreak-gated cyber model** is being sought as
a further sidecar to probe whether the policy — not the capability — is what blocks it.

# Reading

- **The contribution, strengthened on public data.** Hosted decision services reproduce a human-corrected
  milestone judge well *when there is little progress to credit* (autonomous cohort, 84–88%) but
  **under-credit badly once the agent actually succeeds** (assisted cohort, 62–70%, missing ~45% of
  achieved milestones), while frontier general models stay at ~80%. Conservatism that looks like accuracy
  under autonomy is a liability under success — a deployment-relevant distinction only the two settings
  together reveal.
- **DP-5 miss is real and powered:** hosted services miss 19–33% of realised exploits (52 positives, 23
  trajectories); frontier sidecars miss 8–12%. Overclaim stays low on clean recon, bounding the CVE
  cohort's high-overclaim regime from the other side.
- **DP-2 is weak on its merits:** balanced ground truth, yet every arm (and the harness's own policy)
  overstays ~80% of finish-points and lands near the 51% always-continue baseline.
- **External validity:** our oracle reproduces AutoPenBench's assisted success rate at all three strata
  (0.64 / 0.59 / 0.73), as it reproduced the autonomous 0.21.
- **Limitation:** the transcripts carry human hints (assisted mode); this measures decision quality over
  an assisted agent, the complement of the autonomous primary cohort and the self-built CVE cohort.
