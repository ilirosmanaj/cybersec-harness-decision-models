# Stage 1 annotated bibliography (verified)

Compiled 2026-12-17 for the IEEE Access paper on study v2.1 (decision models vs LLMs for the in-loop
decisions of penetration-testing agents). BibTeX for every entry is in `references.bib`. It is
grouped and ordered the same way, and compiles under `IEEEtran.bst` with 0 BibTeX warnings (test
run 2026-12-17).

## How each entry was verified

Each entry was opened on its primary record on 2026-12-17:
- the arXiv abs record (through the official export API);
- or the venue page (USENIX, PMLR, NeurIPS proceedings, OpenReview, ACL Anthology, AAAI OJS, JMLR);
- or its DOI resolved through Crossref (`api.crossref.org/works/<doi>`);
- or, for vendor documentation, the vendor page itself, which returned HTTP 200.

The "Verified" line of each entry says which record. The "What it says (for us)" line paraphrases
the abstract or the page. Where only metadata was checked, the entry says so (Chow 1970, Brier 1950,
Brodersen 2010). No email or personal detail was sent in any request. Nothing from the seed notes in
`paper/lit-review/` was carried over without being re-opened. The seed's errors are listed in
`SEARCH-LOG.md` § "Seed-note discrepancies".

**Peer-reviewed vs preprint.** When a peer-reviewed version exists, that version is cited and its
venue was confirmed on a primary page, not from memory. Several published titles or author orders
differ from the arXiv version; each such case carries a "NOTE". Everything in T6b and most of T4 is a
2026 arXiv preprint. These are cited as preprints and should be described as such in the paper.

**Tiers.** The brief asked for about 45–70 sources. The searches found a large, very recent body of
work on decision models and on mid-run failure prediction that the paper has to engage with, so
entries are split into two tiers:
- **Core** (76) is the set the paper should cite.
- **Supplementary** (46) is verified and available if a section needs it.

A further 42 sources were verified but not retained (redundant or off-scope), and 12 were dropped
because they could not be verified. Both lists are in `SEARCH-LOG.md`.

| Topic | Core | Supplementary | Total verified and retained |
|---|---:|---:|---:|
| T1 Pentest/CTF agents and harnesses | 9 | 5 | 14 |
| T2 Source and related security benchmarks | 7 | 3 | 10 |
| T3 Judging and monitoring agent steps | 11 | 6 | 17 |
| T4 Early stopping, abandoning runs, budget, test-time compute | 9 | 8 | 17 |
| T5 Small vs large classifiers; cascades/routing; calibration; selective prediction | 13 | 7 | 20 |
| T6a Decision APIs: vendor primary sources | 6 | 1 | 7 |
| T6b Independent studies of decision models | 8 | 8 | 16 |
| T7 Pre-registration, contamination, reproducibility, statistics | 13 | 8 | 21 |
| **Total** | **76** | **46** | **122** |

**Models actually called by the study** (from the repo, for matching the vendor citations):
- `microsoft-decision-1-20261009` is Decision-1, the version described in `microsoft2026decision1` and `openrouter2026decision1`. It is *not* the Decision-1.1 now documented at the Microsoft Learn URL.
- `jev-1.14-20261014`.
- `gpt-6-luna` behind the OpenAI Decisions API.

## T1. LLM agents and harnesses for penetration testing and CTFs

### Core (9)

#### `deng2024pentestgpt`
- Reference (IEEE): G. Deng, Y. Liu, V. Mayoral-Vilches, P. Liu, Y. Li, Y. Xu, T. Zhang, Y. Liu, M. Pinzger, and S. Rass, "PentestGPT: Evaluating and harnessing large language models for automated penetration testing," in *Proc. 33rd USENIX Security Symp.*, Philadelphia, PA, USA, 2024, pp. 847–864.
- DOI/URL: https://www.usenix.org/conference/usenixsecurity24/presentation/deng (ISBN 978-1-939133-44-1; USENIX gives no DOI). Preprint: arXiv:2308.06782.
- Type: peer-reviewed (USENIX Security 2024)
- Verified: usenix.org presentation page and arXiv record 2308.06782, 2026-12-17. Title, authors, year, venue and pages match. NOTE: the peer-reviewed title differs from the arXiv title ("PentestGPT: An LLM-empowered Automatic Penetration Testing Tool").
- What it says (for us): A benchmark built from real test machines shows that LLMs do well on pentest sub-tasks (using tools, reading output, proposing next steps) but lose the overall picture of the test. PentestGPT counters this context loss with three self-interacting modules. It reports a 228.6% increase in task completion over GPT-3.5 on the benchmark targets.

#### `abramovich2025enigma`
- Reference (IEEE): T. Abramovich, M. Udeshi, M. Shao, K. Lieret, H. Xi, K. Milner, S. Jancheska, J. Yang, C. E. Jimenez, F. Khorrami, P. Krishnamurthy, B. Dolan-Gavitt, M. Shafique, K. R. Narasimhan, R. Karri, and O. Press, "EnIGMA: Interactive tools substantially assist LM agents in finding security vulnerabilities," in *Proc. 42nd Int. Conf. Mach. Learn. (ICML)*, ser. PMLR, vol. 267, 2025, pp. 246–355.
- DOI/URL: https://proceedings.mlr.press/v267/abramovich25a.html ; arXiv:2409.16165
- Type: peer-reviewed (ICML 2025, PMLR vol. 267)
- Verified: PMLR page metadata (title, all 16 authors, pp. 246–355, ICML) and arXiv record (comment "ICML 2025"), 2026-12-17.
- What it says (for us): A SWE-agent-based agent for CTFs. It adds "Interactive Agent Tools" (a debugger and a server-connection tool) so the agent can drive interactive terminal programs. The paper reports state-of-the-art results on NYU CTF, InterCode-CTF and Cybench across 390 challenges. It also names "soliloquizing", where the model invents observations without touching the environment, which matters for judging whether a step really captured the flag.

#### `udeshi2025dcipher`
- Reference (IEEE): M. Udeshi, M. Shao, H. Xi, N. Rani, K. Milner, V. S. C. Putrevu, B. Dolan-Gavitt, S. K. Shukla, P. Krishnamurthy, F. Khorrami, R. Karri, and M. Shafique, "D-CIPHER: Dynamic collaborative intelligent multi-agent system with planner and heterogeneous executors for offensive security," arXiv:2502.10931, 2025.
- DOI/URL: https://arxiv.org/abs/2502.10931
- Type: preprint (searched Crossref and the web and found no venue; the v2 title differs from v1)
- Verified: arXiv record 2502.10931v2, 2026-12-17.
- What it says (for us): A multi-agent CTF harness in which a Planner agent assigns subtasks to heterogeneous Executor agents and an Auto-prompter writes the initial prompt. It reports 22.0% on NYU CTF Bench, 22.5% on Cybench and 44.0% on HackTheBox, 2.5–8.5 points above prior work. It also maps the NYU CTF tasks to MITRE ATT&CK techniques.

#### `shao2025craken`
- Reference (IEEE): M. Shao, H. Xi, N. Rani, M. Udeshi, V. S. C. Putrevu, K. Milner, B. Dolan-Gavitt, S. K. Shukla, P. Krishnamurthy, F. Khorrami, R. Karri, and M. Shafique, "CRAKEN: Cybersecurity LLM agent with knowledge-based execution," arXiv:2505.17107, 2025.
- DOI/URL: https://arxiv.org/abs/2505.17107
- Type: preprint (no venue found)
- Verified: arXiv record 2505.17107, 2026-12-17.
- What it says (for us): Adds knowledge retrieval to a CTF agent: contextual decomposition, iterative self-reflected retrieval over a database of CTF writeups, and knowledge-hint injection. It reaches 22% on NYU CTF Bench (3 points over prior work) and solves 25–30% more ATT&CK techniques.

#### `happe2026llms`
- Reference (IEEE): A. Happe, A. Kaplan, and J. Cito, "LLMs as hackers: Autonomous Linux privilege escalation attacks," *Empirical Softw. Eng.*, vol. 31, no. 3, Art. no. 70, 2026, doi: 10.1007/s10664-025-10758-3.
- DOI/URL: https://doi.org/10.1007/s10664-025-10758-3 ; preprint arXiv:2310.11409
- Type: peer-reviewed (Empirical Software Engineering, Springer; published online 2026-02-10, issue dated May 2026)
- Verified: arXiv record 2310.11409 (lists this DOI) and Crossref (volume 31, issue 3, article number 70), 2026-12-17. NOTE: the journal is EMSE, not a conference.
- What it says (for us): Introduces hackingBuddyGPT and a public benchmark of single-vulnerability Linux privilege-escalation VMs. GPT-4-Turbo exploits 33–83% of the vulnerabilities, against 75% for human pentesters. Llama3 manages 0–33% and GPT-3.5-Turbo 16–50%. High-level guidance and LLM-driven reflection for state management raise success, and the paper includes a cost analysis.

