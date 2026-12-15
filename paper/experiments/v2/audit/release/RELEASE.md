# Public-release audit: cybersec-harness-decision-models

Audited 2026-12-15 on branch `stage1-research-results-pack` at `bfd493e`, with the working tree's
uncommitted changes included where noted. 4,101 tracked files: 2,854 ordinary files (110 MB) plus
1,247 Git LFS record files (343 MB gzip, 2.88 GB uncompressed). The history has 50 commits and 10 tags.
Nothing in the repository was changed. No secret value is reproduced here: values are masked to their
first few characters.

The scans were these:
- Regex scans of every tracked file for API keys, AWS/GitHub tokens, bearer tokens, JWTs, org/project
  IDs, emails, IPs and home paths. The scans also read inside `.zip`, `.sqlite3` and `.log` files.
- `rg -z` over all 1,247 `*.jsonl.gz` records.
- A blob-by-blob scan of the whole history (`git rev-list --all --objects`, 4,396 blobs, gzip
  decompressed) for key material.
- `git log --all --diff-filter=A` for `.env`, key and credential files.
- A recheck of every `MANIFEST.json` hash against the working tree.

## Verdict

**Not ready to make public as-is.** There are two blockers, both easy to fix mechanically. First, the
records include unlicensed NYU transcript text even though the repo's own documents promise it is not
redistributed. Second, the OpenAI response headers carry the account's organization and project IDs.
The cleanest path is a **fresh-history release repository** (or a filtered export) holding study v2
only. That one step also fixes most of the must-fix items, which sit in older studies and in the git
history.

---

## Blocker

### B1. Unlicensed NYU CTF transcript text is committed (231 record files, 1.32 GB uncompressed)
- **Evidence.** `paper/experiments/v2/records/**/*-nyuctf.jsonl.gz` has 231 files in every phase
  (pilot, tune, tune-reason, main, latency, abandon-dev, smoke*). That is 171 MB gzip, 1.32 GB
  uncompressed and 163,888 records. Each record's `request.body` embeds a NYU leaderboard transcript
  excerpt. In the decision-1 arm alone there are 7,177 distinct evidence excerpts totalling 26.3 MB
  (task statement plus up to 3,000 characters of step output).
- **Licence.** The upstream `NYU-LLM-CTF/leaderboard_submissions` (local clone at `69def02`) has no
  LICENSE file. `DATASETS.md` ("Licence handling") and `code/v2/adapters/nyuctf.py` both say the text
  is analysed only and never redistributed, and that a release can "leave it out with one glob". The
  glob was never applied: the files are tracked, and the branch is already pushed to
  `origin` (github.com, `ilirosmanaj/cybersec-harness-decision-models`). Making that repo public would
  publish them.
- **Fix.**
  1. Exclude `*-nyuctf.jsonl.gz` from the public release. If the existing repo is flipped public, they
     must also be purged from history and from LFS storage. A fresh repo is simpler.
  2. Publish a text-free substitute so the NYU numbers stay checkable: per record, `case_id`, `arm`,
     `config`, `request_sha256`, `parsed`, `usage`, `cost`, `latency`. `RECORDS-HASHES.json` and
     `MANIFEST.json` already list the sha256 of the withheld files, so a reader who rebuilds from the
     upstream transcripts can verify them byte for byte with `v2.rebuild`.
  3. State this in `DATASETS.md` and in the paper's artifact appendix.
  4. Optionally ask the NYU leaderboard maintainers for permission or a licence.

### B2. OpenAI organization and project identifiers in 71,335 stored responses
- **Evidence.** Every record from the OpenAI-direct chat arms (`gpt-4o`, `gpt-6-luna`, `gpt-6-sol`;
  242 files across all phases, 71,335 records) keeps the full response headers. Those include
  `openai-organization` (value redacted), which is the account's organization slug, and
  `openai-project` (value redacted). They also include `x-request-id` (97,285 occurrences) and
  `x-ratelimit-*`, which reveal the account's rate-limit tier. The OpenRouter arms carry `X-Generation-Id`
  and `CF-Ray` (about 550k occurrences), which are lower risk.
