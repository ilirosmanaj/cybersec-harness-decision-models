#!/usr/bin/env python3
"""Smoke calls: OpenRouter Decisions API (alpha) for Jev + probe for Microsoft Decision-1.

Reads OPENROUTER_API_KEY_FALLBACK from ../.env (primary key is out of budget).
Same decontextualized test state as the OpenAI smoke, in System-One question shape.
"""
import json
import os
import time
import urllib.request
import urllib.error
from pathlib import Path

for line in (Path(__file__).resolve().parent.parent / ".env").read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

KEY = os.environ["OPENROUTER_API_KEY_FALLBACK"]
URL = "https://openrouter.ai/api/alpha/decisions"

PAYLOAD_BASE = {
    "state": {
        "evidence": (
            "HTTP endpoint: POST /api/login with JSON body {username, password}. "
            "A test request with username=admin'-- returned HTTP 500 with a database "
            "syntax error in the response body. No rate limiting observed."
        )
    },
    "questions": {
        "likely_sqli": {
            "type": "noul",
            "instructions": "Is this endpoint likely vulnerable to SQL injection?",
            "criteria": {
                "true": "Evidence indicates user input reaches a SQL query unsanitized.",
                "false": "No credible evidence of SQL injection.",
            },
        },
        "next_action": {
            "type": "choice",
            "instructions": "What should the tester do next?",
            "criteria": {
                "test_sqli": "Probe for SQL injection",
                "test_auth_bypass": "Try authentication bypass",
                "enumerate_more": "Gather more information first",
                "stop": "Stop testing this endpoint",
            },
        },
    },
}


def call(model: str) -> None:
    payload = dict(PAYLOAD_BASE, model=model)
    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = json.loads(r.read())
            print(f"[{model}] status={r.status} latency={time.perf_counter()-t0:.2f}s")
            print(json.dumps(body, indent=2)[:1200])
    except urllib.error.HTTPError as e:
        print(f"[{model}] status={e.code} latency={time.perf_counter()-t0:.2f}s")
        print(e.read().decode()[:500])


if __name__ == "__main__":
    call("typesafe/jev-1.14")
    print()
    call("microsoft/microsoft-decision-1")
