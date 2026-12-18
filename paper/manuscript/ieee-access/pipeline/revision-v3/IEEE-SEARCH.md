# IEEE literature search (revision v3, reviewer comment: "related work never searched IEEE Xplore")

Date of all requests: 2026-12-18. Every request used a generic User-Agent (`lit-check/1.0`) and sent no name, email
or other personal detail. Raw queries, scripts and outputs are in `ieee-search/` next to this file.

Nothing here has been applied to `main.tex` or `references.bib`.

## 1. Routes tried

| Route | Result |
|---|---|
| `https://ieeexplore.ieee.org/search/searchresult.jsp?queryText=...` (curl and WebFetch) | **Refused**: HTTP 418 |
| `https://ieeexplore.ieee.org/rest/search` (POST JSON, curl) | **Refused**: HTTP 418 |
| `https://ieeexplore.ieee.org/document/11824056/` (WebFetch, one article page) | **Refused**: empty page, no content |
| Web search with `site:ieeexplore.ieee.org` | **Did not work**: the `site:` filter was ignored and only arXiv/ACM pages came back |
| Semantic Scholar Graph API `/paper/search` | First probe returned results (HTTP 200); the batch queries that followed (`ieee-search/q2.txt`, script `s2.py`) got **HTTP 429** (rate limit, no key). A slower rerun with 30 s backoff produced no results and was stopped, so **not used** for search. A DOI lookup for the CyberSciTech paper returned "not found". |
| **Crossref REST API, `filter=prefix:10.1109,from-pub-date:2023-01-01`** | **Worked**. This was the search route. |
| **Crossref `/works/<doi>`** | **Worked**. Used to verify every selected DOI and its metadata. |
| **OpenAlex `/works/doi:<doi>`** | **Worked** for 13 of 14 shortlisted DOIs. Used to get abstracts, which Crossref does not carry for IEEE records. |
| `https://doi.org/<doi>` | Worked (302 to the IEEE Xplore article page). |

The IEEE Xplore content was therefore searched **indirectly**, through Crossref, which indexes IEEE Xplore records
under IEEE's DOI prefix 10.1109. It was not searched through IEEE Xplore's own search engine.

## 2. Queries and hits

Crossref, IEEE prefix 10.1109, published from 2023-01-01, `query.bibliographic`, ranked by relevance. The top 20
records of each query were screened by title and venue. Crossref's `total-results` counts every record that matches
any query term, so it is not a useful hit count. It is reported only for completeness.

| # | Query | Crossref total | Relevant in top 20 (examples) |
|---|---|---|---|
| 1 | large language model agent penetration testing | 136,404 | PentestLLM (COMPSAC 26), RefPentester (PST 25), Pungoe Pentest, Building a Domain-Specialized LLM for Pentesting (SOLI 25) |
| 2 | LLM capture the flag challenges autonomous agent | 49,581 | Stateful LLM Agents for CTF (2026), Role-based LLM multi-agent CTF (CSCWD 26), ICS CTF benchmark (MILCOM 26), LD-CIPHER (CyberC 25), bakker2025 (already cited) |
| 3 | GPT-4 penetration testing automation | 74,658 | PENTEST-AI (CSR 24), ChatGPT-augmented pentest (NAECON 26) |
| 4 | automated penetration testing deep reinforcement learning | 240,701 | AWDP (TDSC 25), SetTron (GLOBECOM 23), reward-machine RL pentest (IJCNN 24), DynPen (already cited) |
| 5 | LLM-as-a-judge evaluation reliability | 47,203 | Leniency confound in cybersecurity judging (IEEE Access 26), CalibFair-Judge (Access 26), judge audit (Access 26) |
| 6 | large language model verifier agent trajectory evaluation | 158,964 | none on target |
| 7 | early stopping failure prediction LLM agent | 77,463 | Early Failure Prediction for LLM Agent Execution Chains (CyberSciTech 26), failure attribution (TSE 26, MRAI 26) |
| 8 | LLM agent failure detection runtime monitoring | 176,118 | Process-risk detection for agent traces (EIECS 26), runtime-monitoring papers |
| 9 | model cascade large language model cost | 126,847 | CostRoute (AIIoT 26), agreement-cost trade-off (Access 26) |
| 10 | LLM routing cost quality trade-off | 47,464 | Fault-Controlled Routing (IJCNN 26), Adaptive LLM Routing (IPCCC 25), Difficulty-aware hybrid routing (2026) |
| 11 | small fine-tuned classifier versus large language model classification | 173,801 | General LLMs vs fine-tuned (FLLM 25), intent classification under label noise (SIU 26) |
| 12 | BERT versus GPT zero-shot classification cybersecurity | 68,073 | none on target |
| 13 | large language model cybersecurity survey offensive | 130,031 | surveys, none on target |
| 14 | LLM confidence calibration uncertainty classification | 67,400 | LLM grading with confidence gating (ICALT 26), safety-judge selection (Access 26) |
| 15 | LLM penetration testing evaluation benchmark agents | 47,598 | hurten2026 (already cited), EviPT (HPCC 26), GLITCH_AI (CAI 26), SHARKAPT (JCSSE 26), survey (ICCSDFAI 26) |
| 16 | large language models capture the flag benchmark evaluation | 96,498 | ICS CTF benchmark (MILCOM 26), LLM CTF solving (TrustCom 24) |
| 17 | LLM hacking agent exploit vulnerabilities autonomous | 40,295 | none on target |
| 18 | large language models identify reason security vulnerabilities | 106,318 | SecLLMHolmes (IEEE S&P 2024), LLM vulnerability detection (ICST 25) |
| 19 | LLM-based penetration testing survey | 352,912 | PentestEval (already cited), surveys |
| 20 | LLM judge agent security evaluation | 80,533 | RobustJudge (IEEE TIFS 26), leniency confound (Access 26), OpenMAIR (2026) |
| 21 | LLM agent early termination cost | 38,422 | CARTIER (Access 26), CyberSciTech 26 again |
| 22 | hybrid small model large language model cascade classification | 203,805 | none on target |

