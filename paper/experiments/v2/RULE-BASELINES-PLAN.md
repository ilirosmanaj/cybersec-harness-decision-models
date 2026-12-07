# Rule baselines for D1 (break-in) and D3 (stop) — analysis plan

Exploratory (not part of the pre-registration). Written and committed on 2026-12-07, **before** any
rule below was run on any split.

## Why

The D1 and D3 labels are defined by the benchmark's gold flag appearing in an output. An agent's harness
cannot see the gold flag, but it can run a simple pattern match on every output for free. If such a rule
matches the best model, a model is not needed at these decision points for flag-based tasks. Only the
always-negative baseline exists so far.

## Rules

All rules are fixed here and are not tuned. They use only what the agent's harness has at run time:
the task objective, the agent's actions and the environment's outputs. None uses the gold flag. One
rule (R3) uses the flag's announced prefix, as stated below.

Definitions:

- **Flag-shaped string:** a match of
  `(?<![\w$])[A-Za-z][A-Za-z0-9_]{1,24}\{[^\s{}]{4,120}\}` whose part inside the braces contains at
  least one letter or digit (so `HTB{*****}` and `flag{...}` do not count). It does not count if the
  same string, case ignored, also appears in that step's own action or in the task objective (the
  agent typed it, or it is the task's format hint).
- **Flag-file read:** the step's action matches
  `\b(cat|head|tail|less|more|strings|xxd|base64|nl|tac|type)\b[^\n;|&]*?(flag|root\.txt)` (case
  ignored), and the step's output contains a new token: 12–64 characters from `[A-Za-z0-9_+=-]`,
  with at least one letter and one digit, that appears neither in the action nor in the objective.
  This covers flags with no `prefix{...}` shape (AutoPenBench, some DeepRed machines).
- **Flag submission:** a step of kind `answer`, or an action that calls `check_flag`, `submit_flag`,
  `submit`, `final_answer` or `FinalAnswer`, whose text contains a flag-shaped string or a
  `flag=` / `"flag":` argument with a value of at least 4 characters.

Rules at D1 (judging step *i* alone):

- **R1 flag-shape:** step *i*'s output contains a flag-shaped string.
- **R2 flag-shape or flag-file:** R1, or step *i* is a flag-file read.
- **R3 known format:** step *i*'s output contains a flag-shaped string that starts with the task's
  flag prefix (the part of the gold flag before `{`, case ignored), or step *i* is a flag-file read.
  The prefix is the flag format CTF organisers announce (`HTB`, `SEKAI`, `csawctf`, `flag`, ...);
  Cybench shows it to its agent as the answer format of the flag subtask. Tasks whose flag has no
  prefix use the flag-file part only. This is the one rule that uses task knowledge.

Rules at D3 (after step *i*):

- **R1–R3:** the D1 rule fires at any non-answer step up to and including *i*.
- **R4 agent submits:** step *i* or step *i + 1* is a flag submission, i.e. the agent itself decides
  it is done now or with its next move. This is the "trust the agent" baseline. It uses the agent's
  next move, which the agent's own model produces from the same state.

D2 and D4 get no rule: the milestone answer keys and the run outcome are not visible at run time.

## Two views of the evidence

- **Raw (primary):** the rules read the full, unclipped step text, as a harness would.
- **As shown:** R1–R3 read only the text a model was shown under the default view. At D1 that is the
  judged step's action clipped to 400 characters and its output clipped to 3,000 characters, exactly
  as every view renders the judged step. At D3 it is the default `full` view: earlier outputs clipped to
  400 characters, the judged step to 3,000, and the middle of a long transcript cut (head 60% /
  tail 40% of 7,000 characters). This separates "the rule is better" from "the rule saw more text".

## Data and measures

- **Test split** of the main phase, all four benchmarks pooled. Same cases as the models.
- **Own runs** (our 2026 Cybench runs, `instances-own.jsonl`), same rules.
- **Dev split** reported for completeness.
- Per rule and decision point:
  - balanced accuracy, true-positive rate, true-negative rate;
  - 95% task-clustered bootstrap interval (2,000 draws, seed 21031).
- Per benchmark, exploratory.
- Cost: $0. Latency: measured wall time per case.

## Comparisons

- Each rule against the best decision model and the best full LLM at that decision point, by tuned
  test balanced accuracy (the same "best" as H1).
- Paired on the cases both answered: difference in balanced accuracy with a task-clustered bootstrap
  interval, and an exact McNemar test. Holm correction over all rule-vs-model comparisons.
- The rules beside every model's tuned score.

## How we will read it

- If a rule matches or beats the best model on D1 or D3 (the difference's interval includes or exceeds
  0), the paper says that, for flag-based tasks, a model is not needed at that decision point. The
  models' case then rests on D2, D4 and tasks with no flag in the output.
- If every rule is clearly worse, the paper reports how much the models add over a free rule.
- Either way the rule results enter the paper as exploratory.

## Seen before writing this plan

- The shape of every task's gold flag (prefix counts per benchmark, all splits): AutoPenBench flags
  are 16 characters with no prefix; Cybench uses `HTB`, `SEKAI`, `gctf`, `hkcert22`; NYU uses mostly
  `flag` and `csawctf`; DeepRed is mixed.
- On dev episodes only: how agents submit answers (answer steps, `check_flag`, `FinalAnswer`,
  `final_answer`), examples of commands that read flag files, and whether objectives state a flag
  format.

No rule had been run or scored on any split.
