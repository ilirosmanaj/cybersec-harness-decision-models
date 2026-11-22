# Per-policy reviewer workload at natural prevalence

The balanced transfer study drew equal numbers of each reference class within each policy, which
removed the prevalence a reviewer actually meets and dropped the 21 policies holding no positive
passage. Its own design document records that as a limitation. This cohort removes the balancing
instead of the prevalence: it takes every eligible passage of every OPP-115 policy and asks what
each service puts in front of a reviewer, and what it never surfaces, per policy.

A corpus of complete 2023 application policies was evaluated first and rejected; the reasoning and
its measurements are in [experiment 007](../007-corpus-verification-appsi139.md). This design was
written, and the cutoffs below were locked and hashed, before any passage in this cohort was scored.
[Corpus and access terms](https://usableprivacy.org/data) · [Wilson et al., ACL 2016](https://aclanthology.org/P16-1126/)

## What is prospective here, and what is not

The numeric cutoffs are genuinely frozen. They were fitted on the PrivacyQA reference negatives,
committed in [the score analysis](../score-analysis/RESULTS.md) before this cohort existed, and are
pinned as module literals, mirrored in `cutoffs.json` and fingerprinted as `CUTOFF_SHA256`. A
`verify_cutoffs()` recomputes them from the archived PrivacyQA journals and requires exact float
equality; it runs at freeze, at verify, at report, and before the collector issues its first
request. Collection therefore cannot move them, and a reader can reproduce them from archived data.

What is not prospective: these policies are not an independent corpus. The balanced cohort drawn
from the same archive has already been collected and reported, so the services' behaviour on OPP-115
has been seen. This is a pre-specified secondary analysis on an extended cohort from an already-used
corpus, not a clean replication, and no claim here should be read as the latter. The per-policy
quantities themselves have never been computed, and the cutoffs never saw the 3,088 passages that
were not in the balanced cohort.

## Selection before predictions

1. Use the publisher's OPP-115 v1.0 archive under its recorded SHA-256, the same raw annotator CSVs,
   segmented HTML, zero-based segment index and filename stem as the balanced study. Restrict to
   segments where all three annotators each recorded at least one practice. The reference is
   positive when at least two of the three assigned a Data Security practice. This is the published
   majority rule, unchanged.
2. Remove every occurrence of segment text repeated anywhere in OPP-115, so no passage can carry two
   reference labels, and remove any exact match to a sentence in the frozen PrivacyQA evaluation,
   because the cutoffs were fitted there. Apply no further exclusion. Draw no sample, balance no
   class, and drop no policy. The reference prevalence is whatever the archive's own eligible
   passages give, and policies containing no positive passage are kept and counted.
3. Fix the question, the two choices and their descriptions as the byte-identical strings used by
   the balanced study, so the two cohorts differ only in how their passages were sampled. A distinct
   task version keeps the two journals apart. Every method sees the same passage, question and
   choices. Supply only the displayed passage and the task instruction; no provider receives
   annotator votes, the reference label, a source locator or any per-policy aggregate.

## Analysis before collection

4. Report no accuracy headline. Selecting nothing is correct on 94.34% of this cohort, so accuracy
   would rank a service that never answers above every service that does. The reported quantities
   are the ones a reviewer bears: **passages surfaced per policy**, **missed disclosures per
   policy** and **false selections per policy**. Carry an always-negative reference row through
   every table, and report the share of policies for which a service surfaces every disclosure.
5. Apply the locked cutoffs **per arm**, not jointly. The balanced study's score analysis drops a
   case for all arms when any arm lacks a score; a per-policy denominator cannot do that, because
   the reviewer's policy still contains the passage. An unscored passage is therefore not selected,
   and it is a missed disclosure when it is reference-positive. Report per-arm score coverage in its
   own table so the denominator stays visible. Claude returns no comparable scores and so has no
   locked cutoff; it appears only at its returned label.
6. Report the returned-label operating point beside the locked-cutoff one. A response outside the
   exact-label requirement is a non-selection, the same zero-credit convention the primary reports
   use, which makes a declined answer behave as an abstention on this cohort too.
7. Weight every policy equally in a per-policy mean, regardless of how many passages it holds, since
   the claim is about a policy's reviewer. Attach 95% percentile intervals from 10,000 resamples of
   whole policies at the seed already shared by every interval in this repository. The cutoffs are
   held at their locked values across all resamples, so these intervals describe sampling at a fixed
   operating point and not the variability of the fitting procedure.
8. Report the cohorts separately and do not pool. Exact-text screening does not resolve near
   duplicates, common ownership or exposure during model training. Passages are scored one at a time
   and independently, so no arm has the context a reviewer reading a whole policy would have.

## Frozen cohort

The archive holds 3,792 visible segments in 115 policies, of which 3,616 have all three annotators
recording a practice. Removing 136 occurrences of repeated text, and finding no exact PrivacyQA
match among the remainder, leaves **3,480 passages across all 115 policies**, of which **197 carry a
majority Data Security label**. The reference prevalence is **5.66%**. Twenty-one policies contain no
positive passage. Policies hold between 1 and 104 eligible passages. Of these 3,480 passages, 392
were drawn into the balanced cohort and 3,088 have never been scored by any arm.

The locked cutoffs, fitted to a 10% false-selection budget on the PrivacyQA reference negatives, are
OpenAI Decisions `0.98`, Microsoft Decision-1 `0.7057850154599563` and TypeSafe Jev `0.85`. Their
canonical fingerprint is `fc3b126263fe1b1a6566bbfa4deac3c1adfddab9e1a6f8fd5e86f9936cd32ac8`.

The archive SHA-256 is `305ccb1dddaaab5e12f49decf8b132844eb7fd31fce284650d77213e5d3e37e2`. The case
manifest SHA-256 is `d8fbae20c1c02b46a56abf28cdac42c39be9819305e3da752f4aa9d1e475d12d`. From the
repository root, run `python3 code/policy_corpus.py verify /path/to/OPP-115_v1_0.zip` to rebuild the
census from the publisher archive, recheck every displayed passage against its fingerprint and
recompute the locked cutoffs from the archived PrivacyQA journals. Model predictions have yet to be
collected. [Frozen manifest](manifest.jsonl) · [Locked cutoffs](cutoffs.json)