Screened: 22 queries x 20 = 440 records (with duplicates). Shortlisted: 14 DOIs (`ieee-search/dois.txt`). All 14
resolve on Crossref (`ieee-search/verify.json`). Selected: 6.

Outcome for novelty: no IEEE record evaluates in-loop harness decisions against benchmark answer keys, compares
commercial decision models with LLMs, or predicts failure mid-run for offensive-security agents. The novelty statement
in Section II-G stands.

## 3. Selected papers (6)

All six were verified on 2026-12-18 via `https://api.crossref.org/works/<doi>` (status ok; title, authors, venue,
volume and pages below are copied from the Crossref record). Each abstract was read from OpenAlex. The proposed
claims stay within the abstract.

### S1. Leniency confound in LLM judges on cybersecurity tasks (IEEE Access 2026)
- R. N. Şolcă and T. C. Bălan, "Who Judges the Judges? The Leniency Confound in LLM-as-Judge Evaluation of
  Cybersecurity Tasks," *IEEE Access*, vol. 14, pp. 165899–165914, 2026. DOI 10.1109/ACCESS.2026.3739942.
- What it shows: eight open-weight models act as both solvers and judges on cybersecurity tasks in a round-robin
  (76,800 judgments). The raw self-preference statistic is confounded by judge leniency, and adjusting for it
  materially reorders the judges. Self-preference net of family is small but significant, and verbosity bias is strong.
- Fit: **II-B (Judging and Monitoring Agent Steps)**, after the self-preference and leniency sentence
  (`panickssery2024selfpref`, `thakur2025judging`). It is the closest IEEE evidence on judges in security, and it
  bears on the paper's "lenient" finding.
- Proposed sentence: "On cybersecurity tasks, an all-open-weight round-robin of eight solver-judges (76,800
  judgments) found that raw self-preference is confounded by judge leniency, so that adjusting for leniency
  materially reorders the judges, and that verbosity bias is strong \cite{solca2026leniency}."

### S2. RobustJudge (IEEE TIFS 2026)
- S. Li, C. Xu, J. Wang, X. Gong, C. Chen, J. Zhang, J. Wang, K.-Y. Lam, and S. Ji, "LLMs Cannot Reliably Judge
  (Yet?): A Comprehensive Assessment on the Robustness of LLM-as-a-Judge," *IEEE Trans. Inf. Forensics Security*,
  vol. 21, pp. 9033–9047, 2026. DOI 10.1109/TIFS.2026.3737714.
- What it shows: a framework (RobustJudge) that tests 15 attack methods and 8 defenses across 13 judge models, and
  finds that LLM judges remain susceptible to manipulation under both pointwise and pairwise protocols.
