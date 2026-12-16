"""Build the v2.1 report page (full detail): ../abstract-page/data/ -> index.html.

    python3.13 paper/experiments/v2.1/abstract-page/build_data.py   # datasets from the v2.1 result files
    python3.13 paper/experiments/v2.1/abstract-page/build_demo.py   # the stored calls of the demo box
    python3.13 paper/experiments/v2.1/report-page/build_page.py     # this page

The report uses the same datasets, drawing code (../abstract-page/render.py) and section text
(../abstract-page/content.py) as the abstract page, with every section in its detailed form: all
tables, the untuned scores, per-decision cost, every cascade, the own cohort model by model, the
registered decision rules and the spend by phase. One self-contained file, no script, opens offline.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "abstract-page"))
import content as C  # noqa: E402
from render import load, page  # noqa: E402

TITLE = "Decision models vs LLMs inside a penetration-testing agent: full report (study v2.1)"


def build():
    D = load()
    toc = " ".join(f'<a href="#{a}">{b}</a>' for a, b in (("compared", "What is compared"), ("rq1", "RQ1"), ("rq2", "RQ2"), ("rq3", "RQ3"),
                                                            ("rq4", "RQ4"), ("rq5", "RQ5"), ("rq6", "RQ6"), ("hyp", "Registered tests"), ("sens", "Sensitivity"),
                                                            ("trust", "Trust"), ("bench", "Benchmark")))
    body = "\n".join([
        C.header(D, "PhD study · study v2.1, the pre-registered re-run · full report", "Can a cheap decision model make the calls inside a hacking agent?"),
        f'<nav class="toc">{toc} <a href="../abstract-page/index.html">← Short version</a></nav>',
        C.kpis(D), C.compared(D, True), C.rq1(D, True), C.rq2(D, True), C.rq3(D, True), C.rq4(D, True), C.rq5(D, True), C.rq6(D, True),
        C.confirmatory(D, True), C.sensitivity(D, True), C.trust(D, True), C.release(D),
    ])
    foot = ("Built by <code>report-page/build_page.py</code> from <code>abstract-page/data/</code>, which <code>build_data.py</code> and "
            "<code>build_demo.py</code> derive from the v2.1 result files (results.json, results-own.json, cascade.json, "
            "ABANDON-THRESHOLD.json, sensitivity.json; the D2 tuning row of TUNING.md), the instance files and the stored records. Every number on this page is computed from those files at build time.")
    return page(TITLE, body, foot)


if __name__ == "__main__":
    out = HERE / "index.html"
    html = build()
    out.write_text(html)
    print(f"{out} {len(html.encode()):,} bytes")
