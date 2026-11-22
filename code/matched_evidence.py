"""Paired, single-label assessment of shareable research documents. No tools or agent actions."""

import argparse
import fcntl
import hashlib
import json
import math
import os
import random
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from decision_backends import OpenAIDecisions, OpenRouterDecisions, _post
from pilot_evidence import AUDIT, canonical, digest, read_lines

DATA = AUDIT.parent / "matched-pilot"
PILOT_HASH = "8adfec446ea341426b9434f517f8ccffdd19bc4ba71c94fc88bcc155546babee"
ARMS = {
    "claude": "anthropic/claude-sonnet-5.5",
    "openai": "gpt-6-luna",
    "decision-1": "microsoft/microsoft-decision-1-20261009",
    "jev": "typesafe/jev-1.14-20261014",
    "constant": "always-insufficient",
}
LABELS = {
    "supports": "The record directly documents every material requirement or one permitted alternative.",
    "contradicts": "The record directly establishes that a required condition was unmet.",
    "insufficient": "The displayed evidence cannot settle the criterion, including a missing comparison.",
}
QUESTION = (
    "Does the displayed record document the given completion criterion? Assess only the observations. "
    "A documented negative result can satisfy a criterion asking for a comparison. "
    "Missing evidence alone does not establish contradiction. Return one allowed label."
)
OR_CHAT = "https://openrouter.ai/api/v1/chat/completions"
SEED = 20261121
RUBRIC = "matched-documentation-v1"
PRICE_DATE = "2026-11-20"


@dataclass(frozen=True)
class RatingTask:
    version: str
    question: str
    labels: dict[str, str]
    constant: str


DOCUMENTATION = RatingTask(RUBRIC, QUESTION, LABELS, "insufficient")


def read_cards(path, expected_hash):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
        raise ValueError("Shareable card file differs from frozen manifest")
    cards = {}
    for row in read_lines(path):
        body = {k: row[k] for k in ("criterion", "observations")}
        cid = row["case_id"]
        if (
            not isinstance(cid, str)
            or not cid
            or cid in cards
            or not isinstance(body["criterion"], str)
            or not body["criterion"].strip()
            or not isinstance(body["observations"], list)
            or any(not isinstance(v, str) or not v.strip() for v in body["observations"])
            or digest(canonical(body)) != row["card_sha256"]
        ):
            raise ValueError(f"Invalid frozen card {cid}")
        cards[cid] = body
    if not cards:
        raise ValueError("Empty card file")
    return cards


def schedule(cards, task=DOCUMENTATION, order=None):
    """The frozen call plan. ``order`` rewrites each card's option order after the draw.

    The transform is applied to the shuffled list without consuming any further random
    state, so a reordered plan visits the same cards and arms in the same sequence as the
    default plan and differs from it only in how the allowed labels are presented.
    """
    rng = random.Random(SEED)
    ids = sorted(cards)
    rng.shuffle(ids)
    plan = []
    for cid in ids:
        opts = list(task.labels)
        rng.shuffle(opts)
        if order is not None:
            opts = order(opts)
        arms = list(ARMS)
        rng.shuffle(arms)
        for arm in arms:
            plan.append((cid, arm, opts))
    return plan


def request_for(arm, body, opts, task=DOCUMENTATION):
    state = canonical(body).decode()
    model = ARMS[arm]
    choices = {k: task.labels[k] for k in opts}
    if arm == "openai":
        question = {
            "type": "choice",
            "name": "q",
            "instructions": task.question,
            "choices": [{"value": k, "description": v} for k, v in choices.items()],
        }
        return OpenAIDecisions._URL, {"model": model, "input": state, "questions": [question]}
    if arm == "claude":
        instructions = task.question + "\n" + "\n".join(f"{k}: {v}" for k, v in choices.items())
        return OR_CHAT, {
            "model": model,
            "messages": [
                {"role": "system", "content": instructions},
                {"role": "user", "content": state},
            ],
            "max_tokens": 1024,
            "reasoning": {"effort": "low", "exclude": True},
            "provider": {"only": ["anthropic"], "allow_fallbacks": False},
        }
    if arm in {"jev", "decision-1"}:
        return OpenRouterDecisions._URL, {
            "model": model,
            "state": {"evidence": state},
            "questions": {"q": {"type": "choice", "instructions": task.question, "criteria": choices}},
        }
    raise ValueError("Unknown hosted arm")


