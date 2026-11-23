"""Refuse a submission PDF that would be desk-rejected for something mechanical.

The venue desk-rejects on page count, on a modified template, on a missing mandatory section, and on
a broken double-blind. Each of those is checkable, and none of them should ever be caught by a human
reading the paper one last time at midnight. This runs against a built PDF and its build directory.

The anonymity scan takes its search terms from the local git configuration and remote rather than
from a list in this file, so no personal detail of the authors is committed to a repository that is
itself released as an artifact. Extra terms can be added, one per line, in an untracked
``paper/manuscript/.anonymity-terms``.

    paper/manuscript/build.sh /tmp/build
    python3 code/check_submission.py /tmp/build
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Retargeted for the harness-evaluation paper; the venue template is vendored under PAPER/template
# once Phase 3 chooses a venue. The privacy (PoPETs) version is at the privacy-evidence-archive tag.
PAPER = ROOT / "paper" / "manuscript"
TEMPLATE = PAPER / "template"
EXTRA_TERMS = PAPER / ".anonymity-terms"

BODY_LIMIT = 12
REQUIRED_SECTIONS = ("Ethical Considerations", "Open Science", "AI Use")
REQUIRED_CLASS = r"\documentclass[sigconf,anonymous,review]{acmart}"
LABEL = re.compile(r"\\newlabel\{endofbody\}\{\{[^}]*\}\{(\d+)\}")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
HOMEPATH = re.compile(r"/Users/[\w.-]+|/home/[\w.-]+")
GENERIC = {"example.com", "anonymous.4open.science"}


def git(*args):
    try:
        out = subprocess.run(
            ["git", "-C", str(ROOT), *args], capture_output=True, text=True, timeout=15
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def identity_terms():
    """Words that would unblind the submission, derived locally and never committed."""
    terms = set()
    for value in (git("config", "user.name"), git("config", "user.email")):
        for part in re.split(r"[\s@.<>]+", value):
            if len(part) > 3:
                terms.add(part.lower())
    remote = git("remote", "get-url", "origin")
    for part in re.split(r"[/:@.]+", remote.removesuffix(".git")):
        if len(part) > 3 and part not in {"github", "gitlab", "https", "com", "org"}:
            terms.add(part.lower())
    if EXTRA_TERMS.exists():
        for line in EXTRA_TERMS.read_text(encoding="utf-8").splitlines():
            line = line.strip().lower()
            if line and not line.startswith("#"):
                terms.add(line)
    return sorted(terms)


def pdf_text(pdf):
    try:
        out = subprocess.run(
            ["pdftotext", str(pdf), "-"], capture_output=True, text=True, timeout=120
        )
    except FileNotFoundError:
        return None
    return out.stdout if out.returncode == 0 else None


def sources():
    """Everything an author wrote, which is where a leak or a leftover placeholder would be."""
    return sorted(
        [PAPER / "main.tex", PAPER / "references.bib"]
        + list((PAPER / "generated").glob("*.tex"))
    )


def check_template(problems):
    sums = TEMPLATE / "SHA256SUMS"
    if not sums.exists():
        problems.append(f"{sums.relative_to(ROOT)} is missing; the template is unverifiable")
        return
    out = subprocess.run(
        ["shasum", "-a", "256", "-c", "SHA256SUMS"],
        cwd=TEMPLATE, capture_output=True, text=True, timeout=60,
    )
    if out.returncode != 0:
        problems.append(
            "the vendored template no longer matches template/SHA256SUMS; the venue forbids "
            f"format modifications:\n{out.stdout.strip()}"
        )


def check_class(problems):
    text = (PAPER / "main.tex").read_text(encoding="utf-8")
    if REQUIRED_CLASS not in text:
        problems.append(f"main.tex must declare {REQUIRED_CLASS} for a double-blind submission")
    if "\\stub{" in text and "\\newcommand{\\stub}" not in text:
        problems.append("main.tex uses \\stub without defining it")
    stubs = text.count("\\stub{")  # the definition reads {\stub}, so only call sites match
    if stubs:
        problems.append(f"main.tex still contains {stubs} \\stub placeholder(s)")


def check_pages(build, problems):
    aux = build / "main.aux"
    if not aux.exists():
        problems.append(f"{aux} is missing; run build.sh first")
        return
    match = LABEL.search(aux.read_text(encoding="utf-8", errors="replace"))
    if match is None:
        problems.append("main.aux has no endofbody label; add \\label{endofbody} before \\appendix")
        return
    pages = int(match.group(1))
    if pages > BODY_LIMIT:
        problems.append(f"the main body ends on page {pages}; the limit is {BODY_LIMIT}")
    else:
        print(f"  main body ends on page {pages} of {BODY_LIMIT}")


def check_log(build, problems):
    log = build / "main.log"
    if not log.exists():
        problems.append(f"{log} is missing; run build.sh first")
        return
    text = log.read_text(encoding="utf-8", errors="replace")
    for phrase in ("Citation", "Reference"):
        if f"{phrase} `" in text and "undefined" in text:
            hits = re.findall(rf"{phrase} `([^']+)' on page \d+ undefined", text)
            if hits:
                problems.append(f"undefined {phrase.lower()}s: {sorted(set(hits))}")


def check_sections(text, problems):
    for section in REQUIRED_SECTIONS:
        if section not in text:
            problems.append(f"the mandatory section {section!r} is not in the built PDF")


def check_anonymity(text, problems):
    terms = identity_terms()
    haystack = text.lower()
    for term in terms:
        if term in haystack:
            problems.append(f"the PDF contains the identifying term {term!r}")
    for path in sources():
        body = path.read_text(encoding="utf-8", errors="replace")
        lowered = body.lower()
        for term in terms:
            if term in lowered:
                problems.append(f"{path.relative_to(ROOT)} contains the identifying term {term!r}")
    for found in set(EMAIL.findall(text)):
        if not any(found.endswith(g) for g in GENERIC):
            problems.append(f"the PDF contains an email address: {found}")
    for found in set(HOMEPATH.findall(text)):
        problems.append(f"the PDF contains a local path: {found}")
    print(f"  anonymity scan used {len(terms)} derived term(s)")


def main(build):
    build = Path(build)
    pdf = build / "main.pdf"
    problems = []
    if not pdf.exists():
        print(f"{pdf} does not exist; run the manuscript build first", file=sys.stderr)
        return 1
    text = pdf_text(pdf)
    if text is None:
        problems.append("pdftotext is unavailable, so the PDF could not be checked")
        text = ""
    check_template(problems)
    check_class(problems)
    check_pages(build, problems)
    check_log(build, problems)
    check_sections(text, problems)
    check_anonymity(text, problems)
    if problems:
        print("submission check FAILED:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print("submission check passed")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", help="the build directory containing main.pdf, main.aux, main.log")
    sys.exit(main(parser.parse_args().build))
