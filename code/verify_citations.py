"""Resolve every reference in the manuscript bibliography against its publisher's record.

The venue states that hallucinated references are grounds for desk rejection and treats fabrication
as research misconduct. An AI assistant drafted this paper, and fabricated citations are a known
failure mode of that tool, so "we checked" is not an adequate control. This module makes the property
checkable: an entry with a DOI is resolved against Crossref and its title, year and author family
names must match; an entry with only a URL has that page fetched and must contain its own title.
Nothing may enter references.bib until it passes here.

The ledger it writes, paper/manuscript/CITATIONS.md, records what was retrieved and when. ``--offline``
re-checks the bibliography against that committed ledger without touching the network, which is the
form the test suite and a third party reproducing the artifact can run.

No personal detail of the authors is sent to either service: requests carry a generic client name and
no contact address, so Crossref serves them from its public pool.

    python3 code/verify_citations.py             # fetch, compare, rewrite the ledger
    python3 code/verify_citations.py --offline   # check the bibliography against the ledger only
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Retargeted for the cybersecurity harness-evaluation paper. The privacy manuscript this tool was
# first built for is recoverable at the ``privacy-evidence-archive`` tag; this generic
# resolve-and-ledger machinery is reused unchanged for the new paper (Phase 3).
BIB = ROOT / "paper" / "manuscript" / "references.bib"
LEDGER = ROOT / "paper" / "manuscript" / "CITATIONS.md"
CROSSREF = "https://api.crossref.org/works/"
DATACITE = "https://api.datacite.org/dois/"
AGENT = "citation-verifier/1.0 (academic bibliography check)"
TIMEOUT = 30

ENTRY = re.compile(r"@(\w+)\s*\{\s*([^,]+),(.*?)\n\}", re.DOTALL)
FIELD = re.compile(r"(\w+)\s*=\s*\{(.*?)\}\s*(?:,|$)", re.DOTALL)
COMMAND = re.compile(r"\\[a-zA-Z]+")
ACCENT = re.compile(r"""\\[`'^"~=.]""")
ALNUM = re.compile(r"[^a-z0-9]+")
TAGS = re.compile(r"<[^>]+>")


@dataclass(frozen=True)
class Reference:
    key: str
    kind: str
    fields: dict

    @property
    def doi(self):
        return self.fields.get("doi")

    @property
    def url(self):
        return self.fields.get("url")

    @property
    def venue(self):
        return self.fields.get("booktitle") or self.fields.get("journal") or ""

    def families(self):
        """Author family names in order, as BibTeX's 'Family, Given' or 'Given Family' forms give them."""
        names = []
        for name in re.split(r"\s+and\s+", self.fields.get("author", "")):
            name = normalize_latex(name).strip()
            if not name:
                continue
            names.append(name.split(",")[0].strip() if "," in name else name.split()[-1])
        return names


def normalize_latex(text):
    """Strip the LaTeX a bib field carries so two spellings of one name compare equal.

    Accent commands go before word commands, so ``Kr{\\"a}mer`` reduces to ``Kramer`` rather than
    losing the vowel. The publisher record spells the same name ``Kr\u00e4mer``, which folds to the
    same letters in :func:`key_of`.
    """
    text = ACCENT.sub("", COMMAND.sub("", text))
    return " ".join(text.replace("{", "").replace("}", "").split())


def key_of(text):
    """A comparison key that ignores case, punctuation and how an accent happens to be written.

    Publisher records often carry JATS markup inside a title, as in ``New a <i>Priori</i>
    Probabilities``. The tags are removed before folding, because stripping only the punctuation
    would leave the tag's own letters behind and no correct bibliography would ever match.
    """
    folded = unicodedata.normalize("NFKD", normalize_latex(TAGS.sub("", text)).lower())
    return ALNUM.sub("", "".join(c for c in folded if not unicodedata.combining(c)))


def references():
    source = BIB.read_text(encoding="utf-8")
    found = []
    for kind, key, body in ENTRY.findall(source):
        fields = {name.lower(): " ".join(value.split()) for name, value in FIELD.findall(body)}
        found.append(Reference(key.strip(), kind.lower(), fields))
    keys = [r.key for r in found]
    duplicates = {k for k in keys if keys.count(k) > 1}
    if duplicates:
        raise ValueError(f"duplicate citation keys: {sorted(duplicates)}")
    return found


def fetch(url, accept=None):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    if accept:
        request.add_header("Accept", accept)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read().decode("utf-8", "replace")


def from_crossref(doi):
    """The publisher's own record for one DOI, reduced to the fields a citation can be wrong about."""
    body = json.loads(fetch(CROSSREF + urllib.parse.quote(doi), "application/json"))["message"]
    issued = body.get("issued", {}).get("date-parts", [[None]])[0]
    containers = body.get("container-title") or [""]
    return {
        "title": (body.get("title") or [""])[0],
        "year": str(issued[0]) if issued and issued[0] else "",
        "authors": [a.get("family", "") for a in body.get("author", []) if a.get("family")],
        "venue": containers[0],
        "type": body.get("type", ""),
        "registry": "Crossref",
    }


def from_datacite(doi):
    """DataCite's record, which is where arXiv and other preprint DOIs are registered.

    Crossref does not mint DOIs for arXiv, PMLR or OpenReview, so a paper whose only persistent
    identifier is its preprint resolves here instead. The year such a record reports is the year the
    preprint was posted, which is legitimately earlier than the year of the venue a bibliography
    cites, so :func:`check` does not treat it as a pass condition. Title and author names still must
    match, and those are what a fabricated reference gets wrong.
    """
    body = json.loads(fetch(DATACITE + urllib.parse.quote(doi), "application/json"))
    attributes = body["data"]["attributes"]
    authors = [
        c.get("familyName") or c.get("name", "")
        for c in attributes.get("creators", [])
        if c.get("familyName") or c.get("name")
    ]
    return {
        "title": (attributes.get("titles") or [{}])[0].get("title", ""),
        "year": str(attributes.get("publicationYear") or ""),
        "authors": authors,
        "venue": attributes.get("publisher", "") or "",
        "type": attributes.get("types", {}).get("resourceTypeGeneral", ""),
        "registry": "DataCite",
    }


# A publisher record can itself be wrong. Where it is, the disagreement is acknowledged here by key
# and field, with the reason, and reproduced in the ledger. An exception is never silent and never
# blanket: it names one field of one reference, so a second disagreement on the same entry still
# fails. Adding one is a deliberate editorial act, not a way to quiet the check.
ACCEPTED = {
    ("zimmeck2019maps", "authors"): (
        "Crossref splits N. Cameron Russell as given 'N.', family 'Cameron Russell'. The "
        "bibliography follows the published paper, and the same author appears as family 'Russell' "
        "in this publisher's own record for wilson2016opp115."
    ),
    ("sathyendra2017choices", "authors"): (
        "Crossref gives family 'Mysore Sathyendra' here and family 'Sathyendra' for the same author "
        "in wilson2016opp115. The bibliography follows the published paper."
    ),
    ("wilson2016opp115", "authors"): (
        "Crossref splits Thomas B. Norton as given 'Thomas', family 'B. Norton'. The bibliography "
        "follows the published paper, which lists the family name as Norton."
    ),
}


def check(ref, record):
    """Every way the bib entry can disagree with the retrieved record, as (field, message) pairs."""
    problems = []
    if key_of(ref.fields.get("title", "")) != key_of(record["title"]):
        problems.append(("title", f"title is {record['title']!r}"))
    registry = record.get("registry", "")
    if registry != "DataCite" and record["year"] and ref.fields.get("year", "") != record["year"]:
        problems.append(("year", f"year is {record['year']}"))
    wanted, got = ref.families(), record["authors"]
    if got and [key_of(n) for n in wanted] != [key_of(n) for n in got]:
        problems.append(("authors", f"authors are {got}"))
    return problems


def unaccepted(ref, problems):
    """Split a reference's disagreements into the ones that fail and the ones already acknowledged."""
    failed, waived = [], []
    for field, message in problems:
        reason = ACCEPTED.get((ref.key, field))
        (waived if reason else failed).append((field, reason or message))
    return failed, waived


def verify_url(ref):
    """A reference with no DOI: the page it names must contain its own title."""
    try:
        page = key_of(TAGS.sub(" ", fetch(ref.url)))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as error:
        return None, [("url", f"{ref.url} could not be fetched: {error}")]
    title = key_of(ref.fields.get("title", ""))
    record = {
        "title": ref.fields.get("title", ""),
        "year": ref.fields.get("year", ""),
        "authors": ref.families(),
        "venue": ref.venue,
        "type": "page",
        "registry": "page fetch",
    }
    return record, [] if title and title in page else [("title", f"title not found on {ref.url}")]


def resolve(ref):
    if ref.doi:
        record = None
        try:
            record = from_crossref(ref.doi)
        except urllib.error.HTTPError as error:
            if error.code != 404:
                return None, [("doi", f"DOI {ref.doi} did not resolve (HTTP {error.code})")]
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as error:
            return None, [("doi", f"DOI {ref.doi} could not be checked: {error}")]
        if record is None:
            try:
                record = from_datacite(ref.doi)
            except urllib.error.HTTPError as error:
                return None, [
                    ("doi", f"DOI {ref.doi} is in neither Crossref nor DataCite (HTTP {error.code})")
                ]
            except (urllib.error.URLError, TimeoutError, ValueError, KeyError) as error:
                return None, [("doi", f"DOI {ref.doi} could not be checked: {error}")]
        return record, check(ref, record)
    if ref.url:
        return verify_url(ref)
    return None, [("source", "no DOI and no URL, so nothing can be verified")]


def ledger_rows():
    """Parse the committed ledger back into records, for --offline."""
    if not LEDGER.exists():
        return {}
    rows = {}
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        key = re.match(r"`([^`]+)`", cells[0])
        if len(cells) < 7 or key is None:
            continue
        rows[key.group(1)] = {
            "identifier": cells[1].strip("`"),
            "registry": cells[2],
            "title": cells[3],
            "authors": [a.strip() for a in cells[4].split(";") if a.strip()],
            "year": cells[5],
            "venue": cells[6],
        }
    return rows


def flat(text):
    """One Markdown table cell. A retrieved title can carry newlines, JATS markup and pipes.

    Written raw, any of those would split or corrupt the row, and the ledger would no longer parse
    back for ``--offline``. The stored value is the publisher's text with its markup removed and its
    whitespace collapsed, which is also the only form a reader can compare by eye.
    """
    return " ".join(TAGS.sub(" ", str(text)).replace("|", "/").split())


# Not applied to identifiers: a DOI such as Brier's 10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2
# contains angle brackets that markup stripping would eat.


def render(results, checked):
    lines = [
        "# Citation verification ledger",
        "",
        "Written by `code/verify_citations.py`. Every entry of",
        "`paper/manuscript/references.bib` appears here with the record retrieved from its",
        "publisher. A reference with a DOI was resolved against Crossref and its title, year and author",
        "family names compared; a reference with only a URL had that page fetched and had to contain its",
        "own title. The venue column reports what the publisher calls the venue and is not used as a",
        "pass condition, because venue strings differ legitimately between a bibliography and a",
        "publisher record. The registry column says which record answered: Crossref for a published",
        "DOI, DataCite for a preprint DOI such as arXiv's, or a direct page fetch for a reference whose",
        "venue mints no DOI at all. A DataCite record reports the year the preprint was posted, which",
        "is legitimately earlier than the year of the venue a bibliography cites, so for those entries",
        "the year is reported but is not a pass condition; the title and the author names still are.",
        "",
        "This exists because the venue treats a hallucinated reference as grounds for desk rejection,",
        "and an AI assistant drafted this paper. The check is mechanical so the property does not rest",
        "on an assurance. Re-run it with `python3 code/verify_citations.py`, or check the bibliography",
        "against this file alone with `--offline`.",
        "",
        f"Checked: {checked}. References: {len(results)}.",
        "",
        "| Key | Identifier | Registry | Retrieved title | Retrieved authors | Year | Venue |",
        "|---|---|---|---|---|---|---|",
    ]
    notes = []
    for ref, record, waived in results:
        identifier = ref.doi or ref.url or ""
        mark = ""
        if waived:
            mark = f" [^{ref.key}]"
            for field, reason in waived:
                notes.append(f"[^{ref.key}]: {field}: {flat(reason)}")
        lines.append(
            f"| `{ref.key}`{mark} | `{' '.join(identifier.split())}` | "
            f"{flat(record.get('registry', ''))} | "
            f"{flat(record['title'])} | {flat('; '.join(record['authors']))} | "
            f"{flat(record['year'])} | {flat(record['venue'])} |"
        )
    if notes:
        lines += ["", "## Acknowledged discrepancies in publisher records", ""] + notes
    lines.append("")
    return "\n".join(lines)


def run(offline):
    refs = references()
    if not refs:
        print("references.bib is empty", file=sys.stderr)
        return 1
    failures, results = [], []
    if offline:
        rows = ledger_rows()
        for ref in refs:
            row = rows.get(ref.key)
            if row is None:
                failures.append(f"{ref.key}: not in {LEDGER.name}; run without --offline")
                continue
            identifier = ref.doi or ref.url or ""
            if row["identifier"] != identifier:
                failures.append(f"{ref.key}: ledger records {row['identifier']!r}, bib has {identifier!r}")
                continue
            failed, _ = unaccepted(ref, check(ref, {**row, "type": ""}))
            failures += [f"{ref.key}: {m}" for _, m in failed]
        verb = "checked against the ledger"
    else:
        for ref in refs:
            record, problems = resolve(ref)
            if record is None:
                failures += [f"{ref.key}: {m}" for _, m in problems]
                continue
            failed, waived = unaccepted(ref, problems)
            if failed:
                failures += [f"{ref.key}: {m}" for _, m in failed]
                continue
            results.append((ref, record, waived))
        if not failures:
            LEDGER.write_text(
                render(results, dt.date.today().isoformat()), encoding="utf-8"
            )
        verb = "resolved against their publishers"
    if failures:
        print("citation verification FAILED:", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1
    print(f"{len(refs)} references {verb}; all verified")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="check against the committed ledger")
    sys.exit(run(parser.parse_args().offline))
