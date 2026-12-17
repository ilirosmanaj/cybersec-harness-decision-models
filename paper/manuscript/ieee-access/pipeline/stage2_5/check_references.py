#!/usr/bin/env python3
"""Stage 2.5 reference existence check (Phase A).

For every entry in references.bib: resolve the DOI through Crossref, the arXiv id
through the arXiv export API, or otherwise fetch the URL; compare title, first-author
surname and year with the bib entry. Writes references_check.json (one row per key,
with the record's title, authors, year and abstract where the record exposes one) and
prints a summary. No personal data is sent; the User-Agent is a generic client name.

Usage: python3 check_references.py <references.bib> <out.json>
"""
import difflib, html, json, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "integrity-check/1.0 (reference verification script)"}


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "replace")


def parse_bib(text):
    entries = {}
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", text, re.S):
        typ, key, body = m.group(1), m.group(2).strip(), m.group(3)
        fields = {}
        for f in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", body):
            fields[f.group(1).lower()] = f.group(2)
        fields["_type"] = typ
        entries[key] = fields
    return entries


def norm(s):
    s = re.sub(r"\\[a-zA-Z]+\s*", "", s or "")
    s = re.sub(r"[{}$\\'\"`^~]", "", s)
    s = html.unescape(s)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def first_surname(author_field):
    first = (author_field or "").split(" and ")[0]
    sur = first.split(",")[0] if "," in first else first.split()[-1] if first.split() else ""
    return norm(sur)


def check_crossref(doi):
    st, body = fetch("https://api.crossref.org/works/" + urllib.parse.quote(doi))
    m = json.loads(body)["message"]
    title = (m.get("title") or [""])[0]
    authors = [a.get("family", a.get("name", "")) for a in m.get("author", [])]
    year = None
    for k in ("published-print", "published-online", "issued", "published"):
        if m.get(k, {}).get("date-parts"):
            year = m[k]["date-parts"][0][0]
            break
    abstract = re.sub(r"<[^>]+>", " ", m.get("abstract", "") or "")
    venue = (m.get("container-title") or [""])[0]
    return dict(source="crossref", title=title, authors=authors, year=year, venue=venue,
                abstract=" ".join(abstract.split()))


def check_arxiv(aid):
    st, body = fetch("http://export.arxiv.org/api/query?id_list=" + aid)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(body)
    e = root.find("a:entry", ns)
    if e is None or e.find("a:title", ns) is None:
        return dict(source="arxiv", title="", authors=[], year=None, abstract="")
    title = " ".join(e.find("a:title", ns).text.split())
    authors = [a.find("a:name", ns).text.split()[-1] for a in e.findall("a:author", ns)]
    year = int(e.find("a:published", ns).text[:4])
    abstract = " ".join(e.find("a:summary", ns).text.split())
    return dict(source="arxiv", title=title, authors=authors, year=year, abstract=abstract)


def check_url(url, title):
    st, body = fetch(url)
    page_title = ""
    m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
    if m:
        page_title = " ".join(html.unescape(m.group(1)).split())
    txt = norm(re.sub(r"<[^>]+>", " ", body))
    found = norm(title) in txt
    # best-effort abstract: meta description
    d = re.search(r'<meta[^>]+(?:name|property)="(?:description|og:description|citation_abstract)"[^>]+content="([^"]*)"', body, re.I)
    return dict(source="url", http=st, title=page_title, title_in_page=found, authors=[], year=None,
                abstract=html.unescape(d.group(1)) if d else "")


def main(bib_path, out_path):
    entries = parse_bib(open(bib_path).read())
    rows = []
    for key, f in entries.items():
        row = dict(key=key, bib_title=f.get("title", ""), bib_year=f.get("year"),
                   bib_first_author=first_surname(f.get("author", "")), doi=f.get("doi"),
                   eprint=f.get("eprint"))
        url = f.get("url") or (re.search(r"\\url\{([^}]+)\}", f.get("howpublished", "")) or [None, None])[1]
        try:
            if f.get("doi"):
                rec = check_crossref(f["doi"])
            elif f.get("eprint"):
                rec = check_arxiv(f["eprint"])
                time.sleep(3)
            elif url:
                rec = check_url(url, f.get("title", ""))
            else:
                rec = dict(source="none", title="", authors=[], year=None, abstract="")
            # an entry with a venue URL but also an arXiv preprint note: fetch arXiv abstract too
            m = re.search(r"arXiv:(\d{4}\.\d{4,5})", f.get("note", "") + f.get("howpublished", ""))
            if m and rec["source"] != "arxiv" and not rec.get("abstract"):
                try:
                    ax = check_arxiv(m.group(1)); time.sleep(3)
                    rec["abstract"] = ax["abstract"]; rec["arxiv_title"] = ax["title"]
                except Exception as e:  # noqa
                    rec["arxiv_error"] = str(e)
        except Exception as e:
            rec = dict(source="error", error=str(e), title="", authors=[], year=None, abstract="")
        row.update(rec)
        t_sim = sim(row["bib_title"], rec.get("title", "")) if rec.get("title") else 0.0
        if rec.get("arxiv_title"):
            t_sim = max(t_sim, sim(row["bib_title"], rec["arxiv_title"]))
        row["title_similarity"] = round(t_sim, 3)
        auth_ok = None
        if rec.get("authors"):
            auth_ok = any(norm(a).split()[-1:] == row["bib_first_author"].split()[-1:] for a in rec["authors"][:1])
        row["first_author_match"] = auth_ok
        row["year_match"] = (str(rec.get("year")) == str(f.get("year"))) if rec.get("year") else None
        if rec["source"] == "url":
            ok = rec.get("http") == 200 and (rec.get("title_in_page") or t_sim >= 0.6)
        else:
            ok = t_sim >= 0.85 and auth_ok is not False
        row["verdict"] = "VERIFIED" if ok else "CHECK"
        rows.append(row)
        print(f"{row['verdict']:8} {key:32} {rec['source']:8} sim={row['title_similarity']} "
              f"auth={auth_ok} year={row['year_match']}", flush=True)
    json.dump(rows, open(out_path, "w"), indent=1, ensure_ascii=False)
    n = len(rows); v = sum(r["verdict"] == "VERIFIED" for r in rows)
    print(f"\nTOTAL {n}  VERIFIED {v}  CHECK {n - v}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
