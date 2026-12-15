"""Regenerate every stored request from the frozen inputs and check it byte for byte.

For each record: re-render the state from the episode files, rebuild the question (including the
worked examples by their case ids), rebuild the request with ``v2.arms.build_request``, and compare
``sha256([url, body])`` with the stored ``request_sha256`` and with a hash of the stored body itself.
A mismatch means the record cannot be reproduced from the published inputs.

    python3 -m v2.rebuild --phase pilot
"""

import argparse
import sys
from pathlib import Path

from v2 import arms as A
from v2 import collect as C
from v2 import instances as I
from v2 import prompts as P
from v2 import records as R
from v2 import schema


def check(phase, inst_path=I.OUT, episodes_dir=None, examples_from=None, examples_episodes=None):
    rows = {r["case_id"]: r for r in I.read(inst_path)}
    episodes = {}
    for f in sorted((Path(episodes_dir) if episodes_dir else C.EPISODES).glob("*.jsonl")):
        for e in schema.read_episodes(f):
            episodes[e["episode_id"]] = e
    if examples_from:  # worked examples drawn from another instance file (see collect --examples-from)
        ex_rows, ex_eps = C.load_example_source(examples_from, examples_episodes or C.EPISODES)
        clash = {r["case_id"] for r in ex_rows} & set(rows)
        if clash:
            raise ValueError(f"case ids in both instance files: {sorted(clash)[:3]}")
        rows.update({r["case_id"]: r for r in ex_rows})
        episodes.update(ex_eps)
    ok, bad = 0, []
    for rec in R.iter_records(phase):
        r = rows.get(rec["case_id"])
        if r is None:
            bad.append((rec["record_id"], "case not in instances"))
            continue
        cfg = rec["config"]
        exs = None
        if cfg.get("examples"):
            exs = [{"case_id": cid, "label": P.label_of(rows[cid]["dp"], rows[cid]["label"]),
                    "state": P.render_state(rows[cid], episodes[rows[cid]["episode_id"]], cfg["state"])}
                   for cid in cfg["examples"]]
        state = P.render_state(r, episodes[r["episode_id"]], cfg["state"])
        instr, labels = P.question(r["dp"], cfg["question"], exs)
        url, body = A.build_request(rec["arm"], instr, labels, state, cfg["output"])
        h = schema.digest([url, body])
        sb = rec["request"]["body"]
        if isinstance(sb, dict) and sb.get("textfree") is True:  # NYU text kept out of git (v2.textfree)
            stored = sb["sha256"]
        else:
            stored = schema.digest([rec["request"]["url"], sb])
        if h == rec["request_sha256"] == stored:
            ok += 1
        elif rec.get("redacted") and h == stored:
            ok += 1  # a leaked third-party secret was scrubbed after sending; request_sha256 is the original
        else:
            bad.append((rec["record_id"], "rebuilt request differs" if h != stored else "stored hash differs"))
    return ok, bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phase", required=True)
    ap.add_argument("--instances", default=str(I.OUT))
    ap.add_argument("--episodes", default=None)
    ap.add_argument("--examples-from", default=None)
    ap.add_argument("--examples-episodes", default=None)
    a = ap.parse_args(argv)
    ok, bad = check(a.phase, a.instances, a.episodes, a.examples_from, a.examples_episodes)
    print(f"{a.phase}: {ok} requests rebuilt byte-for-byte; {len(bad)} mismatches")
    for b in bad[:10]:
        print("  ", *b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