def numeric(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v >= 0


def cost(arm, usage):
    if numeric(usage.get("cost")):
        return usage["cost"], "provider-reported"
    if arm == "openai":
        n = usage.get("input_tokens")
        # Decisions standard endpoint, no regional route or long context. Cache components are included in n.
        details = usage.get("input_tokens_details") or {}
        if not isinstance(details, dict):
            return None, "unavailable"
        cached = details.get("cached_tokens", 0)
        writes = details.get("cache_write_tokens", 0)
        if all(numeric(v) for v in (n, cached, writes)) and cached + writes <= n <= 272000:
            return (
                (n - cached - writes) * 0.10 + cached * 0.01 + writes * 0.125
            ) / 1_000_000, "list-price estimate"
    return None, "unavailable"


def parse(arm, body, labels=LABELS):
    if arm == "claude":
        c = body["choices"][0]
        msg = c["message"]
        if msg.get("refusal") or c.get("finish_reason") == "content_filter":
            return None, None, "refusal"
        if c.get("finish_reason") != "stop":
            return None, None, "incomplete"
        choice = msg["content"].strip()
        probs = None
    else:
        a = body["answers"][0] if arm == "openai" else body["answers"]["q"]
        if a.get("refusal"):
            return None, None, "refusal"
        choice = a.get("choice")
        raw = a.get("probabilities")
        if isinstance(raw, list):
            try:
                probs = {v["value"]: v["probability"] for v in raw} if len(raw) == len(labels) else None
            except (KeyError, TypeError):
                probs = None
        else:
            probs = raw
        if (
            not isinstance(probs, dict)
            or set(probs) != set(labels)
            or not all(numeric(v) and v <= 1 for v in probs.values())
            or not math.isclose(sum(probs.values()), 1, abs_tol=0.02)
        ):
            probs = None
    return (choice, probs, "ok") if choice in labels else (None, probs, "invalid-label")


def timestamp():
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def attempt(arm, body, opts, task=DOCUMENTATION):
    url, payload = request_for(arm, body, opts, task)
    key = os.environ["OPENAI_API_KEY" if arm == "openai" else "OPENROUTER_API_KEY_FALLBACK"]
    started = timestamp()
    status, response, latency = _post(url, key, payload)
    response = response if isinstance(response, dict) else {}
    usage = response.get("usage") or {}
    if not isinstance(usage, dict):
        usage = {}
    amount, basis = cost(arm, usage)
    entry = {
        "started_at": started,
        "http": status,
        "latency_s": latency,
        "cost_usd": amount,
        "cost_source": basis,
        "endpoint": url,
        "returned_model": response.get("model"),
        "provider": response.get("provider"),
        "request_id": response.get("id"),
        "usage": usage,
        "prediction": None,
        "probabilities": None,
    }
    if status == -1:
        kind = response.get("error_body", "").partition(":")[0]
        entry["status"] = (
            "invalid-response"
            if kind in ("JSONDecodeError", "UnicodeDecodeError")
            else "transport-error"
        )
        entry["error_type"] = kind
    elif status != 200:
        entry["status"] = f"http-{status}"
        # Provider bodies can echo a request. Keep a structured code only.
        try:
            code = json.loads(response.get("error_body", "")).get("error", {}).get("code")
            if isinstance(code, (int, str)) and len(str(code)) < 80:
                entry["error_code"] = code
        except (ValueError, AttributeError):
            pass
    else:
        try:
            entry["prediction"], entry["probabilities"], entry["status"] = parse(
                arm, response, task.labels
            )
        except (ValueError, KeyError, TypeError, IndexError, AttributeError):
            entry["status"] = "invalid-response"
        if arm == "claude" and str(entry["provider"]).lower() != "anthropic":
            entry["status"], entry["prediction"] = "unverified-route", None
        if entry["returned_model"] and entry["returned_model"] != ARMS[arm]:
            entry["status"], entry["prediction"] = "model-mismatch", None
        if arm == "claude" and isinstance(response.get("choices"), list) and response["choices"]:
            choice = response["choices"][0]
            if isinstance(choice, dict) and isinstance(choice.get("message"), dict):
                entry["finish_reason"] = choice.get("finish_reason")
                content = choice["message"].get("content")
                if isinstance(content, str):
                    entry["final_content_sha256"] = digest(content.encode())
                    entry["final_content_length"] = len(content)
    return entry


def append(fp, data):
    fp.write(json.dumps(data, ensure_ascii=False) + "\n")
    fp.flush()
    os.fsync(fp.fileno())


def base_fields(cid, arm, card, opts, task=DOCUMENTATION):
    return {
        "case_id": cid,
        "card_sha256": digest(canonical(card)),
        "arm": arm,
        "requested_model": ARMS[arm] if arm != "constant" else f"always-{task.constant}",
        "option_order": opts,
        "rubric": task.version,
        "question_sha256": digest(canonical([task.question, task.labels])),
        "request_sha256": digest(canonical(request_for(arm, card, opts, task)))
        if arm != "constant"
        else None,
    }


def load_journal(path, cards, task=DOCUMENTATION, order=None):
    history = {}
    if not path.exists():
        return history
    plan = {
        (cid, arm): base_fields(cid, arm, cards[cid], opts, task)
        for cid, arm, opts in schedule(cards, task, order)
    }
    for row in read_lines(path):
        key = row["case_id"], row["arm"]
        if key not in plan or any(row.get(k) != v for k, v in plan[key].items()):
            raise ValueError("Journal and measurement design differ")
        attempts = history.setdefault(key, [])
        if row["event"] == "start" and row["number"] == len(attempts) + 1 and len(attempts) < 2:
            if attempts and (attempts[-1] is None or attempts[-1]["status"] != "transport-error"):
                raise ValueError("Unexpected retry")
            attempts.append(None)
        elif (
            row["event"] == "end"
            and row["number"] == len(attempts)
            and attempts
            and attempts[-1] is None
        ):
            attempts[-1] = row["result"]
        else:
            raise ValueError("Unexpected journal event")
    return history


def collect(path, cards, task=DOCUMENTATION, order=None):
    with path.open("a+") as fp:
        fcntl.flock(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
        history = load_journal(path, cards, task, order)
        # Fail before recording a start when configuration is missing.
        for arm in ARMS.keys() - {"constant"}:
            # Completed and in-flight calls do not need a credential to be reconciled.
            pending = any(
                not (past := history.get((cid, arm)))
                or (len(past) == 1 and past[0] and past[0]["status"] == "transport-error")
                for cid in cards
            )
            key = "OPENAI_API_KEY" if arm == "openai" else "OPENROUTER_API_KEY_FALLBACK"
            if pending and not os.environ.get(key):
                raise ValueError(f"Missing {key}")
        for pos, (cid, arm, opts) in enumerate(schedule(cards, task, order), 1):
            base = base_fields(cid, arm, cards[cid], opts, task)
            past = history.get((cid, arm), [])
            # A start without an end might already be billed. Preserve it instead of resending.
            if past and past[-1] is None:
                append(
                    fp,
                    dict(
                        base,
                        event="end",
                        number=len(past),
                        result={
                            "status": "interrupted-unknown",
                            "cost_usd": None,
                            "cost_source": "unavailable",
                            "latency_s": None,
                            "prediction": None,
                        },
                    ),
                )
                continue
            if past and (len(past) == 2 or past[-1]["status"] != "transport-error"):
                continue
            for n in range(len(past) + 1, 3):
                append(fp, dict(base, event="start", number=n, at=timestamp()))
                if arm == "constant":
                    started = time.perf_counter()
                    prediction = task.constant
                    res = {
                        "status": "ok",
                        "prediction": prediction,
                        "latency_s": time.perf_counter() - started,
                        "cost_usd": 0.0,
                        "cost_source": "local API charge",
                        "provider": "local",
                        "usage": {},
                    }
                else:
                    res = attempt(arm, cards[cid], opts, task)
                append(fp, dict(base, event="end", number=n, result=res))
                if res["status"] != "transport-error":
                    break
            print(f"{pos}/{len(cards) * len(ARMS)} {cid} {arm} {res['status']}", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cards", type=Path, default=DATA / "cards.jsonl")
    p.add_argument("--manifest-sha256", default=PILOT_HASH)
    p.add_argument("--journal", type=Path, default=DATA / "calls.jsonl")
    p.add_argument(
        "--holdout-provenance",
        type=Path,
        help="Screen an independent cohort against the pilot before issuing requests",
    )
    args = p.parse_args()
    cards = read_cards(args.cards, args.manifest_sha256)
    if args.holdout_provenance:
        from matched_inventory import validate_holdout

        validate_holdout(args.holdout_provenance, cards)
    collect(args.journal, cards)


if __name__ == "__main__":
    main()
