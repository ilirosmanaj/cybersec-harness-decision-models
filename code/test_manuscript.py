"""Tests for the chain that carries a number from an archived journal into the manuscript.

The repository's rule is that every published number is regenerated from the journals and verified
byte-for-byte. The manuscript used to be the one artifact outside that chain, because its numbers
were typed by hand. These tests close it: the generated macros must match the committed reports, the
generator must be deterministic, the manuscript may only cite macros it defines, and the bibliography
must still agree with the verification ledger.

    PYTHONPATH=code python3 -m unittest test_manuscript
"""

import re
import subprocess
import unittest
from pathlib import Path

import manuscript_numbers as mn
import verify_citations as vc

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "paper" / "manuscript" / "popets"
MAIN = PAPER / "main.tex"
MACROS = PAPER / "generated" / "macros.tex"

DEFINED = re.compile(r"\\newcommand\{\\([A-Za-z]+)\}")
USED = re.compile(r"\\([A-Za-z]+)")
# Macro names the document defines for itself rather than taking from a report.
LOCAL = {"stub"}


def body_of(text):
    """The manuscript without its comment lines, which may legitimately mention anything."""
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("%"))


class GeneratedMacros(unittest.TestCase):
    def test_generated_files_are_current(self):
        self.assertEqual(
            mn.write(check=True), 0,
            "generated/ is stale; run python3 code/manuscript_numbers.py",
        )

    def test_generation_is_deterministic(self):
        self.assertEqual(mn.macros(), mn.macros())
        for tabular in mn.TABULARS:
            self.assertEqual(tabular.render(), tabular.render())

    def test_every_macro_has_a_unique_name(self):
        names = [entry.name for entry in mn.specification()]
        self.assertEqual(sorted(names), sorted(set(names)))

    def test_macro_names_are_letters_only(self):
        for entry in mn.specification():
            self.assertRegex(entry.name, r"^[A-Za-z]+$", entry.name)


class ReportedValues(unittest.TestCase):
    """Literal expectations, so a silent change anywhere in the chain trips a test.

    These are the figures the paper leads with. They are written out here rather than read from the
    reports, because a test that derives its expectation from the same file it checks would pass
    through any change at all.
    """

    def setUp(self):
        self.macros = dict(
            re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}", MACROS.read_text(encoding="utf-8"))
        )

    def test_census_scale(self):
        self.assertEqual(self.macros["CensusPassages"], "3480")
        self.assertEqual(self.macros["CensusPolicies"], "115")
        self.assertEqual(self.macros["CensusPrevalence"], "5.66")
        self.assertEqual(self.macros["CensusNullAccuracy"], "94.34")

    def test_locked_cutoff_workload(self):
        self.assertEqual(self.macros["CensusLockedMissedDecisionOne"], "0.18")
        self.assertEqual(self.macros["CensusLockedSurfacedDecisionOne"], "3.53")
        self.assertEqual(self.macros["CensusNothingMissed"], "1.71")

    def test_prespecified_transfer_contrast(self):
        self.assertEqual(self.macros["TransferSecurityDiff"], "+2.0")
        self.assertEqual(self.macros["TransferOtherDiff"], "+15.8")
        self.assertEqual(self.macros["TransferOtherCI"], "[+10.9, +21.3]")

    def test_stability_headline(self):
        self.assertEqual(self.macros["FlipOppOpenAIRepeatTwoDay"], "0.0")
        self.assertEqual(self.macros["FlipOppOpenAIReorder"], "3.3")
        self.assertEqual(self.macros["FlipPrivacyQAClaudeReorder"], "13.1")
        self.assertEqual(self.macros["MovedOtherReorder"], "+11.7")

    def test_the_control_arm_never_flips(self):
        for cohort, label in (("opp115", "Always no"), ("privacyqa", "Always irrelevant")):
            table = mn.table("stability", mn.AXES["Opp" if cohort == "opp115" else "PrivacyQA"])
            row = mn.row_cells(table, label)
            for cell in row[1:]:
                self.assertTrue(cell.startswith("0.0%"), f"{label}: {cell}")


class Manuscript(unittest.TestCase):
    def setUp(self):
        self.text = MAIN.read_text(encoding="utf-8")
        self.body = body_of(self.text)
        self.defined = set(DEFINED.findall(MACROS.read_text(encoding="utf-8")))

    def test_every_macro_used_is_defined(self):
        known = self.defined | LOCAL
        generated = {entry.name for entry in mn.specification()}
        used = {name for name in USED.findall(self.body) if name in generated or name in known}
        self.assertTrue(used <= known, f"undefined macros: {sorted(used - known)}")

    def test_no_report_macro_is_cited_without_being_generated(self):
        """A macro that looks like one of ours but is not in the specification is a typo."""
        generated = {entry.name for entry in mn.specification()}
        self.assertEqual(generated, self.defined)

    def test_double_blind_options_are_present(self):
        self.assertIn(r"\documentclass[sigconf,anonymous,review]{acmart}", self.text)

    def test_the_body_ends_at_a_label_the_page_check_can_find(self):
        self.assertIn(r"\label{endofbody}", self.text)
        self.assertLess(self.text.index(r"\label{endofbody}"), self.text.index(r"\appendix"))

    def test_mandatory_sections_are_present(self):
        for environment in ("ethics", "openscience", "ai"):
            self.assertIn(f"\\begin{{{environment}}}", self.text)
            self.assertIn(f"\\end{{{environment}}}", self.text)

    @unittest.skipIf(r"\stub{" in MAIN.read_text(encoding="utf-8"), "body is still drafted in stubs")
    def test_every_generated_macro_is_used(self):
        used = set(USED.findall(self.body))
        self.assertTrue(
            self.defined <= used, f"macros generated but never cited: {sorted(self.defined - used)}"
        )

    @unittest.skipIf(r"\stub{" in MAIN.read_text(encoding="utf-8"), "body is still drafted in stubs")
    def test_prose_cites_macros_rather_than_typing_numbers(self):
        prose = re.sub(r"\\[A-Za-z]+(\[[^\]]*\])?(\{[^{}]*\})?", " ", self.body)
        bare = [n for n in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", prose)]
        self.assertEqual(bare, [], f"numbers typed into prose instead of cited as macros: {bare}")


class Template(unittest.TestCase):
    def test_vendored_template_still_verifies(self):
        out = subprocess.run(
            ["shasum", "-a", "256", "-c", "SHA256SUMS"],
            cwd=PAPER / "template", capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(out.returncode, 0, out.stdout)


class Bibliography(unittest.TestCase):
    def test_bibliography_agrees_with_the_verification_ledger(self):
        self.assertEqual(vc.run(offline=True), 0)

    def test_every_reference_carries_an_identifier(self):
        for ref in vc.references():
            self.assertTrue(ref.doi or ref.url, f"{ref.key} has no DOI and no URL")

    def test_every_reference_is_cited(self):
        text = body_of(MAIN.read_text(encoding="utf-8"))
        cited = set()
        for group in re.findall(r"\\cite[tp]?\{([^}]*)\}", text):
            cited |= {key.strip() for key in group.split(",")}
        for ref in vc.references():
            self.assertIn(ref.key, cited, f"{ref.key} is in references.bib but never cited")


if __name__ == "__main__":
    unittest.main()
