# Experiment 007 — Corpus verification: APPSI-139 rejected as a reference class (2026-11-22)

The next study needs a corpus of complete policies at natural prevalence with per-policy
denominators. [APPSI-139](https://aclanthology.org/2026.acl-long.168/) (Zhu et al., ACL 2026) was
the candidate. This memo records the verification and the decision not to use it. Nothing was
collected against it and no request was issued.

## What the publication claims, and what checked out

Every descriptive claim verified against the released data. The corpus holds 30,877 sentences with
36,351 label applications across 14 labels, of which 1,069 carry `Data Security` (3.46%). The
policies were current as of October 2023 and drawn from the top-100 lists of Google Play and the App
Store. The repository states a CC BY 4.0 data licence in its README badge; it ships no data licence
file. The five annotators are described in the paper as "five experts, each holding a master's
degree with a legal background and possessing lawyer certification", which is a stronger panel than
either corpus already in use.

The guideline definition of the category, quoted in full from Appendix B, is:

> **Data Security**: How user information is protected and measures for handling data breaches.

That is the entire definition. It carries no examples, no exclusions and no decision rule. Its
neighbours are `Data Retention` ("How user information is stored, including the duration and
location of storage") and `Edit/Control` ("How users manage and handle their provided personal
data").

## Why it was rejected

**The labels are measurably inconsistent for this category.** Among sentences that appear more than
once in the corpus with identical normalised text, 144 groups received contradictory `Data Security`
labels. Those groups contain 357 sentences, and 160 of the corpus's 1,069 positives (15.0%) sit in
one. Because the test matches only exact repeats, 15.0% is a lower bound.

The clearest instance is the sentence "Your information is protected by physical, electronic, and
procedural safeguards to prevent unauthorized disclosure." It appears three times in the corpus,
character for character. Two occurrences carry `Data Security` and one carries no label at all. It
is a textbook statement of the quoted definition, so the disagreement is not an edge case.

**"No label" does not mean "judged negative".** 12,528 sentences (40.6%) carry no label at all, and
the release does not distinguish a sentence an annotator considered and rejected from one never
considered. The unlabelled occurrence quoted above is the demonstration: a reference class built by
treating unlabelled sentences as negatives would mark a service wrong for selecting a sentence that
the same corpus labels positive twice elsewhere. Of the 12,528 unlabelled sentences, 7,888 are
substantive prose rather than headings or fragments, and 240 of those contain a security term
(encrypt, secure, security, safeguard, breach, ssl, tls, firewall or confidential). For scale, that
term set appears in 46.3% of the labelled positives.

**There is no agreement evidence for this category.** Each expert was assigned one subtask, so the
data-practice labels are single-annotator. The sole reported figure, Cohen's kappa of 0.892, is a
preliminary analysis of five documents and is stated to cover Special Marking, Importance, Risk and
Sensitivity — not the data-practice categories. Ambiguity handling is described only as resolution
"through discussion, with final adjudication by senior reviewers", with no record of how often that
occurred.

**Per-policy denominators are not recoverable.** The release carries no document identifier. Runs of
consecutive annotation ids in published file order yield 141 blocks against the stated 139 policies,
and sorting by id instead merges distinct policies into 41 blocks of up to 5,050 sentences. A study
whose unit is the policy cannot take its denominator from a proxy that disagrees with the
publication's own count and cannot be adjudicated from the data.

The first three findings are disqualifying together rather than separately. The planned headline
metric is false selections per policy, read as wasted reviewer effort. At a measured lower bound of
15.0% label inconsistency, concentrated in exactly the borderline region where the services differ,
a reported false selection cannot be attributed to the service rather than to the corpus. Worse, the
bias has a direction: under-labelling inflates the apparent error of whichever service selects more,
which would reward abstention. [The operating-point analysis](operating-points/RESULTS.md) has
already shown that one service wins a band of the cost axis precisely because its invalid labels act
as abstentions, so this corpus would confirm that result for the wrong reason.

## Reproduction

```sh
curl -L -o repo.zip https://github.com/EnlightenedAI/APPSI-139/archive/refs/heads/main.zip
unzip -q repo.zip
python3 -I code/verify_appsi139.py APPSI-139-main/APPSI_139_Corpus/Dataset/Annotation/annotation.json --examples 10
```

`code/verify_appsi139.py` gates on SHA-256 `c38dbe2f470c241f835cc28ba9ba2c678b4f79041ea096ac9a850e994a1083e8`
for `annotation.json` and prints every count quoted above. The repository default branch is mutable,
so a future snapshot may not match the gate.

## Decision

APPSI-139 is not used as a reference class. The natural-prevalence study instead extends the OPP-115
cohort already registered in this repository, which supplies three independent annotators per
segment, an explicit per-policy identity and a published majority rule. Of 3,480 eligible segments
across all 115 policies, 197 are majority-positive, a natural prevalence of 5.66%; 392 were drawn
for the balanced transfer study and 3,088 have never been scored. Twenty-one of the 115 policies
contain no majority-positive segment at all. The design and its prospective status are recorded in
that study's own `DESIGN.md` before collection.

APPSI-139 remains usable for a measurement that needs no reference class. Passages surfaced per
policy is reviewer workload and is defined without labels, so the corpus could still support an
external-validity probe on 2023 application policies. That is recorded as an option, not a
commitment.