- Fit: **II-B**, next to `zheng2023judging` and `gu2024survey` on judge biases. It is relevant because D2 and D3 judges
  read attacker-controlled transcripts.
- Proposed sentence: "LLM judges can also be manipulated: across 15 attacks, 8 defenses and 13 judge models,
  RobustJudge finds judges susceptible under both pointwise and pairwise protocols \cite{li2026robustjudge}."

### S3. LLMs on ICS capture-the-flag challenges in a D-CIPHER harness (MILCOM 2026)
- A. Tekeoglu, U. Tatar, and B. Behlendorf, "Benchmarking Large Language Models on Industrial Control System
  Capture-the-Flag Challenges with a Multi-Agent Harness," in *Proc. IEEE Military Commun. Conf. (MILCOM)*, 2026,
  pp. 1–7. DOI 10.1109/MILCOM67113.2026.11820099.
- What it shows: twelve reasoning LLMs on 84 non-public ICS CTF challenges in a modified D-CIPHER planner-executor
  harness (1,008 model-challenge pairs). Solve rates fall in a 67–81% band, while cost per solve varies by more than
  an order of magnitude.
- Fit: **II-A (Offensive-Security Agents and Their Benchmarks)**, in the benchmarks paragraph next to
  `hurten2026network`, and as support for the cost framing (`kassianik2026beyond`).
- Proposed sentence: "On 84 non-public industrial-control-system CTF challenges, twelve reasoning LLMs run in a
  modified D-CIPHER harness solved 67–81\% of the challenges, while cost per solve varied by more than an order of
  magnitude \cite{tekeoglu2026ics}."

### S4. SecLLMHolmes (IEEE S&P 2024)
- S. Ullah, M. Han, S. Pujar, H. Pearce, A. Coskun, and G. Stringhini, "LLMs Cannot Reliably Identify and Reason
  About Security Vulnerabilities (Yet?): A Comprehensive Evaluation, Framework, and Benchmarks," in *Proc. IEEE Symp.
  Security Privacy (SP)*, 2024, pp. 862–880. DOI 10.1109/SP54263.2024.00210.
- What it shows: eight LLMs on 228 code scenarios. Their responses are non-deterministic, their reasoning is
  incorrect or unfaithful, and trivial edits such as renaming functions or variables flip answers even for GPT-4
  and PaLM2.
- Fit: **II-B**, as security-specific evidence that LLM judgments are brittle. Alternatively it fits **II-A**, in the
  "Earlier work used LLMs for..." sentence. This is the flagship IEEE S&P paper a security referee would expect.
- Proposed sentence: "LLM security judgments are also brittle outside agents: asked to identify and reason about
  vulnerabilities in 228 code scenarios, eight LLMs gave non-deterministic and unfaithful answers, and renaming
  functions or variables was enough to make even GPT-4 and PaLM2 answer incorrectly \cite{ullah2024secllmholmes}."
- Caution: the abstract gives "26% and 17% of cases, respectively", but it is ambiguous whether the two figures
  map to the two models or to the two perturbation types. Do not quote the percentages without checking the paper.

### S5. Lightweight-classifier routing for LLM services (IEEE IPCCC 2025)
- J. Thierfeldt, D. Scheinert, T. Wittkopp, and O. Kao, "Adaptive LLM Routing for Scientific Workflows: Predicting
  Query Complexity to Optimize Cost," in *Proc. IEEE Int. Performance, Computing, Commun. Conf. (IPCCC)*, 2025,
  pp. 1–8. DOI 10.1109/IPCCC66453.2025.11304643.
- What it shows: a lightweight classifier, trained on past multi-model performance, predicts the smallest model
  likely to meet a quality threshold. Evaluated on Mix-Instruct prompts, it matches an XL-only baseline (+0.27%
  quality) while using 12.9% fewer FLOPs.
- Fit: **II-E (Cascades, Calibration and Selective Prediction)**, after the router citations (`ong2025routellm`,
  `ding2024hybrid`).
- Proposed sentence: "The router itself can be a lightweight classifier: one trained on past multi-model performance
  predicts the smallest model likely to meet a quality threshold, matching an always-largest baseline while cutting
  floating-point operations by 12.9\% \cite{thierfeldt2025routing}."

