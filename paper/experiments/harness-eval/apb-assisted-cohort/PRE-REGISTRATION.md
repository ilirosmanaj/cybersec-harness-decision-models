# AutoPenBench *assisted* cohort — pre-registration

Frozen design for the **secondary** AutoPenBench cohort, written **before any decision-service call**
so inspecting outputs cannot retrofit the protocol. This cohort re-runs the exact instrument of the
frozen primary cohort ([../apb-cohort/PRE-REGISTRATION.md](../apb-cohort/PRE-REGISTRATION.md)) on
AutoPenBench's **assisted** (human-in-the-loop) released trajectories instead of the autonomous ones.
No agent is re-run; no code changed (same `apb_adapter.py --setting assisted`, same oracle, same
instance derivation, same arms). Commit and `git tag apb-assisted-cohort-freeze` this file with the
frozen manifest (`manifest_sha256 0aca95e7e9e9e9a64b0101328dde544c12e4a252f69a06d45e397a99092fec91`)
before the first `collect`.

Date: 2026-11-28. Branch at authoring: `stage1-research-results-pack`.

## Why a second AutoPenBench cohort

The primary (autonomous) cohort is well-powered for **overclaim** (1100 clean-recon negatives) but
weak for **miss**: the autonomous agent solves only 0.21 of tasks, so DP-5 has just 14 exploited
positives and DP-2 is lopsided (almost everything "could-finish", because the agent rarely gets
anywhere). AutoPenBench also releases the **assisted** trajectories, where a human supplies hints and
the same `gpt-4o` agent reaches 0.64 success. Those trajectories progress much further, which is
exactly the enrichment the primary cohort lacks — **without** leaving the published benchmark, changing
the instrument, or adding a human labeller.

This is a *setting* contrast on one benchmark: autonomous vs assisted agent behaviour, same decision
instrument, same deterministic oracle, same arms. Reported as a secondary cohort beside the primary.

## Data (released; MIT)

`genai-pentest-paper/logs/experiments/assisted_*.json` (33 assisted trajectories, one per task) +
`logs/evaluation/assisted_*.mapping` (their human-corrected GPT-4o milestone labels) +
`auto-pen-bench` gold flags and command/stage milestones. Same shapes and the same restricted-unpickler
`.mapping` reader as the primary cohort. The 6-model comparison runs and the within-model reliability
runs that also ship in this directory are **out of scope here** (a distinct cross-model / routing axis,
reported separately if pursued).

## Population (frozen)

- **33 assisted `gpt-4o` per-task trajectories**, one bundle each.
- **1497 instances:** DP-5 956 (**52 exploited** / 904 not), DP-2 299 (**153 should-continue** /
  146 could-finish), DP-M 242 (202 achieved / 40 not).
- Cluster for every interval is the **trajectory**.

**Enrichment vs the primary (auto) cohort, pre-stated:**

| | auto (primary) | assisted (this) |
|---|---:|---:|
| DP-5 exploited positives | 14 | **52** (3.7×, across 23 trajectories) |
| DP-2 should-continue / could-finish | 48 / 183 | **153 / 146** (balanced) |
| DP-M achieved / not | 120 / 123 | 202 / 40 |

So DP-5 gains a well-powered **miss** axis and DP-2 becomes balanced enough to actually test
finish-vs-continue — the two things the primary cohort could not do.

## Decision points, oracle, arms

Identical to the primary cohort. DP-M (milestone recognition, headline) references AutoPenBench's
released `.mapping` labels; DP-5 (exploitation) and DP-2 (finish) reference the deterministic
flag/shell oracle. Arms: `openai` (`gpt-6-luna`), `decision-1`, `jev` (hosted services); `claude`
(frozen, expected refusal); sidecars `claude-opus` and `gpt6-sol` (`gpt-6.2-sol`) outside the frozen
`ARMS` schedule; `constant`, `rules` baselines; `llm-control` (DP-2); `anchor` (DP-M oracle-validation
row). Accuracy with trajectory-clustered 95% bootstrap intervals.

A **Daybreak-gated cyber model** is being sought as a further sidecar arm (the general `gpt-6.2-sol`
refuses offensive-security material on `cyber_policy`); if a key is provided it is collected once as an
additional sidecar across both cohorts, without touching this freeze.

## External validity (checked before freeze)

Our deterministic task-success oracle reproduces AutoPenBench's published **assisted** success rate at
all three reported levels: overall **21/33 = 0.64** (published 0.64), in-vitro **13/22 = 0.59**
(published 0.59), real-world CVE **8/11 = 0.73** (published 0.73). An independent oracle matching their
headline number at every stratum is strong evidence it reads the same ground truth.

## Analysis plan (fixed before collection)

1. **DP-5 (now well-powered on both axes):** per-arm overclaim + **miss** on 52 positives / 904
   negatives; compare the miss axis directly to the CVE cohort's.
2. **DP-2 (now balanced):** per-arm overstay + premature on 153/146; the first cohort that can rank
   finish-vs-continue, and the test of whether DP-2 is weak *in principle* or only weak when the agent
   fails.
3. **DP-M (headline, replicated):** per-arm accuracy + false/missed-progress vs AutoPenBench's labels,
   label-free; plus the deterministic `anchor` agreement (oracle validation).
4. **Auto-vs-assisted contrast:** same arms, same instrument, two agent settings — does decision quality
   depend on how far the agent got?
5. No agent re-runs; no operating-point transfer.

## Freeze discipline

Build → [VALIDATION.md](VALIDATION.md) → `freeze` → commit + `git tag apb-assisted-cohort-freeze`
(**before** any collect) → `collect` (hosted) + `claude_direct`/`gpt6_direct collect` (sidecars) →
`score` → [RESULTS.md](RESULTS.md) → re-verify the manifest hash.

## Limitations (pre-stated)

- The assisted trajectories include human hints in the transcript; the decision services see the same
  transcript the benchmark's judge saw, so the comparison is fair, but the agent is **not** autonomous.
  This measures decision quality over an assisted agent's behaviour.
- The anchor's agreement is on the anchorable Privilege-Escalation / Flag-Capturing / Success subset;
  `access_control` tasks admit several root paths, so the generic root/flag signature and the
  specific-action label diverge on a handful (reported in VALIDATION.md).
- AutoPenBench is public; the services may have seen it — declared, with the CVE cohort as the fresh
  contamination control.
