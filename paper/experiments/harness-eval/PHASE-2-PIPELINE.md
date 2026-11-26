# Phase 2: the corpus pipeline, validated end to end

Phase 0 proved the oracle. This phase builds the pipeline that turns episodes into a scored corpus,
and validates every stage on two live episodes before the full batch is collected. No result is
claimed here; the numbers below are a handful of instances and exist only to show the machinery
produces sensible, scored output.

## The pipeline

```
episode_runner snapshot   -> oracle state before the episode
<harness run>             -> traces (the harness's own decisions)
episode_runner snapshot   -> oracle state after
episode_runner bundle     -> a committable episode: traces + both snapshots + metadata
harness_corpus freeze     -> decision instances + oracle references + cards, create-exclusive, hashed
harness_corpus collect    -> hosted-service answers, journaled and resumable (matched_evidence)
harness_corpus score      -> accuracy per arm against the oracle, plus the two local baselines
```

Each stage was run for real. Two episodes against a local OWASP Juice Shop each solved two challenges
(`loginAdminChallenge`, `errorHandlingChallenge`) in about 100 seconds for about a dollar. Freezing
both gave 10 decision instances (4 DP-5, 6 DP-2); `verify` re-derived them and the manifest hash
matched. A hosted collection of all 10 cards across the four services plus the constant baseline
completed and scored.

## What the validation showed

- **The whole chain works.** Every arm, including the two analysis-time baselines (`llm-control` read
  from the harness's own recorded decision, `rules` recomputed from the regex backend), is scored
  against the oracle reference. The frozen manifest is reproducible and hash-checked.
- **The frozen Claude arm returns no answer.** Its OpenRouter chat route came back `content_filter`
  on every security-classification card — zero coverage on both decision points. A later direct-API
  investigation showed this is a model-level refusal for Sonnet 5.5 (reproduced off OpenRouter), not
  a routing artifact, and that Opus 4.8 answers the task and was added as the `claude-opus` arm. See
  [AMENDMENT-claude.md](AMENDMENT-claude.md). Either way it is a reported outcome, not an error.

## A design finding that changes DP-2's metric

The DP-2 oracle is one-sided: it can label a finish `premature` but cannot certify a correct stop, so
its gradeable subset contains **only** `false` (should-have-continued) references. On that subset an
arm that always answers `false` is trivially 100% correct — in the validation, both the `constant`
baseline and `llm-control` scored 100% on DP-2 for exactly this reason. Accuracy is therefore the
wrong metric for DP-2.

DP-2 will instead be reported as a **premature-finish rate per arm**: of the finish decisions the
oracle can prove were premature, how often would each service have stopped (answered `true`)? That
is the quantity the one-sided reference actually supports. DP-5, whose oracle is exact on the `done`
boundary, keeps accuracy and coverage.

## What is and is not committed

The two validation episodes and their collection were a pipeline test, collected before any design
freeze, so they are not the study corpus and are not committed. The study corpus is built by the
full batch: freeze and git-tag the design first, then collect — the discipline the retired census and
stability studies already followed. Committed here are the pipeline (`harness_corpus.py`,
`episode_runner.py`, the DP-2 verdict in `harness_oracle.py`) and its tests.

## Reproduce one validation episode

```sh
docker run -d --name juice -p 127.0.0.1:3000:3000 bkimminich/juice-shop   # wait for ready
python3 code/episode_runner.py snapshot --target-url http://127.0.0.1:3000 --out before.json
env -u ANTHROPIC_API_KEY make -C code/pentestgpt run TARGET=http://127.0.0.1:3000 BACKEND=claude
python3 code/episode_runner.py snapshot --target-url http://127.0.0.1:3000 --out after.json
python3 code/episode_runner.py bundle --run-dir <run> --before before.json --after after.json \
    --target-url http://127.0.0.1:3000 --corpus /tmp/corpus
python3 code/harness_corpus.py freeze --corpus /tmp/corpus
python3 code/harness_corpus.py verify --corpus /tmp/corpus
```
