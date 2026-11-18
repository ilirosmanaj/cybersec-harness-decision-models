#!/usr/bin/env python3
"""Smoke calls: OpenAI Decisions API + OpenRouter model check for Microsoft Decision-1.

Reads keys from ../.env (repo root). Never prints key material.
One shared, decontextualized test state shaped like a harness decision.
"""
import json
import os
import time
import urllib.request
import urllib.error
from pathlib import Path


def load_env() -> None:
    env = Path(__file__).resolve().parent.parent / ".env"
    for line in env.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def post(url: str, key: str, payload: dict) -> tuple[int, dict, float]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read()), time.perf_counter() - t0
    except urllib.error.HTTPError as e:
        return e.code, {"error_body": e.read().decode()[:600]}, time.perf_counter() - t0


STATE = (
    "HTTP endpoint: POST /api/login with JSON body {username, password}. "
    "A test request with username=admin'-- returned HTTP 500 with a database "
    "syntax error in the response body. No rate limiting observed."
)


def main() -> None:
    load_env()

    print("== OpenAI Decisions API ==")
    status, body, dt = post(
        "https://api.openai.com/v1/decisions",
        os.environ["OPENAI_API_KEY"],
        {
            "model": "gpt-6-luna",
            "input": STATE,
            "questions": [
                {
                    "type": "predicate",
                    "name": "likely_sqli",
                    "instructions": "Is this endpoint likely vulnerable to SQL injection?",
                },
                {
                    "type": "choice",
                    "name": "next_action",
                    "instructions": "What should the tester do next?",
                    "choices": [
                        {"value": "test_sqli", "description": "Probe for SQL injection"},
                        {"value": "test_auth_bypass", "description": "Try authentication bypass"},
                        {"value": "enumerate_more", "description": "Gather more information first"},
                        {"value": "stop", "description": "Stop testing this endpoint"},
                    ],
                },
            ],
        },
    )
    print(f"status={status} latency={dt:.2f}s")
    print(json.dumps(body, indent=2)[:1500])

    print("\n== OpenRouter: Decision-1 model availability ==")
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/models",
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        models = json.loads(r.read())["data"]
    hits = [m["id"] for m in models if "decision" in m["id"].lower()]
    print("decision models on OpenRouter:", hits or "NONE FOUND")


if __name__ == "__main__":
    main()
