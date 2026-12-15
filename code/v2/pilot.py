"""Apply the pre-registered pilot screen and write PILOT.md.

Rule (fixed before the pilot ran, in the study plan): a model enters the main study only if it
gives a usable label on at least 90% of the pilot's dev cards (100 per decision point, default
config). Refusals, off-format answers and truncations all count against it; transient transport
failures that were retried to success do not. Models below the bar are reported in an appendix only.

    python3 -m v2.pilot [--phase pilot] [--out paper/experiments/v2/PILOT.md]
"""

import argparse
from pathlib import Path

from v2 import arms as A
from v2 import instances as I
from v2 import schema
from v2 import score as S

THRESHOLD = 0.90


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phase", default="pilot")
    ap.add_argument("--out", default=str(schema.STUDY / "PILOT.md"))
    a = ap.parse_args(argv)
    inst = I.read()
    res = S.collect_phase(a.phase, inst)
    rows, keep, drop = [], [], []
    for arm, by_cfg in sorted(res.items()):
        m = next(iter(by_cfg.values()))["all"]
        ok = (m["coverage"] or 0) >= THRESHOLD
        (keep if ok else drop).append(arm)
        rows.append(f"| {arm} | {A.ARMS[arm]['family']} | {A.ARMS[arm]['model']} | {m['answered']}/{m['n']} "
                    f"| {100 * m['coverage']:.1f}% | {m['refusal']} | {m['invalid']} | {m['other']} | "
                    f"{'main study' if ok else 'appendix only'} |")
    unavailable = [f"- `{n}` ({s['model']}): {s['unavailable']}" for n, s in A.ARMS.items() if s.get("unavailable")]
    text = [
        "# Pilot screen (pre-registered refusal / coverage gate)", "",
        f"Phase `{a.phase}`: 100 dev cards per decision point (D1-D4), default config "
        f"`full:plain:label`, every model asked the same 400 cards. Rule: usable label on >= "
        f"{int(THRESHOLD * 100)}% of cards to enter the main study.", "",
        "| Model | Family | Model id | Usable | Coverage | Refused | Off-format / cut off | Other | Decision |",
        "|---|---|---|---:|---:|---:|---:|---:|---|", *rows, "",
        f"**Main study roster ({len(keep)}):** " + ", ".join(f"`{k}`" for k in keep), "",
        f"**Appendix only ({len(drop)}):** " + (", ".join(f"`{k}`" for k in drop) or "none"), "",
        "**Not reachable:**", *(unavailable or ["- none"]), "",
        "Accuracy on these dev cards is *not* a result (n=100 per decision, used for screening only); "
        "see `pilot-scores.md` for the full table.",
    ]
    Path(a.out).write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