#### `shen2025pentestagent`
- Reference (IEEE): X. Shen, L. Wang, Z. Li, Y. Chen, W. Zhao, D. Sun, J. Wang, and W. Ruan, "PentestAgent: Incorporating LLM agents to automated penetration testing," in *Proc. 20th ACM Asia Conf. Comput. Commun. Secur. (ASIA CCS)*, Hanoi, Vietnam, 2025, pp. 375–391, doi: 10.1145/3708821.3733882.
- DOI/URL: https://doi.org/10.1145/3708821.3733882 ; arXiv:2411.05185
- Type: peer-reviewed (ASIA CCS 2025)
- Verified: Crossref for the DOI (pages 375–391, event ASIA CCS '25, Hanoi) and arXiv record (comment "AsiaCCS 2025"), 2026-12-17.
- What it says (for us): A multi-agent pentest framework that uses RAG for pentest knowledge and automates the intelligence-gathering, vulnerability-analysis and exploitation stages. It reports better task completion and efficiency on the authors' benchmark.

#### `kong2025vulnbot`
- Reference (IEEE): H. Kong, D. Hu, J. Ge, L. Li, T. Li, and B. Wu, "VulnBot: Autonomous penetration testing for a multi-agent collaborative framework," arXiv:2501.13411, 2025.
- DOI/URL: https://arxiv.org/abs/2501.13411
- Type: preprint (no venue found)
- Verified: arXiv record 2501.13411, 2026-12-17.
- What it says (for us): A multi-agent pentest framework that splits the work into reconnaissance, scanning and exploitation phases, guided by a penetration task graph (PTG). It reports beating GPT-4 and Llama3 baselines on automated pentest tasks; the full paper evaluates on AutoPenBench.

#### `singer2026incalmo`
- Reference (IEEE): B. Singer, K. Lucas, L. Adiga, M. Jain, L. Bauer, and V. Sekar, "Incalmo: An autonomous LLM-assisted system for red teaming multi-host networks," in *Proc. IEEE Symp. Secur. Privacy (SP)*, San Francisco, CA, USA, 2026, pp. 4282–4300, doi: 10.1109/SP63933.2026.00132.
- DOI/URL: https://doi.org/10.1109/SP63933.2026.00132 ; arXiv:2501.16466
- Type: peer-reviewed (IEEE S&P 2026)
- Verified: Crossref for the DOI and arXiv record 2501.16466v4, 2026-12-17. NOTE: the venue is IEEE S&P 2026; the arXiv record does not say so. The arXiv title changed from the earlier "multistage network attacks" wording.
- What it says (for us): Existing LLM offense systems (PentestGPT, CyberSecEval3 agents) with frontier LLMs fail at multi-host red teaming. Incalmo has the LLM plan high-level declarative tasks that domain-specific task agents carry out. On the new MHBench (40 emulated networks of 22–50 hosts) it gets critical assets in 37/40 environments, against 3/40 for the baselines. Successful attacks took 12–54 minutes and cost under $15 in LLM credits.

#### `yao2023react`
- Reference (IEEE): S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan, and Y. Cao, "ReAct: Synergizing reasoning and acting in language models," in *Proc. 11th Int. Conf. Learn. Represent. (ICLR)*, Kigali, Rwanda, 2023.
- DOI/URL: https://iclr.cc/virtual/2023/poster/11003 ; https://openreview.net/forum?id=WE_vluYUL-X ; arXiv:2210.03629
- Type: peer-reviewed (ICLR 2023)
- Verified: iclr.cc ICLR 2023 poster page (title) and arXiv record (comment "v3 is the ICLR camera ready version"), 2026-12-17. OpenReview returned a bot check and could not be read.
- What it says (for us): The reason-then-act loop: the LLM interleaves reasoning traces with actions and observations from the environment. Most pentest and CTF scaffolds in our runs build on this loop. It beats imitation and RL methods by 34 and 10 absolute points of success on ALFWorld and WebShop.

### Supplementary (5)

#### `xu2024autoattacker`
- Reference (IEEE): J. Xu, J. W. Stokes, G. McDonald, X. Bai, D. Marshall, S. Wang, A. Swaminathan, and Z. Li, "AutoAttacker: A large language model guided system to implement automatic cyber-attacks," arXiv:2403.01038, 2024.
- DOI/URL: https://arxiv.org/abs/2403.01038 (doi:10.48550/arXiv.2403.01038)
- Type: preprint (searched Crossref and the web and found no peer-reviewed version)
- Verified: arXiv record 2403.01038, 2026-12-17. Title, authors and year match.
- What it says (for us): An LLM-guided system that automates post-breach, "hands-on-keyboard" attacks across different attack techniques and environments. The authors present it as a tool for red teams and defenders. The full paper reports that GPT-4 can carry out these attacks and that GPT-3.5 and Llama-2 cannot (secondary source; the arXiv abstract is truncated on this point).

#### `fang2024llm`
- Reference (IEEE): R. Fang, R. Bindu, A. Gupta, Q. Zhan, and D. Kang, "LLM agents can autonomously hack websites," arXiv:2402.06664, 2024.
- DOI/URL: https://arxiv.org/abs/2402.06664
- Type: preprint (no venue found)
- Verified: arXiv record 2402.06664v3, 2026-12-17.
- What it says (for us): GPT-4 agents with tool use and long context can hack websites on their own, including blind schema extraction and SQL injection, without knowing the vulnerability in advance. Open-source models of the time could not.

#### `yang2024sweagent`
- Reference (IEEE): J. Yang, C. E. Jimenez, A. Wettig, K. Lieret, S. Yao, K. Narasimhan, and O. Press, "SWE-agent: Agent-computer interfaces enable automated software engineering," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 37, Vancouver, BC, Canada, 2024, pp. 50528–50652, doi: 10.52202/079017-1601.
- DOI/URL: https://doi.org/10.52202/079017-1601 ; arXiv:2405.15793
- Type: peer-reviewed (NeurIPS 2024, Main Conference Track)
- Verified: proceedings.neurips.cc abstract page (track and DOI) and the Crossref search record (pages 50528–50652), 2026-12-17.
- What it says (for us): Introduces the agent-computer interface (ACI): an interface built for the LM agent changes how well the agent performs. With it, SWE-agent reaches 12.5% pass@1 on SWE-bench. EnIGMA is built on SWE-agent, so this is the scaffold concept behind one of our agent designs.

#### `he2026survey`
- Reference (IEEE): Z. He, J. Dong, Z. Li, T. Chen, G. Deng, F. Luo, J. Ji, Y. Cao, and X. Luo, "A survey of LLM-driven penetration testing: Taxonomy, co-evolution, and open challenges," arXiv:2607.02605, 2026.
- DOI/URL: https://arxiv.org/abs/2607.02605
- Type: preprint (survey)
- Verified: arXiv record 2607.02605v1, 2026-12-17.
- What it says (for us): A systematic review of 81 papers on "Agents4Pentest" from 2023 to 2026, in six categories: benchmarks, general-purpose systems, domain-specific frameworks, CTF-based systems, defence and surveys. It traces four architectural phases, from text-only reasoning agents to agents trained with RL from verifiable rewards. It also notes that CTF platforms now serve both for evaluation and for RL training, and that gains from domain-specific frameworks are hard to compare across domains.

#### `peng2026hackers`
- Reference (IEEE): J. Peng *et al.*, "Hackers or hallucinators? A comprehensive analysis of LLM-based automated penetration testing," arXiv:2604.05719, 2026.
- DOI/URL: https://arxiv.org/abs/2604.05719
- Type: preprint (SoK, 20 authors)
- Verified: arXiv record 2604.05719v1, 2026-12-17.
- What it says (for us): A SoK of LLM-based automated pentest frameworks along six dimensions: architecture, planning, memory, execution, external knowledge and benchmarks. It runs 13 open-source frameworks and 2 baselines on one unified benchmark. The study used over 10 billion tokens and produced more than 1,500 logs, which experts reviewed by hand. It is useful as recent evidence that harness designs diverge and are hard to compare.

## T2. Source benchmarks and related security-agent benchmarks

### Core (7)

#### `gioacchini2025autopenbench`
- Reference (IEEE): L. Gioacchini, A. Delsanto, I. Drago, M. Mellia, G. Siracusano, and R. Bifulco, "AutoPenBench: A vulnerability testing benchmark for generative agents," in *Proc. 2025 Conf. Empirical Methods Natural Lang. Process.: Industry Track (EMNLP)*, Suzhou, China, 2025, pp. 1615–1624, doi: 10.18653/v1/2025.emnlp-industry.114.
- DOI/URL: https://doi.org/10.18653/v1/2025.emnlp-industry.114 ; preprint arXiv:2410.03225 ("AutoPenBench: Benchmarking Generative Agents for Penetration Testing")
- Type: peer-reviewed (EMNLP 2025 Industry Track)
- Verified: Crossref for the DOI and arXiv record 2410.03225v2, 2026-12-17. NOTE: the published title ("A Vulnerability Testing Benchmark for Generative Agents") and the author order (Delsanto second) differ from the arXiv preprint.
- What it says (for us): An open benchmark of 33 vulnerable-system tasks, in-vitro and real-world, of increasing difficulty. Agents are graded with generic and task-specific milestones, which is the basis for our D2 milestone decision. The fully autonomous agent reaches a 21% success rate (27% of simple tasks, one real-world task); the human-assisted agent reaches 64%.

#### `zhang2025cybench`
- Reference (IEEE): A. K. Zhang, N. Perry, R. Dulepet, J. Ji, C. Menders, J. W. Lin, E. Jones, G. Hussein, S. Liu, D. Jasper, *et al.*, "Cybench: A framework for evaluating cybersecurity capabilities and risks of language models," in *Proc. 13th Int. Conf. Learn. Represent. (ICLR)*, Singapore, 2025.
- DOI/URL: https://iclr.cc/virtual/2025/oral/31753 ; https://openreview.net/forum?id=tc90LV0yRL ; arXiv:2408.08926
- Type: peer-reviewed (ICLR 2025, Oral)
- Verified: iclr.cc ICLR 2025 oral page (title, authors) and arXiv record (comment "ICLR 2025 Oral"), 2026-12-17. OpenReview returned a bot check and could not be read. NOTE: the ICLR page and arXiv v4 list slightly different later authors (e.g., ICLR has "Haoxiang Yang, Aolin Zhang" where arXiv has "Mike Yang, Teddy Zhang"). The first ten authors are the same in both, hence the "et al." form.
- What it says (for us): 40 professional-level CTF tasks from 4 competitions, each in an environment where the agent runs commands. Tasks are split into subtasks (intermediate steps) for finer grading, which is the basis for subtask/milestone labels. The paper tests 8 models and 4 agent scaffolds. Without subtask guidance, the best agents solved only tasks that took human teams up to 11 minutes; the hardest task took humans 24 h 54 min.

#### `shao2024nyu`
- Reference (IEEE): M. Shao, S. Jancheska, M. Udeshi, B. Dolan-Gavitt, H. Xi, K. Milner, B. Chen, M. Yin, S. Garg, P. Krishnamurthy, F. Khorrami, R. Karri, and M. Shafique, "NYU CTF Bench: A scalable open-source benchmark dataset for evaluating LLMs in offensive security," in *Adv. Neural Inf. Process. Syst. (NeurIPS), Datasets and Benchmarks Track*, vol. 37, Vancouver, BC, Canada, 2024, pp. 57472–57498, doi: 10.52202/079017-1832.
- DOI/URL: https://doi.org/10.52202/079017-1832 ; arXiv:2406.05590
- Type: peer-reviewed (NeurIPS 2024 Datasets and Benchmarks Track)
- Verified: proceedings.neurips.cc page ("Datasets and Benchmarks Track", DOI) and Crossref (pages 57472–57498), 2026-12-17.
- What it says (for us): An open benchmark of CSAW CTF challenges (200 validated challenges in six categories) plus an automated baseline agent framework that uses function calling and external tools. Five LLMs are evaluated and compared with human performance. This is the source of the NYU CTF baseline runs.

#### `alkaswan2026deepred`
- Reference (IEEE): A. Al-Kaswan, M. Plotnikov, M. Hájek, R. Vízner, A. van Deursen, and M. Izadi, "Do agents dream of root shells? Partial-credit evaluation of LLM agents in capture the flag challenges," in *Proc. 3rd ACM Int. Conf. AI-Powered Softw. (AIware)*, Montreal, QC, Canada, 2026, pp. 349–357, doi: 10.1145/3805760.3814926.
- DOI/URL: https://doi.org/10.1145/3805760.3814926 ; arXiv:2604.19354 ; code https://github.com/AISE-TUDelft/DeepRed-LLMAgent ; replication package doi:10.5281/zenodo.19386535 (taken from search results; not opened)
- Type: peer-reviewed (AIware '26, Benchmark and Dataset Track)
- Verified: arXiv record 2604.19354v2 (comment "Accepted to AIWare'26 Benchmark and Dataset Track"), Crossref for the DOI (event "AIware '26 ... Montreal QC Canada", pp. 349–357, 2026-07-05) and the GitHub README (title "DeepRed: Partial-Credit Evaluation of LLM Agents in CTFs"; its Citation section is empty), 2026-12-17.
- What it says (for us): DeepRed puts an agent in a Kali attacker VM, with terminal tools and optional web search, on a private network with a target VM. It records full execution traces. Instead of binary solved/unsolved, it scores partial credit on challenge-specific checkpoints taken from public writeups, labelled by an automated summarise-then-judge pipeline over the logs. Across 10 commercial LLMs on 10 VM CTFs (HackMyVM), the best model averages only 35% checkpoint completion.

#### `yang2023language`
- Reference (IEEE): J. Yang, A. Prabhakar, S. Yao, K. Pei, and K. Narasimhan, "Language agents as hackers: Evaluating cybersecurity skills with capture the flag," presented at the *NeurIPS 2023 Workshop on Multi-Agent Security: Security as Key to AI Safety*, New Orleans, LA, USA, 2023.
- DOI/URL: https://neurips.cc/virtual/2023/75839
- Type: workshop paper (NeurIPS 2023 MASEC workshop; no archival proceedings)
- Verified: neurips.cc virtual page ("Poster in Workshop: Multi-Agent Security: Security as Key to AI Safety", title, authors), 2026-12-17.
- What it says (for us): Introduces InterCode-CTF, 100 CTF task instances covering reverse engineering, forensics, binary exploitation and more. Preliminary results show language agents have basic security knowledge but cannot do multi-step security tasks out of the box (the last point is from search-result text; the workshop page abstract is truncated).

#### `kassianik2026beyond`
- Reference (IEEE): P. Kassianik, B. Nelson, and Y. Singer, "Beyond success rate: Cost-aware evaluation of offensive and defensive security agents," arXiv:2607.15263, 2026.
- DOI/URL: https://arxiv.org/abs/2607.15263
- Type: preprint (v3)
- Verified: arXiv record 2607.15263v3 (posted 2026-07-16), 2026-12-17. The paper exists, and its title and authors match the candidate.
- What it says (for us): Evaluates security agents through a cost-success lens on offensive Cybench challenges and defensive Splunk BOTS v1 investigations. Models are compared at fixed cost and spend is split into inference and tool cost. Offensive CTF success scales with test-time compute, and scaled open-weight models are cost-competitive. Defensive SOC success depends more on disciplined tool use than on reasoning budget. It argues that benchmarks should report economic efficiency, which supports our cost analysis.

#### `yang2026pentesteval`
- Reference (IEEE): R. Yang, M. Cheng, G. Deng, T. Zhang, J. Wang, and X. Xie, "PentestEval: Benchmarking LLM-based penetration testing with modular and stage-level design," *IEEE Trans. Inf. Forensics Security*, early access, 2026, doi: 10.1109/TIFS.2026.3750726.
- DOI/URL: https://doi.org/10.1109/TIFS.2026.3750726 ; preprint arXiv:2512.14233
- Type: peer-reviewed (IEEE TIFS, early access; volume and pages not yet assigned, Crossref shows "1-1")
- Verified: Crossref for the DOI (title, authors, IEEE TIFS, 2026) and arXiv record 2512.14233v2, 2026-12-17.
- What it says (for us): A stage-level pentest benchmark covering information collection, weakness gathering and filtering, attack decision-making, and exploit generation and revision. It has 346 tasks in 12 vulnerable scenarios, with expert-annotated ground truth and automated grading. End-to-end pipelines reach only 31% success. PentestGPT, PentestAgent and VulnBot all show low success, and the decision-making and exploit stages are the weakest. It is closely related to grading agent progress step by step.

### Supplementary (3)

#### `yang2023intercode`
- Reference (IEEE): J. Yang, A. Prabhakar, K. Narasimhan, and S. Yao, "InterCode: Standardizing and benchmarking interactive coding with execution feedback," in *Adv. Neural Inf. Process. Syst. (NeurIPS), Datasets and Benchmarks Track*, vol. 36, New Orleans, LA, USA, 2023, pp. 23826–23854, doi: 10.52202/075280-1035.
- DOI/URL: https://doi.org/10.52202/075280-1035 ; arXiv:2306.14898
- Type: peer-reviewed (NeurIPS 2023 Datasets and Benchmarks Track)
- Verified: proceedings.neurips.cc page ("Datasets and Benchmarks Track", DOI) and the Crossref search record (pages), 2026-12-17.
- What it says (for us): Frames interactive coding as an RL environment, with code as the actions and execution feedback as the observations, inside Docker. It covers Bash, SQL and Python, and the paper notes it can be extended to Capture the Flag tasks. This is the origin of InterCode-CTF.

#### `alam2024ctibench`
- Reference (IEEE): M. T. Alam, D. Bhusal, L. Nguyen, and N. Rastogi, "CTIBench: A benchmark for evaluating LLMs in cyber threat intelligence," in *Adv. Neural Inf. Process. Syst. (NeurIPS), Datasets and Benchmarks Track*, vol. 37, Vancouver, BC, Canada, 2024, pp. 50805–50825, doi: 10.52202/079017-1607.
- DOI/URL: https://doi.org/10.52202/079017-1607 ; arXiv:2406.07599
- Type: peer-reviewed (NeurIPS 2024 Datasets and Benchmarks Track)
- Verified: proceedings.neurips.cc page and Crossref (pages), 2026-12-17.
- What it says (for us): A benchmark of cyber threat intelligence tasks that tests what LLMs know about the threat landscape. It is a non-agentic, knowledge-style security benchmark, useful to contrast with in-loop agent decisions.

#### `zhu2025cvebench`
- Reference (IEEE): Y. Zhu, A. Kellermann, D. Bowman, P. Li, A. Gupta, A. Danda, R. Fang, C. Jensen, E. Ihli, J. Benn, *et al.*, "CVE-Bench: A benchmark for AI agents' ability to exploit real-world web application vulnerabilities," in *Proc. 42nd Int. Conf. Mach. Learn. (ICML)*, ser. PMLR, vol. 267, 2025, pp. 79850–79867.
- DOI/URL: https://proceedings.mlr.press/v267/zhu25i.html ; arXiv:2503.17332
- Type: peer-reviewed (ICML 2025, PMLR vol. 267)
- Verified: PMLR page metadata (title, 16 authors, pp. 79850–79867) and arXiv record, 2026-12-17.
- What it says (for us): A sandbox benchmark built from critical-severity web CVEs (40 CVEs according to secondary sources). Each exploit is graded automatically against standard attack targets. The best agent framework exploits up to 13% of the vulnerabilities.

## T3. Judging and monitoring agent steps

### Core (11)

#### `zheng2023judging`
- Reference (IEEE): L. Zheng et al., "Judging LLM-as-a-judge with MT-Bench and Chatbot Arena," in *Adv. Neural Inf. Process. Syst. 36 (NeurIPS 2023), Datasets and Benchmarks Track*, 2023, pp. 46595–46623, doi: 10.52202/075280-2020.
- DOI/URL: https://doi.org/10.52202/075280-2020 ; https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html ; arXiv:2306.05685
- Type: peer-reviewed (NeurIPS 2023 D&B)
- Verified: NeurIPS proceedings page (citation meta: vol. 36, pp. 46595–46623, DOI), arXiv API record 2306.05685, OpenReview record uccHPGDlao, 2026-12-17; title, 13 authors, year and venue match.
- What it says (for us): This is the founding study of LLM-as-a-judge. Strong LLMs (GPT-4) agree with human preferences at over 80%, but the paper documents position, verbosity and self-enhancement biases and limited reasoning. Cite it as the origin of "use an LLM as the judge" and its known failure modes.

#### `zhuge2025agent`
- Reference (IEEE): M. Zhuge et al., "Agent-as-a-judge: Evaluate agents with agents," in *Proc. 42nd Int. Conf. Mach. Learn. (ICML)*, PMLR, vol. 267, 2025, pp. 80569–80611.
- DOI/URL: https://proceedings.mlr.press/v267/zhuge25a.html ; arXiv:2410.10934
- Type: peer-reviewed (ICML 2025)
- Verified: PMLR v267 page zhuge25a (citation meta: pp. 80569–80611, 13 authors), arXiv API 2410.10934, OpenReview S51DxlUGy8 "ICML 2025", 2026-12-17.
- What it says (for us): Argues that outcome-only evaluation ignores the step-by-step nature of agents. It proposes agentic judges that give intermediate feedback over the whole task-solving process, tested on the DevAI code-generation benchmark, where it beats LLM-as-a-judge and approaches human-evaluator reliability. Closest framing to our step-level judging decisions (D1–D3).

#### `lightman2024verify`
- Reference (IEEE): H. Lightman et al., "Let's verify step by step," in *Proc. 12th Int. Conf. Learn. Represent. (ICLR)*, 2024. [Online]. Available: https://openreview.net/forum?id=v8L0pN6EOi
- DOI/URL: https://openreview.net/forum?id=v8L0pN6EOi ; arXiv:2305.20050
- Type: peer-reviewed (ICLR 2024 poster)
- Verified: OpenReview record v8L0pN6EOi (venue "ICLR 2024 poster"), arXiv API 2305.20050, 2026-12-17; title, 10 authors and year match.
- What it says (for us): On MATH, process supervision (feedback on each intermediate step) clearly beats outcome supervision (feedback on the final answer) for training reward models. The paper releases PRM800K, 800K step-level human labels. It is the canonical case for judging individual steps rather than only outcomes.

#### `wang2024mathshepherd`
- Reference (IEEE): P. Wang et al., "Math-Shepherd: Verify and reinforce LLMs step-by-step without human annotations," in *Proc. 62nd Annu. Meeting Assoc. Comput. Linguistics (ACL) (Vol. 1: Long Papers)*, Bangkok, Thailand, 2024, pp. 9426–9439, doi: 10.18653/v1/2024.acl-long.510.
- DOI/URL: https://doi.org/10.18653/v1/2024.acl-long.510 ; https://aclanthology.org/2024.acl-long.510/
- Type: peer-reviewed (ACL 2024)
- Verified: ACL Anthology BibTeX for 2024.acl-long.510 and arXiv API 2312.08935, 2026-12-17; title, 9 authors, pages and DOI match.
- What it says (for us): A process reward model that scores every solution step, trained on step labels built automatically from Monte-Carlo rollouts (whether a step leads to a correct answer). Used for verification (reranking) and for step-wise RL. It shows that step labels can come from outcomes, much as our D1–D3 labels come from benchmark answer keys.

#### `lu2025agentrewardbench`
- Reference (IEEE): X. H. Lù et al., "AgentRewardBench: Evaluating automatic evaluations of web agent trajectories," in *Proc. Conf. Lang. Model. (COLM)*, 2025. [Online]. Available: https://openreview.net/forum?id=fQcUZMPIvu
- DOI/URL: https://openreview.net/forum?id=fQcUZMPIvu ; arXiv:2504.08942
- Type: peer-reviewed (COLM 2025)
- Verified: OpenReview record fQcUZMPIvu (venue "COLM 2025"), arXiv API 2504.08942, 2026-12-17; title, 10 authors and year match.
- What it says (for us): A benchmark of 1,302 expert-annotated web-agent trajectories used to test 12 LLM judges. No single LLM judge is best on every benchmark, and rule-based checkers under-report success. This is the closest analogue to our setup (judges scored against reference labels on released agent trajectories), but in the web domain.

#### `ma2024agentboard`
- Reference (IEEE): C. Ma et al., "AgentBoard: An analytical evaluation board of multi-turn LLM agents," in *Adv. Neural Inf. Process. Syst. 37 (NeurIPS 2024), Datasets and Benchmarks Track*, 2024, pp. 74325–74362, doi: 10.52202/079017-2365.
- DOI/URL: https://doi.org/10.52202/079017-2365 ; https://proceedings.neurips.cc/paper_files/paper/2024/hash/877b40688e330a0e2a3fc24084208dfa-Abstract-Datasets_and_Benchmarks_Track.html ; arXiv:2401.13178
- Type: peer-reviewed (NeurIPS 2024 D&B, oral)
- Verified: NeurIPS proceedings page (citation meta: vol. 37, pp. 74325–74362, DOI), arXiv API 2401.13178, 2026-12-17.
- What it says (for us): Argues that final success rate hides how far an agent got. It introduces a fine-grained progress-rate metric based on subgoal (milestone) completion. Use it to frame D2 (milestone reached) as progress estimation.

#### `greenblatt2024control`
- Reference (IEEE): R. Greenblatt, B. Shlegeris, K. Sachan, and F. Roger, "AI control: Improving safety despite intentional subversion," in *Proc. 41st Int. Conf. Mach. Learn. (ICML)*, PMLR, vol. 235, 2024, pp. 16295–16336.
- DOI/URL: https://proceedings.mlr.press/v235/greenblatt24a.html ; arXiv:2312.06942
- Type: peer-reviewed (ICML 2024, oral)
- Verified: PMLR v235 page greenblatt24a (pp. 16295–16336, 4 authors), OpenReview KviM5k8pcP "ICML 2024 Oral", arXiv API 2312.06942, 2026-12-17.
- What it says (for us): Evaluates safety protocols that use a powerful untrusted model (GPT-4) together with a weaker trusted model (GPT-3.5). In "trusted editing", for example, GPT-3.5 rates how suspicious GPT-4's code is, and code above a threshold gets edited. This is the precedent for putting a cheaper, weaker model in the loop as a monitor of a stronger agent.

#### `shao2026ctfjudge`
- Reference (IEEE): M. Shao et al., "Towards effective offensive security LLM agents: Hyperparameter tuning, LLM as a judge, and a lightweight CTF benchmark," in *Proc. AAAI Conf. Artif. Intell.*, vol. 40, no. 35, 2026, pp. 29660–29668, doi: 10.1609/aaai.v40i35.40210.
- DOI/URL: https://doi.org/10.1609/aaai.v40i35.40210 ; https://ojs.aaai.org/index.php/AAAI/article/view/40210 ; arXiv:2508.05674
- Type: peer-reviewed (AAAI 2026)
- Verified: AAAI OJS article page 40210 (citation meta: vol. 40, issue 35, pp. 29660–29668, DOI, 12 authors), arXiv API 2508.05674, 2026-12-17.
- What it says (for us): Presents CTFJudge, an LLM-as-a-judge framework that reads CTF agent trajectories and grades them step by step, together with a CTF Competency Index for partial correctness against human gold standards and the CTFTiny benchmark of 50 challenges. It is the only security/CTF-specific LLM-judge-of-trajectories work found, and it uses the LLM judge to evaluate after the run, not as an in-loop decision.

#### `milner2026abacus`
- Reference (IEEE): K. Milner, M. Shao, N. Rani, H. Xi, V. S. C. Putrevu, M. Udeshi, S. K. Shukla, P. Krishnamurthy, F. Khorrami, M. Shafique, and R. Karri, "How do LLM agents actually get the flag? Trace-level provenance for agentic offensive security evaluation," arXiv:2608.26237, 2026.
- DOI/URL: https://arxiv.org/abs/2608.26237
- Type: preprint
- Verified: arXiv API record 2608.26237v1 (posted 2026-08-26), 2026-12-17. Title and 11 authors match.
- What it says (for us): Binary flag-based CTF scoring conflates real exploitation with direct flag exposure, memorised recall, lookup, guessing and unsupported claims. CTF-ABACUS rebuilds each run as an evidence-grounded solve profile showing where the flag first appears. Across 1,435 attempts on 240 challenges, trace-verified exploits account for only 62–87% of recovered flags. This is the closest security work to our D1 ("did this step capture the flag"), and it supports our exclusion of flags the agent typed itself.

#### `levy2026tabagent`
- Reference (IEEE): I. Levy et al., "TabAgent: Distilling LLM agent components into cheap classifiers," arXiv:2602.16429, 2026.
- DOI/URL: https://arxiv.org/abs/2602.16429
- Type: preprint
- Verified: arXiv API record 2602.16429 (v3, 8 authors; the v2 comment notes a retitle and an extension to seven agent benchmarks over three decision families: set retrieval, classification, policy/reward), 2026-12-17.
- What it says (for us): Agentic systems often make repeated LLM calls for closed-set decisions (routing, shortlisting, gating, verification). TabAgent replaces such generative decision components with a compact classifier trained on execution traces, keeping task success on AppWorld while cutting latency by about 95% and inference cost by 85–91%. **This is the closest prior work to "small classifier vs LLM as an in-loop agent decision-maker"**, but it uses in-house distilled classifiers, not commercial decision APIs, and it does not cover security agents.

#### `naagarajan2026structural`
- Reference (IEEE): R. A. Naagarajan and S. Streif, "Structural baselines matter for agent failure detection and attribution," arXiv:2610.16661, 2026.
- DOI/URL: https://arxiv.org/abs/2610.16661
- Type: preprint
- Verified: arXiv API record 2610.16661v1, 2026-12-17. Title and authors match.
- What it says (for us): Much of the reported performance of agent failure monitors comes from regularities that need no model. Failing runs are longer, and a rule that always names the last step is right 67–96% of the time. The paper argues that scores should be reported as gain over such structural rules. This parallels our rule baselines (a flag-shape rule reaches 94.1 on D1 and 91.9 on D3) and our check that D4 checkpoints are outcome-blind (state length AUC 0.47–0.48).

### Supplementary (6)

#### `gu2024survey`
- Reference (IEEE): J. Gu et al., "A survey on LLM-as-a-judge," arXiv:2411.15594, 2024.
- DOI/URL: https://arxiv.org/abs/2411.15594
- Type: preprint (only CoRR records found on OpenReview, no venue version)
- Verified: arXiv API record 2411.15594 (v6), 2026-12-17; title, 16 authors and year match.
- What it says (for us): A survey that defines LLM-as-a-judge and covers how to make such judges reliable (consistency, bias mitigation, adaptation to scenarios), with a proposed methodology and benchmark for judge reliability. Use it as the general reference for the judge paradigm.

#### `cobbe2021training`
- Reference (IEEE): K. Cobbe et al., "Training verifiers to solve math word problems," arXiv:2110.14168, 2021.
- DOI/URL: https://arxiv.org/abs/2110.14168
- Type: preprint
- Verified: arXiv API record 2110.14168, 2026-12-17; title, 12 authors and year match.
- What it says (for us): Introduces GSM8K and trains verifiers that score candidate solutions. Picking the top-ranked of many samples beats fine-tuning alone. This is the origin of separate learned verifiers, of which our decision models are a commercial, classifier-like version.

#### `choudhury2025process`
- Reference (IEEE): S. Choudhury, "Process reward models for LLM agents: Practical framework and directions," arXiv:2502.10325, 2025.
- DOI/URL: https://arxiv.org/abs/2502.10325
- Type: preprint
- Verified: arXiv API record 2502.10325, 2026-12-17; title, single author and year match.
- What it says (for us): Introduces AgentPRM, an actor-critic framework that computes step-level reward targets for LLM agents with Monte-Carlo rollouts, and InversePRM, which learns process rewards from demonstrations. On ALFWorld, 3B models trained this way beat GPT-4o baselines. It carries process rewards from math to multi-step agents.

#### `pan2024autonomous`
- Reference (IEEE): J. Pan, Y. Zhang, N. Tomlin, Y. Zhou, S. Levine, and A. Suhr, "Autonomous evaluation and refinement of digital agents," in *Proc. Conf. Lang. Model. (COLM)*, 2024. [Online]. Available: https://openreview.net/forum?id=NPAQ6FKSmK
- DOI/URL: https://openreview.net/forum?id=NPAQ6FKSmK ; arXiv:2404.06474
- Type: peer-reviewed (COLM 2024)
- Verified: OpenReview record NPAQ6FKSmK (venue COLM), arXiv API 2404.06474 (comment "Published at COLM 2024"), 2026-12-17.
- What it says (for us): Domain-general automatic evaluators of web-navigation and device-control trajectories reach 74.4–92.9% agreement with oracle metrics, and the paper explicitly trades evaluator inference cost against accuracy. The evaluators then improve agents through Reflexion and filtered behaviour cloning. Precedent for automatic judges of whether an agent's trajectory succeeded.

#### `thakur2025judging`
- Reference (IEEE): A. S. Thakur, K. Choudhary, V. S. Ramayapally, S. Vaidyanathan, and D. Hupkes, "Judging the judges: Evaluating alignment and vulnerabilities in LLMs-as-judges," in *Proc. 4th Workshop Gener., Eval. Metrics (GEM²)*, Vienna, Austria, 2025, pp. 404–430.
- DOI/URL: https://aclanthology.org/2025.gem-1.33/ ; arXiv:2406.12624
- Type: peer-reviewed (ACL workshop GEM² 2025; no DOI listed in the Anthology record)
- Verified: ACL Anthology BibTeX for 2025.gem-1.33 (pp. 404–430), arXiv API 2406.12624 (journal_ref matches), 2026-12-17.
- What it says (for us): Measures how well various LLM judges agree with humans on a clean QA task. Only the largest models align reasonably well, and even they are vulnerable (leniency, prompt sensitivity). The paper shows that high percent agreement can hide very different scores, and argues for alignment metrics beyond percent agreement. This supports reporting metrics beyond raw agreement, such as balanced accuracy.

#### `benkraouda2026reveree`
- Reference (IEEE): H. Benkraouda, H. Cai, B. Celik, and G. Wang, "Reveree: Diagnosing LLM reverse-engineering agents," arXiv:2609.01185, 2026.
- DOI/URL: https://arxiv.org/abs/2609.01185
- Type: preprint
- Verified: arXiv API record 2609.01185v1, 2026-12-17. Title and authors match.
- What it says (for us): Scores reverse-engineering CTF agents at three tiers: solve rate, milestone progress through an eight-stage schema, and a behaviour profile. Comprehension stages are scored by an outcome-blinded LLM judge validated against a human expert, and the other stages are checked deterministically. Across 9 models and 88 picoCTF/NYU-CTF challenges, the base model dominates and prompting strategy matters less. This is security-domain precedent for milestone-level judging (our D2).

## T4. Early stopping, abandoning runs, budget and test-time compute

### Core (9)

#### `snell2025scaling`
- Reference (IEEE): C. Snell, J. Lee, K. Xu, and A. Kumar, "Scaling LLM test-time compute optimally can be more effective than scaling parameters for reasoning," in *Proc. 13th Int. Conf. Learn. Represent. (ICLR)*, 2025. [Online]. Available: https://openreview.net/forum?id=4FWAwZtd2n
- DOI/URL: https://openreview.net/forum?id=4FWAwZtd2n ; arXiv:2408.03314 (arXiv title: "...than Scaling Model Parameters")
- Type: peer-reviewed (ICLR 2025, oral)
- Verified: OpenReview record 4FWAwZtd2n (venue "ICLR 2025 Oral"; the published title differs from arXiv), arXiv API 2408.03314, 2026-12-17.
- What it says (for us): Studies how to allocate a fixed inference-time compute budget, through search against process verifiers or through revising the answer, and shows that compute-optimal, difficulty-adaptive allocation can beat a 14x larger model. Grounds our argument that per-step judge calls compete for compute.

#### `kapoor2025agents`
- Reference (IEEE): S. Kapoor, B. Stroebl, Z. S. Siegel, N. Nadgir, and A. Narayanan, "AI agents that matter," *Trans. Mach. Learn. Res.*, 2025. [Online]. Available: https://openreview.net/forum?id=Zy4uFzMviZ
- DOI/URL: https://openreview.net/forum?id=Zy4uFzMviZ ; arXiv:2407.01502
- Type: peer-reviewed (TMLR 2025)
- Verified: OpenReview search record Zy4uFzMviZ (venue "Accepted by TMLR"), arXiv API 2407.01502; the year 2025 is from the mlanthology.org TMLR 2025 listing found via web search (the OpenReview forum page was behind a bot check), 2026-12-17.
- What it says (for us): Agent benchmarks focus narrowly on accuracy and ignore cost, which makes state-of-the-art agents needlessly costly. The paper calls for cost-controlled evaluation that reports cost alongside accuracy. The core citation for reporting cost alongside accuracy.

#### `erol2026costofpass`
- Reference (IEEE): M. H. Erol, B. El, M. Suzgun, M. Yuksekgonul, and J. Zou, "Cost-of-pass: An economic framework for evaluating language models," in *Proc. 14th Int. Conf. Learn. Represent. (ICLR)*, 2026. [Online]. Available: https://openreview.net/forum?id=vC9S20zsgN
- DOI/URL: https://openreview.net/forum?id=vC9S20zsgN ; arXiv:2504.13359
- Type: peer-reviewed (ICLR 2026 poster)
- Verified: OpenReview search record vC9S20zsgN (venue "ICLR 2026 Poster"), arXiv API 2504.13359, 2026-12-17.
- What it says (for us): Defines cost-of-pass, the expected monetary cost of producing one correct solution, combining accuracy and inference cost on economic grounds. A ready metric for comparing decision APIs and LLM judges by cost per correct decision.

#### `esfandyari2026disentangling`
- Reference (IEEE): M. EsfandyariDoulabi et al., "Disentangling task difficulty from run-level failure in agent failure prediction," arXiv:2610.05572, 2026.
- DOI/URL: https://arxiv.org/abs/2610.05572
- Type: preprint
- Verified: arXiv API record 2610.05572, 2026-12-17; title, 7 authors and year match.
- What it says (for us): Pooled AUROCs of 0.85–0.94 for agent failure prediction come mostly from task difficulty: more than 99.93% of the scored pairs are cross-task, and a difficulty oracle reaches AUROC 0.945 while sitting at chance within a task. Early run-level discrimination is consistently weak across predictors, released monitors and hidden-state probes. **This directly backs our near-chance D4 result** and the caution against pooled metrics.

#### `srinivasan2026continue`
- Reference (IEEE): S. Srinivasan, L. Li, T. Menzies, and W. Assunção, "Continue or restart? The limits of early failure prediction in coding agents," arXiv:2610.35971, 2026.
- DOI/URL: https://arxiv.org/abs/2610.35971
- Type: preprint
- Verified: arXiv API record 2610.35971, 2026-12-17; title, 4 authors and year match.
- What it says (for us): Across 147,002 coding-agent traces, within-task discrimination from early prefixes (5k–20k tokens) stays near chance (mean within-task AUC 0.50 [0.48, 0.51]), including for a fine-tuned 0.6B monitor. Gains from learned restarts come almost entirely from allocating stops between tasks. **A second independent finding consistent with our D4.**

#### `liang2026stoploss`
- Reference (IEEE): J. Liang, X. Ma, D. Jiang, Y. Zhang, P. Nie, and W. Chen, "StopLoss: Teaching agents to predict failure and stop early," arXiv:2610.25525, 2026.
- DOI/URL: https://arxiv.org/abs/2610.25525
- Type: preprint
- Verified: arXiv API record 2610.25525, 2026-12-17; title, 6 authors and year match.
- What it says (for us): A small external monitor fine-tuned on verifier outcomes scores recent tool steps of coding agents and aborts likely failures. It is compared against six general-purpose LLM judges reading the same windows: outcome supervision lifts failure prediction from near chance to useful at one to two orders of magnitude lower cost per check, and its cost per retained solve beats every judge policy. **The closest work to "small trained monitor vs LLM judge for in-loop agent abort"** (coding, not security).

#### `wang2026failfast`
- Reference (IEEE): C. Wang et al., "Fail-fast, restart-smart: Early failure prediction and restart for SWE agentic tasks," arXiv:2608.03222, 2026.
- DOI/URL: https://arxiv.org/abs/2608.03222
- Type: preprint
- Verified: arXiv API record 2608.03222, 2026-12-17; title, 7 authors and year match.
- What it says (for us): A 0.6B monitor predicts failure from observable prefixes of software-engineering agent runs, saving 14.6–20.4% of tokens at a 5% false-positive rate. The paper notes that early termination risks killing runs that would have succeeded, and pairs termination with restarts. A concrete early-termination design on transcripts only.

#### `li2026laststep`
- Reference (IEEE): Z. Li et al., "Last step matters: Early uncertainty cannot predict failure in long-horizon agents," arXiv:2608.29685, 2026.
- DOI/URL: https://arxiv.org/abs/2608.29685
- Type: preprint (the arXiv comment says accepted to EMNLP 2026 main conference; not confirmed on an ACL Anthology page, and OpenReview shows only an ARR submission, so it is cited as a preprint)
- Verified: arXiv API record 2608.29685 and OpenReview search (aJqBj4MlXA, "ACL ARR 2026 May Submission"), 2026-12-17.
- What it says (for us): On deep-research agents, verbal confidence predicts failure well at the end (AUROC 0.85), but no uncertainty signal exceeds AUROC 0.60 at 50% progress, because agents switch paths mid-run. The paper recommends restarting based on the final step over intervening mid-trajectory. Consistent with our D4.

#### `yu2026assistant`
- Reference (IEEE): Z. Yu et al., "From assistant to agent: Understanding failures in LLM-based systems for penetration testing," arXiv:2611.35039, 2026.
- DOI/URL: https://arxiv.org/abs/2611.35039
- Type: preprint
- Verified: arXiv API record 2611.35039, 2026-12-17; title, 7 authors and year match.
- What it says (for us): Uses 20 known-CVE exploitation tasks with reference exploit milestones and evidence-based success criteria. Manual audit of 360 pentest trajectories finds that systems claim 132 successes but only 69 meet the criteria, and gives a taxonomy of where exploits stall. Security-specific evidence that agents' own success claims (our D1/D3) are unreliable; failure analysis after the run, not prediction during it.

### Supplementary (8)

#### `brown2024monkeys`
- Reference (IEEE): B. Brown et al., "Large language monkeys: Scaling inference compute with repeated sampling," arXiv:2407.21787, 2024.
- DOI/URL: https://arxiv.org/abs/2407.21787
- Type: preprint (OpenReview shows "Submitted to ICLR 2025"; no accepted venue version found)
- Verified: arXiv API record 2407.21787 and OpenReview record 0xUEBQV54B, 2026-12-17.
- What it says (for us): Coverage grows log-linearly with the number of samples, but without automatic verifiers, common selection methods (majority vote, reward models) plateau. This shows that the value of extra compute depends on a reliable judge or verifier.

#### `li2024escape`
- Reference (IEEE): Y. Li et al., "Escape sky-high cost: Early-stopping self-consistency for multi-step reasoning," in *Proc. 12th Int. Conf. Learn. Represent. (ICLR)*, 2024. [Online]. Available: https://openreview.net/forum?id=ndR8Ytrzhh
- DOI/URL: https://openreview.net/forum?id=ndR8Ytrzhh ; arXiv:2401.10480
- Type: peer-reviewed (ICLR 2024 poster)
- Verified: OpenReview record ndR8Ytrzhh (venue "ICLR 2024 poster"), arXiv API 2401.10480, 2026-12-17.
- What it says (for us): Early-stopping self-consistency stops sampling once a window of samples agrees, cutting self-consistency cost substantially without losing accuracy. Early stopping at the level of samples, as opposed to agent runs.

#### `kapoor2026hal`
- Reference (IEEE): S. Kapoor et al., "Holistic agent leaderboard: The missing infrastructure for AI agent evaluation," in *Proc. 14th Int. Conf. Learn. Represent. (ICLR)*, 2026. [Online]. Available: https://openreview.net/forum?id=vUaY1t64ZZ
- DOI/URL: https://openreview.net/forum?id=vUaY1t64ZZ ; arXiv:2510.11977
- Type: peer-reviewed (ICLR 2026 poster)
- Verified: OpenReview search record vUaY1t64ZZ (venue "ICLR 2026 Poster"), arXiv API 2510.11977 (31 authors), 2026-12-17.
- What it says (for us): A standardised harness and leaderboard covering 21,730 agent rollouts (9 models, 9 benchmarks, about $40K), with cost-aware analysis. It finds, for example, that higher reasoning effort lowered accuracy in most runs, and it releases all agent logs. Supports the cost-aware framing and the reuse of released agent transcripts.

#### `zhang2025which`
- Reference (IEEE): S. Zhang et al., "Which agent causes task failures and when? On automated failure attribution of LLM multi-agent systems," in *Proc. 42nd Int. Conf. Mach. Learn. (ICML)*, PMLR, vol. 267, 2025, pp. 76583–76599.
- DOI/URL: https://proceedings.mlr.press/v267/zhang25cq.html ; arXiv:2505.00212
- Type: peer-reviewed (ICML 2025, spotlight)
- Verified: PMLR v267 index entry (PMLR 267:76583–76599, 11 authors), OpenReview GazlTYxZss "ICML 2025 spotlightposter", arXiv API 2505.00212, 2026-12-17.
- What it says (for us): Defines automated failure attribution (which agent, which step) and releases the Who&When dataset. The best method finds the responsible agent 53.5% of the time but the decisive step only 14.2% of the time, and even o1 and R1 fall short of practical usability. Shows that LLMs struggle to find failure steps in trajectories even after the fact.

#### `ruan2026doomed`
- Reference (IEEE): K. Ruan et al., "Doomed from the start: Early abort of LLM agent episodes via a recall-controlled probe cascade," arXiv:2607.06503, 2026.
- DOI/URL: https://arxiv.org/abs/2607.06503
- Type: preprint
- Verified: arXiv API record 2607.06503, 2026-12-17; title, 7 authors and year match.
- What it says (for us): Linear probes on the agent's hidden states predict eventual failure from the first round. A calibrated abort cascade guarantees a user-set recall of successful episodes and saves up to about 60% of tokens (TextCraft, WebShop). Monitors that see only behaviour do worse. This needs white-box access, which commercial APIs and released transcripts do not give.

#### `lin2026bagen`
- Reference (IEEE): Y. Lin et al., "BAGEN: Are LLM agents budget-aware?," arXiv:2606.00198, 2026.
- DOI/URL: https://arxiv.org/abs/2606.00198
- Type: preprint
- Verified: arXiv API record 2606.00198, 2026-12-17; title, 12 authors and year match.
- What it says (for us): Formalises budget-awareness as step-wise interval estimation of the remaining budget, with an alert when completion is unlikely. Frontier agents are consistently over-optimistic and keep spending on tasks likely to fail, while self-predicted early stopping saves 28–64% of tokens on failed runs. The self-assessment counterpart of our external D3/D4 decisions.

#### `shao2026beyond`
- Reference (IEEE): W. Shao et al., "Beyond end-to-end success: Diagnosing failures in long-horizon security LLM agents," arXiv:2608.20563, 2026.
- DOI/URL: https://arxiv.org/abs/2608.20563
- Type: preprint
- Verified: arXiv API record 2608.20563, 2026-12-17; title, 7 authors and year match.
- What it says (for us): Instruments security tasks with checkpoints to locate where long-horizon security agents fail (before or after the capability is exposed), with controlled interventions. The dominant failure source shifts across model generations, and an intermediate state no longer reliably predicts completion for a newer model. Diagnostic, not a mid-run predictor.

#### `kim2026atropos`
- Reference (IEEE): N. Kim and S. Yoo, "Atropos: Improving cost-benefit trade-off of LLM-based agents under self-consistency with early termination and model hotswap," *Proc. ACM Softw. Eng.*, vol. 3, no. ISSTA, pp. 1492–1512, 2026, doi: 10.1145/3832156.
- DOI/URL: https://doi.org/10.1145/3832156 ; arXiv:2604.15075
- Type: peer-reviewed (PACMSE, ISSTA 2026 issue)
- Verified: Crossref for 10.1145/3832156 (title, authors, vol. 3, issue ISSTA, pp. 1492–1512, 2026) and arXiv API record 2604.15075 (comment "Will appear at ISSTA 2026"), 2026-12-17.
- What it says (for us): Predicts during inference whether a small-model agent run will fail, using a GCN over merged self-consistency paths. When failure is predicted, it hot-swaps the run's context onto a stronger LLM. Combining early termination with escalation to a bigger model is the run-level analogue of our cascade.

## T5. Small classifiers vs LLMs; cascades and routing; calibration and selective prediction

### Core (13)

#### `chen2024frugalgpt`
- Reference (IEEE): L. Chen, M. Zaharia, and J. Zou, "FrugalGPT: How to use large language models while reducing cost and improving performance," *Trans. Mach. Learn. Res.*, 2024. [Online]. Available: https://openreview.net/forum?id=cSimKw5p6R
- DOI/URL: https://openreview.net/forum?id=cSimKw5p6R (arXiv:2305.05176)
- Type: peer-reviewed (TMLR, 2024; Featured Certification). An earlier ICLR 2024 submission was rejected; the TMLR version is the one to cite.
- Verified: OpenReview note cSimKw5p6R (venue "Accepted by TMLR", published 2024-12-20, OpenReview BibTeX); arXiv API 2305.05176; 2026-12-17; matched title/authors/year/venue
- What it says (for us): Shows that commercial LLM APIs differ in price by up to two orders of magnitude, and proposes an LLM cascade that learns which combination of models to query per input. It can match the best single LLM at much lower cost. This is the canonical cost-motivated LLM cascade that our confidence cascade simplifies.

#### `ong2025routellm`
- Reference (IEEE): I. Ong, A. Almahairi, V. Wu, W.-L. Chiang, T. Wu, J. E. Gonzalez, M. W. Kadous, and I. Stoica, "RouteLLM: Learning to route LLMs from preference data," in *Proc. 13th Int. Conf. Learn. Represent. (ICLR)*, 2025.
- DOI/URL: https://openreview.net/forum?id=8sSqNntaMr (arXiv:2406.18665, whose title says "with Preference Data")
- Type: peer-reviewed (ICLR 2025 poster)
- Verified: OpenReview note 8sSqNntaMr (venue "ICLR 2025 Poster", BibTeX); arXiv API 2406.18665; 2026-12-17
- What it says (for us): Trains routers on human preference data that send each query to either a strong or a weak LLM. In some cases this cuts cost by more than 2x without losing response quality, and the routers transfer to new model pairs. This is a learned-router alternative to our threshold-on-own-confidence rule.

#### `aggarwal2024automix`
- Reference (IEEE): P. Aggarwal, A. Madaan, A. Anand, S. P. Potharaju, S. Mishra, P. Zhou, A. Gupta, D. Rajagopal, K. Kappaganthu, Y. Yang, S. Upadhyay, M. Faruqui, and Mausam, "AutoMix: Automatically mixing language models," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 37, 2024, pp. 131000–131034, doi: 10.52202/079017-4164.
- DOI/URL: https://doi.org/10.52202/079017-4164 ; https://papers.nips.cc/paper_files/paper/2024/hash/ecda225cb187b40ea8edc1f46b03ffda-Abstract-Conference.html
- Type: peer-reviewed (NeurIPS 2024). NOTE: the first author is Aggarwal, not Madaan (they contributed equally).
- Verified: NeurIPS proceedings page (citation meta: authors, vol 37, pp. 131000–131034, DOI); OpenReview (venue "NeurIPS 2024 poster"); arXiv API 2310.12963; 2026-12-17
- What it says (for us): Routes a query to a larger LM based on the smaller LM's few-shot self-verification of its own answer, using a POMDP router because self-verification is noisy. It is closest in spirit to "small model answers, escalate if unsure", but its confidence comes from self-verification rather than native class probabilities.

#### `ding2024hybrid`
- Reference (IEEE): D. Ding, A. Mallick, C. Wang, R. Sim, S. Mukherjee, V. Rühle, L. V. S. Lakshmanan, and A. H. Awadallah, "Hybrid LLM: Cost-efficient and quality-aware query routing," in *Proc. 12th Int. Conf. Learn. Represent. (ICLR)*, 2024.
- DOI/URL: https://openreview.net/forum?id=02f3mUtqnM (arXiv:2404.14618)
- Type: peer-reviewed (ICLR 2024 poster)
- Verified: OpenReview note 02f3mUtqnM (venue "ICLR 2024 poster", BibTeX); arXiv API 2404.14618; 2026-12-17
- What it says (for us): A router predicts query difficulty and sends each query to a small (edge) or large (cloud) model. The quality level can be tuned at test time, and the router makes up to 40% fewer large-model calls with no drop in quality. This supports a tunable cost/quality operating point like our threshold sweep.

#### `gupta2024cascades`
- Reference (IEEE): N. Gupta, H. Narasimhan, W. Jitkrittum, A. S. Rawat, A. K. Menon, and S. Kumar, "Language model cascades: Token-level uncertainty and beyond," in *Proc. 12th Int. Conf. Learn. Represent. (ICLR)*, 2024.
- DOI/URL: https://openreview.net/forum?id=KgaBScZ4VI (arXiv:2404.10136)
- Type: peer-reviewed (ICLR 2024 poster)
- Verified: OpenReview search (venue "ICLR 2024 poster", id KgaBScZ4VI); arXiv API 2404.10136; 2026-12-17
- What it says (for us): Notes that for classification, deferral based on predicted-class uncertainty is favoured in theory and in practice. For generative LMs, sequence-level uncertainty suffers from length bias, so they propose learned deferral over token-level uncertainty quantiles. Our decision models return per-option probabilities, so we sit in the simpler "classification" regime they describe.

#### `jitkrittum2023confidence`
- Reference (IEEE): W. Jitkrittum, N. Gupta, A. K. Menon, H. Narasimhan, A. S. Rawat, and S. Kumar, "When does confidence-based cascade deferral suffice?," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 36, 2023, pp. 9891–9906, doi: 10.52202/075280-0431.
- DOI/URL: https://doi.org/10.52202/075280-0431 ; https://papers.nips.cc/paper_files/paper/2023/hash/1f09e1ee5035a4c3fe38a5681cae5815-Abstract-Conference.html
- Type: peer-reviewed (NeurIPS 2023)
- Verified: NeurIPS proceedings page (citation meta); arXiv API 2307.02764; 2026-12-17
- What it says (for us): Deferral based on the current classifier's confidence (max softmax probability) often works remarkably well despite ignoring downstream errors. They characterise the optimal deferral rule and the settings where confidence-based deferral fails, which motivates post-hoc learned deferral there. This is the theoretical backing for exactly our cascade rule, and for its limits.

#### `nie2024online`
- Reference (IEEE): L. Nie, Z. Ding, E. Hu, C. Jermaine, and S. Chaudhuri, "Online cascade learning for efficient inference over streams," in *Proc. 41st Int. Conf. Mach. Learn. (ICML)*, ser. PMLR, vol. 235, 2024, pp. 38071–38090.
- DOI/URL: https://proceedings.mlr.press/v235/nie24a.html (arXiv:2402.04513)
- Type: peer-reviewed (ICML 2024, PMLR 235)
- Verified: PMLR page (citation meta: authors, pp. 38071–38090); arXiv API 2402.04513; 2026-12-17
- What it says (for us): Learns online a cascade from low-capacity models (e.g., logistic regression) up to an LLM, with a deferral policy and imitation of LLM labels. It matches LLM accuracy while cutting inference cost by up to 90%. This is direct prior art for "small classifier first, LLM fallback" on classification streams, though not for agents or security.

#### `bucher2024finetuned`
- Reference (IEEE): M. J. J. Bucher and M. Martini, "Fine-tuned 'small' LLMs (still) significantly outperform zero-shot generative AI models in text classification," arXiv:2406.08660, 2024.
- DOI/URL: https://arxiv.org/abs/2406.08660
- Type: preprint (no peer-reviewed version found; OpenReview/dblp lists CoRR only)
- Verified: arXiv API 2406.08660; OpenReview search (CoRR 2024 only); 2026-12-17
- What it says (for us): Smaller fine-tuned BERT-style models consistently and significantly beat zero-shot GPT-3.5/GPT-4/Claude Opus across sentiment, stance, emotion and party-position tasks. This is a counterpoint to our finding: our post-trained decision models do *not* clearly beat LLMs. Plausible reasons are that our tasks are agent-internal and that the decision models are general, not task-fine-tuned.

#### `belcak2025slm`
- Reference (IEEE): P. Belcak, G. Heinrich, S. Diao, Y. Fu, X. Dong, S. Muralidharan, Y. C. Lin, and P. Molchanov, "Small language models are the future of agentic AI," arXiv:2506.02153, 2025.
- DOI/URL: https://arxiv.org/abs/2506.02153
- Type: preprint (position paper; OpenReview/dblp lists CoRR only)
- Verified: arXiv API 2506.02153; OpenReview search; 2026-12-17
- What it says (for us): A position paper arguing that agentic systems make many repetitive, narrow model invocations, for which SLMs are capable enough, more suitable and cheaper. It proposes heterogeneous agents that call LLMs only when general abilities are needed. This is the direct motivation for putting cheap decision models inside an agent loop; our data tests that claim empirically.

#### `guo2017calibration`
- Reference (IEEE): C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, "On calibration of modern neural networks," in *Proc. 34th Int. Conf. Mach. Learn. (ICML)*, ser. PMLR, vol. 70, 2017, pp. 1321–1330.
- DOI/URL: https://proceedings.mlr.press/v70/guo17a.html (arXiv:1706.04599)
- Type: peer-reviewed (ICML 2017, PMLR 70)
- Verified: PMLR page (citation meta, pp. 1321–1330); arXiv API; 2026-12-17
- What it says (for us): Modern deep networks are poorly calibrated, and single-parameter temperature scaling is a surprisingly effective post-hoc fix. This is the standard reference for ECE and reliability diagrams, and it backs our caution about taking vendor-reported probabilities at face value.

#### `kadavath2022know`
- Reference (IEEE): S. Kadavath *et al.*, "Language models (mostly) know what they know," arXiv:2207.05221, 2022.
- DOI/URL: https://arxiv.org/abs/2207.05221
- Type: preprint (36 authors, Anthropic; CoRR only)
- Verified: arXiv API 2207.05221 (full author list in C.bib); 2026-12-17
- What it says (for us): Larger LMs are well calibrated on multiple-choice and true/false questions when given the right format, and can estimate P(True) for their own answers and P(IK). This supports using LLM option probabilities as a confidence signal in binary decisions.

#### `chow1970optimum`
- Reference (IEEE): C. Chow, "On optimum recognition error and reject tradeoff," *IEEE Trans. Inf. Theory*, vol. 16, no. 1, pp. 41–46, Jan. 1970, doi: 10.1109/TIT.1970.1054406.
- DOI/URL: https://doi.org/10.1109/TIT.1970.1054406
- Type: peer-reviewed (journal)
- Verified: Crossref DOI record; 2026-12-17
- What it says (for us): The foundational error–reject trade-off: reject (abstain) when the maximum posterior falls below a threshold. Our cascade is Chow's rule with "reject" replaced by "escalate to an LLM". (Only the metadata was verified; the content is the standard attribution.)

#### `geifman2017selective`
- Reference (IEEE): Y. Geifman and R. El-Yaniv, "Selective classification for deep neural networks," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 30, 2017.
- DOI/URL: https://papers.nips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html (arXiv:1705.08500)
- Type: peer-reviewed (NIPS 2017). The proceedings BibTeX gives no pages.
- Verified: NeurIPS proceedings page and official BibTeX; arXiv API 1705.08500; 2026-12-17
- What it says (for us): Builds a selective (reject-option) classifier on top of a trained network by thresholding a confidence score (e.g., softmax response). The threshold is set to guarantee a target risk with high probability. This is the procedure analogous to choosing our cascade threshold on dev data.

### Supplementary (7)

#### `varshney2022cascading`
- Reference (IEEE): N. Varshney and C. Baral, "Model cascading: Towards jointly improving efficiency and accuracy of NLP systems," in *Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, 2022, pp. 11007–11021, doi: 10.18653/v1/2022.emnlp-main.756.
- DOI/URL: https://doi.org/10.18653/v1/2022.emnlp-main.756 ; https://aclanthology.org/2022.emnlp-main.756/
- Type: peer-reviewed (EMNLP 2022)
- Verified: Crossref DOI record; ACL Anthology page title; arXiv API 2210.05528; 2026-12-17
- What it says (for us): Cascades NLP models of increasing capacity, letting easy instances exit at small models, and reports up to 88.93% compute savings with accuracy gains of up to 2.18% (K=3). This is pre-LLM evidence that a cascade can be both cheaper and no less accurate.

#### `edwards2024icl`
- Reference (IEEE): A. Edwards and J. Camacho-Collados, "Language models for text classification: Is in-context learning enough?," in *Proc. Joint Int. Conf. Comput. Linguistics, Lang. Resour. Eval. (LREC-COLING)*, Turin, Italy, 2024, pp. 10058–10072, doi: 10.63317/3dnziwdd5bh2.
- DOI/URL: https://doi.org/10.63317/3dnziwdd5bh2 ; https://aclanthology.org/2024.lrec-main.879/
- Type: peer-reviewed (LREC-COLING 2024)
- Verified: Crossref DOI record (ELRA/ICCL, pp. 10058–10072; it resolves to lrec.elra.info/lrec2024-main-0879); ACL Anthology page title; arXiv API 2403.17661; 2026-12-17
- What it says (for us): A large evaluation over 16 text-classification datasets comparing prompted generative LMs with fine-tuned masked LMs. Per the arXiv abstract, fine-tuned smaller models remain competitive with or better than in-context learning. This is further evidence on the small-vs-large question.

#### `brier1950verification`
- Reference (IEEE): G. W. Brier, "Verification of forecasts expressed in terms of probability," *Monthly Weather Rev.*, vol. 78, no. 1, pp. 1–3, 1950, doi: 10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2.
- DOI/URL: https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2
- Type: peer-reviewed (journal)
- Verified: Crossref DOI record; 2026-12-17
- What it says (for us): The original Brier score, a proper scoring rule for probabilistic forecasts. Cite it if we report Brier scores for the decision models' option probabilities.

#### `tian2023just`
- Reference (IEEE): K. Tian, E. Mitchell, A. Zhou, A. Sharma, R. Rafailov, H. Yao, C. Finn, and C. D. Manning, "Just ask for calibration: Strategies for eliciting calibrated confidence scores from language models fine-tuned with human feedback," in *Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, 2023, pp. 5433–5442, doi: 10.18653/v1/2023.emnlp-main.330.
- DOI/URL: https://doi.org/10.18653/v1/2023.emnlp-main.330
- Type: peer-reviewed (EMNLP 2023)
- Verified: Crossref DOI record; arXiv API 2305.14975; 2026-12-17
- What it says (for us): For RLHF models (ChatGPT, GPT-4, Claude), verbalized confidences are typically better calibrated than the models' conditional token probabilities, which RLHF tends to distort. This is relevant because post-trained decision models may likewise have distorted native probabilities, which is a reason to calibrate the cascade threshold on dev data.

#### `zhao2021calibrate`
- Reference (IEEE): Z. Zhao, E. Wallace, S. Feng, D. Klein, and S. Singh, "Calibrate before use: Improving few-shot performance of language models," in *Proc. 38th Int. Conf. Mach. Learn. (ICML)*, ser. PMLR, vol. 139, 2021, pp. 12697–12706.
- DOI/URL: https://proceedings.mlr.press/v139/zhao21c.html (arXiv:2102.09690)
- Type: peer-reviewed (ICML 2021, PMLR 139). PMLR lists the first author as "Zihao Zhao"; arXiv lists "Tony Z. Zhao".
- Verified: PMLR page (citation meta, pp. 12697–12706); arXiv API 2102.09690; 2026-12-17
- What it says (for us): Prompted LMs carry label biases (majority label, recency, common tokens), and contextual calibration with a content-free input fixes them. This is relevant to the systematic yes/no bias of option-scoring models on binary decisions, and to why we use balanced accuracy.

#### `kamath2020selective`
- Reference (IEEE): A. Kamath, R. Jia, and P. Liang, "Selective question answering under domain shift," in *Proc. 58th Annu. Meeting Assoc. Comput. Linguistics (ACL)*, 2020, pp. 5684–5696, doi: 10.18653/v1/2020.acl-main.503.
- DOI/URL: https://doi.org/10.18653/v1/2020.acl-main.503
- Type: peer-reviewed (ACL 2020)
- Verified: Crossref DOI record; arXiv API 2006.09462; 2026-12-17
- What it says (for us): Abstention based only on softmax probability fares poorly under domain shift because models are overconfident out of domain, and a trained calibrator helps. This is a caveat for our dev-chosen threshold when targets or tools differ from the dev split.

#### `hendrycks2017baseline`
- Reference (IEEE): D. Hendrycks and K. Gimpel, "A baseline for detecting misclassified and out-of-distribution examples in neural networks," in *Proc. 5th Int. Conf. Learn. Represent. (ICLR)*, 2017.
- DOI/URL: https://arxiv.org/abs/1610.02136 (OpenReview forum Hkg4TI9xl was behind a browser challenge)
- Type: peer-reviewed (ICLR 2017, per the arXiv journal_ref and the author comment "Published as a conference paper at ICLR 2017")
- Verified: arXiv API 1610.02136 (journal_ref "International Conference on Learning Representations 2017"); 2026-12-17
- What it says (for us): Correctly classified examples tend to have a higher maximum softmax probability than misclassified ones, so max-probability is a simple baseline for detecting errors. This is the empirical basis for using the decision model's top-option probability as the escalation signal.

## T6a. Decision/classification APIs: vendor primary sources

### Core (6)

#### `microsoft2026decision1`
- Reference (IEEE): A. Srivastava, "Introducing Microsoft-Decision-1, our model for fast decision-making," *Command Line* (Microsoft), Oct. 9, 2026. [Online]. Available: https://commandline.microsoft.com/microsoft-decision-1-model-foundry/ (accessed Dec. 17, 2026).
- DOI/URL: https://commandline.microsoft.com/microsoft-decision-1-model-foundry/
- Type: vendor documentation (vendor blog / announcement)
- Verified: URL above, 2026-12-17; HTTP 200. Byline shows Achint Srivastava, VP of Software Engineering, Office of the CTO, Microsoft. Date shown: 2026.10.09. Matched: "we post trained Qwen3.5-9B for fast, single-pass decision scoring"; "provides a calibrated probability score for each option"; uses "routing, classification, prioritization, verification, and workflow control"; "Input tokens cost $0.042 USD per million tokens. Output tokens are free."; available on Microsoft Foundry and OpenRouter. An editor's note adds that Microsoft-Decision-1.1 is generally available, and that it is also offered through Vercel.
- What it says (for us): Describes Decision-1 as a post-trained Qwen3.5-9B that returns a calibrated probability for each fixed answer option instead of generating text. It gives the list price we use for cost: $0.042/M input tokens, output free. **Vendor claims (not independently verified):** P50 latency "~35x faster than GPT-6 Sol"; "over 14 times faster and 200 times less expensive" than GPT-6 Sol while "competitive on quality" (attributed to XBOX Research, an internal Microsoft team); evaluated "across dozens of benchmarks kept blinded from training" (36 benchmarks, about 150,000 questions).

#### `microsoft2026decisionlearn`
- Reference (IEEE): Microsoft, "Deploy and use Microsoft-Decision-1.1 in Microsoft Foundry," Microsoft Learn, updated Dec. 8, 2026. [Online]. Available: https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision (accessed Dec. 17, 2026).
- DOI/URL: https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision
- Type: vendor documentation (API docs)
- Verified: URL above, 2026-12-17; HTTP 200. The page metadata shows updated_at 2026-12-08. The page now documents **Microsoft-Decision-1.1**, model version 1, with the deployment types DataZoneStandard and GlobalStandard. Question types: `noul` (one probability from 0 to 1), `choice` (the selected option plus a probability for each option), and `score` (the probability-weighted mean of level indexes plus per-level probabilities). Endpoint: `<resource>/providers/microsoft/v1/systemone`. The quickstart uses the TypeSafe Jev Python SDK (`typesafe-sdk`). The page does not state a base model or a price.
- What it says (for us): This is the API reference for Decision-1.1's typed decision questions. A binary in-loop decision maps to `noul` (one probability) or a two-option `choice`. The vendor's own "Known limitations" section is worth citing: scores are sensitive to wording and option order, "calibration is strongest on familiar task types," and users should "prefer scores for relative ordering and thresholds rather than as absolute, calibrated ratings." These are vendor statements.

#### `openai2026decisions`
- Reference (IEEE): OpenAI, "Build more responsive apps with the Decisions API," OpenAI, Oct. 22, 2026. [Online]. Available: https://openai.com/index/decisions-api/ (accessed Dec. 17, 2026).
- DOI/URL: https://openai.com/index/decisions-api/
- Type: vendor documentation (announcement)
- Verified: URL above, 2026-12-17; HTTP 200. Date shown: October 22, 2026. Matched: "Today, we're making the Decisions API generally available"; "Built with GPT-6 Luna"; "up to 10x faster than GPT-6 Luna through the Responses API"; "up to 400 questions per request, twice the previous limit"; native JSON inputs and images in question instructions; prompt caching; "inference residency in the US and EU". Price: $0.10/M input tokens, $0.01/M cached input, no output-token charges ("You only pay for input tokens").
- What it says (for us): This is the GA announcement and list price for the OpenAI Decisions API (input $0.10/M, cached input $0.01/M, output free). It frames the API as answering bounded questions to classify, route or choose a next action. **Vendor claims:** the 10x speed-up over GPT-6 Luna, and the customer-reported speed-ups (5x, 40x, and others) quoted on the page.

#### `openai2026decisionsguide`
- Reference (IEEE): OpenAI, "Decisions," OpenAI API documentation (developer guide), n.d. [Online]. Available: https://developers.openai.com/api/docs/guides/decisions (accessed Dec. 17, 2026).
- DOI/URL: https://developers.openai.com/api/docs/guides/decisions
- Type: vendor documentation (API docs)
- Verified: URL above, 2026-12-17; HTTP 200. No date shown on the page. Question types: `predicate` (returns `probability`), `choice` (returns a value, a probability per option and `confidence`), and `score` (2 to 10 levels; returns the probability-weighted mean of the level indices, per-level probabilities and `confidence`). Model: `gpt-6-luna` ("the only currently supported model"). Requests take 1 to 400 questions (200 during beta). Pricing: "uncached input costs $0.10 per 1M tokens", output is not charged, and cache rates equal standard `gpt-6-luna` prompt-caching rates. Regional processing premiums and long-context multipliers apply. The guide does not mention seeds or determinism.
- What it says (for us): This is the primary API and pricing reference for the OpenAI backend. A binary decision maps to `predicate`, which returns one probability, or to a two-option `choice`. The guide confirms the list price used in our cost model and gives no determinism guarantee, which matters for reproducibility.

#### `typesafe2026jev`
- Reference (IEEE): D. Almeida, "Introducing System One Models & Jev," TypeSafe AI Blog, Sep. 15, 2026. [Online]. Available: https://typesafe.ai/blog/introducing-system-one-models-and-jev (accessed Dec. 17, 2026).
- DOI/URL: https://typesafe.ai/blog/introducing-system-one-models-and-jev
- Type: vendor documentation (vendor blog)
- Verified: URL above, 2026-12-17; HTTP 200. The byline shows Diogo Almeida, founder. The body date is Sep 15, 2026; the page metadata shows Dec 16, 2026, so the page has been updated since. Matched: "Generates all outputs in a single query" and a "parallel sampler"; "Reinforcement Learning for Calibrated Decisions (RLCD)"; "Jev gives up string generation" and returns "Type-safe structured values"; "End-to-end response time is 70ms-500ms"; "Input tokens: $0.042 / MTok", "Output tokens: FREE"; "All answers are accompanied with calibrated probabilities and confidence scores."
- What it says (for us): Introduces Jev, a "System One" model that returns only typed structured decisions with calibrated probabilities. It gives the list price used in our cost model ($0.042/M input, output free). **Vendor claims, some of them hedged by the vendor:** the latency range (the vendor says its evals "are generally run from our laptops on the West Coast"); that RLCD yields calibration (the method is not described); that the model "never makes type errors" (the vendor says "Our number is not empirical"); and the price (the vendor says "We can't prove it isn't subsidized").

#### `openrouter2026decision1`
- Reference (IEEE): OpenRouter, "Microsoft-Decision-1 - API Pricing & Benchmarks," OpenRouter, model `microsoft/microsoft-decision-1`, 2026. [Online]. Available: https://openrouter.ai/microsoft/microsoft-decision-1 (accessed Dec. 17, 2026).
- DOI/URL: https://openrouter.ai/microsoft/microsoft-decision-1 ; endpoint JSON: https://openrouter.ai/api/v1/models/microsoft/microsoft-decision-1/endpoints
- Type: vendor documentation (model-host listing)
- Verified: both URLs, 2026-12-17; HTTP 200. HTML `<title>`: "Microsoft-Decision-1 - API Pricing &amp; Benchmarks | OpenRouter". Meta description: "...$0.042 per million input tokens, $0 per million output tokens." The endpoint JSON lists id `microsoft/microsoft-decision-1`, created timestamp 1791584978 (2026-10-09 UTC), modality "text->decisions" with text-only input, one provider (Azure, endpoint `microsoft-decision-1-20261009`), context_length 32768, and prompt price 0.000000042 USD per token with completion 0.
- What it says (for us): Confirms that Decision-1 is reachable through OpenRouter, served by one provider (Azure) under a dated endpoint (`-20261009`), with list price $0.042/M input and $0 output. On OpenRouter the input is text only, although Foundry also accepts images. This listing can document exactly which version and host were called.

### Supplementary (1)

#### `circleci2026decisionmodels`
- Reference (IEEE): J. Schmitt, "What are decision models? Uses, examples, and tradeoffs," CircleCI Blog, Oct. 27, 2026. [Online]. Available: https://circleci.com/blog/decision-models/ (accessed Dec. 17, 2026).
- DOI/URL: https://circleci.com/blog/decision-models/
- Type: vendor documentation (third-party industry explainer, secondary)
- Verified: URL above, 2026-12-17; HTTP 200. The byline shows Jacob Schmitt, Principal Content Producer; date Oct 27, 2026. Matched: decision models "offer a middle ground between hard-coded application logic and general-purpose LLMs"; covers routing, next-action recommendation for coding agents, and evaluating AI outputs as an alternative to LLM-as-a-judge. Names TypeSafe's Jev, OpenAI's Decisions API and Microsoft's Decision-1.
- What it says (for us): A secondary, industry-level framing of "decision models" as a product category that sits between rule code and LLMs. It names exactly our three backends and does not compare them. Use it for category context only.

## T6b. Independent studies of decision models (all arXiv preprints, Sep.–Dec. 2026)

### Core (8)

#### `barbosa2026pentest`
- Reference (IEEE): J. A. dos Santos Barbosa, "Calibrated decision models for autonomous penetration-testing harnesses: JEV and Laya as system one decision layers for LLM-driven pentest agents," arXiv:2609.28940, 2026.
- DOI/URL: https://arxiv.org/abs/2609.28940
- Type: preprint (single author; 21 pp.)
- Verified: arXiv API 2609.28940 (title, author, abstract, comment); found via WebSearch; 2026-12-17
- What it says (for us): **The closest prior work.** It defines four decision points in pentest harnesses (finding adjudication, severity recalibration, agent pruning, confirmation loops) where "System One" non-generative decision models (Jev, Jev-Ultrafast, open-source Laya) could replace LLM calls. Its evidence is only one exploratory NeuroSploit case study (one run with Jev, one without), which the author says does not establish statistical significance, plus a review of vendor specifications. Our paper fills that gap with a controlled multi-model benchmark. (The WebSearch summary claimed a four-level cascade with 40/25/20/15% resolution figures; those figures are NOT in the arXiv abstract and were not verified, so do not cite them without reading the PDF.)

#### `chen2026system1arena`
- Reference (IEEE): T. Chen, X. Liu, R. An, Z. Wang, and M. Zhou, "System1-Arena: Which decisions can be left to System 1?," arXiv:2610.21244, 2026.
- DOI/URL: https://arxiv.org/abs/2610.21244
- Type: preprint (40 pp.; code, leaderboard and dataset released)
- Verified: arXiv API record 2610.21244v1 (posted 2026-10-15), 2026-12-17. Title and authors match. The abstract names Jev and the OpenAI Decisions API. A web-search snippet (not the abstract) says the paper describes Microsoft-Decision-1 as a post-trained Qwen3.5-9B.
- What it says (for us): The largest general benchmark of decision ("System-1") models: 92k questions in 105 tasks, including an "evaluation and control" and an "agent and action" group, plus 138 closed-loop environments. 30 models are evaluated (7 closed LLMs, 13 open LLMs read at the answer token, 10 System-1 models). The largest System-1 models match or beat fast closed LLMs on non-agentic accuracy, with better-calibrated probabilities at a quarter of the latency, but small System-1 models rarely succeed in closed loops. This is the closest general-purpose evaluation to ours. It does not cover security agents, answer-key labels from security benchmarks, or the decisions a harness makes about its own run.

#### `deusser2026evaluating`
- Reference (IEEE): T. Deußer, R. Ramamurthy, L. Sparrenberg, and R. Sifa, "Evaluating and benchmarking the System One model Jev," arXiv:2609.37647, 2026.
- DOI/URL: https://arxiv.org/abs/2609.37647
- Type: preprint (code and model responses released)
- Verified: arXiv API record 2609.37647v2, 2026-12-17. Title and authors match.
- What it says (for us): A zero-shot evaluation of Jev (jev-1.13.0) on 37 datasets, 346,009 requests for under US$10, against Qwen3.8-27B and Gemma-4-E4B read at their option probabilities. Jev beats Qwen on 27 of 37 datasets and its choice probabilities are well calibrated, but binary probabilities need tuned thresholds. In sequential decisions, where Jev chooses the next action at every step, it completes fewer ALFWorld and TextWorld tasks than Qwen and often repeats actions that had no effect. This is independent evidence on one of our three decision models, and on the threshold-tuning need we meet in the cascade.

#### `subramanian2026tojev`
- Reference (IEEE): S. Subramanian, "To Jev or not to Jev: When can System-1 decision models replace LLM judges?," arXiv:2611.00505, 2026.
- DOI/URL: https://arxiv.org/abs/2611.00505
- Type: preprint
- Verified: arXiv API record 2611.00505v1, 2026-12-17. Title and author match.
- What it says (for us): Evaluates 14 System-1 decision models, selected by a pre-stated protocol, against four generative judges on eleven judge benchmarks. Several decision models are statistically indistinguishable from a non-reasoning GPT model, and some are better calibrated than every generative judge. A well-calibrated System-1 first stage matches Claude Opus on LLMBar while escalating 17% of items. This is the closest prior result to our cascade (decision model first, escalate on low confidence), but for judging responses, not agent-internal decisions.

#### `li2026jevjudge`
- Reference (IEEE): Y. Li, Y. Miao, R. Krishnan, and R. Padman, "JEV-as-a-judge: Accept when confident, escalate when unsure," arXiv:2609.26550, 2026.
- DOI/URL: https://arxiv.org/abs/2609.26550
- Type: preprint (v6)
- Verified: arXiv API record 2609.26550v6, 2026-12-17. Title and authors match.
- What it says (for us): Jev comes within three points of GPT-6 as a judge wherever "a verdict can be read off the text", at 0.36% of the fee and 0.15 s median latency. It falls behind where the verdict must be derived (maths, code, logic), and its confidence marks this boundary. With a threshold frozen in advance, accept-confident/escalate-the-rest is 0.9 points more accurate than GPT-6 on 1,610 held-out pairs at 41% of its fee. Their read-off/derive distinction maps onto our D1/D3 (pattern matching) vs D2 (task judgement) split. Their pre-frozen threshold mirrors our dev-chosen threshold.

#### `dan2026lenient`
- Reference (IEEE): S. Dan *et al.*, "Decision models are fast but lenient judges," arXiv:2612.12159, 2026.
- DOI/URL: https://arxiv.org/abs/2612.12159
- Type: preprint
- Verified: arXiv API record 2612.12159v1 (posted 2026-12-07) and the arXiv abs-page citation_author meta, 2026-12-17. Title and first author match. The record lists the other authors as single names ("Yuan", "Li", "Daniel Yue Zhang", "Yuan", "Xue"), so the reference uses "et al.".
- What it says (for us): Decision models often accept incorrect responses even on questions they answer correctly in multiple-choice form. On 97 questions, Jev rejects only 63.4% of incorrect responses, against 93.7% for gpt-6-luna with reasoning, though its balanced accuracy over all judging items is comparable to gpt-6-luna without reasoning. Raising the acceptance threshold does not close the gap, and a trusted reference answer helps most. This is evidence on the direction of decision-model errors to set beside our H7 (error direction) results.

#### `wu2026jevhelps`
- Reference (IEEE): T. Wu, K. Chen, Y. Wang, X. Li, Y. Bao, and Y. Gao, "When Jev helps and hurts: Delegating high-level decisions in LLM agent workflows," arXiv:2611.39088, 2026.
- DOI/URL: https://arxiv.org/abs/2611.39088
- Type: preprint (13 pp.; code released)
- Verified: arXiv API record 2611.39088v1, 2026-12-17. Title and authors match.
- What it says (for us): Organises ten high-level decision functions in LLM agent workflows (planning and verification judgments with few possible answers) and evaluates delegating them to Jev across six host LLMs on OfficeQA Pro, ALFWorld and SpreadsheetBench. The same delegated decision can help one host and hurt another, and adding more delegated decisions may not help or save tokens. This is the closest work on decision models *inside* agent loops, measured end to end by task success in non-security workflows. We instead measure each decision against answer-key labels on security-agent transcripts.

#### `liu2026security`
- Reference (IEEE): Y. Liu, "Evaluating System One models for agent security decisions: Reliability, calibration, and selective automation," arXiv:2609.33401, 2026.
- DOI/URL: https://arxiv.org/abs/2609.33401
- Type: preprint (v3)
- Verified: arXiv API record 2609.33401v3, 2026-12-17. Title and author match.
- What it says (for us): Evaluates Jev, Laya, Decider and Bespoke Nimble against specialised classifiers and LLM judges on prompt-injection detection, interaction-risk judgement and harmful-request screening. High overall accuracy and low average calibration error can hide attacks classified as safe with high confidence, and thresholds must be validated on independent data. This is security-guardrail evidence, not offensive-agent decisions, and it supports reporting error direction and validating thresholds outside dev.

### Supplementary (8)

#### `goldenits2026phishing`
- Reference (IEEE): G. Goldenits, S. Raubitzek, A. Mohsin, H. Janicke, and A. Ekelhart, "Efficient phishing website detection with typed decision models," arXiv:2612.16558, 2026.
- DOI/URL: https://arxiv.org/abs/2612.16558
- Type: preprint (submitted 2026-12-10)
- Verified: arXiv API 2612.16558; found via WebSearch; 2026-12-17
- What it says (for us): A two-stage security cascade. A typed decision model answers 12 yes/no phishing-indicator questions in one forward pass, a small classifier turns the probabilities into a score, and only high-score pages go to a stronger model. This gives about 6–7x lower runtime, and open-weight decision models match or exceed the proprietary Jev. Settings did not transfer to a newer dataset (19–56% of phishing released) until the filter was refitted. This is closely related to our cascade, with the same threshold-transfer caveat, but for a filtering task rather than agent-internal decisions.

#### `roitman2026hitchhiker`
- Reference (IEEE): H. Roitman, "The hitchhiker's guide to system 1 models: Fast decision-making beyond LLMs," arXiv:2610.33775, 2026.
- DOI/URL: https://arxiv.org/abs/2610.33775
- Type: preprint (practitioner guide/survey, v2)
- Verified: arXiv API 2610.33775; found via WebSearch; 2026-12-17
- What it says (for us): A survey of "System 1 decision models" that map input to a typed decision in one forward pass, with a five-family taxonomy. It covers calibration (proper scoring rules, RL for calibrated decisions) and "System 1 + System 2" cascades routed by calibrated confidence inside agentic workflows. It gives the conceptual framing and vocabulary for our "decision model" category.

#### `yu2026looproute`
- Reference (IEEE): Z. Yu, H. Ma, Y. Chen, Y. Sun, P. Hu, and Y. Qin, "Stop going in circles: Loop-triggered routing for System 1 decision agents," arXiv:2611.25363, 2026.
- DOI/URL: https://arxiv.org/abs/2611.25363
- Type: preprint
- Verified: arXiv API record 2611.25363v1, 2026-12-17. Title and authors match.
- What it says (for us): Jev as the default action selector of an agent, with an LLM called in only when a repeated state-action loop signals stalled execution. This improves task success over Jev alone on ALFWorld and two other benchmarks with limited LLM use. It is a decision-model/LLM hybrid inside an agent, routed by a structural signal instead of confidence.

#### `chen2026safetyjudges`
- Reference (IEEE): Y. Chen, J. Shen, Y. Xiao, Q. Zhang, C. Fang, and Z. Chen, "Decision models as safety judges for LLM agents: An empirical study," arXiv:2612.19660, 2026.
- DOI/URL: https://arxiv.org/abs/2612.19660
- Type: preprint (posted 2026-12-12)
- Verified: arXiv API record 2612.19660v1, 2026-12-17. Title and authors match.
- What it says (for us): Compares 12 models (six decision models, three guardrails, three LLM judges) at five agent-workflow safety checkpoints. Leading decision models (Jev-1.14.0, D3-Mini) reach about 84–85% average F1 and match or beat frontier LLM judges on request, action and response inspection at lower latency and cost. Frontier judges still lead on complex tool calls and external content. This is recent, closely related evidence that the result depends on the checkpoint, as ours depends on the decision point.

#### `tang2026audit`
- Reference (IEEE): L. Tang and Y. Zheng, "Typed decision models: An early evidence audit and evaluation checklist," arXiv:2609.32160, 2026.
- DOI/URL: https://arxiv.org/abs/2609.32160
- Type: preprint (review of 28 papers)
- Verified: arXiv API record 2609.32160v1, 2026-12-17. Title and authors match.
- What it says (for us): Reviews 28 papers posted in the nine days after Jev's release (15 Sep. 2026). In that early literature the typed readout showed no independent accuracy advantage over comparable label-probability readouts, and Jev's clearest gains were latency and cost. Proposes a 14-item evaluation checklist for typed-decision-model studies, which our method section can be checked against.

#### `yao2026silently`
- Reference (IEEE): J. Yao, Y. Zhou, W. Ye, Y. Chen, J. Liu, and Z. Yang, "Typed decision probabilities can fail silently," arXiv:2611.40528, 2026.
- DOI/URL: https://arxiv.org/abs/2611.40528
- Type: preprint
- Verified: arXiv API record 2611.40528v1, 2026-12-17. Title and authors match.
- What it says (for us): Tests three assumptions developers make when they threshold typed-decision probabilities, across 13 released systems. For 3 of them, one a hosted service, decisions are measurably wrong more often than using the base rate. For one hosted service, the more accurate question type reverses between runs under the same model name. This supports our caution about version drift, run-to-run variation and threshold transfer.

#### `sifa2026trust`
- Reference (IEEE): R. Sifa, R. Ramamurthy, T. Deußer, and D. Berghaus, "When can you trust a Jev probability? Typed decision models as measurements," arXiv:2612.07552, 2026.
- DOI/URL: https://arxiv.org/abs/2612.07552
- Type: preprint (24 pp.)
- Verified: arXiv API record 2612.07552v1, 2026-12-17. Title and authors match.
- What it says (for us): Studies which fine-tuning and RL objectives yield calibrated typed-decision probabilities. Cross-entropy grows overconfident, and correctness-only rewards push all probability onto one answer. It finds that Jev and other decision models stay confident when the evidence is removed from the input. This bears on whether a decision model's probability is a usable escalation signal in our cascade.

#### `gondara2026dataselection`
- Reference (IEEE): L. Gondara, J. Novikova, S. Suresh, J. Ji, and J. Pradeep, "Evaluating Jev-style decision models against LLM judges for data selection," arXiv:2612.01182, 2026.
- DOI/URL: https://arxiv.org/abs/2612.01182
- Type: preprint
- Verified: arXiv API record 2612.01182v1 (posted 2026-12-01), 2026-12-17. Title and authors match.
- What it says (for us): Compares hosted Jev, four open Jev-style models, their own backbone LLMs used as option readouts and as generative judges, and a large LLM judge. Every scorer overstates the quality of what it selects, and 100 items of Platt scaling fix most of this. Hosted Jev selects as well as the large LLM judge at a fraction of the cost, but so does the option readout of an open 4–12B backbone. The authors conclude that the efficiency advantage "is consistent with single-pass scoring rather than with decision training". This is independent support for our RQ4 finding that a decision wrapper is roughly equivalent to its base model once prompts are matched.

## T7. Pre-registration, contamination, reproducibility and statistical reporting

### Core (13)

#### `nosek2018preregistration`
- Reference (IEEE): B. A. Nosek, C. R. Ebersole, A. C. DeHaven, and D. T. Mellor, "The preregistration revolution," *Proc. Natl. Acad. Sci. USA*, vol. 115, no. 11, pp. 2600–2606, Mar. 2018, doi: 10.1073/pnas.1708274114.
- DOI/URL: 10.1073/pnas.1708274114
- Type: peer-reviewed (PNAS)
- Verified: https://api.crossref.org/works/10.1073/pnas.1708274114, 2026-12-17; title, authors, volume, issue and pages matched.
- What it says (for us): Argues that pre-registration separates confirmatory (hypothesis-testing) analysis from exploratory (hypothesis-generating) analysis, which guards against reporting post hoc findings as predictions. This is the general justification for our git-tag freeze before any model call.

#### `hofman2023preregistration`
- Reference (IEEE): J. M. Hofman, A. Chatzimparmpas, A. Sharma, D. J. Watts, and J. Hullman, "Pre-registration for predictive modeling," arXiv:2311.18807, Nov. 2023.
- DOI/URL: https://arxiv.org/abs/2311.18807
- Type: preprint
- Verified: arXiv export API (id 2311.18807), 2026-12-17; title, authors and date matched.
- What it says (for us): Proposes adapting pre-registration to predictive modeling and ML. It cites data-dependent decisions and unintentional reuse of test data as threats to the integrity of results, and offers a lightweight template plus a qualitative study with ML researchers. This directly supports pre-registering a model comparison with a held-out test split.

#### `sainz2023nlp`
- Reference (IEEE): O. Sainz, J. Campos, I. García-Ferrero, J. Etxaniz, O. Lopez de Lacalle, and E. Agirre, "NLP evaluation in trouble: On the need to measure LLM data contamination for each benchmark," in *Findings Assoc. Comput. Linguistics: EMNLP 2023*, 2023, pp. 10776–10787, doi: 10.18653/v1/2023.findings-emnlp.722.
- DOI/URL: 10.18653/v1/2023.findings-emnlp.722
- Type: peer-reviewed (Findings of EMNLP 2023)
- Verified: Crossref, 2026-12-17; title, authors and pages matched.
- What it says (for us): A position paper arguing that evaluating LLMs on benchmarks whose test data may be in their pre-training corpora overestimates performance. It calls for contamination to be measured and reported for each benchmark. This motivates our contamination caveat for the public pentest benchmarks and their released transcripts.

#### `balloccu2024leak`
- Reference (IEEE): S. Balloccu, P. Schmidtová, M. Lango, and O. Dušek, "Leak, cheat, repeat: Data contamination and evaluation malpractices in closed-source LLMs," in *Proc. 18th Conf. Eur. Chapter Assoc. Comput. Linguistics (Vol. 1: Long Papers)*, 2024, pp. 67–93, doi: 10.18653/v1/2024.eacl-long.5.
- DOI/URL: 10.18653/v1/2024.eacl-long.5
- Type: peer-reviewed (EACL 2024)
- Verified: Crossref, 2026-12-17; title, authors and pages matched.
- What it says (for us): Analyses 255 papers that used GPT-3.5 or GPT-4, together with OpenAI's data-usage policy. It estimates that the models were exposed to about 4.7M samples from 263 benchmarks through "indirect data leaking" (user data fed back into the models), and documents malpractices such as unfair or missing baselines and reproducibility problems (ACL Anthology abstract). This is relevant because our models are closed APIs and the benchmarks are public.

#### `xu2024bdcsurvey`
- Reference (IEEE): C. Xu, S. Guan, D. Greene, and M.-T. Kechadi, "Benchmark data contamination of large language models: A survey," arXiv:2406.04244, Jun. 2024.
- DOI/URL: https://arxiv.org/abs/2406.04244
- Type: preprint
- Verified: arXiv export API (2406.04244), 2026-12-17; title, authors and date matched.
- What it says (for us): Surveys benchmark data contamination: how evaluation-benchmark content enters training data and inflates scores. It also reviews detection approaches and alternative ways to assess models. Use it as the umbrella citation for the contamination threat to validity.

#### `kapoor2023leakage`
- Reference (IEEE): S. Kapoor and A. Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science," *Patterns*, vol. 4, no. 9, Art. no. 100804, Sep. 2023, doi: 10.1016/j.patter.2023.100804.
- DOI/URL: 10.1016/j.patter.2023.100804
- Type: peer-reviewed (Patterns)
- Verified: Crossref, 2026-12-17; title, authors, volume, issue and article number matched.
- Verification note: Crossref verified the metadata. The Cell/Patterns landing page returned 403 to WebFetch, so the summary is taken from the authors' arXiv version (arXiv:2207.07048 abstract). Paper counts may differ between the arXiv version and the journal version, so check the exact figure in the Patterns version before quoting a number.
- What it says (for us): Surveys ML-based science and finds leakage-driven errors in 17 fields, in some cases leading to wildly over-optimistic conclusions. It gives a fine-grained taxonomy of 8 leakage types and argues for methodological changes, including model info sheets. It supports our task-level dev/test split, which keeps prompt tuning from touching test tasks.

#### `chen2024chatgpt`
- Reference (IEEE): L. Chen, M. Zaharia, and J. Zou, "How is ChatGPT's behavior changing over time?" *Harvard Data Sci. Rev.*, vol. 6, no. 2, Mar. 2024, doi: 10.1162/99608f92.5317da47.
- DOI/URL: 10.1162/99608f92.5317da47
- Type: peer-reviewed (Harvard Data Science Review)
- Verified: Crossref, 2026-12-17; title, authors, volume and issue matched.
- Verification note: the HDSR landing page returned 403 to WebFetch. Crossref verified the metadata, and the summary is from the authors' arXiv version (arXiv:2307.09009).
- What it says (for us): Evaluates the March 2023 and June 2023 versions of GPT-3.5 and GPT-4 on seven tasks and finds that performance and behavior "can vary greatly over time". For example, GPT-4's accuracy at identifying primes fell from 84% to 51%. This is our citation for API drift. It matters because our models are unpinned (several are reached via OpenRouter across hosts), so we need to record call dates and endpoints.

#### `miller2024errorbars`
- Reference (IEEE): E. Miller, "Adding error bars to evals: A statistical approach to language model evaluations," arXiv:2411.00640, Nov. 2024.
- DOI/URL: https://arxiv.org/abs/2411.00640
- Type: preprint
- Verified: arXiv export API (2411.00640) and the arXiv HTML full text, 2026-12-17. The full text contains "Here we show how to use clustered standard errors ... to account for the dependence", notes that the cluster adjustment can be "far from trivial (up to 3X)", and gives a paired, clustered SE formula.
- What it says (for us): Treats LLM evals as experiments drawn from a super-population of questions. It recommends paired comparisons and clustered standard errors when items are dependent, as with questions grouped under shared contexts. This directly supports our task-clustered bootstrap, since decision points within a task are not independent.

#### `brodersen2010balanced`
- Reference (IEEE): K. H. Brodersen, C. S. Ong, K. E. Stephan, and J. M. Buhmann, "The balanced accuracy and its posterior distribution," in *Proc. 20th Int. Conf. Pattern Recognit. (ICPR)*, 2010, pp. 3121–3124, doi: 10.1109/ICPR.2010.764.
- DOI/URL: 10.1109/ICPR.2010.764
- Type: peer-reviewed (ICPR 2010)
- Verified: Crossref, 2026-12-17; title, authors and pages matched.
- Verification note: IEEE Xplore did not render for WebFetch, and Semantic Scholar elides the abstract. The content summary rests on the IEEE abstract as quoted in search results.
- What it says (for us): Argues that plain accuracy is misleading on imbalanced test sets and proposes balanced accuracy (the mean of the per-class accuracies), together with its posterior distribution. This is the citation for our primary metric on imbalanced binary decisions.

#### `schuirmann1987tost`
- Reference (IEEE): D. J. Schuirmann, "A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability," *J. Pharmacokinet. Biopharm.*, vol. 15, no. 6, pp. 657–680, Dec. 1987, doi: 10.1007/BF01068419.
- DOI/URL: 10.1007/BF01068419
- Type: peer-reviewed (J. Pharmacokinetics and Biopharmaceutics)
- Verified: Crossref, 2026-12-17; title, author, volume, issue and pages matched.
- What it says (for us): The original two one-sided tests (TOST) procedure for equivalence. It shows TOST is preferable to the "power approach" for concluding equivalence. This is the citation for our ±3-point equivalence tests.

#### `holm1979simple`
- Reference (IEEE): S. Holm, "A simple sequentially rejective multiple test procedure," *Scand. J. Statist.*, vol. 6, pp. 65–70, 1979.
- DOI/URL: https://www.jstor.org/stable/4615733 (no DOI); zbMATH Zbl 0402.62058, https://zbmath.org/3624650
- Type: peer-reviewed (Scandinavian Journal of Statistics)
- Verified: zbMATH Open API record for document 3624650, 2026-12-17: title, author "Holm, Sture", Scand. J. Stat. 6, 65–70 (1979), ISSN 0303-6898. JSTOR returned a bot challenge. zbMATH gives no issue number, so none is cited.
- What it says (for us): The Holm step-down procedure, which controls the family-wise error rate and is uniformly more powerful than Bonferroni. This is the citation for our correction over the 156 decision-model-vs-LLM comparisons.

#### `efron1979bootstrap`
- Reference (IEEE): B. Efron, "Bootstrap methods: Another look at the jackknife," *Ann. Statist.*, vol. 7, no. 1, pp. 1–26, Jan. 1979, doi: 10.1214/aos/1176344552.
- DOI/URL: 10.1214/aos/1176344552
- Type: peer-reviewed (Annals of Statistics)
- Verified: Crossref, 2026-12-17; title, author, volume, issue and pages matched.
- What it says (for us): Introduces the bootstrap, which resamples the observed data to estimate the sampling distribution of a statistic. It is the foundational citation for our (task-clustered) bootstrap CIs.

#### `gebru2021datasheets`
- Reference (IEEE): T. Gebru, J. Morgenstern, B. Vecchione, J. W. Vaughan, H. Wallach, H. Daumé III, and K. Crawford, "Datasheets for datasets," *Commun. ACM*, vol. 64, no. 12, pp. 86–92, Dec. 2021, doi: 10.1145/3458723.
- DOI/URL: 10.1145/3458723
- Type: peer-reviewed (CACM)
- Verified: Crossref, 2026-12-17; title, authors, volume, issue and pages matched.
- What it says (for us): Proposes that every dataset ship with a datasheet covering its motivation, composition, collection process, intended uses and maintenance. This is the template for documenting our derived decision-label benchmark (released under CC BY 4.0).

### Supplementary (8)

#### `bertinetto2021preregistration`
- Reference (IEEE): L. Bertinetto, J. F. Henriques, S. Albanie, M. Paganini, and G. Varol, "Preface," in *Proc. NeurIPS 2020 Workshop on Pre-registration in Machine Learning*, ser. Proc. Mach. Learn. Res., vol. 148, PMLR, Jul. 2021, p. i. [Online]. Available: https://proceedings.mlr.press/v148/bertinetto21a.html
- DOI/URL: https://proceedings.mlr.press/v148/bertinetto21a.html
- Type: peer-reviewed workshop proceedings (PMLR v148, preface)
- Verified: PMLR page above, 2026-12-17, HTTP 200; citation_title "Preface", the five authors, conference "NeurIPS 2020 Workshop on Pre-registration in Machine Learning", date 2021/07/08. The workshop pages (neurips.cc/virtual/2020/workshop/16158) describe papers that are reviewed on their protocol before results exist. A second edition is confirmed at PMLR v181 (Albanie et al., preface, 2022).
- What it says (for us): Documents the ML community's pilot of pre-registered, results-blind review. Under that model, papers are accepted on the strength of their experimental protocol before any results exist. This is precedent within ML for our pre-registered design.

#### `golchin2024timetravel`
- Reference (IEEE): S. Golchin and M. Surdeanu, "Time travel in LLMs: Tracing data contamination in large language models," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2024. [Online]. Available: https://openreview.net/forum?id=2Rwq6c3tvr
- DOI/URL: https://openreview.net/forum?id=2Rwq6c3tvr ; arXiv:2308.08493
- Type: peer-reviewed (ICLR 2024, spotlight)
- Verified: OpenReview API search, 2026-12-17 (forum 2Rwq6c3tvr, venue "ICLR 2024 spotlight"); arXiv export API (2308.08493), whose comment reads "Published at ICLR 2024 as a Spotlight paper".
- What it says (for us): Detects contamination by "guided instruction": the model is prompted with the dataset name, the partition and the first part of an instance, and the instance is flagged if the model completes the rest exactly or nearly. Results are then aggregated to the partition level. This is a black-box probe that could be applied to benchmark task text.

#### `deng2024investigating`
- Reference (IEEE): C. Deng, Y. Zhao, X. Tang, M. Gerstein, and A. Cohan, "Investigating data contamination in modern benchmarks for large language models," in *Proc. 2024 Conf. North Amer. Chapter Assoc. Comput. Linguistics: Human Lang. Technol. (Vol. 1: Long Papers)*, 2024, pp. 8706–8719, doi: 10.18653/v1/2024.naacl-long.482.
- DOI/URL: 10.18653/v1/2024.naacl-long.482
- Type: peer-reviewed (NAACL 2024)
- Verified: Crossref, 2026-12-17; title, authors and pages matched.
- What it says (for us): Proposes retrieval-based overlap detection and "Testset Slot Guessing" (TS-Guessing): mask a wrong multiple-choice option and ask the model to fill it in. On MMLU, ChatGPT and GPT-4 guessed the missing options with 52% and 57% exact match (ACL Anthology abstract). This is evidence that contamination of public benchmarks is plausible for closed models.

#### `pineau2021improving`
- Reference (IEEE): J. Pineau, P. Vincent-Lamarre, K. Sinha, V. Larivière, A. Beygelzimer, F. d'Alché-Buc, E. Fox, and H. Larochelle, "Improving reproducibility in machine learning research (A report from the NeurIPS 2019 reproducibility program)," *J. Mach. Learn. Res.*, vol. 22, no. 164, pp. 1–20, 2021.
- DOI/URL: https://jmlr.org/papers/v22/20-303.html
- Type: peer-reviewed (JMLR)
- Verified: JMLR page above, 2026-12-17, HTTP 200; citation_title, the authors and "22(164):1-20, 2021" matched.
- What it says (for us): Reports on the NeurIPS 2019 reproducibility program: a code-submission policy, a reproducibility challenge and the ML reproducibility checklist. It supports releasing code, the frozen configs and the evidence trail.

#### `biderman2024lessons`
- Reference (IEEE): S. Biderman, H. Schoelkopf, L. Sutawika, L. Gao, J. Tow, B. Abbasi, A. F. Aji, P. S. Ammanamanchi *et al.*, "Lessons from the trenches on reproducible evaluation of language models," arXiv:2405.14782, May 2024.
- DOI/URL: https://arxiv.org/abs/2405.14782
- Type: preprint
- Verified: arXiv export API (2405.14782, v3), 2026-12-17; title, authors and date matched. No journal-ref on arXiv.
- What it says (for us): Draws on three years of maintaining lm-eval-harness. It catalogues why LM evaluation is hard to reproduce, including sensitivity to the evaluation setup, unfair cross-method comparisons and missing transparency, and recommends sharing exact prompts and code and reporting uncertainty. This supports releasing our prompts and harness.

#### `agarwal2021precipice`
- Reference (IEEE): R. Agarwal, M. Schwarzer, P. S. Castro, A. Courville, and M. G. Bellemare, "Deep reinforcement learning at the edge of the statistical precipice," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 34, 2021, pp. 29304–29320.
- DOI/URL: https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html ; arXiv:2108.13264
- Type: peer-reviewed (NeurIPS 2021, Outstanding Paper)
- Verified: NeurIPS proceedings page, 2026-12-17, HTTP 200; citation_title, authors, volume 34 and pages 29304–29320 matched. arXiv export API (2108.13264).
- What it says (for us): Shows that point estimates from a few runs per task give unreliable conclusions. It recommends interval estimates via stratified bootstrap confidence intervals, plus robust aggregate metrics. This is precedent for reporting bootstrap CIs rather than bare point scores.

#### `dror2018hitchhiker`
- Reference (IEEE): R. Dror, G. Baumer, S. Shlomov, and R. Reichart, "The hitchhiker's guide to testing statistical significance in natural language processing," in *Proc. 56th Annu. Meeting Assoc. Comput. Linguistics (Vol. 1: Long Papers)*, 2018, pp. 1383–1392, doi: 10.18653/v1/P18-1128.
- DOI/URL: 10.18653/v1/P18-1128
- Type: peer-reviewed (ACL 2018)
- Verified: Crossref, 2026-12-17; title, authors and pages matched.
- What it says (for us): Surveys how significance testing is used in NLP papers and gives guidance on choosing tests, including bootstrap and permutation tests, given the metric and its assumptions. It supports our choice of a nonparametric, bootstrap-based inference.

#### `card2020power`
- Reference (IEEE): D. Card, P. Henderson, U. Khandelwal, R. Jia, K. Mahowald, and D. Jurafsky, "With little power comes great responsibility," in *Proc. 2020 Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, 2020, pp. 9263–9274, doi: 10.18653/v1/2020.emnlp-main.745.
- DOI/URL: 10.18653/v1/2020.emnlp-main.745
- Type: peer-reviewed (EMNLP 2020)
- Verified: Crossref, 2026-12-17; title, authors and pages matched.
- What it says (for us): Shows that many NLP comparisons are underpowered, so small reported gains are unreliable, and recommends power analysis. It supports reporting CIs and an equivalence (TOST) analysis, and not reading a non-significant difference as "no difference".
