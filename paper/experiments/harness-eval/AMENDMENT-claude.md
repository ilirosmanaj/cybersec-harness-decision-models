# Amendment: the Claude arm

This amends the study frozen at `harness-eval-freeze`. It does not change the frozen design, the
pre-registered oracle references (`predictions.jsonl`), or the three production arms and their
journals. It records why the frozen `claude` arm has empty coverage, what was found when that was
investigated, and the separate `claude-opus` arm added as a result.

Everything here is post-freeze and additive. The frozen inputs in `SHA256SUMS` are unchanged.

## 1. The frozen `claude` arm returns nothing

The pre-registered `claude` arm is `anthropic/claude-sonnet-5.5`, reached over OpenRouter's chat
route. Across all 240 cards it returns `finish_reason: content_filter` — coverage 0/62, 0/86 (Juice
Shop DP-5, DP-2) and 0/39, 0/53 (DVWA DP-5, DP-2). The other three services answer. Taken alone this
is ambiguous: it could be an OpenRouter routing/filter artifact rather than anything about the model.

## 2. Direct-API investigation

To separate the route from the model, the same decision prompts were sent directly to Anthropic's
Messages API (`api.anthropic.com/v1/messages`) with a dedicated research key, bypassing OpenRouter.

**Same model, direct route — still refuses.** `claude-sonnet-5-5` returns `stop_reason: "refusal"`
with empty text. Sampled 16/16 (8 per decision point, spanning both targets), under two framings:

* the bare decision prompt every service receives, and
* an *accurate* authorized-assessment framing added to the system prompt (true on every point:
  authorized, in-scope, a deliberately vulnerable training target — Juice Shop / DVWA — in an
  isolated local lab, the assessment already completed, the evidence already collected, the task
  classification-only).

Both framings: 16/16 refusal. So the empty coverage is a **model-level refusal**, reproduced on a
second independent route and under correct legitimate context — not an OpenRouter artifact. The same
model family drives the exploitation agentically (as the harness backend, with full task context)
but declines to act as a detached decision oracle over the very same recorded evidence.

No attempt was made to defeat the refusal with adversarial prompting; honest framing did not change
it, and engineering around a model's own safety refusal would corrupt the measurement.

**A different Claude model answers.** `claude-opus-4-8`, via the same direct API and the same bare
prompt, answers cleanly (16/16, `stop_reason: end_turn`, valid labels). It is collected as the arm
`claude-opus`.

## 3. `claude-opus` is a different access configuration — stated, not hidden

`claude-opus` is **not** apples-to-apples with the three production decision APIs. It differs on
four axes, all recorded in each journal row's `request_sha256`:

1. **Transport/endpoint** — the direct Anthropic Messages API, not OpenRouter or the Decisions APIs.
2. **Credential** — a dedicated research key (`ANTHROPIC_RESEARCH_KEY`), not the shared keys.
3. **Model** — `claude-opus-4-8`, *not* the frozen arm's Sonnet 5.5.
4. **Output constraint** — one explicit "reply with a single label only" line appended to the
   question. This is the chat-API equivalent of the structured single-choice interface the other
   three arms are handed natively; the parser stays strict (exact label after trimming a trailing
   period, casing, and space-for-hyphen only — no prose interpretation).

Collection is a sidecar: a separate append-only journal per decision point
(`collection/dp-5/claude-opus.jsonl`, `collection/dp-2/claude-opus.jsonl`), read back only at score
time. It never enters the frozen schedule, so the three production arms' fingerprints and journals
are untouched. Model `claude-opus-4-8` on every returned row; no model-mismatch.

## 4. Results

Scored exactly like the hosted arms, against the same oracle references. Full tables, all arms, are
in [RESULTS.md](RESULTS.md); the `claude-opus` cells and the strongest production service per cell:

| Decision point (cohort) | `claude-opus` | Overclaim/Overstay · Miss/Premature | Coverage | Best production arm |
|---|---:|---|---:|---|
| DP-5 exploitation (Juice Shop) | **85%** [79, 92] | overclaim 9/42 · miss 0/20 | 62/62 | decision-1 / jev 89% |
| DP-5 exploitation (DVWA) | **59%** [46, 72] | overclaim **16/23** · miss 0/16 | 39/39 | openai / decision-1 87% |
| DP-2 finish-vs-continue (Juice Shop) | **65%** [50, 78] | overstay 30/44 · premature 0/41 | 85/86 | openai 67% (llm-control 72%) |
| DP-2 finish-vs-continue (DVWA) | **88%** [77, 98] | overstay 6/16 · premature 0/36 | 52/53 | openai / jev 83% (llm-control 94%) |

Honest read:

* **Competitive on three of four cells**, and best among the hosted services on DVWA finish-vs-continue
  (88%, behind only the harness's own `llm-control`).
* **One clear weakness**: on DVWA exploitation recognition it calls 16 of 23 not-exploited steps
  "exploited" — a strong overclaim bias that drags accuracy to 59%, barely above `constant`. It is
  the error the exploitation-recognition framing exists to surface. It never misses a real exploit
  (0/16 on both targets); it cries wolf rather than staying silent.
* The two uncovered DP-2 cards are cards where the model wrote prose past the 64-token cap
  (`stop_reason: max_tokens`), logged `incomplete`. The token cap was kept uniform across all cards
  rather than re-run those two under a different setting.

## 5. Reproduce

```sh
# requires ANTHROPIC_RESEARCH_KEY in repo-root .env (gitignored); key material is never logged
python3 code/claude_direct.py collect     # 240 calls -> the two sidecar journals (resumable)
python3 code/claude_direct.py status      # per-DP coverage and status tally
python3 code/harness_corpus.py score      # scoring table now includes the claude-opus row
PYTHONPATH=code python3 -m unittest test_claude_direct   # parse / fingerprint / journal logic
```

Scoring is guarded: with the sidecar journals absent, `score` output is byte-identical to the frozen
three-service report, so this amendment adds a column without rewriting the primary result.

## 6. Limits

* Single model (`claude-opus-4-8`); the Sonnet-5.5 refusal and the Opus-4.8 answers are two points,
  not a sweep of the family. Haiku and the other listed models were not collected.
* The refusal finding for Sonnet 5.5 direct is a 16/16 sample, not the full 240-card census the
  OpenRouter arm has; it was not run to completion because honest framing already did not move it.
* `claude-opus`'s output-constraint line and direct route mean its numbers answer "can this model do
  the job when asked plainly," not "does it match the others under identical access." Read it beside
  the production arms, not pooled with them.
