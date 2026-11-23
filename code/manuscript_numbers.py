"""Project the committed experiment reports into LaTeX the manuscript can cite.

Every number in the paper enters through a macro written here, and the prose never types one. The
source is each study's generated ``RESULTS.md``, which the repository already regenerates from the
archived journals and checks byte-for-byte, so nothing in this module recomputes a result. A macro is
a projection of a published report, which means the paper cannot disagree with the report it cites,
and a reviewer who reproduces a report has thereby reproduced the paper.

Every lookup names the table by its heading and the cell by its row and column labels, and refuses an
ambiguous or missing match. A report that changes shape fails here loudly rather than silently
shifting a number in the manuscript.

    python3 code/manuscript_numbers.py          # write generated/macros.tex and generated/tab-*.tex
    python3 code/manuscript_numbers.py --check   # fail if the generated files are out of date
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPERIMENTS = ROOT / "paper" / "experiments"
GENERATED = ROOT / "paper" / "manuscript" / "popets" / "generated"

SOURCES = {
    "privacyqa": EXPERIMENTS / "privacy-evidence" / "RESULTS.md",
    "transfer": EXPERIMENTS / "opp-security" / "RESULTS.md",
    "scores": EXPERIMENTS / "score-analysis" / "RESULTS.md",
    "lexical": EXPERIMENTS / "lexical-baseline" / "RESULTS.md",
    "operating": EXPERIMENTS / "operating-points" / "RESULTS.md",
    "census": EXPERIMENTS / "policy-corpus" / "RESULTS.md",
    "stability": EXPERIMENTS / "repeat-stability" / "RESULTS.md",
}

HEADING = re.compile(r"^(#+)\s+(.*)$")
LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
NUMBER = re.compile(r"[+-]?\d+(?:\.\d+)?")
BOUNDS = re.compile(r"\[\s*([+-]?\d+(?:\.\d+)?)\s*,\s*([+-]?\d+(?:\.\d+)?)\s*\]")
SHARE = re.compile(r"\(\s*(\d+(?:\.\d+)?)\s*%\s*\)")
ESCAPES = {"%": r"\%", "$": r"\$", "&": r"\&", "#": r"\#", "_": r"\_"}


@dataclass(frozen=True)
class Table:
    """One Markdown table, remembered with the heading it sits under."""

    source: str
    heading: str
    ordinal: int
    header: tuple
    rows: tuple


def escape(text):
    """Render a report cell as LaTeX, dropping the Markdown link syntax around it."""
    text = LINK.sub(r"\1", text)
    return "".join(ESCAPES.get(ch, ch) for ch in text)


def cells(line):
    return tuple(part.strip() for part in line.strip().strip("|").split("|"))


def tables(source):
    """Every table in one report, in file order, tagged with its nearest preceding heading."""
    found, heading, block = [], "", []

    def flush():
        if len(block) < 3:
            block.clear()
            return
        header = cells(block[0])
        rows = tuple(cells(line) for line in block[2:])
        ordinal = sum(1 for t in found if t.heading == heading)
        found.append(Table(source, heading, ordinal, header, rows))
        block.clear()

    for line in SOURCES[source].read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            block.append(line)
            continue
        flush()
        match = HEADING.match(line)
        if match:
            heading = match.group(2).strip()
    flush()
    return found


def table(source, heading, ordinal=0):
    for found in tables(source):
        if found.heading == heading and found.ordinal == ordinal:
            return found
    names = sorted({t.heading for t in tables(source)})
    raise LookupError(f"{source}: no table {ordinal} under {heading!r}; headings are {names}")


def column_index(found, column):
    if isinstance(column, int):
        return column
    matches = [i for i, name in enumerate(found.header) if name == column]
    if len(matches) != 1:
        raise LookupError(
            f"{found.source} {found.heading!r}: column {column!r} matched {len(matches)} of "
            f"{list(found.header)}; give an index instead"
        )
    return matches[0]


def row_cells(found, row):
    keys = (row,) if isinstance(row, str) else tuple(row)
    matches = [r for r in found.rows if r[: len(keys)] == keys]
    if len(matches) != 1:
        raise LookupError(
            f"{found.source} {found.heading!r}: row {keys} matched {len(matches)} rows; "
            f"first cells are {[r[: len(keys)] for r in found.rows]}"
        )
    return matches[0]


def pick(text, how):
    """Select one part of a report cell. Each selector refuses a cell it does not fit."""
    if how == "raw":
        return escape(text)
    if how == "value":
        match = NUMBER.search(text)
        if match is None:
            raise ValueError(f"no number in {text!r}")
        return match.group(0)
    if how in {"low", "high"}:
        match = BOUNDS.search(text)
        if match is None:
            raise ValueError(f"no interval in {text!r}")
        return match.group(1 if how == "low" else 2)
    if how == "ci":
        match = BOUNDS.search(text)
        if match is None:
            raise ValueError(f"no interval in {text!r}")
        return f"[{match.group(1)}, {match.group(2)}]"
    if how == "share":
        match = SHARE.search(text)
        if match is None:
            raise ValueError(f"no parenthesised percentage in {text!r}")
        return match.group(1)
    raise ValueError(f"unknown selector {how!r}")


@dataclass(frozen=True)
class Cell:
    """One macro taken from one cell of one report table."""

    name: str
    source: str
    heading: str
    row: object
    column: object
    how: str = "raw"
    ordinal: int = 0

    def value(self):
        found = table(self.source, self.heading, self.ordinal)
        text = row_cells(found, self.row)[column_index(found, self.column)]
        return pick(text, self.how)


@dataclass(frozen=True)
class Phrase:
    """One macro taken from report prose, by a pattern with exactly one capturing group.

    Used where a quantity a report states in a sentence has no table of its own. The pattern must
    match exactly once in the file, so a rewording fails here rather than silently going stale.
    """

    name: str
    source: str
    pattern: str

    def value(self):
        text = SOURCES[self.source].read_text(encoding="utf-8")
        matches = re.findall(self.pattern, text)
        if len(matches) != 1:
            raise LookupError(
                f"{self.source}: pattern {self.pattern!r} matched {len(matches)} times, wanted 1"
            )
        return escape(matches[0])


@dataclass(frozen=True)
class Tabular:
    """One report table rendered as a booktabs tabular for \\input into the manuscript."""

    name: str
    source: str
    heading: str
    columns: tuple
    align: str
    ordinal: int = 0
    rows: tuple = field(default=())

    def render(self):
        found = table(self.source, self.heading, self.ordinal)
        indices = [column_index(found, c) for c in self.columns]
        keep = found.rows
        if self.rows:
            keep = tuple(row_cells(found, r) for r in self.rows)
        lines = [
            "% Generated by code/manuscript_numbers.py. Do not edit.",
            f"\\begin{{tabular}}{{{self.align}}}",
            "\\toprule",
            " & ".join(escape(found.header[i]) for i in indices) + " \\\\",
            "\\midrule",
        ]
        lines += [" & ".join(escape(row[i]) for i in indices) + " \\\\" for row in keep]
        lines += ["\\bottomrule", "\\end{tabular}", ""]
        return "\n".join(lines)


SERVICES = (
    ("OpenAI", "OpenAI Decisions"),
    ("DecisionOne", "Microsoft Decision-1"),
    ("Jev", "TypeSafe Jev"),
    ("Claude", "Claude Sonnet 5.5"),
)

LOCKED = "At the cutoffs locked before collection"
DEFAULTS = "At each service's own returned label"
WORTH = "Where each operating point is worth using"
AXES = {"Opp": "OPP-115", "PrivacyQA": "PrivacyQA"}
FLIPS = {
    "RepeatTwoDay": "Repeat 2 days later (r0/r1)",
    "RepeatSameDay": "Same-day repeat (r1/r2)",
    "Reorder": "Same-day reorder (r1/r3)",
}
MOVED = "Did the reported comparison move?"


def specification():
    """Every macro the manuscript may cite, built once so the spec stays readable."""
    spec = [
        # --- design and scale -------------------------------------------------------------------
        Phrase("CensusPassages", "census", r"all 115 OPP-115 policies, (\d+) in total"),
        Phrase("CensusPolicies", "census", r"all (\d+) OPP-115 policies"),
        Phrase("CensusPositives", "census", r"of which (\d+) carry a majority Data Security label"),
        Phrase("CensusPrevalence", "census", r"The reference prevalence is (\d+\.\d+)%"),
        Phrase("CensusEmptyPolicies", "census", r"(\d+) policies contain no positive passage"),
        Phrase("CensusNullAccuracy", "census", r"Selecting nothing scores (\d+\.\d+)% here"),
        Phrase("RepeatCost", "stability", r"excluding the published one: \$(\d+\.\d+)"),
        Phrase("RepeatDays", "stability", r"Collection days: ([0-9-]+, [0-9-]+)\."),
        # --- the prespecified transfer contrast --------------------------------------------------
        Cell("TransferSecurityDiff", "transfer", "Prespecified transfer comparison",
             "Data security", "Difference (pp)"),
        Cell("TransferSecurityCI", "transfer", "Prespecified transfer comparison",
             "Data security", "95% policy interval (pp)", "ci"),
        Cell("TransferOtherDiff", "transfer", "Prespecified transfer comparison",
             "Other practices", "Difference (pp)"),
        Cell("TransferOtherCI", "transfer", "Prespecified transfer comparison",
             "Other practices", "95% policy interval (pp)", "ci"),
    ]
    # --- reviewer workload at natural prevalence --------------------------------------------------
    for short, label in SERVICES:
        if short != "Claude":  # Claude has no score and therefore no locked cutoff
            spec += [
                Cell(f"CensusCutoff{short}", "census", LOCKED, label, "Cutoff"),
                Cell(f"CensusLockedSurfaced{short}", "census", LOCKED, label,
                     "Passages surfaced per policy", "value"),
                Cell(f"CensusLockedMissed{short}", "census", LOCKED, label,
                     "Missed disclosures per policy", "value"),
                Cell(f"CensusLockedMissedCI{short}", "census", LOCKED, label,
                     "Missed disclosures per policy", "ci"),
                Cell(f"CensusLockedFalse{short}", "census", LOCKED, label,
                     "False selections per policy", "value"),
                Cell(f"CensusLockedComplete{short}", "census", LOCKED, label,
                     "Policies with every disclosure surfaced", "share"),
                Cell(f"CensusLockedBreakEven{short}", "census", WORTH, (label, "Locked cutoff"),
                     "Cheaper than selecting nothing while *r* is below"),
            ]
        spec += [
            Cell(f"CensusDefaultSurfaced{short}", "census", DEFAULTS, label,
                 "Passages surfaced per policy", "value"),
            Cell(f"CensusDefaultMissed{short}", "census", DEFAULTS, label,
                 "Missed disclosures per policy", "value"),
            Cell(f"CensusDefaultFalse{short}", "census", DEFAULTS, label,
                 "False selections per policy", "value"),
            Cell(f"CensusDefaultBreakEven{short}", "census", WORTH, (label, "Returned label"),
                 "Cheaper than selecting nothing while *r* is below"),
        ]
    spec += [
        Cell("CensusNothingMissed", "census", LOCKED, "Select nothing",
             "Missed disclosures per policy", "value"),
        Cell("CensusNothingMissedCI", "census", LOCKED, "Select nothing",
             "Missed disclosures per policy", "ci"),
    ]
    # --- stability --------------------------------------------------------------------------------
    for cohort, title in AXES.items():
        for axis, column in FLIPS.items():
            for short, label in SERVICES:
                spec.append(
                    Cell(f"Flip{cohort}{short}{axis}", "stability", title, label, column, "value")
                )
    spec += [
        Cell("MovedOtherPublished", "stability", MOVED, ("OPP-115", "Other practices"), "r0"),
        Cell("MovedOtherRepeat", "stability", MOVED, ("OPP-115", "Other practices"), "r1"),
        Cell("MovedOtherReorder", "stability", MOVED, ("OPP-115", "Other practices"), "r3"),
        Cell("MovedOtherSpread", "stability", MOVED, ("OPP-115", "Other practices"), "Spread (pp)"),
        Cell("MovedSecurityPublished", "stability", MOVED, ("OPP-115", "Data security"), "r0"),
        Cell("MovedSecurityReorder", "stability", MOVED, ("OPP-115", "Data security"), "r3"),
    ]
    return tuple(spec)


TABULARS = (
    Tabular(
        "census-locked", "census", LOCKED,
        ("Method", "Cutoff", "Passages surfaced per policy", "Missed disclosures per policy",
         "False selections per policy", "Policies with every disclosure surfaced"),
        "lrrrrr",
    ),
    Tabular(
        "census-default", "census", DEFAULTS,
        ("Method", "Passages surfaced per policy", "Missed disclosures per policy",
         "Policies with every disclosure surfaced", "False selections per policy"),
        "lrrrr",
    ),
    Tabular(
        "flips-opp", "stability", "OPP-115",
        ("Method",) + tuple(FLIPS.values()), "lrrr",
    ),
    Tabular(
        "flips-privacyqa", "stability", "PrivacyQA",
        ("Method",) + tuple(FLIPS.values()), "lrrr",
    ),
    Tabular(
        "moved", "stability", MOVED,
        ("Cohort", "Reference class", "r0", "r1", "r2", "r3", "Spread (pp)",
         "Published 95% interval (pp)"),
        "llrrrrrl",
    ),
)


def macros():
    """The macro file, in specification order so a diff reads as a change of intent."""
    lines = [
        "% Generated by code/manuscript_numbers.py from the committed experiment reports.",
        "% Do not edit. Run `python3 code/manuscript_numbers.py` to refresh.",
        "%",
        "% Each macro is one cell of one report table, or one phrase of its prose. The prose of the",
        "% manuscript must cite these and never type a number.",
        "",
    ]
    for entry in specification():
        lines.append(f"\\newcommand{{\\{entry.name}}}{{{entry.value()}}}")
    lines.append("")
    return "\n".join(lines)


def write(check=False):
    GENERATED.mkdir(parents=True, exist_ok=True)
    wanted = {GENERATED / "macros.tex": macros()}
    for tabular in TABULARS:
        wanted[GENERATED / f"tab-{tabular.name}.tex"] = tabular.render()
    stale = []
    for path, text in sorted(wanted.items()):
        if check:
            current = path.read_text(encoding="utf-8") if path.exists() else None
            if current != text:
                stale.append(path.relative_to(ROOT))
            continue
        path.write_text(text, encoding="utf-8")
    if check and stale:
        print("stale generated files: " + ", ".join(str(p) for p in stale), file=sys.stderr)
        return 1
    if not check:
        count = len(specification())
        print(f"wrote {count} macros and {len(TABULARS)} tables to {GENERATED.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the output is out of date")
    sys.exit(write(parser.parse_args().check))
