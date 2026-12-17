# Stage 4 literature additions (REV-15, REV-16, REV-37)

All requests on 2026-12-17 used a generic User-Agent (`lit-check/1.0`); no name, email or other personal detail was sent.

## IEEE Xplore and DBLP (REV-15)

- `https://ieeexplore.ieee.org/rest/search` returned HTTP 418 to an automated request, as in Stage 1.
- `https://dblp.org/search/publ/api?...` returned an anti-bot challenge page ("Making sure you're not a bot!"), as in Stage 1.
- Substitute: the Crossref REST API restricted to IEEE's DOI prefix (`filter=prefix:10.1109,from-pub-date:2023-01-01`), which indexes IEEE Xplore content by DOI. Script: `analyses/xref_ieee.py`; raw output: `lit/xref_ieee_out.txt` (12 top hits per query). Queries:
  1. `large language model penetration testing agent`
  2. `LLM agent capture the flag`
  3. `decision model API large language model`
  4. `LLM agent penetration testing evaluation benchmark`
  5. `automated penetration testing reinforcement learning planning`
  6. `LLM judge agent trajectory verification`
  7. `early termination failure prediction LLM agent`
  8. `LLM cascade routing cost classification`
- Outcome: IEEE-venue work exists on LLM pentest and CTF agents (frameworks, a network-realistic benchmark) and on reinforcement-learning and model-based attack planning. No hit evaluates in-loop harness decisions against benchmark answer keys, compares commercial decision models with LLMs, or predicts failure mid-run for security agents, so the novelty statement stands. Hits on judges, early termination and cascades were outside security or did not evaluate per-decision accuracy against ground truth.
- Cited from this search (metadata from the Crossref DOI record, `lit/xref_new_refs.json`): `bakker2025autonomous` (CARS 2025), `hurten2026network` (MILCOM 2026), `li2024dynpen` (IEEE TIFS 2024), `enoch2024attackplanning` (IUCC 2024). They are cited for what their titles and venues establish (LLM CTF agents; a pentest benchmark; RL and model-based attack planning), not for detailed findings, because the abstracts were not available through Crossref.

## Decision-theoretic attack planning (REV-16, REV-37)

Crossref `query.bibliographic` (script `analyses/xref.py`), each record opened by DOI:
- `sarraute2012pomdps`: Sarraute, Buffet, Hoffmann, "POMDPs Make Better Hackers", AAAI 26(1):1816–1824, doi 10.1609/aaai.v26i1.8363 (abstract read: attack planning as planning under uncertainty with POMDPs).
- `hoffmann2015simulated`: Hoffmann, "Simulated Penetration Testing: From 'Dijkstra' to 'Turing Test++'", ICAPS 25:364–372, doi 10.1609/icaps.v25i1.13684 (abstract read: model-based attack planning, used commercially since 2010).
- `schwartz2020pomdp`: Schwartz, Kurniawati, El-Mahassni, "POMDP + Information-Decay", ICAPS 30:235–243, doi 10.1609/icaps.v30i1.6666 (abstract read: autonomous pentesting as planning under uncertainty).

## Agents named by R2 (REV-37)

- `zhu2025cvebench`: CVE-Bench, ICML 2025 (PMLR 267), verified in Stage 1 (BIBLIOGRAPHY.md); entry copied from `stage1/references.bib`.
- `happe2023pwnd`: Happe and Cito, ESEC/FSE 2023, pp. 2082–2086, doi 10.1145/3611643.3613083 (Crossref record; also "verified but not retained" in Stage 1).
- `muzsai2024hacksynth`: HackSynth, arXiv:2412.01778 (arXiv export API: title, three authors, posted 2024-12-02; Stage 1 found no venue).
