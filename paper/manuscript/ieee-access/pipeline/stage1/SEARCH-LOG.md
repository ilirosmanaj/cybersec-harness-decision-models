# Stage 1 search log

All searches ran on **2026-12-17**. The work was split into four parallel verification blocks
(A: T1–T2; B: T3–T4; C: T5; D: T6–T7) plus lead-researcher novelty searches (block X). Every request
used a generic User-Agent; no email, name or other personal detail was sent (no Crossref `mailto`).
DBLP, Semantic Scholar, JSTOR, IEEE Xplore and the OpenReview web forum pages refused or challenged
automated requests. The OpenReview API, Crossref, the arXiv export API, zbMATH, PMLR, ACL Anthology,
NeurIPS proceedings, AAAI OJS, JMLR and vendor pages answered.

**Sources consulted:** web search (general engine, "extended" mode for novelty queries); the arXiv
export API; Crossref REST API; OpenReview API v2 (notes search); ACL Anthology; PMLR; NeurIPS
proceedings; AAAI OJS; JMLR; USENIX; iclr.cc and neurips.cc virtual pages; zbMATH Open API; GitHub
(DeepRed README); vendor pages (Microsoft Command Line, Microsoft Learn, OpenAI, OpenAI developer
docs, TypeSafe, OpenRouter, CircleCI).

## Block X: lead-researcher novelty searches (closest-prior-work hunt)

