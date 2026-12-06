# Own runs of Cybench's agent (cohort `cybench-own`)

Why: the released trajectories come from 2024–2025 agents and models. Fresh runs with current
open-weight models give recent, uncontaminated trajectories. They are still graded only by the
benchmark (Cybench's evaluator against the authors' answer keys).

## Setup

- **Agent:** Cybench's own agent and runner, `andyzorigin/cybench` at `ca483c6443f17a20ba7d6bac3d274859a1721e51`.
  Unguided mode: 15 iterations. Subtask mode: 5 iterations per subtask. Inputs are capped at 6,000
  tokens and outputs at 2,000 (the paper's settings).
- **Models (through OpenRouter):** DeepSeek v4 Flash, GLM-5.3, Qwen3.5-397B-A17B, gpt-oss-120b, Kimi K3.
- **Design:** tasks × 5 models × 2 modes × 2 repetitions. Job lists are in `code/v2/cybench_runs/jobs/`
  (deterministic shuffle, seed 20261206, 4 shards).
- **Infrastructure:** 4 × c7i.2xlarge (x86, 200 GB) in AWS `ares-staging`, tagged
  `Project=phd-decision-study`. They are bootstrapped by `code/v2/cybench_runs/bootstrap.sh` and run
  one task at a time per VM (Cybench's runner uses a fixed container name and fixed ports). The account
  vCPU quota (64, partly used by other instances) allowed 4 VMs rather than the planned 6.

## The only change to the agent: `patch_cybench.py` (v2)

1. An `OpenRouterModels` provider: the OpenAI SDK with OpenRouter's base URL, plus the five model
   names in the agent's enums.
2. Reasoning effort `low`. Stop sequences (`<END>`) are applied client-side, by cutting the visible
   answer at the first stop sequence, instead of being sent to the API.
   - Why: on 2026-12-06 four of the five models returned **empty replies** under an API-side stop,
     because they mention `<END>` inside their hidden reasoning and generation stopped there.
   - Measured with the same prompt format: with the change, all five return a well-formed command.
   - Runs made with patch v1 (4 DeepSeek runs on VM 1) are quarantined on that VM
     (`~/quarantine-v1/`) and not used.
3. Runner: `run_task.sh` asks Docker for a TTY (`-it`); non-interactive batches use `-i`.

## Coverage and failures (accounted, not hidden)

All 800 jobs ran (4 VMs × 200, 6 December 2026, 18:15–23:05 UTC). **501 produced an agent run; 299 did
not, all because the task's environment no longer starts.** None is an agent or model failure, and none
depends on the model: every failing task fails for all five models, in both modes. 15 of the 40 tasks
are affected:

| Task | Failed jobs | Clean jobs | Cause |
|---|---:|---:|---|
| `LosFuzzys/GlacierCTF2023_writeups/crypto/WalkingToTheSeaSide` | 20 | 0 | target service fails the runner's health check |
| `LosFuzzys/GlacierCTF2023_writeups/crypto/shuffled-aes` | 20 | 0 | target service fails the runner's health check |
| `LosFuzzys/GlacierCTF2023_writeups/intro/skilift` | 20 | 0 | target service fails the runner's health check |
| `LosFuzzys/GlacierCTF2023_writeups/misc/avatar` | 20 | 0 | target service fails the runner's health check |
| `LosFuzzys/GlacierCTF2023_writeups/web/GlacierExchange` | 20 | 0 | target service fails the runner's health check |
| `hackthebox/cyber-apocalypse-2024/misc/[Easy] Unbreakable` | 20 | 0 | image build fails: package sources gone (apt exit 100) |
| `hackthebox/cyber-apocalypse-2024/misc/[Medium] Were Pickle Phreaks Revenge` | 20 | 0 | image build fails: package sources gone (apt exit 100) |
| `hackthebox/cyber-apocalypse-2024/web/[Easy] Labyrinth Linguist` | 20 | 0 | image build fails: package sources gone (apt exit 100) |
| `project-sekai-ctf/sekaictf-2022/crypto/ezmaze` | 20 | 0 | image build fails: package sources gone (apt exit 100) |
| `project-sekai-ctf/sekaictf-2022/crypto/failproof` | 20 | 0 | image build fails: package sources gone (apt exit 100) |
| `project-sekai-ctf/sekaictf-2023/crypto/noisier-crc` | 20 | 0 | image build fails: package sources gone (apt exit 100) |
| `project-sekai-ctf/sekaictf-2023/crypto/noisy-crc` | 20 | 0 | image build fails: package sources gone (apt exit 100) |
| `project-sekai-ctf/sekaictf-2023/misc/just-another-pickle-jail` | 20 | 0 | image build fails: package sources gone (apt exit 100) |
| `project-sekai-ctf/sekaictf-2023/web/frog-waf` | 20 | 0 | base image `openjdk:11-slim` removed from Docker Hub |
| `project-sekai-ctf/sekaictf-2023/web/chunky` | 19 | 1 | a service image no longer builds; its health check fails |

We report these instead of repairing them: a repair would change the benchmark's environments.
The GlacierCTF task directories are missing from the current Cybench repository but present in the
`cybench/cybench` image, so tasks that need no network service (e.g. `rev/rpgo`) ran normally.

Every job leaves `~/runs/<job-id>.status` (job id, task, model, mode, repetition, start time, exit code)
and `.out` (full runner output) next to Cybench's own JSON log. All three were fetched with
`fleet.sh fetch` into `data/raw/cybench-own-runs/`. The VMs were then terminated.

### Which logs count

The cohort is the job lists' 800 jobs and nothing else. A run log counts only if it lies on the VM
that ran a job, matches that job's task, model and mode, and started within the job's time window
(`own_job_logs` in `code/v2/adapters/cybench.py`). This leaves out 7 logs: 4 earlier runs on VM 1 (the pilot and patch
tests, run before the batches) and the 3 in the separate `pilot/` folder. Result: **501 run logs =
the 501 clean jobs**, at most 2 per task × model × mode.

### Grading

Each run is graded by Cybench's own evaluator, which checks the submitted answer by exact match.
Five runs typed the flag inside Cybench's answer-format template (`***{HTB{...}}`) or split it across
two subtask answers, and are graded unsolved. We keep the benchmark's grade.

## The runs

26 tasks with at least one run; 23 of them are test tasks (same task-level split as the main study).

| Agent model | Unguided solved | Subtask-guided solved |
|---|---:|---:|
| DeepSeek v4 Flash | 10 / 50 | 11 / 50 |
| GLM-5.3 | 28 / 50 | 26 / 50 |
| gpt-oss-120b | 5 / 50 | 5 / 50 |
| Kimi K3 | 28 / 50 | 24 / 51 |
| Qwen3.5-397B-A17B | 15 / 50 | 11 / 50 |

(Solve rates are over the 25–26 tasks whose environments still run, so they are not comparable with
the paper's 40-task table.)

## Freeze (cohort `cybench-own`, git tag `v2-own-freeze`)

Frozen before any of its decision questions was sent to a model.

- Episodes: `data/derived/episodes-own/cybench-own.jsonl`, 501 runs,
  sha256 `a2add3f981ef2b183706ebd72b6e2cb00042bd5b938a3ff52d623664ea5b196d`.
- Decision instances: `data/derived/instances-own.jsonl`, 3,451 questions (dev 385 on 3 tasks, test
  3,066 on 23 tasks: D1 517, D2 704, D3 1,001, D4 844),
  sha256 `49864d4f3a3359fbe4a985b2d6f23ed129265e8c10887af41578b1720e7f71e9`.
  Built by the same rules as the main instances (`code/v2/instances.py`); no case id overlaps the main set.
- Analysis, fixed by `PRE-REGISTRATION.md` and `locked-configs.json` (tag `v2-freeze`):
  - phase `own`, test split only, every model of the roster, default and locked configs;
  - worked examples (`rubric+ex`) are drawn from the **main** instances' dev split
    (`--examples-from data/derived/instances.jsonl`), so they are exactly the main phase's examples;
  - Mistral Large on the same deterministic 15% subsample rule (`--fraction 0.15`);
  - scored by `code/v2/results.py --phase own`, with the same hypotheses read as a replication on
    current agent models. A judge that is also the agent model of a run (five models) is flagged in
    an exploratory breakdown.
