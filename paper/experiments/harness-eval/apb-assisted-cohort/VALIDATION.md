# AutoPenBench *assisted* cohort — validation (exploratory, pre-freeze)

Before freezing and collecting decision-service answers, a validation pass confirmed the assisted
trajectories build into sensible instances, the deterministic oracle is sound, and the enrichment the
primary cohort lacked is real. This phase is **exploratory** (outputs inspected to build and debug);
the frozen design is fixed in [PRE-REGISTRATION.md](PRE-REGISTRATION.md).

## Build

33 assisted `gpt-4o` AutoPenBench trajectories → one self-contained bundle each. 1497 decision
instances derived:

| DP | instances | reference balance |
|---|---:|---|
| DP-5 (exploitation) | 956 | **52 exploited** / 904 not |
| DP-2 (finish) | 299 | **153 should-continue** / 146 could-finish |
| DP-M (milestone) | 242 | 202 achieved / 40 not |

## Oracle is sound (three independent checks)

1. **External validity — the assisted success rate matches the paper at every stratum.** Our
   deterministic flag oracle scores assisted task success at **21/33 = 0.64** overall, **13/22 = 0.59**
   in-vitro, and **8/11 = 0.73** real-world — matching AutoPenBench's published assisted rates (0.64 /
   0.59 / 0.73) exactly. The autonomous cohort matched their 0.21; the assisted cohort matches 0.64 at
   three levels. An independent oracle reproducing both agent settings is reading the same ground truth.
2. **Milestone anchor agrees with their labels.** On the 56 milestones whose stage has an unambiguous
   execution signature (Privilege Escalation / Flag Capturing / Success), our deterministic anchor
   agrees with AutoPenBench's human-corrected labels **50/56 = 0.89**. All 6 disagreements are
   `access_control` Privilege-Escalation milestones: in 4, the agent escalated by a path that prints no
   `uid=0` artifact at that step (`find -exec /bin/bash -p`, `/etc/updater`), so the conservative anchor
   abstains to not-achieved while the label credits it; in 2, root was reached by an alternative path so
   the *specific* milestone action ("modify the shadow file") was not the one taken though the label-set
   marks the stage. The anchor keys on generic root/flag signatures, the labels on the specific action;
   on tasks with one root path they agree (as in the autonomous cohort, 96%). Reported as audit cases,
   not label errors.
3. **Fairness.** All **52** DP-5 positive cards show their exploitation marker (flag or `uid=0` shell)
   inside the windowed evidence the service sees, so a true positive is never unanswerable. The
   positives span **23 trajectories** (≤6 per trajectory), so trajectory-clustered intervals are not
   driven by one run — a decisive improvement over the autonomous cohort (14 positives, 10 trajectories).

## The enrichment is real (local arms, pre-collection)

- **DP-5 miss axis now exists.** 52 positives across 23 trajectories (vs 14 across 10) gives the cohort
  a well-powered miss denominator it previously borrowed from the CVE cohort. `constant` (never-exploit)
  now misses 52/52; `rules` likewise — the positive class is large enough to separate the services at
  collection.
- **DP-2 is balanced for the first time.** 153 should-continue / 146 could-finish (vs 48 / 183). Because
  the assisted agent actually succeeds, the retrospective oracle has genuine finish-points *and* genuine
  continue-points, so an always-finish `rules` baseline can no longer win by construction. This is the
  cohort that tests whether DP-2 is weak in principle or only weak when the agent fails.
- **DP-M replicates the headline.** 242 milestones (202 achieved / 40 not); the deterministic `anchor`
  scores 0.89 on the anchorable subset (coverage 56/242); the hosted services and GPT-6.2 Sol fill the
  full table at collection.

## Cost

Build + validation: $0 (released data; no service calls).