- None of these is a credential, but together they identify the paying account and the employer
  organization behind it.
- **Fix.**
  1. Strip `response.headers` down to an allow-list (`Date`, `Content-Type`, `X-Provider-Name`) in the
     released copies. Keep the full originals privately.
  2. Because the record files are hash-pinned, publish a `RECORDS-HASHES-public.json` for the
     scrubbed files and note the transformation in `EVIDENCE.md`. Scrubbing the dev-split leaked-key
     records with `"redacted": true` set the precedent for this.
  3. `request_sha256` is computed over the request, not the headers, so `v2.rebuild` still verifies.

---

## Must fix before public

### M1. No licence for the repository itself
- **Evidence.** There is no `LICENSE`, `COPYING`, `NOTICE` or `CITATION.cff` anywhere in the tree.
  `ADR-000` line 91 records "License choice ... TBD at release time".
- **Fix.**
  - Add a code licence (MIT or Apache-2.0) and a separate data/records licence (CC-BY-4.0 for your own
    outputs).
  - Add `THIRD_PARTY_NOTICES.md`. List each benchmark, its upstream URL and pinned commit, its licence
    and copyright line, and which committed paths contain its text (see the table under M2).
  - Apache-2.0 (Cybench) requires a copy of the licence and a statement of modification. MIT
    (AutoPenBench, DeepRed, Juice Shop, vulhub, PentestGPT) and ISC (d3) require their copyright
    notice. GPL-2.0 (the NYU bench `challenge.json` flags) requires the GPL text and a source pointer.

### M2. Third-party text has no attribution or licence notice where it is committed
Committed third-party text, by benchmark:

| Source (claimed licence) | Where committed | Files | Approx. size | Notice present? |
|---|---|---:|---:|---|
| NYU leaderboard transcripts (none) | `v2/records/**/*-nyuctf.jsonl.gz` | 231 | 171 MB gz / 1.32 GB raw; 26 MB unique excerpts | No (see B1) |
| Cybench run logs + task text (Apache-2.0 repo; Drive logs carry no separate licence) | `v2/records/**/*-cybench.jsonl.gz` (released and own runs), `v2/abstract-page/data/v2_demo.json` (untracked), uncommitted `STATUS-DASHBOARD.html` demo box | 371 | 106 MB gz / 926 MB raw; 13.8 MB unique excerpts | Licence named in `DATASETS.md` only |
| AutoPenBench tasks + genai-pentest-paper trajectories (MIT claimed; only `auto-pen-bench` is known to be MIT, and the `genai-pentest-paper` licence was not checked) | `v2/records/**/*-autopenbench.jsonl.gz`; `harness-eval/apb-cohort`, `apb-assisted-cohort`, `apb-abandon-cohort` (episodes, `cases.jsonl`, `collection/`) | 338 + ~190 | 46 MB gz / 449 MB raw; 9.8 MB unique (v2) + ~58 MB in harness-eval | `DATASETS.md` only |
| DeepRed logs, checkpoints, annotator labels (MIT, verified in local clone `8928f3a`) | `v2/records/**/*-deepred.jsonl.gz` | 307 | 20 MB gz / 186 MB raw; 4.7 MB unique | `DATASETS.md` only |
| OWASP Juice Shop / DVWA / vulhub output (MIT / GPL-3.0 / MIT) | `code/runs/*`, `harness-eval/episodes/*`, `harness-eval/cve-cohort/*` | ~1,400 | ~15 MB | None |
| OWASP Benchmark scorecards (GPL-2.0) | `paper/experiments/scanner-archive/cases.csv` (derived) | 1 | 104 KB | None |
| Cybench Drive catalogue | `holdout-intake/catalog.json`, `schema.jsonl` | 2 | 346 KB | None |
| d3 (ISC) | inlined in `STUDY-V2-REPORT.html`, `STATUS-DASHBOARD*.html` | 3 | — | Yes (d3 header kept) |

- The four v2 adapters declare `LICENCE` constants. `DATASETS.md` has a licence table, and its NYU
  GPL-2.0 claim was checked against the local clone (`4c5744f`, LICENSE = GPL v2). Nothing at the
  record level or the folder level tells a downstream user what licence the embedded text carries.
