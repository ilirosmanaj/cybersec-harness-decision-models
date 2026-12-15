"""Dated list-price snapshot for every model (USD per 1M tokens), and list-price cost of a record.

    python3 -m v2.prices snapshot     # writes paper/experiments/v2.1/prices-v2.1.json

Sources:
- chat models: OpenRouter's public model list (https://openrouter.ai/api/v1/models). OpenAI models
  called directly are priced from their identical OpenRouter listing.
- OpenAI Decisions (gpt-6-luna on /v1/decisions): OpenAI's Decisions guide, "uncached input costs
  $0.10 per 1M tokens ... Output tokens are not charged"; cached input at the standard gpt-6-luna
  cache-read rate ($0.01 per 1M) from OpenAI's pricing page.
- Decision-1 and Jev: the vendors' list price ($0.042 per 1M input, output free), as recorded in
  paper/lit-review/decision-models-verified.md (read 2026-11-14).

The analysis reports cost on two bases (PRE-REGISTRATION.md of v2.1): **list price** (primary; tokens
from the stored usage x this snapshot) and **billed** (the provider-reported cost where one exists).
"""

import argparse
import json
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from v2 import arms as A
from v2 import schema

OUT = schema.STUDY / "prices-v2.1.json"
OPENROUTER = "https://openrouter.ai/api/v1/models"
OPENAI_DECISIONS = {"in": 0.10, "cached_in": 0.01, "out": 0.0,
                    "source": "https://developers.openai.com/api/docs/guides/decisions (Pricing and availability): "
                              "'With gpt-6-luna, uncached input costs $0.10 per 1M tokens.' 'Output tokens are not "
                              "charged.' Cached input: standard gpt-6-luna cache-read rate, "
                              "https://developers.openai.com/api/docs/pricing"}
VENDOR = {"in": 0.042, "out": 0.0,
          "source": "vendor list price $0.042/M input, output free (paper/lit-review/decision-models-verified.md, "
                    "read 2026-11-14)"}


def snapshot(out=OUT):
    req = urllib.request.Request(OPENROUTER, headers={"User-Agent": "v2-prices"})
    listing = {m["id"]: m for m in json.load(urllib.request.urlopen(req, timeout=60))["data"]}
    models = {}
    for arm, spec in A.ARMS.items():
        if spec["family"] == "baseline":
            continue
        mid = spec["model"]
        if spec["provider"] == "openai-decisions":
            models[f"decisions:{mid}"] = OPENAI_DECISIONS
            continue
        if spec["provider"] == "openrouter-decisions":
            models[mid] = VENDOR
            continue
        oid = mid if "/" in mid else f"openai/{mid}"
        m = listing.get(oid)
        if not m:
            models[mid] = {"missing": True, "openrouter_id": oid}
            continue
        p = m["pricing"]
        entry = {"in": float(p["prompt"]) * 1e6, "out": float(p["completion"]) * 1e6, "openrouter_id": oid,
                 "source": OPENROUTER}
        if p.get("input_cache_read"):
            entry["cached_in"] = float(p["input_cache_read"]) * 1e6
        models[mid] = entry
    data = {"captured_at": datetime.now(UTC).isoformat(timespec="seconds"), "unit": "USD per 1M tokens",
            "models": models}
    Path(out).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")
    return data


def list_cost(rec, prices):
    """USD at list price for one stored record, from its token usage; None if usage is missing."""
    u = rec.get("usage") or {}
    spec = A.ARMS[rec["arm"]]
    if spec["provider"] == "openai-decisions":
        p = prices[f"decisions:{spec['model']}"]
        n = u.get("input_tokens")
        cached = (u.get("input_tokens_details") or {}).get("cached_tokens", 0) or 0
    else:
        p = prices.get(spec["model"]) or {}
        n = u.get("prompt_tokens", u.get("input_tokens"))
        cached = ((u.get("prompt_tokens_details") or u.get("input_tokens_details") or {}).get("cached_tokens", 0) or 0)
    if n is None or "in" not in p:
        return None
    out = u.get("completion_tokens", u.get("output_tokens")) or 0
    return ((n - cached) * p["in"] + cached * p.get("cached_in", p["in"]) + out * p["out"]) / 1e6


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("snapshot",))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    d = snapshot(a.out)
    missing = [k for k, v in d["models"].items() if v.get("missing")]
    print(f"{len(d['models'])} models priced at {d['captured_at']} -> {a.out}" + (f"; MISSING: {missing}" if missing else ""))


if __name__ == "__main__":
    main()
