#!/usr/bin/env python3
"""Unified decision-backend adapters (stdlib only).

One interface over: OpenAI Decisions API, OpenRouter Decisions API
(Microsoft Decision-1, TypeSafe Jev). Every call returns a DecisionResult
with per-option probabilities plus latency/cost/usage provenance — the raw
material for calibration and error-cost sensitivity analysis.

Keys are read from repo-root .env. No key material is ever logged.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


def _load_env() -> None:
    env = Path(__file__).resolve().parent.parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_env()


@dataclass
class DecisionResult:
    backend: str
    model: str
    kind: str  # "predicate" | "choice"
    probabilities: dict[str, float]  # option-value -> probability (predicate: {"true": p})
    choice: str | None
    confidence: float | None
    latency_s: float
    cost_usd: float | None
    input_tokens: int | None
    raw_id: str | None = None
    error: str | None = None
    meta: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.error is None


def _post(url: str, key: str, payload: dict, timeout: int = 60) -> tuple[int, dict, float]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read()), time.perf_counter() - t0
    except urllib.error.HTTPError as e:
        return e.code, {"error_body": e.read().decode()[:800]}, time.perf_counter() - t0
    except Exception as e:  # transport errors are data (RQ(b)), not crashes
        return -1, {"error_body": f"{type(e).__name__}: {e}"}, time.perf_counter() - t0


class DecisionBackend(Protocol):
    name: str
    model: str

    def predicate(self, state: str, instructions: str,
                  criteria_true: str, criteria_false: str) -> DecisionResult: ...

    def choice(self, state: str, instructions: str,
               options: dict[str, str]) -> DecisionResult: ...


class OpenAIDecisions:
    """POST https://api.openai.com/v1/decisions (model gpt-6-luna)."""

    name = "openai-decisions"
    model = "gpt-6-luna"
    _URL = "https://api.openai.com/v1/decisions"

    def _call(self, state: str, question: dict, kind: str) -> DecisionResult:
        status, body, dt = _post(self._URL, os.environ["OPENAI_API_KEY"],
                                  {"model": self.model, "input": state, "questions": [question]})
        if status != 200:
            return DecisionResult(self.name, self.model, kind, {}, None, None, dt, None, None,
                                  error=f"HTTP {status}: {body.get('error_body', '')[:300]}")
        ans = body["answers"][0]
        usage = body.get("usage") or {}
        if kind == "predicate":
            probs = {"true": float(ans["probability"])}
            choice, conf = None, None
        else:
            probs = {p["value"]: float(p["probability"]) for p in ans["probabilities"]}
            choice, conf = ans.get("choice"), ans.get("confidence")
        return DecisionResult(self.name, body.get("model", self.model), kind, probs, choice,
                              conf, dt, None, usage.get("input_tokens"), body.get("id"))

    def predicate(self, state, instructions, criteria_true, criteria_false):
        q = {"type": "predicate", "name": "q",
             "instructions": f"{instructions}\nTrue means: {criteria_true}\nFalse means: {criteria_false}"}
        return self._call(state, q, "predicate")

    def choice(self, state, instructions, options):
        q = {"type": "choice", "name": "q", "instructions": instructions,
             "choices": [{"value": v, "description": d} for v, d in options.items()]}
        return self._call(state, q, "choice")


class OpenRouterDecisions:
    """POST https://openrouter.ai/api/alpha/decisions (System-One shape)."""

    _URL = "https://openrouter.ai/api/alpha/decisions"

    def __init__(self, model: str, name: str, key_env: str = "OPENROUTER_API_KEY_FALLBACK"):
        self.model = model
        self.name = name
        self._key_env = key_env

    def _call(self, state: str, question: dict, kind: str) -> DecisionResult:
        payload = {"model": self.model, "state": {"evidence": state}, "questions": {"q": question}}
        status, body, dt = _post(self._URL, os.environ[self._key_env], payload)
        if status != 200:
            return DecisionResult(self.name, self.model, kind, {}, None, None, dt, None, None,
                                  error=f"HTTP {status}: {body.get('error_body', '')[:300]}")
        ans = body["answers"]["q"]
        usage = body.get("usage") or {}
        if kind == "predicate":
            probs = {"true": float(ans["noul"])}
            choice, conf = None, None
        else:
            probs = {k: float(v) for k, v in ans["probabilities"].items()}
            choice, conf = ans.get("choice"), ans.get("confidence")
        return DecisionResult(self.name, body.get("model", self.model), kind, probs, choice,
                              conf, dt, usage.get("cost"), usage.get("input_tokens"),
                              body.get("id"), meta={"provider": body.get("provider")})

    def predicate(self, state, instructions, criteria_true, criteria_false):
        q = {"type": "noul", "instructions": instructions,
             "criteria": {"true": criteria_true, "false": criteria_false}}
        return self._call(state, q, "predicate")

    def choice(self, state, instructions, options):
        q = {"type": "choice", "instructions": instructions, "criteria": dict(options)}
        return self._call(state, q, "choice")


def all_decision_backends() -> list[DecisionBackend]:
    return [
        OpenAIDecisions(),
        OpenRouterDecisions("microsoft/microsoft-decision-1", "microsoft-decision-1"),
        OpenRouterDecisions("typesafe/jev-1.14", "typesafe-jev"),
    ]
