"""Stage 4.5 round-1c: two rhetorical length cuts (no claim, number or hedge)."""
import sys
from pathlib import Path
P = Path(sys.argv[1]); t = P.read_text()
E = [
 ("cut: topic sentence", "LLM-based pentest and CTF agents differ mainly in their scaffolding. PentestGPT", "PentestGPT"),
 ("cut: rhetoric", "Whatever its architecture, a harness does more than ask a model for the next command. It also makes small, bounded decisions about the run itself.", "A harness also makes small, bounded decisions about the run itself."),
]
for tag, old, new in E:
    n = t.count(old)
    if n != 1: sys.exit(f"{tag}: {n} matches")
    t = t.replace(old, new)
P.write_text(t); print(len(E), "edits applied")
