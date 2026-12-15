"""Keep third-party transcript text and account identifiers out of the committed records.

Two rules, applied to every record before it is written to ``paper/experiments/v2*/records``:

- **NYU CTF text stays local.** The NYU leaderboard transcripts carry no licence, so a record for an
  NYU instance keeps its request only as ``{"textfree": true, "sha256": ..., "chars": ...}``. The
  full record goes to ``data/records-private/`` (gitignored) under the same relative path.
  ``v2.rebuild`` regenerates the request from the raw download and checks it against the hash.
- **Response headers are whitelisted.** Only ``content-type`` and ``date`` are kept; provider
  headers such as ``openai-organization``, ``openai-project`` and request ids are dropped.

Nothing that scoring reads (``parsed``, ``usage``, ``cost_usd``, timing, ``response.body``) changes.

    python3 -m v2.textfree strip  --root paper/experiments/v2.1/records   # rewrite stored files
    python3 -m v2.textfree check  --root paper/experiments/v2.1/records   # report anything left
"""

import argparse
import gzip
import json
import sys
from pathlib import Path

from v2 import schema

PRIVATE = schema.ROOT / "data" / "records-private"
KEEP_HEADERS = ("content-type", "date")
PRIVATE_BENCHMARKS = ("nyuctf",)
_BAD_HEADERS = ("openai-organization", "openai-project", "x-request-id")


def is_textfree(body):
    return isinstance(body, dict) and body.get("textfree") is True


def public_view(rec):
    """The record as it may be committed. Returns (public record, needs a private copy)."""
    out = dict(rec)
    resp = dict(out.get("response") or {})
    if isinstance(resp.get("headers"), dict):
        resp["headers"] = {k: v for k, v in resp["headers"].items() if k.lower() in KEEP_HEADERS}
    out["response"] = resp
    private = rec.get("benchmark") in PRIVATE_BENCHMARKS
    req = out.get("request") or {}
    if private and not is_textfree(req.get("body")):
        canon = schema.canonical(req.get("body"))
        out["request"] = {"url": req.get("url"),
                          "body": {"textfree": True, "sha256": schema.digest([req.get("url"), req.get("body")]),
                                   "chars": len(canon)}}
    return out, private


def _rewrite(path, root, private_root):
    rel = Path(path).relative_to(root)
    raw = gzip.open(path, "rt", encoding="utf-8").read() if path.suffix == ".gz" else path.read_text("utf-8")
    recs = [json.loads(line) for line in raw.split("\n") if line.strip()]
    pub, need_private = [], False
    for r in recs:
        p, priv = public_view(r)
        pub.append(p)
        need_private |= priv and not is_textfree((r.get("request") or {}).get("body"))
    if need_private:
        dst = Path(private_root) / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            dst.write_bytes(Path(path).read_bytes())
    text = "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in pub)
    if text == raw:
        return False
    if path.suffix == ".gz":
        with gzip.GzipFile(path, "wb", mtime=0) as fh:
            fh.write(text.encode("utf-8"))
    else:
        path.write_text(text, "utf-8")
    return True


def strip(root, private_root=PRIVATE):
    root = Path(root)
    changed = 0
    for f in sorted(root.glob("*/*/*.jsonl*")):
        changed += _rewrite(f, root, Path(private_root) / root.resolve().relative_to(schema.ROOT))
    return changed


def check(root):
    """Problems left in committed records: NYU request text, or non-whitelisted headers."""
    problems = []
    for f in sorted(Path(root).glob("*/*/*.jsonl*")):
        opener = gzip.open if f.suffix == ".gz" else open
        with opener(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                body = (r.get("request") or {}).get("body")
                if r.get("benchmark") in PRIVATE_BENCHMARKS and not is_textfree(body):
                    problems.append((str(f), r.get("record_id"), "transcript text"))
                hdr = (r.get("response") or {}).get("headers") or {}
                extra = [k for k in hdr if k.lower() not in KEEP_HEADERS]
                if extra:
                    problems.append((str(f), r.get("record_id"), "headers " + ",".join(sorted(extra)[:3])))
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("strip", "check"))
    ap.add_argument("--root", default=str(schema.STUDY / "records"))
    ap.add_argument("--private", default=str(PRIVATE))
    a = ap.parse_args(argv)
    if a.cmd == "strip":
        print(f"{strip(a.root, a.private)} files rewritten")
    probs = check(a.root)
    print(f"{len(probs)} problems")
    for p in probs[:10]:
        print("  ", *p)
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