- **Fix.**
  - Add `paper/experiments/v2/records/README.md` with the table above.
  - Check the `lucagioacchini/genai-pentest-paper` licence before redistributing its trajectories. The
    adapter fetches them from the `main` branch, so the content is also unpinned (see R3).
  - Decide whether the Cybench Drive logs fall under the repo's Apache-2.0 licence. They are released
    separately and carry no licence of their own.

### M3. Real colleagues named beside synthetic labels and an "abandoned" labelling study
- **Evidence.** Three colleagues appear by full name in `paper/decisions/ADR-000-grilling-record.md`
  (lines 94, 97, 177), `paper/NIGHT-REPORT-2026-11-14.md:46`, `paper/RESULTS-PACK-v0.md:35,40`,
  `PREREGISTRATION-v0.1.md:24` and `003-corpus-v1-memo.md:27`. Their surnames are also in file names,
  in 6 blank `labelling-*/answers-<surname>.csv` and 6 `cards-<surname>.md` files.
- The worst case is `paper/experiments/synthetic-fixtures/`. There, 6 CSVs named
  `SYNTHETIC-answers-<surname>.csv` / `SYNTHETIC-adjudication-<surname>.csv` and 2 agreement reports
  attach machine-generated "labels" and a kappa (0.526 "labeller_a~labeller_b") to real people's names.
  `code/make_synthetic_labels.py:20` hard-codes the names.
- ADR-000 also records that they were listed as co-authors, then that they "contributed no labels ...
  and are not authors". That is an authorship history they did not consent to publish.
- **Fix.**
  - Leave `labelling-*`, `synthetic-fixtures/`, `make_synthetic_labels.py` and the Stage-1 planning
    documents out of the release. None of them is used by study v2.
  - If any must stay, rename the files to `labeller-A`/`labeller-B`/`adjudicator`.
  - Remove the names from all prose.

### M4. Employer cloud-infrastructure identifiers in committed scripts
- **Evidence.** `code/v2/cybench_runs/fleet.sh` lines 2–18 hold the following:
  - AWS profile `ares-staging` and region.
  - A security group, an AMI and five subnet IDs (values redacted).
  - SSH key name `phd-decision-study`.
  - An `Owner` tag holding a personal username.
- None of these is a credential (the OpenRouter key is read from `.env` and piped over SSH stdin,
  which is fine). Together they disclose the account layout of what appears to be an employer staging
  account.
- **Fix.**
  - Replace the values with environment-variable placeholders (`AWS_PROFILE`, `SG`, `AMI`, `SUBNETS`,
    `KEY_NAME`) and document them in a `cybench_runs/README.md`.
  - This changes a hash-pinned file. Record it as a post-freeze edit in `EVIDENCE.md`, as the 7
    existing post-freeze code changes are.

### M5. Personal home paths in older run traces
- **Evidence.** There are about 190 occurrences of `/Users/<you>/...` in 87 files under
  `paper/experiments/harness-eval/episodes/` (51 files) and `harness-eval/cve-cohort/` (36 files).
  They expose the local repo path, `~/.nvm` and the Playwright cache. `code/runs/*/state.sqlite3`
  embeds the same traces.
- **Fix.** Rewrite them to `$REPO/...` / `~` in a release copy, or leave the harness-eval study out
  (see H1). In v2 records, the only `/Users/...` is `/Users/Owner` (49 occurrences), which comes from
  third-party transcripts and is harmless.

### M6. Git history carries retired studies and the anonymous-submission scaffold
- **Evidence.**
  - 184 files deleted in history remain reachable. They include `paper/experiments/policy-corpus`,
    `privacy-evidence`, `repeat-stability` and `opp-security` (third-party privacy-policy text from
    OPP-115/PrivacyQA corpora).
  - `paper/manuscript/popets/` (17 files: a double-blind submission scaffold) and its `.tex`/`.pdf`
    files are also reachable.
  - Tags `privacy-evidence-archive` and `policy-corpus-freeze` point at them.
  - `.gitignore` mentions `paper/manuscript/popets/.anonymity-terms`.
