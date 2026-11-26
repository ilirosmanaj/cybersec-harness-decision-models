#!/usr/bin/env python3
"""Sidecar re-collection of a Claude decision arm via the direct Anthropic Messages API.

Amendment to the frozen harness-eval design (git tag: harness-eval-freeze). See
``paper/experiments/harness-eval/AMENDMENT-claude.md`` for the full account. In short:

* The frozen ``claude`` arm (``anthropic/claude-sonnet-5.5`` via OpenRouter) returns
  ``content_filter`` on ~all cards.
* A direct-Anthropic probe of that *same* model (``claude-sonnet-5-5``) returns
  ``stop_reason="refusal"`` at the model layer -- on both decision points, both targets,
  bare and with an accurate authorized-assessment framing. So the empty coverage is a
  model-level refusal, not an OpenRouter artifact.
* ``claude-opus-4-8`` via the same direct API answers the task cleanly, so it is collected
  here as the arm ``claude-opus``.

This module does NOT touch the frozen schedule, the three production arms, or their journals.
It writes a separate append-only journal per decision point and is read back only at score
time. It is honestly a *different access configuration* than the three production decision
APIs, on every axis, and the amendment states each one:

  1. transport/endpoint : direct Anthropic Messages API, not OpenRouter / the Decisions APIs;
  2. credential         : a dedicated research key (``ANTHROPIC_RESEARCH_KEY``);
  3. model              : ``claude-opus-4-8`` -- NOT the frozen arm's Sonnet 5.5;
  4. output constraint  : one explicit "single label only" line appended to the question,
                          the chat-API equivalent of the other arms' structured choice.

Stdlib only; no key material is ever logged.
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

ARM = "claude-opus"
MODEL = "claude-opus-4-8"
ENDPOINT = "https://api.anthropic.com/v1/messages"
KEY_ENV = "ANTHROPIC_RESEARCH_KEY"
ANTHROPIC_VERSION = "2023-06-01"
MAX_TOKENS = 64
# The chat-API equivalent of the structured single-choice interface the other three arms are
# given. Recorded verbatim in each request_sha256; see the amendment for why it is fair.
OUTPUT_LINE = "Respond with exactly one of the labels above, as a single word, and nothing else."
WORKERS = 8
MAX_ATTEMPTS = 2  # retry transport errors once; a refusal/answer is terminal.


def _journal(corpus, dp):
    return Path(corpus) / "collection" / dp.lower() / f"{ARM}.jsonl"


def request_for(body, opts, task):
    """(endpoint, Anthropic Messages payload) for one card. Mirrors the frozen claude arm's
    question+label presentation; adds the single-label output line and uses the Messages shape."""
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
        "max_tokens": MAX_TOKENS,
        "system": system,
        "messages": [{"role": "user", "content": state}],
    }
    return ENDPOINT, payload


def base_fields(cid, card, opts, task):
    """Audit fingerprint for a journal row -- same shape as matched_evidence.base_fields."""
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


def _post(payload, timeout=60):
    """POST to the Anthropic Messages API. Returns (status, dict, latency) like decision_backends._post,
    but with Anthropic's x-api-key / anthropic-version headers instead of a Bearer token."""
    import time

    key = os.environ[KEY_ENV]
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode(),
        headers={
            "x-api-key": key,
            "anthropic-version": ANTHROPIC_VERSION,
            "content-type": "application/json",
        },
        method="POST",
    )
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read()), time.perf_counter() - t0
    except urllib.error.HTTPError as e:
        return e.code, {"error_body": e.read().decode()[:800]}, time.perf_counter() - t0
    except Exception as e:  # transport errors are data, not crashes
        return -1, {"error_body": f"{type(e).__name__}: {e}"}, time.perf_counter() - t0


def parse(response, labels):
    """(choice, status). Strict: a valid label only when the model returns exactly one, after
    minimal normalization (trim, drop a trailing period, lowercase, space->hyphen)."""
    stop = response.get("stop_reason")
    content = response.get("content") or []
    text = "".join(
        b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"
    )
    if stop == "refusal":
        return None, "refusal"
    if stop == "max_tokens":
        return None, "incomplete"
    norm = text.strip().strip(".").lower().replace(" ", "-")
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
        "cost_usd": None,
        "cost_source": "unavailable",
        "endpoint": url,
        "returned_model": response.get("model"),
        "request_id": response.get("id"),
        "stop_reason": response.get("stop_reason"),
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
            code = json.loads(response.get("error_body", "")).get("error", {}).get("type")
            if isinstance(code, (int, str)) and len(str(code)) < 80:
                entry["error_code"] = code
        except (ValueError, AttributeError):
            pass
    else:
        try:
            entry["prediction"], entry["status"] = parse(response, task.labels)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError):
            entry["status"] = "invalid-response"
        if entry["returned_model"] and entry["returned_model"] != MODEL:
            entry["status"], entry["prediction"] = "model-mismatch", None
        content = response.get("content") or []
        text = "".join(
            b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"
        )
        entry["final_content_sha256"] = digest(text.encode())
        entry["final_content_length"] = len(text)
    return entry


def _load(path, cards, task):
    """Reconcile an existing journal. Returns (done, starts) keyed by case id. Validates every
    row's fingerprint against the recomputed plan, so a design drift is caught, not silently used."""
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
            cid
            for cid in sorted(cards)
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
        ref = sum(1 for s in statuses if s == "refusal")
        print(f"{dp}: {len(pending)} calls ({ok} ok, {ref} refusal) -> {path.relative_to(corpus)}")
        total += len(pending)
    if total == 0:
        print("Nothing pending; journals already complete.")
    return 0


def predictions(corpus, dp, cards, task):
    """{case_id: choice} for every card this arm answered with a valid label. Used by scoring."""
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
