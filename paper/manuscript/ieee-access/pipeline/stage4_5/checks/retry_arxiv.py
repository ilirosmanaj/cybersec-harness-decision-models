"""Stage 4.5: slow retry (one request per 4 s, generic User-Agent) of the reference checks that failed on
arXiv rate limits. Compares the bib title and first author's surname with the arXiv abstract page's
citation_title / citation_author meta tags. Usage: retry_arxiv.py references.bib references_check.json out.json"""
import json, re, sys, time, unicodedata, urllib.request, html
bib = open(sys.argv[1]).read(); prev = json.load(open(sys.argv[2]))
keys = [r["key"] for r in prev if r.get("source") == "error"]
def norm(s): s = unicodedata.normalize("NFKD", html.unescape(s)); return re.sub(r"[^a-z0-9]", "", s.lower())
out = []
for k in keys:
    m = re.search(r"@\w+\{" + re.escape(k) + r",(.*?)\n\}", bib, re.S); e = m.group(1)
    f = lambda n: (re.search(n + r"\s*=\s*\{(.*?)\},?\s*\n", e, re.S) or [None, ""])[1]
    eid = f("eprint") or (re.search(r"arXiv[:.](\d{4}\.\d{4,5})", e) or [None, ""])[1] or (re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", e) or [None, ""])[1]
    row = {"key": k, "eprint": eid, "bib_title": f("title")}
    if not eid: row["verdict"] = "NO_ARXIV_ID"; out.append(row); continue
    try:
        req = urllib.request.Request(f"https://arxiv.org/abs/{eid}", headers={"User-Agent": "reference-checker/1.0"})
        page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        t = re.search(r'<meta name="citation_title" content="([^"]*)"', page).group(1)
        authors = re.findall(r'<meta name="citation_author" content="([^"]*)"', page)
        first = f("author").split(" and ")[0].strip()
        sur = first.split(",")[0] if "," in first else first.split()[-1]
        row.update(arxiv_title=html.unescape(t), arxiv_first_author=authors[0] if authors else "",
                   title_ok=norm(row["bib_title"].replace("{", "").replace("}", "")) == norm(t),
                   author_ok=norm(sur.replace("{", "").replace("}", "")) in norm(authors[0] if authors else ""),
                   n_authors=len(authors))
        row["verdict"] = "VERIFIED" if row["title_ok"] and row["author_ok"] else "CHECK"
    except Exception as ex:
        row["verdict"] = "ERROR"; row["error"] = str(ex)[:80]
    out.append(row); print(row["verdict"], k, eid, flush=True); time.sleep(4)
json.dump(out, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
from collections import Counter; print(Counter(r["verdict"] for r in out))