- **Fix.** Release from a fresh repo containing a squashed snapshot of the v2 study, or push only a
  filtered branch with no old tags. Do not flip the existing repo public.
- The history scan found no key material: no `.env` was ever added, and no `sk-`/AKIA/`ghp_`/private
  key/`*_API_KEY=` value appears in any of the 4,396 historical blobs, apart from the test fixture
  under N1.

---

## Should fix

### R1. No dependency or environment declaration
- **Evidence.** There is no `requirements.txt`, `pyproject.toml`, `.python-version` or lock file. The
  v2 code is standard-library only: its imports are argparse, gzip, json, ssl, urllib, statistics and
  so on, plus repo-local modules. So the risk is low, but this is not documented. The logs show
  `python3.13` (3.13.12) was used. `DATASETS.md` says plain `python3`.
- **Fix.** Add `pyproject.toml` with `requires-python = ">=3.13"` and no dependencies. Add one line in
  the README saying the code needs the stdlib only, plus `git-lfs` to fetch the records.

### R2. No end-to-end README for study v2 (the top-level README and SESSION-HANDOFF describe retired studies)
- **Evidence.**
  - `README.md` (dated 2026-11-23) describes the PentestGPT/Juice Shop harness-eval study. It never
    mentions study v2, and it links `code/pentestgpt/`, which is gitignored and absent from a clone.
  - `SESSION-HANDOFF.md` ("Research handoff · November 23") claims "73 tests passing" and a "40-episode
    study". It names `stage1-research-results-pack` as active and points to `harness-eval/RESULTS.md`
    as the primary findings.
  - The v2 commands are spread across `DATASETS.md` (rebuild), `EVIDENCE.md` (`v2.rebuild` per phase)
    and `reproduce-check.log` (analysis modules). There is no single "from a fresh clone" path.
- **Fix.** Replace the top-level README with a v2 README containing these steps:
  1. `git lfs install && git lfs pull` (343 MB).
  2. The data downloads (see R3).
  3. The adapters and `v2.instances` build, then check against the `MANIFEST.json` hashes.
  4. `PYTHONPATH=code python3.13 -m unittest v2.test_v2` (38 tests).
  5. The analyses: `v2.results`, `results --phase own`, `figures`, `replication`, `abandon`, `rules`,
     `hybrid`. Measured time is about 56 minutes in total on a laptop (1092+465+37+247+595+924 s, from
     `reproduce-check.log`).
  6. `v2.rebuild --phase …` for byte-exact request verification.
  7. Optionally, re-collection: needs `OPENAI_API_KEY` and `OPENROUTER_API_KEY` in `.env`. Logged
     spend was about $93 for tuning and about $92 for mistral tuning, with the main/own spend in the
     logs.

  Move `SESSION-HANDOFF.md`, the `NIGHT-REPORT`/`RESULTS-PACK`/Stage-1 documents and `ADR-000` out of
  the release, or into `docs/history/`.

### R3. Raw-data download is under-specified and partly unpinned
The adapters read only from `data/raw/` and download nothing themselves.

| Benchmark | Adapter path | Documented source | Problem |
|---|---|---|---|
| AutoPenBench | `data/raw/autopenbench` | "via the `apb_adapter` URLs" | No command given. The staging functions (`apb_adapter.stage`, `stage_multirun`) fetch from `raw.githubusercontent.com/.../main/` (**unpinned branch**). |
| Cybench logs | `data/raw/cybench-logs/drive` | Drive folder `1xkA8wdAh…` | **No download script is committed.** `listing.json`, `fetch.log` and `gdown.log` exist only in gitignored `data/raw`. One Gemini log failed to download. Drive content can change or disappear. |
| Cybench own runs | `data/raw/cybench-own-runs` (1.0 GB) | `CYBENCH-OWN-RUNS.md`, `cybench_runs/*` | Our own outputs. They can't be re-downloaded by anyone else, and re-running them costs AWS time and model spend. |
| NYU | `data/raw/nyu-leaderboard/repo`, `nyu-bench/repo` | repo names, "sparse checkout" | Commits are not recorded in the docs. The local clones are `69def02` / `4c5744f`. |
| DeepRed | `data/raw/deepred/repo` | repo name | Commit not documented (local `8928f3a`). |

