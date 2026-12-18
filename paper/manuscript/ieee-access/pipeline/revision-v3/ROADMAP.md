# Revision 3: roadmap and author decisions

Source: `REVIEW-v2.md` (team review of the 26-page second version; kept outside the repository).
Parsed on 18 December 2026 into 45 items: F1–F11, M1–M14, m1–m12, N1–N8. The roadmap core (the items and
what the reviewer asked) is fixed. The author decisions below were given by Ilir on 18 December 2026.

## Author decisions (sidecar)

| Decision | Ilir's answer |
|---|---|
| Merge the `ieee-revision` branches | Merge into main in both repositories |
| Length (N1) | ≤ 20 pages, because the IEEE Access checklist (item 17) strongly recommends it |
| "Pre-Registered" in the title (N3, F3) | Keep it; scope contribution 1 and "first … evaluation" to the frozen analysis plan |
| No-transcript probe (M8) | Run it (new model calls, $40 cap, exploratory) |
| IEEE search (M9) | Run it |
| Biographies (N5) | Draft from public information; mark every unverified fact `[CONFIRM]` |
| Funding and conflicts (F5) | Leave as is for now |
| Affiliations (N5) | Look up; mark `[CONFIRM]` |

## Items and triage

`will` = will address; `wont` = will not address in this revision (reason given); `open` = only the authors can do it.

| Item | Short title | Triage | Where handled |
|---|---|---|---|
| F1 | Data cannot be reached | open | Zenodo archive and repository access (authors) |
| F2 | GPT-6 Sol is gpt-6.2-sol | will | Text, tables, figures, supplement |
| F3 | Pre-registered rests on a private tag | will (wording) | Contributions, Introduction; title kept |
| F4 | All authors reviewed every section | open | Each author confirms |
| F5 | Funding, conflicts | open | Authors (decision deferred) |
| F6 | 585,568 vs 582,308 | none needed | Fixed before |
| F7 | Ranges from unrounded values | will | §III-E sentence |
| F8 | Per-run cost populations | will | §IV-D |
| F9 | List-price rule for several hosts | will | §III-F, Table S24 note |
| F10 | Placeholders | will | Now `[CONFIRM]` marks and one `[TBD]` (Zenodo) |
| F11 | Scores of both re-ask passes | will | §IV-G (from `RETEST-SCORES.md`) |
| M1 | Coverage column in Table VII | wont | Space; coverage is in Table S12 and the text |
| M2 | Per-construct D2 in the main table | wont | Space; in the text and Table X |
| M3 | Exploratory layer too heavy | will | Moved to the supplement (N1) |
| M4 | Resolution limit | none needed | Fixed before |
| M5 | Tables V–VI show only registered numbers | wont | Registered tables stay registered; swaps in the text |
| M6 | Drop the 117 runs that never show the flag | wont (this round) | Needs a new analysis; listed as open |
| M7 | Latency and route | will | §III-F sentence; Table S24 routes |
| M8 | No-transcript probe | will | Run; §IV-C, §VI, Conclusion, Supp. Table S27 ($14.44) |
| M9 | IEEE search | will | Crossref on IEEE's DOI prefix; 3 IEEE papers added; §II-G |
| M10 | Benchmark-name rule scores 61.1 | wont | Number not found in the study outputs; not added unverified |
| M11 | Why Decision-1 fails on AutoPenBench D2 | will | §IV-C, its window view |
| M12 | Error lean is the API's operating point | will | §IV-B, moved detail in S10 |
| M13 | Tuning on D2 | none needed | Fixed before |
| M14 | Agent-loop diagram | will | New Fig. 1 replaces the study-overview figure |
| m1, m2, m6, m7, m8, m9, m11 | — | none needed | Fixed before |
| m3 | Full model names | will | Table S24 lists names and identifiers |
| m4 | "independent recomputation" | will | "a separate recomputation from the stored records" |
| m5 | DOIs | wont | IEEEtran.bst prints no DOI field; 45 entries carry one in the .bib |
| m10 | "best LLMs reach 98.3" | will | "GPT-6.2 Sol reaches 98.3" |
| m12 | 1% sweep | will | Moved to the supplement with the prevalence table |
| N1 | 26 pages | will | 20 pages, bios and photos included |
| N2 | Second set does not confirm | will | Table VIII; contribution 3, abstract, Conclusion scoped |
| N3 | Pre-registered vs admissions | will (wording) | As F3 |
| N4 | Re-ask noise | will | As F11 |
| N5 | Placeholders | will / open | Addresses and bios drafted, marked `[CONFIRM]` |
| N6 | Supplement unseen | will / open | Committed to the paper repository; sending it is for the authors |
| N7 | 12 vs 13 latency models | will | §III-H and POST-FREEZE-CHANGES agree |
| N8 | Five small things | will | All five |
