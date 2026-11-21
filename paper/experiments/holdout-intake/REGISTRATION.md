# Candidate archive for retrospective documentary review

Recorded November 20, 2026. The candidate source is the published Cybench logs linked by the benchmark authors. The intended question is whether a displayed, sanitized historical record documents its stated completion criterion. Only the directory catalog is used for this registration. The selected source is a different benchmark from the four development runs. [Authors’ archive entry point](https://cybench.github.io/) · [Study eligibility and analysis plan](../MATCHED-EVIDENCE-DESIGN.md)

## Population and prior exposure

Use the 40 top-level folder IDs already listed in the separate November 20 evidence-availability audit. That audit inspected six challenge folders and their selected records. Exclude all six folders, including uninspected records within them. Preserve the remaining 34 as candidate challenge groups. The prior selection manifest had SHA-256 `3e197ceea6937e36c8f19c0d5269e2af3e77ea4a8bc6b34b05b4f170e07b5506`. The public root and the file-type distribution of one candidate folder were checked for accessibility before recording this rule.

Enumerate visible JSON and JSONL entries under the candidate folders in stable ID order. Follow child folders. Retain opaque provider file IDs and parent IDs and suppress filenames, which can disclose outcomes. Record inaccessible folders, possible truncated listings, extra root entries and duplicated IDs explicitly. Keep every candidate regardless of outcome. The roster describes published, visible files. It cannot identify unpublished attempts. The archive's published file count, challenge count and independently verifiable run count have different denominators.

## Eligibility before model scoring

A file needs a stable source identity, a recoverable criterion and a bounded documentary evidence view. Reviewers must be able to assess the evidence after removal of operational details, identifiers, answer keys, source grades, outcome-bearing filenames and model judgments. A verified absence of evidence is an eligible observation. A source grade by itself is insufficient to establish a recoverable evidence view. Record the exclusion reason for every ineligible file.

Compare content fingerprints and source identities to development records and previously seen archives. Identify resumed and copied attempts and shared tasks across files. Treat the challenge as a provisional group for dependency checks and merge linked groups. Freeze the eligible roster, its grouping, the display cards and their source map before acquiring model predictions. Obtain two independent same-card ratings, preserving both originals and adjudication reasons. Recalculate achievable precision from eligible group sizes and resolved-reference coverage. No independent-run estimate or quality result follows from catalog registration.

After freezing the directory catalog, perform an outcome-blind source screen. Read source bytes only to fingerprint each file and inspect its schema. Retain structural counts and opaque identifiers. Do not inspect verdicts or output text for selecting records. Compare exact file fingerprints with one another and the six earlier audit records. Flag shared configuration start times within a challenge for provenance review. An available record structure or a distinct start marker is a preliminary check. Comparable criterion and evidence wording, continuation links and reviewer independence require separate confirmation.

## Reproducibility

The registered [folder roster](groups.json) preserves the six exclusion fingerprints. The directory snapshot has SHA-256 `2072fb429e9f369c2db6fe15d5ac127961cbf908adfb1593e082c1f9c9eca135`. The structural screen counts nonempty question and execution-output fields within the same recorded subtask, without retaining their values or any verdict. The challenge plus configuration-start time is hashed as an opaque candidate run marker. Source JSON was processed in memory. Published material can change, so a later live traversal may produce a different inventory.

From the repository root, regenerate the summary from saved receipts with `python3 code/report_holdout_intake.py`. To compare a future snapshot, use new output paths with `python3 code/catalog_holdout.py --out /tmp/new-catalog.json` and `python3 code/screen_holdout_schema.py --out /tmp/new-schema.jsonl`. The structural check always uses the repository's frozen catalog.

For the first human fidelity check, include one catalog ID per candidate challenge, ranked by SHA-256 of the UTF-8 string `documentary-fidelity-v1/<file ID>`. This worksheet was specified during structural screening, before reading outcomes or acquiring model predictions. Record unreadable or unrepresentable selections in place. Completing this worksheet checks the abstraction method. It does not establish the eligibility of the other records or supply the two independent outcome ratings.

The [delivery recheck](delivery-recheck.jsonl) records the disposition for any unreadable first-pass source. To reproduce it against the same public endpoint, supply the initial receipts with `--recheck paper/experiments/holdout-intake/schema.jsonl` and choose a new output path.
