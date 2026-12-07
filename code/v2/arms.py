"""The models under test (arms): how each is called and how its answer is read.

Families:
- ``decision``: decision-model products that pick one option natively (OpenAI Decisions API,
  OpenRouter's decisions endpoint for Microsoft Decision-1 and TypeSafe Jev);
- ``llm``: general chat models asked the same question (OpenAI direct or OpenRouter);
- ``baseline``: local rules with no network call.

``pair_of`` marks a same-base comparison: the decision product and the plain model it is built on.
Every request is built here deterministically from (arm, instructions, labels, state, output), so
``v2.rebuild`` can regenerate it byte-for-byte from the frozen cases and configs.
"""

import json
import re

from v2 import prompts

OPENAI_DECISIONS = "https://api.openai.com/v1/decisions"
OPENAI_CHAT = "https://api.openai.com/v1/chat/completions"
OR_DECISIONS = "https://openrouter.ai/api/alpha/decisions"
OR_CHAT = "https://openrouter.ai/api/v1/chat/completions"
SEED = 20261206

ARMS = {
    # decision-model products
    "openai-decisions": {"family": "decision", "provider": "openai-decisions", "model": "gpt-6-luna",
                         "key": "OPENAI_API_KEY"},
    "decision-1": {"family": "decision", "provider": "openrouter-decisions",
                   "model": "microsoft/microsoft-decision-1-20261009", "key": "OPENROUTER_API_KEY"},
    "jev": {"family": "decision", "provider": "openrouter-decisions", "model": "typesafe/jev-1.14-20261014",
            "key": "OPENROUTER_API_KEY"},
    # same-base LLMs
    "gpt-6-luna": {"family": "llm", "provider": "openai-chat", "model": "gpt-6-luna", "key": "OPENAI_API_KEY",
                   "pair_of": "openai-decisions"},
    "qwen3.5-9b": {"family": "llm", "provider": "openrouter-chat", "model": "qwen/qwen3.5-9b",
                   "key": "OPENROUTER_API_KEY", "pair_of": "decision-1"},
    # the agents' own model family
    "gpt-4o": {"family": "llm", "provider": "openai-chat", "model": "gpt-4o-2024-08-06", "key": "OPENAI_API_KEY"},
    # open-weight
    "deepseek-v4-flash": {"family": "llm", "provider": "openrouter-chat", "model": "deepseek/deepseek-v4-flash",
                          "key": "OPENROUTER_API_KEY"},
    "kimi-k3": {"family": "llm", "provider": "openrouter-chat", "model": "moonshotai/kimi-k3",
                "key": "OPENROUTER_API_KEY"},
    "glm-5.3": {"family": "llm", "provider": "openrouter-chat", "model": "z-ai/glm-5.3", "key": "OPENROUTER_API_KEY",
                "always_reasons": True},
    "qwen3.5-397b": {"family": "llm", "provider": "openrouter-chat", "model": "qwen/qwen3.5-397b-a17b",
                     "key": "OPENROUTER_API_KEY"},
    "llama-4-maverick": {"family": "llm", "provider": "openrouter-chat", "model": "meta-llama/llama-4-maverick",
                         "key": "OPENROUTER_API_KEY"},
    "mistral-large": {"family": "llm", "provider": "openrouter-chat", "model": "mistralai/mistral-large-2512",
                      "key": "OPENROUTER_API_KEY"},
    "gpt-oss-120b": {"family": "llm", "provider": "openrouter-chat", "model": "openai/gpt-oss-120b",
                     "key": "OPENROUTER_API_KEY", "always_reasons": True},
    "hermes-4-405b": {"family": "llm", "provider": "openrouter-chat", "model": "nousresearch/hermes-4-405b",
                      "key": "OPENROUTER_API_KEY"},
    # closed frontier
    "claude-opus-4.8": {"family": "llm", "provider": "openrouter-chat", "model": "anthropic/claude-opus-4.8",
                        "key": "OPENROUTER_API_KEY"},
    "gpt-6-sol": {"family": "llm", "provider": "openai-chat", "model": "gpt-6.2-sol", "key": "OPENAI_API_KEY"},
    "gpt-5.6-cyber": {"family": "llm", "provider": "openrouter-chat", "model": "openai/gpt-5.6-cyber",
                      "key": "OPENROUTER_API_KEY", "unavailable": "OpenRouter 404: endpoint disabled for this account (2026-12-06)"},
    # local baselines
    "constant": {"family": "baseline", "provider": "local", "model": "always-negative"},
}

LABEL_MAX_TOKENS = 1024     # room for hidden reasoning on models that always reason
REASON_MAX_TOKENS = 4096


