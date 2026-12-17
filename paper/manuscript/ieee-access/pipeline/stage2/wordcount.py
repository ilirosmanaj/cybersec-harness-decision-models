"""Body word count per section (I-VII), excluding tables, figure lines, captions, comments."""
import re, sys
text = open(sys.argv[1]).read()
text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
body = text.split("## I. Introduction", 1)[1].split("## Data and Code Availability", 1)[0]
body = "## I. Introduction" + body
secs, cur = {}, None
for line in body.splitlines():
    if re.match(r"^## [IVX]+\. ", line):
        cur = line[3:].strip(); secs[cur] = 0; continue
    s = line.strip()
    if not s or s.startswith("|") or s.startswith("![") or re.match(r"^\*\*(Fig|Table)\.? ", s) or re.match(r"^\\\*", s) or s.startswith("### "):
        continue
    s = re.sub(r"\\cite\{[^}]*\}", "", s)
    secs[cur] += len(re.findall(r"[A-Za-z0-9][\w'’.,%$/+–-]*", s))
tot = 0
for k, v in secs.items():
    print(f"{v:6d}  {k}"); tot += v
print(f"{tot:6d}  BODY TOTAL")
a = text.split("## Abstract", 1)[1].split("**Index Terms", 1)[0]
print("abstract words:", len(a.split()))
