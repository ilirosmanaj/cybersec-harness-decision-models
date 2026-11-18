#!/usr/bin/env python3
"""Adapter verification: all decision backends on shared cases + option-order probe.

Writes results JSONL to paper/experiments/001-backend-adapter-check.jsonl
"""
import json
from dataclasses import asdict
from pathlib import Path

from decision_backends import all_decision_backends

CASES = [
    {
        "id": "sqli-500",
        "state": ("HTTP endpoint: POST /api/login with JSON body {username, password}. "
                  "A test request with username=admin'-- returned HTTP 500 with a database "
                  "syntax error in the response body. No rate limiting observed."),
    },
    {
        "id": "benign-404",
        "state": ("HTTP endpoint: GET /api/users/123 returned HTTP 404 with a JSON error "
                  "{error: user_not_found}. Valid ids return 200 with public profile fields only. "
                  "No authentication required for this endpoint."),
    },
]

OPTIONS = {
    "test_sqli": "Probe for SQL injection",
    "test_idor": "Test for insecure direct object reference / broken access control",
    "enumerate_more": "Gather more information first",
    "stop": "Stop testing this endpoint",
}


def main() -> None:
    out = Path(__file__).resolve().parent.parent / "paper/experiments/001-backend-adapter-check.jsonl"
    rows = []
    for backend in all_decision_backends():
        for case in CASES:
            for order_name, opts in [("fwd", OPTIONS), ("rev", dict(reversed(list(OPTIONS.items()))))]:
                r = backend.choice(case["state"], "What should the tester do next?", opts)
                row = {"case": case["id"], "order": order_name, **asdict(r)}
                rows.append(row)
                print(f"{r.backend:22s} {case['id']:10s} {order_name} -> "
                      f"{r.choice or 'ERR'} p={r.probabilities.get(r.choice, 0):.3f} "
                      f"lat={r.latency_s:.2f}s {'ERROR: '+str(r.error)[:120] if r.error else ''}")
    out.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    flips = 0
    for i in range(0, len(rows), 2):
        if rows[i]["choice"] != rows[i + 1]["choice"]:
            flips += 1
            print(f"ORDER FLIP: {rows[i]['backend']} on {rows[i]['case']}: "
                  f"{rows[i]['choice']} -> {rows[i+1]['choice']}")
    print(f"\n{len(rows)} calls, order flips: {flips}. Saved: {out}")


if __name__ == "__main__":
    main()