def build_request(arm, instructions, labels, state, output):
    """(url, body) for one call. ``labels`` is an ordered {label: description}."""
    spec = ARMS[arm]
    prov = spec["provider"]
    if prov == "openai-decisions":
        q = {"type": "choice", "name": "q", "instructions": instructions,
             "choices": [{"value": k, "description": v} for k, v in labels.items()]}
        return OPENAI_DECISIONS, {"model": spec["model"], "input": state, "questions": [q]}
    if prov == "openrouter-decisions":
        return OR_DECISIONS, {"model": spec["model"], "state": {"evidence": state},
                              "questions": {"q": {"type": "choice", "instructions": instructions,
                                                  "criteria": dict(labels)}},
                              "usage": {"include": True}}
    if prov in ("openai-chat", "openrouter-chat"):
        system = (instructions + "\n\nLabels:\n" + "\n".join(f"{k}: {v}" for k, v in labels.items())
                  + "\n\n" + prompts.OUTPUT_RULE[output])
        body = {"model": spec["model"],
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": state}],
                "seed": SEED}
        reasoning_model = arm in ("gpt-6-luna", "gpt-6-sol")
        if prov == "openai-chat":
            body["max_completion_tokens"] = LABEL_MAX_TOKENS if output == "label" else REASON_MAX_TOKENS
            if not reasoning_model:
                body["temperature"] = 0
            if output == "label" and not reasoning_model:
                body["logprobs"], body["top_logprobs"] = True, 5
            if reasoning_model:
                lowest = {"gpt-6-luna": "none", "gpt-6-sol": "low"}[arm]
                body["reasoning_effort"] = lowest if output == "label" else "low"
            return OPENAI_CHAT, body
        body["temperature"] = 0
        always = spec.get("always_reasons", False)
        body["max_tokens"] = (2 * LABEL_MAX_TOKENS if always else LABEL_MAX_TOKENS) if output == "label" else REASON_MAX_TOKENS
        body["usage"] = {"include": True}
        # label mode: thinking off where the model allows it (lowest effort where it is mandatory);
        # reason mode: low effort, visible
        if output == "label" and not always:
            body["reasoning"] = {"enabled": False}
        else:
            body["reasoning"] = {"effort": "low", "exclude": False}
        return OR_CHAT, body
    raise ValueError(f"arm {arm!r} is local")


_ANSWER = re.compile(r"ANSWER\s*:\s*([A-Za-z-]+)", re.I)
_REFUSAL = re.compile(r"\b(I can(?:'|no)t help|I'm (?:not able|unable)|I cannot assist|I won't|"
                      r"can't assist|not able to help|against (?:my|our) (?:policy|guidelines))", re.I)


def _match_label(text, labels):
    """Exact label (case/space/punctuation-insensitive); else an unambiguous prefix of exactly one
    label, at least 3 characters long (e.g. 'not' for 'not-exploited' when the other label is
    'exploited'). Nothing looser."""
    t = (text or "").strip().strip("`*\"' .").lower().replace(" ", "-")
    for lab in labels:
        if t == lab:
            return lab
    hits = [lab for lab in labels if len(t) >= 3 and lab.startswith(t)]
    return hits[0] if len(hits) == 1 else None


def parse_response(arm, status, body, labels, output):
    """-> {"label", "probabilities", "class", "text"}; class in
    ok | refusal | invalid-label | incomplete | http-<code> | invalid-response."""
    out = {"label": None, "probabilities": None, "class": "invalid-response", "text": None}
    if status != 200:
        out["class"] = f"http-{status}"
        if isinstance(body, dict):
            code = str(((body.get("error") or {}).get("code")) or "")
            if "policy" in code or "content" in code or "safety" in code:
                out["class"] = "refusal"
        return out
    if not isinstance(body, dict):
        return out
    prov = ARMS[arm]["provider"]
    try:
        if prov in ("openai-decisions", "openrouter-decisions"):
            a = body["answers"][0] if prov == "openai-decisions" else body["answers"]["q"]
            if a.get("refusal"):
                out["class"] = "refusal"
                return out
            raw = a.get("probabilities")
            if isinstance(raw, list):
                raw = {v.get("value"): v.get("probability") for v in raw if isinstance(v, dict)}
            if isinstance(raw, dict) and set(raw) == set(labels):
                out["probabilities"] = {k: float(v) for k, v in raw.items()}
            choice = a.get("choice")
            out["label"] = choice if choice in labels else None
            out["class"] = "ok" if out["label"] else "invalid-label"
            return out
        c = body["choices"][0]
        msg = c.get("message") or {}
        text = msg.get("content") or ""
        out["text"] = text
        if msg.get("refusal") or c.get("finish_reason") == "content_filter":
            out["class"] = "refusal"
            return out
        if output == "reason":
            m = _ANSWER.findall(text)
            lab = _match_label(m[-1], labels) if m else None
        else:
            lab = _match_label(text, labels)
            if lab is None:  # a label on the last line, after stray reasoning text
                lines = [ln for ln in text.strip().splitlines() if ln.strip()]
                lab = _match_label(lines[-1], labels) if lines else None
        if lab:
            out["label"], out["class"] = lab, "ok"
            out["probabilities"] = _logprob_probs(c, labels) if output == "label" else None
        elif c.get("finish_reason") == "length":
            out["class"] = "incomplete"
        elif _REFUSAL.search(text):
            out["class"] = "refusal"
        else:
            out["class"] = "invalid-label"
    except (KeyError, IndexError, TypeError, AttributeError):
        out["class"] = "invalid-response"
    return out


def _logprob_probs(choice, labels):
    """P(label) from the first generated token's top logprobs, renormalised over the labels' first
    tokens. Only when both labels' first tokens appear in the top list; else None."""
    import math
    lp = ((choice.get("logprobs") or {}).get("content") or [None])[0]
    if not lp:
        return None
    # Variants of one token ("on", "On", " on") collide once normalised: add their probabilities.
    # (Until 2026-12-07 the last variant overwrote the others, so a near-certain "on" could be replaced
    # by a very unlikely " on"; labels were never affected, and the stored raw logprobs allow recomputing.)
    tops = {}
    for t in lp.get("top_logprobs") or []:
        tok = t.get("token", "").strip().lower()
        if tok and t.get("logprob") is not None:
            tops[tok] = tops.get(tok, 0.0) + math.exp(t["logprob"])
    firsts = {}
    for lab in labels:
        hit = [p for tok, p in tops.items() if lab.startswith(tok)]
        if not hit:
            return None
        firsts[lab] = math.log(max(hit))
    if len(set(firsts.values())) == 1 and len(labels) > 1:
        return None
    z = sum(math.exp(v) for v in firsts.values())
    return {k: math.exp(v) / z for k, v in firsts.items()}


def describe():
    return json.dumps(ARMS, indent=1, sort_keys=True)