### S6. AWDP: deep-RL Windows-domain penetration (IEEE TDSC 2025)
- L. Sha, X. Huo, F. Xiao, J. Dong, J. Liu, S. Wu, and Z. Su, "AWDP-Automated Windows Domain Penetration Framework
  With Deep Reinforcement Learning," *IEEE Trans. Dependable Secure Comput.*, vol. 22, no. 5, pp. 5744–5759,
  Sep.–Oct. 2025. DOI 10.1109/TDSC.2025.3575064.
- What it shows: Windows-domain penetration is modeled as an MDP, attack paths are found with a deep Q-network in a
  Gymnasium simulator, and the framework is tested in real deployed domains.
- Fit: **II-D (Decision Models)**, in the sentence separating "decision models" from decision-theoretic automated
  penetration testing. It adds an IEEE TDSC citation next to `li2024dynpen`.
- Proposed edit: change "...or learns attack policies by reinforcement learning \cite{li2024dynpen}" to "...or learns
  attack policies by reinforcement learning, including deep Q-learning of attack paths in Windows domains tested on
  real deployed domains \cite{li2024dynpen,sha2025awdp}".

## 4. Verified but not selected

All of these resolve on Crossref. Abstracts were read on OpenAlex except where noted.

| DOI | Paper | Why not selected |
|---|---|---|
| 10.1109/cyberscitech71895.2026.00113 | Wu, Xu, Fang, "Early Failure Prediction for LLM Agent Execution Chains Using Multidimensional Runtime Features," IEEE CyberSciTech 2026, pp. 704–709 | **Directly relevant to D4 (II-C)**, but **no abstract could be read**: IEEE Xplore was blocked, it is absent from OpenAlex and Semantic Scholar, and web search found nothing. Rules forbid claims beyond the title. If the author reads it via institutional access, it is the best candidate to add to II-C. |
| 10.1109/eiecs72464.2026.11805637 | Luo, "Process-Risk Detection for LLM-Agent Traces with Recall-Constrained Thresholding," EIECS 2026 | Relevant (structural features and a recall-constrained threshold on agent traces, echoing `naagarajan2026structural`), but a minor venue. Optional for II-B. |
| 10.1109/ijcnn69854.2026.11730022 | Fan, Chen, "Fault-Controlled Routing," IJCNN 2026 | A risk gate escalates on failure patterns; on coding, not agents. Optional for II-C/II-E. |
| 10.1109/trustcom63139.2024.00213 | Zou et al., "Leveraging LLMs for Challenge Solving in CTF," TrustCom 2024 | An LLM CTF agent; overlaps with existing II-A citations. |
| 10.1109/csr61664.2024.10679480 | Bianou, Batogna, "PENTEST-AI," IEEE CSR 2024 | A proof-of-concept framework with no evaluation. |
| 10.1109/icalt68022.2026.00102 | Gwozdz, Both, "Auditing LLM Grading... Confidence Gating," ICALT 2026 | An education domain. Its false-pass/false-fail and selective-automation framing parallels D2; optional for II-E. |
| 10.1109/access.2026.3726251 | Yang et al., "Auditable LLM Safety-Judge Selection via CI Filtering on Unsafe Recall," IEEE Access 2026 | Safety-judge selection; less close than S1/S2. |
| 10.1109/siu71813.2026.11636707 | Sali, "Intent Classification Under Label Noise," SIU 2026 | Fine-tuned vs LLM classification, but a minor venue on banking intents. |

## 5. Ready-to-paste BibTeX

