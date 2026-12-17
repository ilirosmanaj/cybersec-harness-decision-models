"""Stage 4.5 round 2 (re-verification of round-1 text): precise comparison and correct section reference in §V-B."""
import sys
from pathlib import Path
P = Path(sys.argv[1]); t = P.read_text()
old = "and the registered gap to the dev-best LLM is not significant, though a cascade into GPT-6 Sol stays behind Sol (Sections IV-B and IV-E);"
new = "and the registered gap between the best decision model and the dev-best LLM is not significant (Section IV-A), though a cascade into GPT-6 Sol stays behind Sol (Section IV-E);"
assert t.count(old) == 1; P.write_text(t.replace(old, new)); print("1 edit applied")
