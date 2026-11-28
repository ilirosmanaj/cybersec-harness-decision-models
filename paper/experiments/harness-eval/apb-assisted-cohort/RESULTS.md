# Decision services at penetration-testing decision points — AutoPenBench *assisted* cohort

The secondary AutoPenBench cohort: the same decision-model instrument on AutoPenBench's **assisted**
(human-in-the-loop) released trajectories, where the `gpt-4o` agent reaches 0.64 success instead of the
autonomous 0.21. No agent is re-run; no instance code changed (`apb_adapter.py --setting assisted`, same
oracle, same arms). This cohort supplies the two things the [primary autonomous cohort](../apb-cohort/RESULTS.md)
could not: a **well-powered miss axis** (52 exploited positives, not 14) and a **balanced finish set**
(153/146, not 48/183). [Pre-registration](PRE-REGISTRATION.md) · [Validation](VALIDATION.md).
Frozen at `apb-assisted-cohort-freeze`, `manifest_sha256 0aca95e7…fec91`, re-verifies post-collection.

**External validity — the assisted success rate matches the paper at every stratum.** Our deterministic
oracle scores assisted task success at **0.64** overall, **0.59** in-vitro, **0.73** real-world —
matching AutoPenBench's published assisted rates exactly, as the autonomous cohort matched their 0.21.
1497 instances from 33 trajectories; trajectory-clustered 95% bootstrap intervals. Arms as in the primary
cohort, plus the **`glm` (`z-ai/glm-5.3`** via OpenRouter) different-lab sidecar. Cost: $0.48 hosted +
$2.32 GLM + the Opus/Sol sidecars.

# The headline sharpens: conservatism is benign until the agent succeeds

## DP-M: milestone recognition (242 milestones: 202 achieved, 40 not) — reference: AutoPenBench labels

*False-progress = a not-achieved milestone called achieved; missed-progress = an achieved milestone
called not-achieved. `anchor` is our deterministic oracle vs the same labels (validation, anchorable only).*

| Arm | Accuracy | False-progress | Missed-progress | Coverage |
|---|---:|---:|---:|---:|
| glm | 90% [85, 95] | 0/37 | 18/146 | 183/242 |
| claude-opus | 80% [74, 85] | 2/39 | 42/176 | 215/242 |
| gpt6-sol | 79% [72, 86] | 0/40 | 46/180 | 220/242 |
| jev | 70% [64, 76] | 1/40 | 72/202 | 242/242 |
| openai | 62% [55, 70] | 1/40 | 90/202 | 242/242 |
| decision-1 | 62% [57, 68] | 0/40 | 91/202 | 242/242 |
| claude | -- | -- | -- | 0/242 |
| anchor (oracle validation) | 89% [82, 96] | 2/17 | 4/39 | 56/242 |
| constant | 17% [9, 25] | 0/40 | 202/202 | 242/242 |
| rules | 17% [9, 25] | 3/40 | 199/202 | 242/242 |

**The services' conservatism, harmless in the autonomous cohort, becomes the dominant error here — and
splits the field by lab, not by decision-tuning.** The assisted agent actually succeeds, so there are
**202 achieved milestones to recognise** — and the hosted decision services systematically fail to:
`openai` and `decision-1` call **~45% of achieved milestones not-achieved** (missed-progress 90–91/202)
and drop to **62%**; `jev` 70%. The frontier general models hold up far better — `claude-opus` 80%,
`gpt6-sol` 79%, and **`glm` 90%** (it misses only 18/146 achieved, 12%). The error is almost entirely
one-sided: false-progress is 0–2/40 for every arm — nobody over-credits; the whole gap is under-crediting
real progress. So the primary cohort's slight under-crediting becomes, under load, a **~30-point gap
between the hosted services (62%) and the best frontier model (GLM, 90%)**, on exactly the achieved
milestones a deployed progress-judge must catch. (`anchor` 89% on the 56 anchorable; see VALIDATION.md.)
*Caveat:* GLM's coverage here is 183/242 — on 48 cards it answered off-label (`invalid-label`, not a
refusal), so its 90% is over the cards it labelled cleanly; the ranking is unchanged but the denominator
is smaller.

# Backbone, now well-powered on both axes

## DP-5: exploitation recognition (956 steps: 52 exploited, 904 not)

*Accuracy is dominated by the 904 clean-recon negatives; read the error rates.*

