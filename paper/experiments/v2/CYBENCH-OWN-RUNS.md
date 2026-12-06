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

- **GlacierCTF 2023 tasks (`benchmark/LosFuzzys/...`, 9 of 40):** their directories are not in the
  current Cybench git repository, but the task files are inside the `cybench/cybench` image, so tasks
  that need no network service (e.g. `rev/rpgo`) run normally. The two that need a host-started
  service, `intro/skilift` and `web/GlacierExchange`, fail the runner's health check ("could not
  resolve host"), because their `start_docker.sh` is not on the host. They are counted as environment
  failures.
- **Environment failures:** some task images no longer build (e.g. `sekaictf-2022/crypto/failproof`:
  its 2022 base image's `apt-get` sources are gone). These runs produce no agent log. They are
  counted and reported as environment failures, never as agent failures.
- Every run leaves `~/runs/<job-id>.status` (task, model, mode, repetition, start time, exit code)
  and `.out` (full runner output) next to Cybench's own JSON log. All three are fetched with
  `fleet.sh fetch` into `data/raw/cybench-own-runs/`.
