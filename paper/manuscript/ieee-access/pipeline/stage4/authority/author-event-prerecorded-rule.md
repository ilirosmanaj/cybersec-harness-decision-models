# AUTHOR-EVENT-PRERECORDED-TRIAGE-RULE

**What this file is.** The input that `author_events[0].input_sha256` in `author-adjudication.json` binds. It is NOT a live author choice. Ilir Osmanaj (principal author) was asleep during Stage 4 and could not answer per-item questions. Before sleeping he recorded a standing instruction ("do most questions in advance and keep writing. I want you to be fully autonomous and when I wake up, to have this ready") and a triage rule, which the pipeline orchestrator relayed verbatim in the Stage 4 dispatch on 2026-12-17. The Stage 4 orchestrator (Claude, running the ARS academic-paper revision mode) applied that rule mechanically to each of the 45 roadmap items. No per-item decision in the sidecar was made or seen by the author. The sidecar schema (`author-adjudication/1.0`) has no field for this provenance and fixes `source` to `explicit_session_user_message`; that value is accurate only in the sense that the rule reached this session as an explicit message relaying the author's words. Every decision should be read as "rule-based, produced by the orchestrator from the author's pre-recorded rule".

## The pre-recorded rule (verbatim as relayed)

> - every `required` item → `will_address`;
> - `suggested` items → `will_address`, unless addressing it would need new data collection / new model calls, or would change a registered (pre-registered) analysis or verdict; then `wont_address` with the reason, or address it as a clearly labelled exploratory analysis if that is possible offline from existing records;
> - `not_on_point` only when the item misreads the manuscript, with the quoted passage as evidence.
>
> If the E6 unregistered-claim-drift checkpoint arises: choose `restore` (never authorize drift without the author).

## Mapping used

The roadmap (`revision-roadmap/1.1`) uses `obligation_class` values `must_fix`, `should_fix` and `consider`. The orchestrator read `must_fix` as "required" and both `should_fix` and `consider` as "suggested".

## How the rule was applied (summary; per-item log in `../CHECKPOINTS.md`)

- 12 `must_fix` items: `will_address`.
- 33 `should_fix`/`consider` items: `will_address`. None needs new data collection or new model calls as a whole, and none needs a change to a registered analysis or verdict; where an item asks for a new analysis, it is done offline from the stored records and labelled exploratory.
- Partial exception recorded, not a triage change: REV-32 also asks for a probe of Cybench D2 without the transcript, which would need new model calls. That part is not done; the offline part (D2 answerability) is done as an exploratory analysis, and the response letter says so.
- Items that need information only the authors hold (REV-12 affiliations, REV-13 archival DOI and public repository, the biographies and photographs in REV-14) are `will_address` under the rule, but cannot be completed by the orchestrator; they are listed for the author in `../CHECKPOINTS.md` and in the response letter.
- No item was judged to misread the manuscript, so no `not_on_point`.
- Authorized targets: each item's full reviewer-proposed target set (the maximum the contract allows); the patch uses a subset.