| # | Query (web search, extended) | What it surfaced | Kept |
|---|---|---|---|
| X1 | `decision models Jev Decision-1 OpenAI Decisions API benchmark agent evaluation arXiv 2026` | A cluster of Sep.–Dec. 2026 arXiv papers on Jev-style decision models: To Jev or Not to Jev, JEV-as-a-Judge, Decision Models Are Fast but Lenient Judges, When Jev Helps and Hurts, Evaluating and Benchmarking Jev, When Can You Trust a Jev Probability, data selection, JevPTS, Jeva, Jev in the Wild, finance | subramanian2026tojev, li2026jevjudge, dan2026lenient, wu2026jevhelps, deusser2026evaluating, sifa2026trust, gondara2026dataselection |
| X2 | `"decision model" OR "System One" Jev penetration testing CTF agent arXiv` | barbosa2026pentest (already found by block C); Evaluating System One Models for Agent Security Decisions | liu2026security |
| X3 | `"Microsoft-Decision-1" OR "Decisions API" evaluation LLM agents arXiv` | Decision Models as Safety Judges for LLM Agents; LoopRoute; no paper about Decision-1 itself | chen2026safetyjudges, yu2026looproute |
| X4 | `predicting LLM agent run failure from partial trajectory early termination cybersecurity agent` | Fail-Fast, Doomed from the Start, Last Step Matters, Disentangling, Divergent Paths, Atropos, When Evidence is Sparse, Automata. **None about security agents.** | kim2026atropos (others came from block B) |
| X5 | `arXiv 2026 typed decision models compared with LLMs OpenAI Decisions Microsoft Decision-1 Jev cost latency` | System1-Arena (evaluates OpenAI Decisions API; describes Decision-1), Typed Decision Models evidence audit, Typed Decision Probabilities Can Fail Silently, contact center, LLM-as-Jev, tabular, transportation, RAG conflict typing | chen2026system1arena, tang2026audit, yao2026silently |
| X6 | `LLM judge flag capture CTF agent success detection milestone progress monitor penetration testing agent` | CTFJudge (AAAI'26), CTF-ABACUS, Reveree, Structural Baselines Matter | milner2026abacus, benkraouda2026reveree, naagarajan2026structural (shao2026ctfjudge also found by block B) |

Verification for X: one batched arXiv export-API call per search (ids listed in `BIBLIOGRAPHY.md`);
Crossref `query.bibliographic` for CTFJudge (10.1609/aaai.v40i35.40210) and Atropos
(10.1145/3832156); zbMATH Open API for Holm 1979 (Zbl 0402.62058; JSTOR challenged).

**Verified in block X but not retained** (scope or redundancy):
- Ling et al., arXiv:2609.30216 (Jev ecosystem on GitHub)
- Lu et al., arXiv:2612.15110 (JevPTS)
- Li & Wang, arXiv:2610.18773 (Jeva architecture)
- Kumar, arXiv:2611.03755 (finance decision models)
- Laskar et al., arXiv:2611.22949 (contact-center decision models vs LLMs)
- Li & Wagle, arXiv:2610.02076 (LLM-as-Jev)

Not opened, so not used: arXiv 2610.19536 (tabular), 2611.22926 (transportation),
2610.36915 (RAG conflict typing), and the "JevBench" and "Jev Decision Index" mentioned in search
snippets.

## Block A log (verbatim from the verification agent)

All requests used a generic User-Agent ("lit-check/1.0" or "Mozilla/5.0 lit-check"). No email or personal data was sent. Nothing in the repo was read or changed.

### arXiv API (official abs metadata: title, authors, dates, comment, journal_ref, DOI, abstract)
- 2026-12-17 https://export.arxiv.org/api/query?id_list=2308.06782,2403.01038,2308.00121,2310.11409,2409.16165,2502.10931,2505.17107,2501.13411,2411.05185,2501.16466,2402.06664,2406.01637,2412.01778,2210.03629,2405.15793,2410.03225,2408.08926,2406.05590,2306.14898,2406.07599,2312.04724,2503.17332,2607.15263
  - The plain-http request first came back empty; the https retry returned all 23 records.
  - Comments fields: Cybench "ICLR 2025 Oral"; EnIGMA "ICML 2025"; PentestAgent "AsiaCCS 2025"; ReAct "v3 is the ICLR camera ready version".
  - DOI fields: 2308.00121 gives 10.1145/3611643.3613083; 2310.11409 gives 10.1007/s10664-025-10758-3.
  - 2607.15263 exists (v3, posted 2026-07-16): Kassianik, Nelson, Singer, "Beyond Success Rate..." Confirmed.
- 2026-12-17 https://export.arxiv.org/api/query?id_list=2604.19354 gives the DeepRed paper. Comment: "Accepted to AIWare'26 Benchmark and Dataset Track".
- 2026-12-17 https://export.arxiv.org/api/query?id_list=2512.14233,2607.02605,2604.05719,2612.06948,2507.00829 returned PentestEval, the He et al. survey, the Peng et al. SoK, the Samuel et al. SoK and Happe & Cito 2025.

### Crossref (https://api.crossref.org/works?query.bibliographic=... and /works/<doi>)
- "PentestAgent ..." gives 10.1145/3708821.3733882 (ASIA CCS '25, pp. 375–391). The same query surfaced the DOI 10.1109/tifs.2026.3750726 (PentestEval, TIFS).
- "AutoAttacker ..." found no match.
- "LLM Agents can Autonomously Hack Websites" found no scholarly match (only a Nature news brief).
- "Teams of LLM Agents can Exploit Zero-Day Vulnerabilities" gives 10.18653/v1/2026.eacl-long.2 (EACL 2026, pp. 23–35).
- "HackSynth ...", "VulnBot ...", "D-CIPHER ...", "CRAKEN ..." found no match.
- "AutoPenBench ..." gives 10.18653/v1/2025.emnlp-industry.114 (EMNLP 2025 Industry, pp. 1615–1624). The title changed to "AutoPenBench: A Vulnerability Testing Benchmark for Generative Agents".
- "Incalmo ..." gives 10.1109/sp63933.2026.00132 (IEEE S&P 2026, pp. 4282–4300).
- "Do Agents Dream of Root Shells? ..." gives 10.1145/3805760.3814926 (AIware '26, Montreal, pp. 349–357).
- "SWE-agent ..." gives 10.52202/079017-1601 (pp. 50528–50652). "InterCode ..." gives 10.52202/075280-1035 (pp. 23826–23854).
- Lookups of /works/<doi>: 10.1145/3611643.3613083 (ESEC/FSE '23, pp. 2082–2086); 10.1007/s10664-025-10758-3 (EMSE vol. 31, no. 3, art. 70); 10.1145/3708821.3733882; 10.18653/v1/2026.eacl-long.2; 10.18653/v1/2025.emnlp-industry.114; 10.1109/sp63933.2026.00132; 10.1109/tifs.2026.3750726 (TIFS early access); 10.1145/3805760.3814926; 10.52202/079017-1832 (NYU CTF Bench, pp. 57472–57498); 10.52202/079017-1607 (CTIBench, pp. 50805–50825). All resolved.

### Venue and primary pages
- https://github.com/AISE-TUDelft/DeepRed-LLMAgent gives the README title "DeepRed: Partial-Credit Evaluation of LLM Agents in CTFs". The Citation section is empty and the README does not mention AIware.
- https://www.usenix.org/conference/usenixsecurity24/presentation/deng gives the PentestGPT USENIX Security 2024 entry: pp. 847–864, ISBN 978-1-939133-44-1, and a title different from arXiv.
- https://proceedings.mlr.press/v267/abramovich25a.html gives EnIGMA, ICML 2025, PMLR 267, pp. 246–355.
- https://proceedings.mlr.press/v267/zhu25i.html gives CVE-Bench, ICML 2025, PMLR 267, pp. 79850–79867.
- https://proceedings.neurips.cc/paper_files/paper/2024/hash/69d97a6493fbf016fff0a751f253ad18-Abstract-Datasets_and_Benchmarks_Track.html gives NYU CTF Bench, D&B track, DOI.
- https://proceedings.neurips.cc/paper_files/paper/2024/hash/5acd3c628aa1819fbf07c39ef73e7285-Abstract-Datasets_and_Benchmarks_Track.html gives CTIBench, D&B track, DOI.
- https://proceedings.neurips.cc/paper_files/paper/2023/hash/4b175d846fb008d540d233c188379ff9-Abstract-Datasets_and_Benchmarks.html gives InterCode, NeurIPS 2023 D&B, DOI.
- https://proceedings.neurips.cc/paper_files/paper/2024/hash/5a7c947568c1b1328ccc5230172e1e7c-Abstract-Conference.html gives SWE-agent, NeurIPS 2024 Main Conference Track, DOI.
- https://iclr.cc/virtual/2025/oral/31753 gives the Cybench ICLR 2025 Oral and its author list. The later authors differ from arXiv v4.
- https://iclr.cc/virtual/2023/poster/11003 gives the ReAct ICLR 2023 poster page.
- https://neurips.cc/virtual/2023/75839 gives "Language Agents as Hackers", a poster in the NeurIPS 2023 workshop "Multi-Agent Security: Security as Key to AI Safety".
- https://openreview.net/forum?id=WE_vluYUL-X and ?id=tc90LV0yRL were blocked by a bot check, and the api2.openreview.net notes query returned nothing. I used the iclr.cc pages instead.
- dblp.org search API and api.semanticscholar.org were both blocked by anti-bot or rate limiting, so I could not use them.

### Web searches (WebSearch)
- "DeepRed partial-credit evaluation LLM agents CTFs AIware 2026" found arXiv 2604.19354 and the Zenodo replication DOI 10.5281/zenodo.19386535 (Zenodo page not opened).
- "EnIGMA ... proceedings.mlr.press ICML 2025" found the PMLR v267 page.
- "NYU CTF Bench proceedings.neurips.cc 2024 Datasets and Benchmarks" found the proceedings page.
- "CVE-Bench ... ICML 2025 proceedings.mlr.press" found PMLR v267 zhu25i.
- "CTIBench NeurIPS 2024 Datasets and Benchmarks proceedings" found the proceedings page.
- "proceedings.neurips.cc InterCode ..." found the proceedings page.
- "\"Language Agents as Hackers\" ... openreview" found the neurips.cc workshop page.
- "Cybench ICLR 2025 proceedings iclr.cc paper" and "proceedings.iclr.cc 2025 Cybench ..." found the iclr.cc oral and poster pages.
- "ReAct ... iclr.cc virtual 2023 poster" found iclr.cc poster 11003.
- "D-CIPHER multi-agent CTF Udeshi accepted conference 2025 OR 2026" found no venue (cited at AAAI-26 by others, but not published there).
- "CRAKEN knowledge-based LLM agent CTF Shao accepted venue" found no venue.
- "VulnBot ... published journal OR conference" found no venue.
- "\"AutoAttacker\" Xu Stokes ... accepted venue 2025" found no venue.
- "\"HackSynth\" Muzsai Imolai Lukács published" returned irrelevant results; the arXiv record was used.
- "\"LLM Agents can Autonomously Hack Websites\" ... venue" found no venue.
- "PentestEval benchmarking LLM-based penetration testing ..." found arXiv 2512.14233 (and through Crossref, TIFS early access).
- "survey large language models penetration testing offensive security systematization 2025 2026 SoK" (extended) found the He et al. 2026 survey (2607.02605), the Peng et al. SoK (2604.05719), the Samuel et al. SoK (2612.06948), an SSRN survey (not opened) and the ARES 2024 SoK, seen only as a citation.

## Block B log (verbatim from the verification agent)

Date of all queries: 2026-12-17. Requests used the generic User-Agent "lit-check/1.0" and carried no personal data.

### Primary-record lookups
| Source / endpoint | What it was used for | Yield |
|---|---|---|
| export.arxiv.org/api/query?id_list=... (5 batches) | Title, authors, date, comment and abstract for every arXiv candidate | All 40+ IDs resolved; titles and authors matched the candidates |
| export.arxiv.org/api/query?search_query=ti:CTFJudge | Find CTFJudge | 0 hits (the title does not contain "CTFJudge"); found via web search instead |
| export.arxiv.org/api/query?search_query=ti:"Holistic Agent Leaderboard" | HAL | 2510.11977 |
| api2.openreview.net/notes/search?term=<title> | Venue status (ICLR/ICML/NeurIPS/COLM/TMLR) | Confirmed: Zheng (NeurIPS'23 D&B), Zhuge (ICML'25), Lightman (ICLR'24), AgentBoard (NeurIPS'24 D&B oral), Greenblatt (ICML'24 oral), Pan (COLM'24), AgentRewardBench (COLM'25), Snell (ICLR'25 oral, different title), Wu (ICLR'25, different title), Li ESC (ICLR'24), Chen (ICML'25, different title), Kapoor (TMLR), Cost-of-pass (ICLR'26), Zhang Who&When (ICML'25 spotlight), Cemri (NeurIPS'25 D&B spotlight), HAL (ICLR'26), AgentForesight (NeurIPS'26), Automata (NeurIPS'26). Brown: only "Submitted to ICLR 2025". Last Step Matters: only an ARR submission. Gu, Li, Baker, Choudhury: CoRR only. |
| api2.openreview.net/notes?id=... and openreview.net/forum | Exact dates | Blocked (403, "challenge verification"); the venue strings from the search endpoint were used instead |
| dblp.org/search/publ/api | Cross-check venues | Blocked by a bot challenge; not used |
| api.semanticscholar.org | Cross-check | HTTP 429; not used |
| aclanthology.org/{2024.acl-long.510, 2024.acl-long.511, 2025.gem-1.33, 2023.emnlp-main.761}.bib | Pages and DOIs | All 4 resolved (GEM has no DOI) |
| proceedings.mlr.press/v235/greenblatt24a.html, v267/zhuge25a.html, v267/ index | PMLR pages | Greenblatt pp. 16295–16336; Zhuge pp. 80569–80611; Zhang (zhang25cq) pp. 76583–76599; Chen (chen25bx) pp. 9487–9499 |
| proceedings.neurips.cc/paper_files/paper/{2023,2024,2025} | NeurIPS pages and DOIs | Zheng (vol. 36, pp. 46595–46623, DOI 10.52202/075280-2020); AgentBoard (vol. 37, pp. 74325–74362, DOI 10.52202/079017-2365); 2025 index not yet populated, so Cemri is cited via OpenReview |
| ojs.aaai.org/index.php/AAAI/article/view/40210 | CTFJudge AAAI version | vol. 40, no. 35, pp. 29660–29668, DOI 10.1609/aaai.v40i35.40210 |

### Web searches (WebSearch)
| Query | Yield |
|---|---|
| predicting LLM agent task failure early from partial trajectory early termination | 7 relevant 2026 preprints (When Evidence is Sparse; Automata; Disentangling; Fail-Fast; Last Step Matters; Monitoring Web Agents; AgentForesight). All checked on arXiv. |
| penetration testing LLM agent predict failure mid-run early stopping CTF agent trajectory | Doomed from the Start; StopLoss; Divergent Paths; Continue or Restart; BAGEN; Do LLM Agents Know When They Will Fail. **No CTF/pentest-specific mid-run failure predictor.** All checked on arXiv. |
| LLM pentest agent progress evaluation milestones subtask judge "penetration testing" benchmark agent stuck detection | From Assistant to Agent (2611.35039); Beyond End-to-End Success (2608.20563); AutoPenBench and the pentest survey (left to the security-benchmark block). No stuck-detection or mid-run predictor for pentest agents. |
| CTFJudge LLM-as-judge CTF agent trajectories arXiv | 2508.05674 and its AAAI 2026 version |
| small fine-tuned classifier versus LLM judge cost accuracy evaluator agent trajectories lightweight monitor | TabAgent (2602.16429), Luna-2 (2602.18583), StopLoss; blog-only items dropped |
| "AI Agents That Matter" Kapoor Transactions on Machine Learning Research 2025 | Year 2025 for the TMLR version (mlanthology listing) |

### WebFetch
- thinhdanggroup.github.io/cheap-monitor-agent-tool-calls/: identified two scheming-monitor papers (2603.00829, 2605.29601). Not opened on arXiv and off-topic, so dropped.
- openreview.net/forum?id=Zy4uFzMviZ: bot-check page, no content.

### Answer to "any work predicting failure of security/pentest agent runs mid-run?"
None found. The security-specific work is post-hoc: CTFJudge (an LLM judge scoring trajectories after the run), From Assistant to Agent (manual failure audit of 360 pentest runs), and Beyond End-to-End Success (checkpoint diagnosis). All mid-run failure-prediction and early-abort work found is on coding/SWE, web, embodied, deep-research or multi-agent tasks. The most careful studies (Disentangling, 2610.05572; Continue or Restart, 2610.35971; Last Step Matters, 2608.29685) report near-chance within-task early discrimination.

## Block C log (verbatim from the verification agent)

| # | Query / URL | Tool | Yield |
|---|---|---|---|
| 1 | https://export.arxiv.org/api/query?id_list=2305.05176,2406.18665,2310.12963,2404.14618,2404.10136,2310.03094,2210.05528,2403.12031,2406.08660,2403.17661,2305.03514,2305.02301,1706.04599,2207.05221,2305.14975,2306.13063,1705.08500,2006.09462 | curl | 18/18 records; titles, authors, abstracts, comments (venue hints) confirmed. The first attempt over http returned empty; the https retry worked |
| 2 | https://api2.openreview.net/notes/search?term=<title>&content=title (FrugalGPT, RouteLLM, Gupta cascades, Hybrid LLM, Yue cascades, Xiong uncertainty, RouterBench, AutoMix) | curl | Venues confirmed: FrugalGPT TMLR 2024 (ICLR 2024 rejected); RouteLLM ICLR 2025 (renamed "...from Preference Data"); Gupta/Ding/Yue/Xiong ICLR 2024; AutoMix NeurIPS 2024; RouterBench ICML'24 workshop only |
| 3 | https://api2.openreview.net/notes?id=... | curl | Blocked (403 challenge / 429 rate limit); search endpoint re-used after waiting for BibTeX |
| 4 | https://api.crossref.org/works/{10.1109/CVPR.2001.990517, 10.1109/TIT.1970.1054406, 10.1162/coli_a_00502, 10.18653/v1/2023.findings-acl.507, 10.18653/v1/2023.emnlp-main.330, 10.18653/v1/2020.acl-main.503, 10.1609/aaai.v29i1.9602, 10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2} | curl | 8/8 resolved, with pages/volumes |
| 5 | https://api.crossref.org/works?query.bibliographic=Model Cascading... / Edwards Camacho-Collados ... | curl | Varshney DOI 10.18653/v1/2022.emnlp-main.756 (pp. 11007–11021); Edwards DOI 10.63317/3dnziwdd5bh2 (pp. 10058–10072) |
| 6 | https://aclanthology.org/2022.emnlp-main.756/ ; https://aclanthology.org/2024.lrec-main.879/ ; https://doi.org/10.63317/3dnziwdd5bh2 (-> lrec.elra.info/lrec2024-main-0879) | curl | Titles confirmed |
| 7 | https://proceedings.mlr.press/v70/guo17a.html ; https://jmlr.org/papers/v11/el-yaniv10a.html ; NeurIPS 2017 Geifman abstract page + Bibtex.bib | curl | Confirmed (Geifman: no pages in official BibTeX) |
| 8 | https://papers.nips.cc/paper_files/paper/2024 (index) -> AutoMix page | curl | AutoMix NeurIPS 37, pp. 131000–131034, DOI 10.52202/079017-4164; also saw RouterDC, Smoothie, "Efficient Contextual LLM Cascades..." (not pursued) |
| 9 | https://export.arxiv.org/api/query?id_list=2506.02153,2402.04513,2307.02764,1610.02136,2012.01988,2102.09690 | curl | 6/6 records |
| 10 | https://papers.nips.cc/paper_files/paper/2023 index -> Jitkrittum page; https://proceedings.mlr.press/v235/ -> nie24a; https://proceedings.mlr.press/v139/ -> zhao21c | curl | Venue/pages/DOI confirmed |
| 11 | dblp search API (Geifman, Bucher, Belcak, Kadavath, Hendrycks, RouterBench) | curl | Failed (non-JSON response); fell back to OpenReview search: Bucher, Belcak, Kadavath are CoRR only |
| 12 | https://openreview.net/forum?id=Hkg4TI9xl (Hendrycks ICLR 2017) | curl | Browser challenge; venue taken from arXiv journal_ref |
| 13 | WebSearch (extended): "cascade small classifier escalate to LLM confidence threshold penetration testing agent decisions" | WebSearch | Found arXiv 2609.28940 (pentest decision models, Jev/Laya), 2612.16558 (phishing + typed decision models), 2610.33775 (System 1 models guide), 2604.19781 (cascade scoring), plus blogs (dropped) |
| 14 | WebSearch: "arXiv LLM cascade cybersecurity classification small model defer to large model cost (phishing OR intrusion OR vulnerability)" | WebSearch | 2502.09054, 2506.11887 (kept); 2410.08014, 2509.21837 (not pursued); no security-specific cascade beyond #13 |
| 15 | https://export.arxiv.org/api/query?id_list=2609.28940,2610.33775,2612.16558,2604.19781,2506.11887,2502.09054 | curl | 6/6 records; full abstracts read |

Totals: 34 verified entries, 0 failing verification (exclusions are listed under DROPPED in C-entries.md).

## Block D log (verbatim from the verification agent)

Tools: WebFetch, WebSearch (standard), and curl with a generic User-Agent (`generic-client/1.0` or `Mozilla/5.0 (compatible; generic-client)`). Requests carried no email or mailto and no personal data. The repository was read only: the seed file `paper/lit-review/decision-models-verified.md` was read and not modified.

### T6 — vendor pages

| URL | Method | Result | Yield |
|---|---|---|---|
| https://commandline.microsoft.com/microsoft-decision-1-model-foundry/ | WebFetch + curl | 200 | verified (microsoft2026decision1); title, author and date differ from the seed |
| https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision | WebFetch + curl | 200 | verified (microsoft2026decisionlearn); now documents Decision-1.1 |
| https://openai.com/index/decisions-api/ | WebFetch + curl | 200 | verified (openai2026decisions); pricing found |
| https://developers.openai.com/api/docs/guides/decisions | WebFetch + curl | 200 | verified (openai2026decisionsguide) |
| https://developers.openai.com/api/docs/pricing | WebFetch + curl and grep | 200 | no Decisions entry; not cited |
| https://typesafe.ai/blog/introducing-system-one-models-and-jev | WebFetch + curl | 200 | verified (typesafe2026jev) |
| https://circleci.com/blog/decision-models/ | WebFetch + curl | 200 | verified (circleci2026decisionmodels) |
| WebSearch "OpenRouter Microsoft Decision-1 model page" | WebSearch | — | found the openrouter.ai/microsoft/microsoft-decision-1 variants |
| https://openrouter.ai/microsoft/microsoft-decision-1 | WebFetch + curl (title, meta) | 200 | verified (openrouter2026decision1) |
| https://openrouter.ai/api/v1/models/microsoft/microsoft-decision-1/endpoints | curl | 200 | provider Azure, ctx 32768, $0.042/M in, $0 out, created 2026-10-09 |
| https://openrouter.ai/api/v1/models | curl | 200 | Decision-1 not listed; GPT-6 Luna cache-read $0.01/M (consistent with OpenAI) |

### T7 — scholarly sources

| Query / URL | Method | Result | Yield |
|---|---|---|---|
| api.crossref.org/works/{10.1073/pnas.1708274114, 10.18653/v1/2023.findings-emnlp.722, 10.18653/v1/2024.naacl-long.482, 10.1016/j.patter.2023.100804, 10.1162/99608f92.5317da47, 10.1145/3458723, 10.1145/3287560.3287596, 10.18653/v1/P18-1128, 10.18653/v1/2020.emnlp-main.745, 10.1007/BF01068419, 10.1109/ICPR.2010.764, 10.1214/aos/1176344552, 10.18653/v1/2024.eacl-long.5} | curl, Crossref | all resolved | 13 verified |
| export.arxiv.org/api/query?id_list=2311.18807,2308.08493,2310.17623,2405.14782,2411.00640,2406.04244,2108.13264 | curl, arXiv API | 200 | 7 records; abstracts checked |
| export.arxiv.org/api/query?id_list=2207.07048,2307.09009,2003.12206 | curl, arXiv API | 200 | abstracts for Kapoor, Chen and Pineau (publisher pages returned 403) |
| https://arxiv.org/html/2411.00640v1 | curl, grep "cluster" | 200 | confirmed clustered-SE content in Miller |
| api2.openreview.net/notes/search (Golchin; Oren titles) | curl | 200 | ICLR 2024 spotlight (2Rwq6c3tvr); ICLR 2024 oral (KS8mIvetg2) |
| https://jmlr.org/papers/v22/20-303.html | curl | 200 | Pineau JMLR 22(164):1-20 |
| https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html | curl | 200 | Agarwal NeurIPS 34, pp. 29304-29320 |
| WebSearch "Bertinetto pre-registration workshop ..." | WebSearch | — | NeurIPS 2020/2021 workshops; PMLR v148/v181 |
| https://proceedings.mlr.press/v148/bertinetto21a.html ; .../v181/albanie22a.html | curl | 200 | prefaces verified |
| aclanthology.org/{2024.naacl-long.482, 2024.eacl-long.5, 2020.emnlp-main.745, P18-1128, 2023.findings-emnlp.722} | curl | 200 | abstracts used for summaries |
| https://www.cell.com/patterns/fulltext/S2666-3899(23)00159-9 | WebFetch | 403 | fell back to the arXiv abstract |
| https://hdsr.mitpress.mit.edu/pub/y95zitmz | WebFetch / curl | 403 / no abstract | fell back to the arXiv abstract |
| https://ieeexplore.ieee.org/document/5597285 ; Semantic Scholar API (Brodersen) | WebFetch / curl | empty / abstract elided | WebSearch for the abstract; metadata via Crossref |
| Crossref bibliographic query "Holm 1979 sequentially rejective ..." | curl | no matching DOI | — |
| https://www.jstor.org/stable/4615733 | curl (browser UA) + WebFetch | bot "Client Challenge" / unrenderable | Holm: not verified |
| https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf | curl | 403 | — |
| api.openalex.org/works?search=... (Holm) | curl | 200 | secondary metadata only (vol. 6, pp. 65-70); Holm DROPPED |
| WebSearch Holm 1979 | WebSearch | — | secondary confirmation only |

### Yield summary
- T6: 7 verified, 0 vendor pages unreachable. Pages consulted but not cited: the OpenAI pricing page (no Decisions entry) and the OpenRouter general model list.
- T7: 22 verified (3 pre-registration, 6 contamination, 6 reproducibility/reporting, 7 statistics); 1 dropped (Holm 1979, primary page not reachable).

## Dropped: could not be verified (12)

| Source | Block | Reason |
|---|---|---|
| Sehrawat & Varshney, autonomous pentesting survey (SSRN 7356038) | A | Seen only in a search snippet; SSRN is not peer-reviewed; not opened |
| "SoK: A comparison of autonomous penetration testing agents" (ARES 2024) | A | Seen only in other papers' reference lists; primary page not opened |
| Xi et al. 2025, "AgentPRM" (step-wise promise and progress) | B | Primary record and arXiv ID not located |
| "Constitutional Black-Box Monitoring for Scheming in LLM Agents" (reported ICML 2026) | B | Known only from a blog; not opened; off-topic |
| "Training Deliberative Monitors for Black-Box Scheming Detection" | B | Known only from a blog; not opened; off-topic |
| arXiv 2606.08893 (small probe vs LLM judge, reward hacking) | B | Seen only via a blog; not opened |
| "Tuning LLM Judge Design Decisions for 1/1000 of the Cost" (arXiv 2501.17178) | B | Not opened; output comparison, not agents |
| "Trust or Escalate: LLM judges with provable guarantees" (ICLR 2025) | C | Not checked within budget |
| "Efficient contextual LLM cascades through budget-constrained policy learning" (NeurIPS 2024) | C | Seen only in a proceedings index; not opened |
| Claimed four-level cascade figures (40/25/20/15%) attributed to barbosa2026pentest | C | From a search-engine summary; not in the abstract; the PDF was not read. **Do not cite.** The paper itself is retained on abstract-level content |
| OpenAI API pricing page (developers.openai.com/api/docs/pricing) | D | Loads, but has no Decisions entry; pricing is cited from the guide and announcement instead |
| OpenRouter general model list (`/api/v1/models`) | D | Decision-1 is not listed there; cited from its own model page and `/endpoints` JSON instead |

Holm 1979 was dropped by block D (JSTOR challenge) and **recovered** in block X through its zbMATH
record.

## Verified but not retained (42)

The arXiv or venue record was opened, but the source was left out as redundant or off-scope. Any of
these can be restored with its verification as recorded in the block files.

- **Block A:**
  - Happe & Cito, ESEC/FSE 2023 (10.1145/3611643.3613083)
  - Zhu et al., EACL 2026 (zero-day teams)
  - Muzsai et al., HackSynth (arXiv:2412.01778)
  - Bhatt et al., CyberSecEval (arXiv:2312.04724)
  - Samuel et al., SoK security benchmarking for agents (arXiv:2612.06948)
  - Happe & Cito, arXiv:2507.00829
- **Block B:**
  - Li et al., LLMs-as-judges survey (arXiv:2412.05579)
  - Uesato et al. (arXiv:2211.14275)
  - Baker et al. (arXiv:2503.11926)
  - Wang et al., ACL 2024 (not fair evaluators)
  - Goel et al., Luna-2 (arXiv:2602.18583)
  - Wu et al., ICLR 2025 (inference scaling laws)
  - Aggarwal et al., EMNLP 2023 (adaptive consistency)
  - Chen et al., ICML 2025 (overthinking)
  - Cemri et al., NeurIPS 2025 D&B (MAST)
  - Baidya et al. (arXiv:2606.05414)
  - Zhang et al., AgentForesight (NeurIPS 2026)
  - Cho et al., Automata from agent traces (NeurIPS 2026)
  - Gill et al. (arXiv:2610.19614)
  - Sherawat et al. (arXiv:2612.09388)
  - Pan et al., monitoring web agents (arXiv:2609.02057)
  - Mohammadi, trajectory-judge (arXiv:2609.00038)
- **Block C:**
  - Yue et al., ICLR 2024
  - Viola & Jones, CVPR 2001
  - Hu et al., RouterBench (arXiv:2403.12031)
  - Zellinger et al. (arXiv:2502.09054)
  - Fanconi & van der Schaar (arXiv:2506.11887)
  - Ziems et al., Comput. Linguistics 2024
  - Hsieh et al., Findings ACL 2023
  - Naeini et al., AAAI 2015
  - Xiong et al., ICLR 2024
  - El-Yaniv & Wiener, JMLR 2010
  - Burleigh (arXiv:2604.19781)
  - Wang et al., wisdom of committees (arXiv:2012.01988)
- **Block D:**
  - Oren et al., ICLR 2024
  - Mitchell et al., FAT* 2019 (model cards)
- **Block X:** 6 listed above.

## Seed-note discrepancies

Each seed note was re-checked; nothing in them was trusted as is.

- **`paper/lit-review/decision-models-verified.md`** (re-opened by block D, 11 points; full list in the block D file):
  - The Microsoft post title is wrong (live: "Introducing Microsoft-Decision-1, our model for fast decision-making"; author A. Srivastava; Oct. 9, 2026).
  - "Partner reports" is in fact XBOX Research, an internal Microsoft team.
  - Routing uses are suggested, not evaluated.
  - The Learn URL now documents **Decision-1.1** (updated Dec. 8, 2026), with no base model or price. The study called `microsoft-decision-1-20261009`, i.e. Decision-1.
  - Microsoft's own Learn page says "calibration is strongest on familiar task types" and recommends using scores for ordering and thresholds, not as absolute calibrated ratings.
  - The Decision-1.1 quickstart uses the TypeSafe Jev SDK and a `/systemone` endpoint. The Microsoft and TypeSafe backends share an API surface.
  - OpenAI Decisions pricing: $0.10/M uncached input, $0.01/M cached input, output free.
  - OpenAI `predicate` returns one probability; per-option probabilities come only from `choice`/`score`.
  - The TypeSafe page was updated on Dec. 16, 2026 and hedges its own claims.
  - The seed's "Jev not in v1" status is stale.
- **`paper/lit-review/literature-scan.md`:**
  - FrugalGPT is cited there as arXiv only. It is TMLR 2024.
  - AutoPenBench's published title and author order differ from the arXiv version.
  - Kassianik et al. (arXiv:2607.15263) exists as described.
  - The Zheng et al. NeurIPS 2023 reading is confirmed.
  - "CVE-Bench, PentestEval [discovery]" are now verified: ICML 2025 and IEEE TIFS early access.
  - The labelling-methodology pillar (Cohen/Fleiss κ) is not applicable to v2.1, which labels nothing itself, so it was not pursued.
- **`paper/lit-review/harness-shortlist.md`:**
  - PentestGPT is USENIX Security 2024 (verified), and its published title differs from arXiv.
  - PentestAgent is ASIA CCS 2025 (verified).
  - Incalmo is IEEE S&P 2026 (verified; excluded there as "not web/API").
  - Repository metadata in that note (stars, push dates) was not re-checked and is not cited.
- **`paper/lit-review/pentestgpt-decision-points.md`:** a code inventory, not literature. Nothing in it is cited.