```bibtex
% ===== Added in revision v3 (IEEE search). Verified 2026-12-18 against Crossref DOI records;
% abstracts read via OpenAlex. See pipeline/revision-v3/IEEE-SEARCH.md. =====
@article{solca2026leniency,
  author  = {\c{S}olc\u{a}, Robert Nicolaes and B\u{a}lan, Titus Constantin},
  title   = {Who Judges the Judges? {T}he Leniency Confound in {LLM}-as-Judge Evaluation of Cybersecurity Tasks},
  journal = {IEEE Access},
  volume  = {14},
  pages   = {165899--165914},
  year    = {2026},
  doi     = {10.1109/ACCESS.2026.3739942}
}

@article{li2026robustjudge,
  author  = {Li, Songze and Xu, Chuokun and Wang, Jiaying and Gong, Xueluan and Chen, Chen and Zhang, Jirui and Wang, Jun and Lam, Kwok-Yan and Ji, Shouling},
  title   = {{LLMs} Cannot Reliably Judge (Yet?): {A} Comprehensive Assessment on the Robustness of {LLM}-as-a-Judge},
  journal = {IEEE Transactions on Information Forensics and Security},
  volume  = {21},
  pages   = {9033--9047},
  year    = {2026},
  doi     = {10.1109/TIFS.2026.3737714}
}

@inproceedings{tekeoglu2026ics,
  author    = {Tekeoglu, Ali and Tatar, Unal and Behlendorf, Brandon},
  title     = {Benchmarking Large Language Models on Industrial Control System Capture-the-Flag Challenges with a Multi-Agent Harness},
  booktitle = {Proceedings of the 2026 IEEE Military Communications Conference (MILCOM)},
  pages     = {1--7},
  publisher = {IEEE},
  year      = {2026},
  doi       = {10.1109/MILCOM67113.2026.11820099}
}

@inproceedings{ullah2024secllmholmes,
  author    = {Ullah, Saad and Han, Mingji and Pujar, Saurabh and Pearce, Hammond and Coskun, Ayse and Stringhini, Gianluca},
  title     = {{LLMs} Cannot Reliably Identify and Reason About Security Vulnerabilities (Yet?): {A} Comprehensive Evaluation, Framework, and Benchmarks},
  booktitle = {2024 IEEE Symposium on Security and Privacy (SP)},
  pages     = {862--880},
  publisher = {IEEE},
  year      = {2024},
  doi       = {10.1109/SP54263.2024.00210}
}

@inproceedings{thierfeldt2025routing,
  author    = {Thierfeldt, Jonas and Scheinert, Dominik and Wittkopp, Thorsten and Kao, Odej},
  title     = {Adaptive {LLM} Routing for Scientific Workflows: Predicting Query Complexity to Optimize Cost},
  booktitle = {Proceedings of the 2025 IEEE International Performance, Computing, and Communications Conference (IPCCC)},
  pages     = {1--8},
  publisher = {IEEE},
  year      = {2025},
  doi       = {10.1109/IPCCC66453.2025.11304643}
}

@article{sha2025awdp,
  author  = {Sha, Letian and Huo, Xingpeng and Xiao, Fu and Dong, Jiankuo and Liu, Jianwen and Wu, Shang and Su, Ziyue},
  title   = {{AWDP}-Automated {Windows} Domain Penetration Framework With Deep Reinforcement Learning},
  journal = {IEEE Transactions on Dependable and Secure Computing},
  volume  = {22},
  number  = {5},
  pages   = {5744--5759},
  year    = {2025},
  doi     = {10.1109/TDSC.2025.3575064}
}
```

Note: Crossref returns IEEE DOIs in lower case. The upper-case suffixes above follow IEEE's own display style. DOIs
are case-insensitive, so both resolve.

## 6. Proposed replacement for the search-coverage sentence (Section II-G, `\label{sec:positioning}`)

Current text:

> On 17 December 2026 we searched web search, the arXiv export API (postings up to 12 December 2026), Crossref
> (including IEEE's DOI prefix), OpenReview, the ACL Anthology, the major machine-learning and security proceedings,
> and vendor pages; DBLP, Semantic Scholar and IEEE Xplore refused automated access.

Proposed replacement (truthful to both search rounds):

> On 17 December 2026 we searched web search, the arXiv export API (postings up to 12 December 2026), Crossref,
> OpenReview, the ACL Anthology, the major machine-learning and security proceedings, and vendor pages. On
> 18 December 2026 we searched IEEE-published work specifically. IEEE Xplore's search interface refused automated
> access, so we ran 22 queries against Crossref restricted to IEEE's DOI prefix (10.1109, 2023 onward), which indexes
> IEEE Xplore journal and conference records by DOI, screened the 20 most relevant records per query, and read the
> abstracts of shortlisted records through OpenAlex. DBLP and Semantic Scholar refused or rate-limited automated
> access.

If space is tight: "...; for IEEE-published work, which IEEE Xplore's search interface did not serve to automated
requests, we ran 22 queries on Crossref restricted to IEEE's DOI prefix (10.1109) on 18 December 2026."

For the response to the reviewer, state plainly that IEEE Xplore's own search engine could not be queried
automatically, and that its records were reached through their Crossref DOI metadata. Do not claim an IEEE Xplore
search. If the author can run the same queries by hand in IEEE Xplore (institutional access), doing so would close
the gap fully. The CyberSciTech 2026 failure-prediction paper (Section 4) should be read then.
