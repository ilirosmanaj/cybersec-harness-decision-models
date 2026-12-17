#!/usr/bin/env python3
"""Build the citation-site inventory: every \\cite with its sentence and line, grouped by key."""
import re, sys, json
t = open(sys.argv[1]).read()
lines = t.split("\n")
sites = []
for ln, line in enumerate(lines, 1):
    for m in re.finditer(r"\\cite\{([^}]*)\}", line):
        # sentence around the cite
        s0 = max(line.rfind(". ", 0, m.start()), line.rfind("| ", 0, m.start()))
        s0 = 0 if s0 < 0 else s0 + 2
        e = line.find(". ", m.end()); e = len(line) if e < 0 else e + 1
        sites.append({"site": len(sites) + 1, "line": ln, "keys": [k.strip() for k in m.group(1).split(",")],
                      "sentence": line[s0:e].strip()})
json.dump(sites, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)
bykey = {}
for s in sites:
    for k in s["keys"]:
        bykey.setdefault(k, []).append(s["site"])
print(len(sites), "sites;", len(bykey), "keys")