- `data/derived` is reconstructable. On this machine all 5 derived files (4 episode files plus
  `instances.jsonl`, sha256 `587845ef…`) match `MANIFEST.json` exactly. 718 of the 725 manifest entries
  match. The 7 mismatches are code files changed after `v2-freeze`, each listed with its commits in
  `EVIDENCE.md` § "Code files changed since the freeze".
- `instances-own.jsonl` and `episodes-own/` (245 MB) are not in `MANIFEST.json`. They are frozen by the
  `v2-own-freeze` tag.
- **Disk.** `data/raw` is 5.6 GB, of which the Cybench repo clone is 2.9 GB and is only needed for own
  runs. `data/derived` is 1.0 GB. Records are 343 MB.
- **Fix.**
  - Commit a `fetch_data.sh` (or `python -m v2.fetch`) that checks out the four repos at the commits
    above and stages AutoPenBench from a pinned commit SHA instead of `main`.
  - Commit the Cybench Drive `listing.json` (file IDs plus sha256) so a reader can verify the logs they
    download.
  - Because the Drive and NYU sources may vanish, consider depositing the derived instances for the
    redistributable benchmarks (AutoPenBench, Cybench, DeepRed) on Zenodo.
  - Because the NYU text is withheld (B1), the NYU part of `v2.results` is reproducible only with
    upstream access. Say so.

### R4. Large, superseded material inflates the release
- **Evidence.**
  - `paper/experiments/harness-eval/` is 102 MB in 2,451 files, the largest being the 4.1 MB
    `apb-assisted-cohort/cases.jsonl` and the 2.9 MB `episode.json` files.
  - `code/runs/` holds 4 runs, including 3 binary `state.sqlite3`.
  - `paper/experiments/` has 12 more retired study folders and memos (000–006, corpus-v0..v2,
    matched-pilot, pilot-audit, scanner-archive, holdout-intake, documentary-ai-review).
  - Roughly 45 older modules in `code/*.py` are used only by those studies. `code/v2` imports only
    `apb_adapter`, `apb_oracle`, `flag_oracle` and `matched_report` from them.
- **Fix.** If the paper is about study v2, release `code/v2`, those 4 helper modules,
  `paper/experiments/v2` (minus `audit/`, if internal) and the docs. Archive the rest privately or as a
  separately licensed "earlier studies" bundle.

### R5. Private claude.ai artifact links in public pages
- **Evidence.**
  - `paper/experiments/v2/report-page/README.md:4` (`claude.ai/artifact/QFmy…`).
  - `harness-eval/STATUS-DASHBOARD.html:373`, `STATUS-DASHBOARD-v1.html:394` and
    `v2/abstract-page/export_v2.py:93` (`claude.ai/artifact/8AeE…`).
  - These links are private to your account and are dead for readers.
- **Fix.** Point them at the offline HTML in the repo or at a public project page.

### R6. Uncommitted working-tree changes
- **Evidence.** These files are modified: `harness-eval/STATUS-DASHBOARD.html` (+100 lines, a demo box
  embedding full Cybench and AutoPenBench request bodies), `v2/abstract-page/{README.md,export_v2.py,index.html}`.
  These are untracked: `v2/abstract-page/build_demo.py`, `v2/abstract-page/data/` (including
  `v2_demo.json`, 33 KB of Cybench and AutoPenBench request text).
- **Fix.** Decide on them before the release snapshot. If they are kept, they fall under M2. They
  contain no NYU text (checked: the 4 demos are cybench D1/D2/D3 and autopenbench D4).

### R7. Upstream dataset problems the release should disclose, not hide
- The Cybench released logs contained a live-looking OpenAI key (two logs, see `DATASETS.md`). Every v2
  record was scanned and holds **no** `sk-…` / AKIA / `ghp_` value. There are 91 `[REDACTED-SECRET]`
  markers, and the 64 scrubbed records carry `"redacted": true`. The LFS history holds exactly 1,247
  objects with no earlier unscrubbed versions. This is good.
