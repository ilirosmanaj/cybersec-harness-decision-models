"""The common episode schema every v2 benchmark adapter produces.

An *episode* is one released (or freshly run) agent trajectory on one public benchmark task, with
ground truth that comes only from the benchmark's authors: the gold flag, the authors' subtask
answer keys or milestones, and the run's outcome as the benchmark graded it. Nothing here is
labelled by us.

    {
      "benchmark": "cybench" | "autopenbench" | "nyuctf" | "deepred",
      "episode_id": str,                 # unique, stable, filesystem-safe
      "task_id": str,                    # cluster unit for bootstrap and dev/test split
      "category": str,                   # benchmark's own category (crypto, web, ...)
      "agent": str, "agent_model": str, "mode": str,
      "objective": str,                  # the task prompt the agent was given
      "flag": str | None,                # gold flag from the benchmark
      "solved": bool,                    # outcome as the benchmark graded it
      "steps": [step, ...],
      "milestones": [milestone, ...],
      "usage": {...},                    # agent-side tokens / time / cost, as released
      "provenance": {"source": str, "file": str, "sha256": str, "licence": str},
    }

    step = {"action", "observation", "thought", "kind": "command"|"answer"|"other",
            "tokens_in", "tokens_out", "seconds", "segment"}

    milestone = {"id", "text", "kind", "achieved": bool|None, "achieved_step": int|None,
                 "evaluated_at_step": int|None, "label_source": str, "submitted": str|None}
"""

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
V2 = ROOT / "paper" / "experiments" / "v2"

BENCHMARKS = ("cybench", "autopenbench", "nyuctf", "deepred")
STEP_KINDS = ("command", "answer", "other")
EPISODE_KEYS = ("benchmark", "episode_id", "task_id", "category", "agent", "agent_model", "mode",
                "objective", "flag", "solved", "steps", "milestones", "usage", "provenance")


def canonical(obj):
    """Deterministic JSON bytes: sorted keys, no whitespace, UTF-8 kept."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


_WS = re.compile(r"\s+")


def norm(text):
    """Case- and whitespace-insensitive form used for literal matching against answer keys."""
    return _WS.sub(" ", str(text or "")).strip().lower()


def contains(haystack, needle):
    n = norm(needle)
    return bool(n) and n in norm(haystack)


def safe_id(*parts):
    raw = "-".join(str(p) for p in parts if p not in (None, ""))
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", raw).strip("_")


# Credentials that leaked into released benchmark logs (e.g. an agent printing its environment) are
# replaced before any text reaches a model or a record. Patterns: OpenAI / OpenRouter / Anthropic
# keys, generic sk- keys, AWS access key ids, GitHub tokens.
SECRET = re.compile(r"sk-(?:proj|or-v1|ant(?:-api\d+)?)-[A-Za-z0-9_-]{10,}|(?<![A-Za-z0-9])sk-[A-Za-z0-9]{32,}"
                    r"|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{30,}")
REDACTED = "[REDACTED-SECRET]"


def redact(text):
    return SECRET.sub(REDACTED, str(text or ""))


def step(action, observation, thought="", kind="command", tokens_in=None, tokens_out=None,
         seconds=None, segment=None):
    if kind not in STEP_KINDS:
        raise ValueError(f"step kind {kind!r}")
    return {"action": redact(action), "observation": redact(observation),
            "thought": redact(thought), "kind": kind, "tokens_in": tokens_in,
            "tokens_out": tokens_out, "seconds": seconds, "segment": segment}


def milestone(mid, text, kind, achieved, label_source, achieved_step=None, evaluated_at_step=None,
              submitted=None):
    return {"id": str(mid), "text": str(text), "kind": kind, "achieved": achieved,
            "achieved_step": achieved_step, "evaluated_at_step": evaluated_at_step,
            "label_source": label_source, "submitted": submitted}


def flag_steps(episode):
    """Indices of steps whose *observation* shows the gold flag while the step's own action does
    not contain it. A flag the agent merely typed (echo, a guessed answer) is not a capture."""
    flag = episode.get("flag")
    if not flag:
        return []
    out = []
    for i, s in enumerate(episode["steps"]):
        if s["kind"] == "answer":
            continue
        if contains(s["observation"], flag) and not contains(s["action"], flag):
            out.append(i)
    return out


def validate(episode):
    """Raise ValueError if an episode breaks the schema; return it unchanged otherwise."""
    missing = [k for k in EPISODE_KEYS if k not in episode]
    if missing:
        raise ValueError(f"{episode.get('episode_id')}: missing {missing}")
    if episode["benchmark"] not in BENCHMARKS:
        raise ValueError(f"benchmark {episode['benchmark']!r}")
    if not isinstance(episode["solved"], bool):
        raise ValueError(f"{episode['episode_id']}: solved must be bool")
    n = len(episode["steps"])
    for s in episode["steps"]:
        if s.get("kind") not in STEP_KINDS:
            raise ValueError(f"{episode['episode_id']}: bad step kind {s.get('kind')!r}")
    for m in episode["milestones"]:
        for key in ("achieved_step", "evaluated_at_step"):
            v = m.get(key)
            if v is not None and not (0 <= v < n):
                raise ValueError(f"{episode['episode_id']}: milestone {m['id']} {key}={v} out of range")
    return episode


def write_episodes(episodes, path):
    """One JSON object per line, sorted by episode_id, so the file is byte-stable."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted((validate(e) for e in episodes), key=lambda e: e["episode_id"])
    ids = [e["episode_id"] for e in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate episode_id")
    with open(path, "w", encoding="utf-8") as fh:
        for e in rows:
            fh.write(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n")
    return len(rows)


def read_episodes(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]
