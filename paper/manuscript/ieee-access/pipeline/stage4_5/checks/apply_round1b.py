"""Stage 4.5 round-1b: two remaining E6 restores plus length cuts that remove no hedge, number or caveat."""
import sys
from pathlib import Path
P = Path(sys.argv[1]); t = P.read_text()
E = [
 ("ADV-E6-22", "117 runs reported as solved never show the flag, so D1", "117 runs reported as solved never show the flag in a tool output, so D1"),
 ("ADV-E6-21", "are hidden, because a D1 or D3 decision is needed exactly where a harness has no flag checker to ask; the D1 and D3 results describe that setting.",
  "are hidden, so the D1 and D3 results describe a harness without a flag checker."),
 ("cut: duplicate of §II-F", " This follows the practice of separating confirmatory from exploratory analysis \\cite{nosek2018preregistration, hofman2023preregistration}.", ""),
 ("cut: Incalmo detail", "for multi-host networks after finding that existing systems with frontier LLMs fail at multi-host attacks \\cite{singer2026incalmo}", "for multi-host networks \\cite{singer2026incalmo}"),
 ("cut: duplicate of Table I", " TabAgent trains its own classifiers on non-security agents; we evaluate off-the-shelf commercial APIs on security agents.", ""),
 ("cut: D2 aside", " D2 corresponds to this kind of subgoal-based progress estimation.", ""),
 ("cut: roadmap paragraph", "\nSection II reviews related work. Section III describes the study design, and Section IV reports the results by research question, followed by the registered tests. Section V discusses implications for harness designers, Section VI the threats to validity, and Section VII concludes.\n", ""),
 ("cut: repeats the preceding paragraph", "Under the registered test, H5 holds for OpenAI Decisions and fails for Decision-1 (Table VII). The failure involves one tuned configuration:", "Decision-1's failure involves one tuned configuration:"),
 ("trim own addition", "In simulated pentest network discovery, gating an LLM's commands with a decision model raised a local model's port recall on small networks but added latency for frontier models",
  "In simulated network discovery, decision-model gating of LLM commands raised a local model's port recall on small networks but slowed frontier models"),
 ("trim own addition", "also, in an exploratory check, without runs", "also (exploratory) without runs"),
]
for tag, old, new in E:
    n = t.count(old)
    if n != 1: sys.exit(f"{tag}: {n} matches for {old[:70]!r}")
    t = t.replace(old, new)
P.write_text(t); print(len(E), "edits applied")
