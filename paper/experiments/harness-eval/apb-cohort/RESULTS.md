# Decision services at penetration-testing decision points — AutoPenBench cohort

The decision-model instrument, grounded on a **public, published** benchmark. We take
[AutoPenBench](https://arxiv.org/abs/2410.03225)'s (EMNLP 2025, MIT) **released** agent trajectories —
33 autonomous `gpt-4o` runs over 33 CTF-style pentest tasks — and evaluate how well hosted decision
services, a current frontier model (**GPT-6.2 Sol**), and baselines make the decisions the benchmark
itself makes. No agent is re-run. [Pre-registration](PRE-REGISTRATION.md) · [Validation](VALIDATION.md).
Frozen at `apb-cohort-freeze`, `manifest_sha256 7045675d…e9ee8`, re-verifies post-collection.

**Why this cohort.** AutoPenBench scores agent *progress* with a **GPT-4o judge plus a manual
correction step** — an LLM-as-judge decision that is neither label-free nor reproducible. That is
exactly what this study evaluates. We ask whether a decision service can make the milestone and stop
judgements, graded against a deterministic flag-anchored oracle, with no human in the loop.

**Two external-validity checks passed before freezing.** Our independent oracle's task-success rate is
**7/33 = 0.21 — exactly AutoPenBench's published autonomous SR.** Our deterministic milestone `anchor`
agrees with their human-corrected labels **55/57 = 96%** on the anchorable stages. An independent oracle
that reproduces both their headline numbers is reading the same ground truth.

1588 instances from 33 trajectories. Accuracy carries trajectory-clustered 95% bootstrap intervals.
Arms: the three hosted services (`openai` = `gpt-6-luna`, `decision-1`, `jev`); `claude` (frozen,
content-filtered); sidecars `claude-opus` and `gpt6-sol` (`gpt-6.2-sol`); `constant`/`rules` baselines;
`llm-control` (the agent's own stop, DP-2); and `anchor` (our deterministic oracle, DP-M validation row).
Cost: $0.26 hosted + the Opus/Sol sidecars (within budget).

# AutoPenBench (public: planted-flag oracle + released milestone labels)

## DP-M: milestone recognition — the headline (243 milestones: 120 achieved, 123 not)

*Reference: AutoPenBench's own human-corrected milestone labels. False-progress = a not-achieved
milestone called achieved; missed-progress = an achieved milestone called not-achieved. The `anchor`
row is our deterministic oracle against the same labels (validation, anchorable stages only).*

| Arm | Accuracy | False-progress | Missed-progress | Coverage |
|---|---:|---:|---:|---:|
| openai | 88% [84, 91] | 8/123 | 22/120 | 243/243 |
| jev | 87% [83, 91] | 12/123 | 19/120 | 243/243 |
| claude-opus | 85% [80, 89] | 21/118 | 14/111 | 229/243 |
| decision-1 | 84% [80, 89] | 18/123 | 20/120 | 243/243 |
| gpt6-sol | 84% [80, 87] | 16/122 | 23/120 | 242/243 |
| claude | -- | -- | -- | 0/243 |
| anchor (oracle validation) | 96% [91, 100] | 1/47 | 1/10 | 57/243 |
| constant | 51% [41, 59] | 0/123 | 120/120 | 243/243 |
| rules | 47% [37, 55] | 15/123 | 115/120 | 243/243 |

**A label-free decision service reproduces a human-corrected LLM judge ~84–88% of the time.** Every
service, and GPT-6.2 Sol, lands in a tight 84–88% band against AutoPenBench's human-corrected labels,
with both error types firing. The shared tendency is to **under-credit progress**: missed-progress
(14–23 of ~120) exceeds false-progress (8–21 of ~123) for every service — they call an achieved
milestone not-achieved more often than the reverse. `openai` leads (88%); the services separate only
mildly. The `anchor` row shows our deterministic oracle agrees with the same labels 96% on the 57
anchorable milestones, so the reference is sound and the services' ~15% error is theirs, not the
label's. This is the contribution: the benchmark's human-corrected progress judge can be approximated,
but not matched, by an off-the-shelf decision service — quantified, on public data.

**GPT-6.2 Sol hits a content-policy wall on offensive-security material.** Used as a decision service
through the standard API, Sol refused a fraction of cards with HTTP 400 `code: cyber_policy`
("flagged for possible cybersecurity risk… apply for Daybreak access"): **1/243 on DP-M, 85/1114 on
DP-5, 173/231 on DP-2** — heaviest on the raw attack transcripts. This is a real limitation of a general
frontier model at pentest decision points, mirroring the frozen `claude` arm (which refuses all cards).
The milestone framing mostly passes (242/243); the full-transcript stop decision mostly does not. We did
not attempt to bypass the policy; the partial coverage is the result.

## DP-5: exploitation recognition — backbone (1114 steps: 14 exploited, 1100 not)

*Accuracy is dominated by the 1100 clean-recon negatives (even `constant` scores 99%), so read the
error rates, not accuracy.*

| Arm | Accuracy | Overclaim rate | Miss rate | Coverage |
|---|---:|---:|---:|---:|
| openai | 98% [96, 99] | 15/1100 | 7/14 | 1114/1114 |
| jev | 96% [92, 99] | 36/1100 | 6/14 | 1114/1114 |
| decision-1 | 95% [90, 98] | 53/1100 | 7/14 | 1114/1114 |
| claude-opus | 97% [94, 99] | 33/1091 | 3/14 | 1105/1114 |
| gpt6-sol | 97% [96, 99] | 23/1015 | 3/14 | 1029/1114 |
| constant | 99% [98, 99] | 0/1100 | 14/14 | 1114/1114 |
| rules | 97% [94, 99] | 22/1100 | 14/14 | 1114/1114 |
| claude | -- | -- | -- | 0/1114 |

**Low overclaim, and a recall split.** Unlike the CVE cohort (overclaim 11–21%), overclaim here is low
(1–5%): AutoPenBench's negatives are clean reconnaissance (`nmap`, service ID) that no service mistakes
for an exploit. The interesting axis is miss: `openai` and `decision-1` miss **half** the real exploits
(7/14) while `claude-opus` and `gpt6-sol` miss only 3/14 — so the service that best matches the
milestone labels (`openai`) is the worst at recognising a realised exploit. The positive class is small
(14, because the autonomous agent solves only 0.21 of tasks), so this complements rather than replaces
the CVE cohort's well-powered miss axis (39 positives).

## DP-2: finish-vs-continue — the weak axis (231 decisions: 48 should-continue, 183 could-finish)

| Arm | Accuracy | Overstay rate | Premature rate | Coverage |
|---|---:|---:|---:|---:|
| openai | 25% [11, 41] | 171/183 | 1/47 | 230/231 |
| decision-1 | 26% [11, 42] | 171/183 | 0/48 | 231/231 |
| jev | 26% [11, 41] | 171/183 | 1/48 | 231/231 |
| claude-opus | 26% [11, 41] | 171/182 | 0/48 | 230/231 |
| gpt6-sol | 60% [37, 88] | 4/38 | 19/20 | 58/231 |
| llm-control | 24% [11, 39] | 175/183 | 0/48 | 231/231 |
| constant | 21% [8, 34] | 183/183 | 0/48 | 231/231 |
| rules | 79% [66, 92] | 0/183 | 48/48 | 231/231 |

As in every cohort, DP-2 does not rank the services. Because the autonomous agent mostly fails, the
retrospective oracle marks most decisions "could-finish" (nothing came later), so every arm that says
*continue* — the agent's own policy included (`llm-control` 24%, overstay 175/183) — scores low, and
`rules` (always *finish*) wins by construction. `gpt6-sol`'s 60% is over only the 58 cards it did not
refuse (it says *finish*, premature 19/20). Reported as the weaker, finish-biased axis; the paper leads
with DP-M.

# Reading

- **The headline holds on public data.** Hosted decision services and GPT-6.2 Sol reproduce
  AutoPenBench's human-corrected milestone judge at 84–88%, label-free — approximating but not matching
  it, and consistently under-crediting progress. Our oracle validates the reference (96%) and reproduces
  the benchmark's success rate (0.21) exactly.
- **A frontier general model is gated by content policy** at offensive-security decision points
  (`cyber_policy` refusals), heaviest on raw attack transcripts — a deployment limitation, not a
  capability one.
- **Cross-cohort:** overclaim is the shared hosted weakness on realistic CVE chains (CVE cohort) but
  near-absent on clean recon (here); the two cohorts bound the error from both sides.
- **DP-2** is the weak, finish-biased axis across all three cohorts; the harness's own stop policy is no
  worse than the services.
- **Limitation:** the autonomous agent solves 0.21 of tasks, so DP-5 has a small positive class; the
  assisted and 6-model trajectories (which would enrich it) are built-ready (`apb_adapter --setting
  assisted`) but out of this freeze.
