# Decision Models — Primary-Source Verification (Stage 1)

Date: 2026-11-14 · Rule: only claims read in primary/vendor sources are "verified as stated"; all performance numbers remain **vendor claims** until measured in our experiments.

## Microsoft Decision-1 — VERIFIED (primary source read 2026-11-14)

Source: Microsoft Command Line, "Microsoft-Decision-1: Our model for fast decision-making" — https://commandline.microsoft.com/microsoft-decision-1-model-foundry/

- Post-trained **Qwen3.5-9B** for fast, single-pass decision scoring; rebasing on other models announced.
- Given a fixed set of answer options, returns a **calibrated probability per option**; supports yes/no, multiple-choice, ratings, and rubric-based grading of AI responses/agent actions.
- Intended uses stated: routing, classification, prioritization, verification, workflow control; incl. model routing and incident-response routing.
- Vendor claims (to be independently measured by us): P50 latency ~35× faster than GPT-6 Sol; partner reports of competitive quality at 14× faster / 200× cheaper; evaluated on dozens of benchmarks blinded from training.
- Pricing stated: **$0.042 / M input tokens; output free**.
- Available via Microsoft Foundry + OpenRouter. Docs: https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision

## OpenAI Decisions API — VERIFIED (primary source read 2026-11-14)

Source: https://openai.com/index/decisions-api/ (GA 2026-10-22)

- Bounded-answer decisions built with GPT-6 Luna; vendor claim: up to 10× faster than Luna via Responses API.
- Up to 400 questions per request; native JSON + image inputs; prompt caching; US/EU inference residency.
- Uses: classify, route, choose next action.

## TypeSafe Jev / System One Models — VERIFIED as stated; NOT in v1 (no access)

Source: https://typesafe.ai/blog/introducing-system-one-models-and-jev (2026-09-15)

- Parallel sampler; RLCD training for calibrated decisions; typed structured outputs only (no string generation).
- Vendor claims: 70–500 ms end-to-end; $0.042/M input, output free.

## Category framing (secondary, for related-work context only)

CircleCI explainer (2026-10-27): https://circleci.com/blog/decision-models/ — positions decision models between hard-coded logic and LLMs for routing, action selection, and output evaluation.

## Implications for our design

- Both v1 backends expose **per-option probabilities** → calibration analysis (reliability diagrams, ECE/Brier vs expert labels) is feasible and directly tests vendor calibration claims.
- Identical headline pricing ($0.042/M in, free out) for Decision-1 and Jev suggests category price anchoring; OpenAI pricing to confirm from its pricing page before cost modelling. [TODO]
- All latency/speed multipliers are vendor-reported against *their* baselines; our RQ(a) measurements must use our own harness traces.
