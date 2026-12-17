#!/usr/bin/env python3
"""Stage 4.5 Phase A3: cite keys in draft vs bib entries; lists citation sites and keys new since Stage 2.5."""
import re, sys, json
draft, bib, oldbib = sys.argv[1:4]
t = open(draft).read(); b = open(bib).read(); ob = open(oldbib).read()
sites = re.findall(r"\\cite\{([^}]*)\}", t)
keys = [k.strip() for s in sites for k in s.split(",")]
cited = set(keys)
bibkeys = re.findall(r"@\w+\{([^,]+),", b); bk = set(k.strip() for k in bibkeys)
oldk = set(k.strip() for k in re.findall(r"@\w+\{([^,]+),", ob))
print("cite commands:", len(sites), "key-uses:", len(keys), "distinct cited:", len(cited))
print("bib entries:", len(bibkeys), "distinct:", len(bk), "duplicates:", len(bibkeys)-len(bk))
print("dangling (cited, not in bib):", sorted(cited-bk))
print("orphans (in bib, not cited):", sorted(bk-cited))
print("new since Stage 2.5 bib:", sorted(bk-oldk))
print("removed since Stage 2.5 bib:", sorted(oldk-bk))
# per-key site count
from collections import Counter
c = Counter(keys); json.dump(dict(c), open(sys.argv[4], "w"), indent=1, sort_keys=True)
