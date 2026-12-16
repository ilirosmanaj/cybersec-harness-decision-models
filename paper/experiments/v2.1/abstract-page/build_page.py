"""Build the v2.1 abstract page: data/ -> index.html (one self-contained file, opens offline).

    python3.13 paper/experiments/v2.1/abstract-page/build_data.py   # data/ from the v2.1 result files
    python3.13 paper/experiments/v2.1/abstract-page/build_demo.py   # data/v21_demo.json from records/latency-2
    python3.13 paper/experiments/v2.1/abstract-page/build_page.py   # index.html

The page has no script and loads nothing: charts are inline SVG drawn by render.py.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import content as C  # noqa: E402
from render import load, page  # noqa: E402

TITLE = "Can a cheap decision model make the calls inside a hacking agent? (study v2.1)"


def build():
    D = load()
    toc = " ".join(f'<a href="#{a}">{b}</a>' for a, b in (("compared", "What is compared"), ("rq1", "RQ1"), ("rq2", "RQ2"), ("rq3", "RQ3"),
                                                            ("rq4", "RQ4"), ("rq5", "RQ5"), ("rq6", "RQ6"), ("hyp", "Registered tests"), ("sens", "Sensitivity"),
                                                            ("trust", "Trust"), ("bench", "Benchmark")))
    body = "\n".join([
        C.header(D, "PhD study · study v2.1, the pre-registered re-run · results on the test split", "Can a cheap decision model make the calls inside a hacking agent?"),
        f'<nav class="toc">{toc} <a href="../report-page/index.html">Full report →</a></nav>',
        C.kpis(D), C.compared(D), C.rq1(D), C.rq2(D), C.rq3(D), C.rq4(D), C.rq5(D), C.rq6(D),
        C.confirmatory(D), C.sensitivity(D), C.trust(D), C.release(D),
    ])
    foot = ("Built by <code>build_page.py</code> from <code>data/</code>, which <code>build_data.py</code> and <code>build_demo.py</code> derive from "
            "the v2.1 result files (results.json, results-own.json, cascade.json, ABANDON-THRESHOLD.json, sensitivity.json; the D2 tuning row of TUNING.md) and the stored records. "
            "Every number on this page is computed from those files at build time. "
            'The full version, with every table: <a href="../report-page/index.html">report page</a>.')
    return page(TITLE, body, foot)


if __name__ == "__main__":
    out = HERE / "index.html"
    html = build()
    out.write_text(html)
    print(f"{out} {len(html.encode()):,} bytes")
