#!/usr/bin/env python3
"""Sidecar collection of a GLM-5.3 decision arm via the OpenRouter Chat Completions API.

A contemporary frontier general model from a *different lab family* (Zhipu/Z.ai, not a US frontier
lab) as a decision contestant, collected like the ``claude-opus`` and ``gpt6-sol`` sidecars: it never
touches the frozen ``ARMS`` schedule, so it cannot invalidate any existing journal. It reuses the
frozen per-card option order (pulled from ``matched_evidence.schedule`` filtered to one arm) and
writes a separate append-only journal per decision point, read back only at score time.

Its reason for being here: GPT-6.2 Sol refuses a large share of the offensive-security transcripts on
HTTP 400 ``cyber_policy``, so its DP-2 coverage is partial. GLM-5.3 answers those same cards, which
lets the study separate "the stop decision is hard" from "the model refused to make it" -- the model
answers full-coverage where Sol could not.

It is a *different access configuration* than the three production decision services:
  1. transport/endpoint : OpenRouter Chat Completions (``/api/v1/chat/completions``);
  2. credential         : ``OPENROUTER_API_KEY_FALLBACK``;
  3. model              : ``z-ai/glm-5.3`` -- a general chat/reasoning model, not decision-tuned;
  4. output constraint  : one explicit "single label only" line, the chat-API equivalent of the
                          other arms' structured single choice.

OpenRouter returns a per-call ``usage.cost``, captured as ``cost_usd``. Stdlib only; no key logged.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import decision_backends  # noqa: F401  -- import runs _load_env(), reading repo-root .env
import harness_corpus as hc
import matched_evidence as me
from pilot_evidence import canonical, digest, read_lines

ARM = "glm"
MODEL = "z-ai/glm-5.3"
ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
KEY_ENV = "OPENROUTER_API_KEY_FALLBACK"
MAX_TOKENS = 4096  # generous headroom: GLM-5.3 spends reasoning tokens (~400 typical) before the label
OUTPUT_LINE = "Respond with exactly one of the labels above, as a single word, and nothing else."
WORKERS = 8
MAX_ATTEMPTS = 2


def _journal(corpus, dp):
    return Path(corpus) / "collection" / dp.lower() / f"{ARM}.jsonl"


def request_for(body, opts, task):
    """(endpoint, Chat Completions payload) for one card -- same question+label presentation as the
    other arms, with the single-label output line appended and the chat message shape."""
    state = canonical(body).decode()
    choices = {k: task.labels[k] for k in opts}
    system = (
        task.question
        + "\n"
        + "\n".join(f"{k}: {v}" for k, v in choices.items())
        + "\n"
        + OUTPUT_LINE
    )
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": state},
        ],
        "max_tokens": MAX_TOKENS,
    }
    return ENDPOINT, payload


def base_fields(cid, card, opts, task):
    return {
        "case_id": cid,
        "card_sha256": digest(canonical(card)),
        "arm": ARM,
        "requested_model": MODEL,
        "option_order": opts,
        "rubric": task.version,
        "question_sha256": digest(canonical([task.question, task.labels])),
        "request_sha256": digest(canonical(request_for(card, opts, task))),
    }


def _post(payload, timeout=90):
    import time

    key = os.environ[KEY_ENV]
    req = urllib.request.Request(
        ENDPOINT,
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
    except Exception as e:
        return -1, {"error_body": f"{type(e).__name__}: {e}"}, time.perf_counter() - t0


def _message(response):
    """(content, finish_reason, refusal) from a chat completion, defensively."""
    choices = response.get("choices") or []
    if not choices or not isinstance(choices[0], dict):
        return "", None, None
    ch = choices[0]
    msg = ch.get("message") or {}
    content = msg.get("content") if isinstance(msg.get("content"), str) else ""
    return content or "", ch.get("finish_reason"), msg.get("refusal")


def parse(response, labels):
    content, finish, refusal = _message(response)
    if refusal:
        return None, "refusal"
    if finish == "content_filter":
        return None, "refusal"
    if finish == "length" and not content.strip():
        return None, "incomplete"
    norm = content.strip().strip(".").lower().replace(" ", "-")
    return (norm, "ok") if norm in labels else (None, "invalid-label")


def attempt(body, opts, task):
    url, payload = request_for(body, opts, task)
    status, response, latency = _post(payload)
    response = response if isinstance(response, dict) else {}
    usage = response.get("usage") if isinstance(response.get("usage"), dict) else {}
    entry = {
        "started_at": me.timestamp(),
        "http": status,
        "latency_s": latency,
        "cost_usd": usage.get("cost") if isinstance(usage.get("cost"), (int, float)) else None,
        "cost_source": "openrouter" if isinstance(usage.get("cost"), (int, float)) else "unavailable",
        "endpoint": url,
        "returned_model": response.get("model"),
        "request_id": response.get("id"),
        "usage": usage,
        "prediction": None,
        "probabilities": None,
    }
    if status == -1:
        kind = str(response.get("error_body", "")).partition(":")[0]
        entry["status"] = (
            "invalid-response" if kind in ("JSONDecodeError", "UnicodeDecodeError") else "transport-error"
        )
        entry["error_type"] = kind
    elif status != 200:
        entry["status"] = f"http-{status}"
        try:
            code = json.loads(response.get("error_body", "")).get("error", {}).get("code")
            if isinstance(code, (int, str)) and len(str(code)) < 80:
                entry["error_code"] = code
        except (ValueError, AttributeError):
            pass
    else:
        try:
            entry["prediction"], entry["status"] = parse(response, task.labels)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError):
            entry["status"] = "invalid-response"
        rm = entry["returned_model"]
        if rm and not str(rm).startswith(MODEL):
            entry["status"], entry["prediction"] = "model-mismatch", None
        content, finish, _ = _message(response)
        entry["finish_reason"] = finish
        entry["final_content_sha256"] = digest(content.encode())
        entry["final_content_length"] = len(content)
    return entry


def _load(path, cards, task):
    done, starts = {}, {}
    if not path.exists():
        return done, starts
    for row in read_lines(path):
        cid = row["case_id"]
        if cid in cards:
            base = base_fields(cid, cards[cid], row.get("option_order"), task)
            if any(row.get(k) != v for k, v in base.items()):
                raise ValueError(f"Journal row for {cid} differs from measurement design")
        if row["event"] == "start":
            starts[cid] = starts.get(cid, 0) + 1
        elif row["event"] == "end":
            done[cid] = row["result"]
    return done, starts


def _complete(result):
    return bool(result) and result.get("status") not in {"transport-error", "interrupted-unknown"}


def collect(args):
    corpus = Path(args.corpus)
    if not os.environ.get(KEY_ENV):
        raise ValueError(f"Missing {KEY_ENV}")
    rows = hc.manifest_rows(corpus)
    total = 0
    for dp, task in hc.TASKS.items():
        cards = hc._cards_for([r for r in rows if r["dp"] == dp], dp)
        if not cards:
            continue
        opts_by = {cid: opts for cid, arm, opts in me.schedule(cards, task) if arm == "claude"}
        path = _journal(corpus, dp)
        path.parent.mkdir(parents=True, exist_ok=True)
        done, starts = _load(path, cards, task)
        counter = dict(starts)
        pending = [
            cid for cid in sorted(cards)
            if not _complete(done.get(cid)) and counter.get(cid, 0) < MAX_ATTEMPTS
        ]
        lock = threading.Lock()
        with path.open("a") as fp:

            def write(obj):
                fp.write(json.dumps(obj, ensure_ascii=False) + "\n")
                fp.flush()
                os.fsync(fp.fileno())

            def run(cid):
                base = base_fields(cid, cards[cid], opts_by[cid], task)
                with lock:
                    n = counter[cid] = counter.get(cid, 0) + 1
                    write(dict(base, event="start", number=n))
                result = attempt(cards[cid], opts_by[cid], task)
                with lock:
                    write(dict(base, event="end", number=n, result=result))
                return result["status"]

            with ThreadPoolExecutor(max_workers=WORKERS) as pool:
                statuses = list(pool.map(run, pending))
        ok = sum(1 for s in statuses if s == "ok")
        bad = sum(1 for s in statuses if s != "ok")
        print(f"{dp}: {len(pending)} calls ({ok} ok, {bad} other) -> {path.relative_to(corpus)}")
        total += len(pending)
    if total == 0:
        print("Nothing pending; journals already complete.")
    return 0


def predictions(corpus, dp, cards, task):
    path = _journal(corpus, dp)
    done, _ = _load(path, cards, task)
    out = {}
    for cid, result in done.items():
        if result.get("status") == "ok" and result.get("prediction") in task.labels:
            out[cid] = result["prediction"]
    return out


def status(args):
    corpus = Path(args.corpus)
    rows = hc.manifest_rows(corpus)
    for dp, task in hc.TASKS.items():
        cards = hc._cards_for([r for r in rows if r["dp"] == dp], dp)
        if not cards:
            continue
        done, _ = _load(_journal(corpus, dp), cards, task)
        from collections import Counter

        tally = Counter(r.get("status") for r in done.values())
        print(f"{dp}: {len(done)}/{len(cards)} cards resolved  {dict(tally)}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("collect", collect), ("status", status)):
        p = sub.add_parser(name)
        p.add_argument("--corpus", default=str(hc.DEFAULT_CORPUS))
        p.set_defaults(fn=fn)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
