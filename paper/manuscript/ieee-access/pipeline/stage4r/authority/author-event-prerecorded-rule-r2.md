# AUTHOR-EVENT-PRERECORDED-TRIAGE-RULE-R2

**What this file is.** The input that `author_events[0].input_sha256` in `author-adjudication.json` (round 2)
binds. It is NOT a live author choice. Ilir Osmanaj (principal author) was asleep during Stage 4' and could
not answer per-item questions. Before sleeping he recorded a standing instruction ("do most questions in
advance and keep writing. I want you to be fully autonomous and when I wake up, to have this ready") and a
triage rule. The pipeline orchestrator relayed both in the Stage 4' dispatch on 2026-12-17. The Stage 4'
reviser (Claude, running the ARS academic-paper revision mode for the orchestrator) applied that rule
mechanically to each of the 30 items of `revision-roadmap.r2.json`. No per-item decision in the round-2
sidecar was made or seen by the author. This sidecar is built fresh for round 2; no round-1 choice is carried
forward. The schema (`author-adjudication/1.0`) has no provenance field and fixes `source` to
`explicit_session_user_message`; read every decision as "rule-based, produced by the orchestrator from the
author's pre-recorded rule".

## The pre-recorded rule (as relayed in the Stage 4' dispatch)

> - `required` → will_address;
> - `suggested`/`consider` → will_address unless it needs new data collection/new model calls or would change
>   a registered analysis/verdict (then wont_address with reason, or a labelled exploratory analysis from
>   existing records);
> - items needing author-only information (affiliations, DOI/release tag, biographies/photos, title approval)
>   → keep placeholders and mark as needing the author.
> - Title (B0001): a heading edit requires author approval, which is not available: do NOT change the title.
> - E6 drift checkpoint: choose `restore`.

## Mapping used

`must_fix` = required; `should_fix` and `consider` = suggested. The author-adjudication schema has only
`will_address`, `wont_address` and `not_on_point`. An item that needs author-only information or action is
recorded as `wont_address` with a reason that begins "Needs the authors:", because this round makes no edit
for it; the reason says what the authors must supply.

## Result (per-item log in `../CHECKPOINTS.md`)

- 2 `must_fix` items (REV-30-R2, REV-NEW-3): `will_address`.
- 23 `should_fix`/`consider` items: `will_address`. Where an item asks for a new figure, it is computed offline
  from the stored records and labelled exploratory (one new script: `../analyses/d4_endings_weighted.py`).
- `wont_address`, needs the authors: REV-12-R2 (affiliations), REV-13-R2 (archival DOI, release tag, public
  repository), REV-14-R2 (biographies and photographs; the reference list is rendered from `references.bib`
  at formatting), REV-15-R2 (a manual IEEE Xplore and DBLP search, which automated access cannot do).
- `wont_address`, new model calls: REV-32-R2 (the no-transcript Cybench D2 probe).
- REV-34-R2: `will_address` with targets narrowed to B0015 and B0036. B0001 (the title, a heading) is not
  authorised: the rule forbids a title change without the author.
- No item misreads the manuscript, so no `not_on_point`.