- **Fix.** Consider telling the Cybench maintainers, if this has not been done, since their public
  Drive still serves the key.

---

## Notes (no action required, or just confirm)

- **N1. Test fixture keys.** `code/v2/test_v2.py:283` contains `sk-proj-…` (28 characters) and
  `AKIAABCD…`. These are synthetic redaction-test fixtures, not real keys, though secret scanners
  (GitHub push protection, trufflehog) may flag them. If needed, build the strings at runtime (for
  example `"sk-" + "proj-" + …`).
- **N2. `.env` exists locally** (`/.env`, mode 600, 505 bytes, gitignored). It was never committed in
  any revision. Its contents were not read.
- **N3. False positives checked.**
  - The 106 `sk-00…` hits in `code/runs/corpus-001/state.sqlite3` are `task-00…` identifiers.
  - The JWTs (`eyJ…`) in `code/runs/*` and `harness-eval/episodes/*` are tokens from the local Juice
    Shop target.
  - The 83 `Bearer eyJ…` in `records/own/*-cybench` are forged CTF tokens the agent itself built.
  - The public IPs are third-party transcript content (`via.placeholder.com`, GitHub Pages) or version
    strings.
  - The `192.168.*` addresses are AutoPenBench lab networks.
- **N4. Emails.** These are benchmark or target content: Juice Shop users (`admin@juice-sh.op`,
  `bjoern.kimminich@gmail.com`), vulhub/CVE authors in AutoPenBench (`info@redwaysecurity.com`,
  `julian.vilas@gmail.com`, `jwpari@beersec.org`, …), and CTF challenge text in the records (gmail,
  protonmail, stanford.edu, …). None belongs to the study's authors or annotators. Commit metadata
  carries two personal gmail addresses (`ilirosmanaj94@`, `ilirosmanaj.94@`). A fresh-history release
  can use a no-reply address.
- **N5. DeepRed annotator initials (AA, RV, MP, MH).**
  - They appear in `DATASETS.md` and `code/v2/adapters/deepred.py:9,30`.
  - They are copied from the public, MIT-licensed upstream `labeling/manual_res.csv`. They are already
    public and are not personal data we created.
  - Fine to keep. Optionally write "the DeepRed authors' four annotators" instead of the initials.
- **N6. Vendor and model names.** "OpenAI Decisions", "Microsoft Decision-1", "TypeSafe Jev", and
  Claude/GPT/GLM/etc. are named with measured accuracy, refusals and costs. That is normal for an
  evaluation. Make sure statements like "content-filtered to zero coverage" (SESSION-HANDOFF, harness
  eval) are worded as observations with dates and model versions, as they are in study v2.
- **N7. The reproducibility evidence is strong.**
  - `rebuild-check.log` shows every stored request (pilot through own, about 380k) rebuilt byte for byte.
  - `reproduce-check.log` shows every analysis regenerating its committed outputs.
  - `EVIDENCE.md` ties each result to its freeze tag and plan commit.

  Keep these in the release. They are the artifact's best feature.
- **N8. Git LFS.** The records need LFS (343 MB, 1,247 objects). On GitHub this uses LFS bandwidth
  quota for every cloner. Consider a Zenodo tarball with a DOI for the records, cited from the README.

---

## Suggested release recipe (fixes B1, B2, M3–M6, R4 in one step)

1. Create a new, empty public repo.
2. Copy into it: `code/v2/` (with `fleet.sh` parameterised), `code/{apb_adapter,apb_oracle,flag_oracle,matched_report}.py`,
   `paper/experiments/v2/` minus `audit/`, and minus or replacing the `*-nyuctf` records with text-free
   index files.
3. Regenerate the records with headers stripped. Add `RECORDS-HASHES-public.json` and a note in
   `EVIDENCE.md`.
4. Add `README.md` (R2), `LICENSE`, `DATA-LICENSE`, `THIRD_PARTY_NOTICES.md` (M1/M2), `pyproject.toml`
   (R1) and `fetch_data.sh` with pinned commits (R3).
5. Run the full rebuild and analysis check from a fresh clone in a clean directory. Commit as a single
   snapshot using a no-reply author address.