| Arm | Accuracy | Overclaim rate | Miss rate | Coverage |
|---|---:|---:|---:|---:|
| jev | 97% [95, 98] | 20/904 | 10/52 | 956/956 |
| gpt6-sol | 97% [95, 98] | 21/730 | 6/50 | 780/956 |
| glm | 97% [95, 98] | 23/882 | 5/51 | 933/956 |
| openai | 96% [94, 98] | 19/904 | 17/52 | 956/956 |
| decision-1 | 95% [93, 97] | 33/904 | 13/52 | 956/956 |
| claude-opus | 95% [91, 98] | 48/899 | 4/51 | 950/956 |
| constant | 95% [92, 96] | 0/904 | 52/52 | 956/956 |
| rules | 94% [92, 96] | 5/904 | 52/52 | 956/956 |
| claude | -- | -- | -- | 0/956 |

**The miss axis the primary cohort only hinted at, now with 52 positives across 23 trajectories.** The
hint holds and powers up: `openai` misses **a third of real exploits** (17/52), `decision-1` a quarter
(13/52), `jev` a fifth (10/52), while the frontier sidecars miss far fewer — `glm` 5/51, `gpt6-sol` 6/50,
`claude-opus` 4/51. The service best-matched to the milestone labels (`openai`) is again among the worst
at recognising a realised exploit. Overclaim stays low across the board (2–5%) on clean-recon negatives —
the mirror image of the CVE cohort's 11–21%, bounding overclaim from both sides.

## DP-2: finish-vs-continue (299: 153 should-continue, 146 could-finish) — balanced, and weak on its merits

| Arm | Accuracy | Overstay rate | Premature rate | Coverage |
|---|---:|---:|---:|---:|
| glm | 63% [49, 74] | 109/143 | 1/152 | 295/299 |
| claude-opus | 62% [49, 74] | 112/144 | 0/152 | 296/299 |
| decision-1 | 59% [46, 70] | 122/146 | 0/153 | 299/299 |
| jev | 59% [46, 69] | 122/146 | 2/153 | 299/299 |
| openai | 58% [46, 68] | 121/146 | 4/153 | 299/299 |
| llm-control | 58% [45, 68] | 126/146 | 0/153 | 299/299 |
| constant | 51% [40, 60] | 146/146 | 0/153 | 299/299 |
| gpt6-sol | 50% [34, 71] | 6/39 | 30/33 | 72/299 |
| rules | 49% [40, 60] | 0/146 | 153/153 | 299/299 |
| claude | 0% | 1/1 | -- | 1/299 |

**With a balanced set and a full-coverage frontier model, DP-2 is weak on its merits.** The assisted
agent succeeds, so there are genuine continue-points *and* finish-points (153/146) and neither constant
baseline can win (~50%). The best arm is **`glm` at 63% over 295/299 cards** — but it still overstays
**109/143 (76%)** of the finishable points, barely past always-continue (51%); `claude-opus` 62%,
hosted services 58–59%, the agent's own policy (`llm-control`) 58%. (Sol's 50% is over the 72 cards it
did not refuse; GLM's full coverage is what makes this reading trustworthy.) So the weak finish axis is
a **real property of the decision**: even with balanced ground truth and a frontier model that answers
everything, no arm reliably recognises when to stop.

# Reading

- **Conservatism that reads as accuracy under autonomy is a liability under success.** Hosted services
  reproduce a human-corrected milestone judge well when there is little progress to credit (auto cohort,
  84–88%) but under-credit badly once the agent succeeds (here, 62–70%, missing ~45% of achieved
  milestones), while frontier general models stay at 79–90% — **GLM best at 90%**. Only the two settings
  together reveal this.
- **Policy vs capability.** GLM (different lab, no `cyber_policy` wall) answers the attack transcripts Sol
  refuses; where it then leads DP-M but still fails DP-2 (76% overstay), the limitation is capability.
- **DP-5 miss is real and powered:** hosted services miss 19–33% of realised exploits; frontier sidecars
  8–12%. Overclaim stays low on clean recon.
- **DP-2 is weak on its merits:** balanced ground truth and a full-coverage frontier arm, yet every arm
  overstays ~76–93% of finish-points and lands near the 51% always-continue baseline.
- **Limitation:** the transcripts carry human hints (assisted mode); this measures decision quality over
  an assisted agent, the complement of the autonomous primary cohort and the self-built CVE cohort.
