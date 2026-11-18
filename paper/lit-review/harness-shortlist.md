# Open Harness Shortlist — Criteria-Scored Desk Review (Stage 1)

Date: 2026-11-14 · Status: **Author selected PentestGPT (2026-11-14)** — desk research only; smoke-run verification pending
Decision context: ADR-000 D-substrate (Option C, existing open harness; author picks from shortlist)

## Criteria (author-approved)

1. Web/API offensive focus
2. Multi-step/multi-agent architecture with instrumentable decision points
3. Active maintenance, runnable today
4. License permits modification + publication of results/traces
5. Compatibility with known-vulnerable apps / public benchmarks
6. Decision backends swappable without harness rewrite (with/without comparison)

## Candidates (evidence: `gh` repo metadata + README inspection, 2026-11-14)

| Candidate | C1 Web/API | C2 Decision points | C3 Maintained | C4 License | C5 Benchmarks | C6 Swappable | Notes |
|---|---|---|---|---|---|---|---|
| [PentestGPT](https://github.com/GreyDGL/PentestGPT) (USENIX Sec 2024) | General pentest incl. web | Reasoning/Generation/Parsing modules + task tree — dense, documented decision points | Pushed 2026-07; 16.4k★ | MIT | Own benchmark lineage; widely reused as baseline | Module boundaries map cleanly to backend swap | Peer-reviewed; the field's reference harness. Module split ≠ subagent routing |
| [VulnBot](https://github.com/KHenryAegis/VulnBot) | General pentest (team simulation) | Explicit multi-agent collaboration; role routing present | Pushed 2026-11; 234★ | MIT | Less benchmark-standardized | Multi-agent seams good for routing experiments | Best fit if task→subagent routing is the first sample; younger/smaller community |
| [D-CIPHER](https://github.com/NYU-LLM-CTF/nyuctf_agents) | CTF (multi-category, web one of several) | Planner/Executor/Auto-prompter — clean agent seams | Pushed 2026-07; 180★ | MIT | NYU CTF Bench native (strong benchmark pairing) | Agent roles swappable | CTF framing ≠ web-app pentest; benchmark rigor high |
| [PentestAgent](https://github.com/nbshenxm/pentest-agent) (ACM paper) | Recon→planning→exploitation pipeline | Recon/Planning/Execution agents | Pushed 2025-12 (stale risk); 139★ | MIT | Paper-reported setups | Agent seams present | Requires ProjectDiscovery API key; maintenance recency weakest |
| [hackingBuddyGPT](https://github.com/ipa-lab/hackingBuddyGPT) | Framework; use-cases incl. privesc/web | Minimal by design — decision points defined per use-case | Pushed 2026-10; 1.3k★ | MIT | Own privesc benchmark | Trivially swappable (thin framework) | Effectively "build your harness on our groundwork" — drifts toward clean-room Option B |
| [Incalmo](https://github.com/cylabcyberautonomy/Incalmo) | Multi-host network red team — fails C1 | Task-planning over network actions | Pushed 2026-11; 150★ | MIT | Network ranges | n/a | Excluded: not web/API |
| [BoxPwnr](https://github.com/0ca/BoxPwnr) | Benchmark runner (HTB/PortSwigger/Cybench…) | Strategy comparison, not a harness per se | Pushed 2026-07; 469★ | **AGPL-3.0** — copyleft complicates derivative publication | Excellent platform coverage | n/a | Candidate as *benchmark infrastructure*, not the harness under study |

## Desk recommendation

- **Primary: PentestGPT** — densest documented decision structure, peer-reviewed reference point reviewers already accept, MIT, maintained.
- **Runner-up: VulnBot** — if task→subagent routing (the author's first named sample) is prioritized over decision-point density.
- D-CIPHER if benchmark-standardization (NYU CTF Bench) outweighs web-app specificity.

## Not yet verified (must precede final selection)

- Runnable check: clone + smoke-run top 2 against a local vulnerable app; record friction.
- Exact decision-point inventory per candidate from code (not README).
- Benchmark target compatibility in practice (which vulnerable apps each drives well).
