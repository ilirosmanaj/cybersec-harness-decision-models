# Citation verification ledger

Written by `code/verify_citations.py`. Every entry of
`paper/manuscript/popets/references.bib` appears here with the record retrieved from its
publisher. A reference with a DOI was resolved against Crossref and its title, year and author
family names compared; a reference with only a URL had that page fetched and had to contain its
own title. The venue column reports what the publisher calls the venue and is not used as a
pass condition, because venue strings differ legitimately between a bibliography and a
publisher record. The registry column says which record answered: Crossref for a published
DOI, DataCite for a preprint DOI such as arXiv's, or a direct page fetch for a reference whose
venue mints no DOI at all. A DataCite record reports the year the preprint was posted, which
is legitimately earlier than the year of the venue a bibliography cites, so for those entries
the year is reported but is not a pass condition; the title and the author names still are.

This exists because the venue treats a hallucinated reference as grounds for desk rejection,
and an AI assistant drafted this paper. The check is mechanical so the property does not rest
on an assurance. Re-run it with `python3 code/verify_citations.py`, or check the bibliography
against this file alone with `--offline`.

Checked: 2026-11-23. References: 39.

| Key | Identifier | Registry | Retrieved title | Retrieved authors | Year | Venue |
|---|---|---|---|---|---|---|
| `wilson2016opp115` [^wilson2016opp115] | `10.18653/v1/P16-1126` | Crossref | The Creation and Analysis of a Website Privacy Policy Corpus | Wilson; Schaub; Dara; Liu; Cherivirala; Giovanni Leon; Schaarup Andersen; Zimmeck; Sathyendra; Russell; B. Norton; Hovy; Reidenberg; Sadeh | 2016 | Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers) |
| `ravichander2019privacyqa` | `10.18653/v1/D19-1500` | Crossref | Question Answering for Privacy Policies: Combining Computational and Legal Perspectives | Ravichander; Black; Wilson; Norton; Sadeh | 2019 | Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP) |
| `harkous2018polisis` | `https://www.usenix.org/conference/usenixsecurity18/presentation/harkous` | page fetch | Polisis: Automated Analysis and Presentation of Privacy Policies Using Deep Learning | Harkous; Fawaz; Lebret; Schaub; Shin; Aberer | 2018 | 27th USENIX Security Symposium (USENIX Security 18) |
| `cui2023poligraph` | `https://www.usenix.org/conference/usenixsecurity23/presentation/cui` | page fetch | {PoliGraph}: Automated Privacy Policy Analysis using Knowledge Graphs | Cui; Trimananda; Markopoulou; Jordan | 2023 | 32nd USENIX Security Symposium (USENIX Security 23) |
| `zimmeck2019maps` [^zimmeck2019maps] | `10.2478/popets-2019-0037` | Crossref | MAPS: Scaling Privacy Compliance Analysis to a Million Apps | Zimmeck; Story; Smullen; Ravichander; Wang; Reidenberg; Cameron Russell; Sadeh | 2019 | Proceedings on Privacy Enhancing Technologies |
| `zimmeck2017automated` | `10.14722/ndss.2017.23034` | Crossref | Automated Analysis of Privacy Requirements for Mobile Apps | Zimmeck; Wang; Zou; Iyengar; Liu; Schaub; Wilson; Sadeh; Bellovin; Reidenberg | 2017 | Proceedings 2017 Network and Distributed System Security Symposium |
| `sathyendra2017choices` [^sathyendra2017choices] | `10.18653/v1/d17-1294` | Crossref | Identifying the Provision of Choices in Privacy Policy Text | Mysore Sathyendra; Wilson; Schaub; Zimmeck; Sadeh | 2017 | Proceedings of the 2017 Conference on Empirical Methods in Natural Language Processing |
| `amos2021overtime` | `10.1145/3442381.3450048` | Crossref | Privacy Policies over Time: Curation and Analysis of a Million-Document Dataset | Amos; Acar; Lucherini; Kshirsagar; Narayanan; Mayer | 2021 | Proceedings of the Web Conference 2021 |
| `bui2021extraction` | `10.2478/popets-2021-0019` | Crossref | Automated Extraction and Presentation of Data Practices in Privacy Policies | Bui; Shin; Choi; Shin | 2021 | Proceedings on Privacy Enhancing Technologies |
| `schaub2014crowdsourcing` | `10.1609/hcomp.v2i1.13190` | Crossref | Crowdsourcing the Extraction of Data Practices from Privacy Policies | Schaub; Breaux; Sadeh | 2014 | Proceedings of the AAAI Conference on Human Computation and Crowdsourcing |
| `srinath2021privaseer` | `10.1007/978-3-030-74296-6_22` | Crossref | PrivaSeer: A Privacy Policy Search Engine | Srinath; Sundareswara; Giles; Wilson | 2021 | Lecture Notes in Computer Science |
| `story2018whichapps` | `10.1007/978-3-030-02547-2_1` | Crossref | Which Apps Have Privacy Policies? | Story; Zimmeck; Sadeh | 2018 | Lecture Notes in Computer Science |
| `chi2023plue` | `10.18653/v1/2023.acl-short.31` | Crossref | PLUE: Language Understanding Evaluation Benchmark for Privacy Policies in English | Chi; Ahmad; Tian; Chang | 2023 | Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 2: Short Papers) |
| `cory2026gdpr` | `10.56553/popets-2026-0026` | Crossref | Word-level Annotation of GDPR Transparency Compliance in Privacy Policies using Large Language Models | Cory; Rieder; Krämer; Raschke; Herbke; Küpper | 2026 | Proceedings on Privacy Enhancing Technologies |
| `ahmad2021intent` | `10.18653/v1/2021.acl-long.340` | Crossref | Intent Classification and Slot Filling for Privacy Policies | Ahmad; Chi; Le; Norton; Tian; Chang | 2021 | Proceedings of the 59th Annual Meeting of the Association for Computational Linguistics and the 11th International Joint Conference on Natural Language Processing (Volume 1: Long Papers) |
| `nejad2020baseline` | `10.1007/978-3-030-58201-2_25` | Crossref | Establishing a Strong Baseline for Privacy Policy Classification | Mousavi Nejad; Jabat; Nedelchev; Scerri; Graux | 2020 | IFIP Advances in Information and Communication Technology |
| `rodriguez2024llmpolicy` | `10.1007/s00607-024-01331-9` | Crossref | Large language models: a new approach for privacy policy analysis at scale | Rodriguez; Yang; Del Alamo; Sadeh | 2024 | Computing |
| `brier1950verification` | `10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2` | Crossref | VERIFICATION OF FORECASTS EXPRESSED IN TERMS OF PROBABILITY | BRIER | 1950 | Monthly Weather Review |
| `naeini2015binning` | `10.1609/aaai.v29i1.9602` | Crossref | Obtaining Well Calibrated Probabilities Using Bayesian Binning | Pakdaman Naeini; Cooper; Hauskrecht | 2015 | Proceedings of the AAAI Conference on Artificial Intelligence |
| `niculescumizil2005probabilities` | `10.1145/1102351.1102430` | Crossref | Predicting good probabilities with supervised learning | Niculescu-Mizil; Caruana | 2005 | Proceedings of the 22nd international conference on Machine learning - ICML '05 |
| `guo2017calibration` | `10.48550/arXiv.1706.04599` | DataCite | On Calibration of Modern Neural Networks | Guo; Pleiss; Sun; Weinberger | 2017 | arXiv |
| `desai2020calibration` | `10.18653/v1/2020.emnlp-main.21` | Crossref | Calibration of Pre-trained Transformers | Desai; Durrett | 2020 | Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP) |
| `geifman2017selective` | `10.48550/arXiv.1705.08500` | DataCite | Selective Classification for Deep Neural Networks | Geifman; El-Yaniv | 2017 | arXiv |
| `kadavath2022know` | `10.48550/arXiv.2207.05221` | DataCite | Language Models (Mostly) Know What They Know | Kadavath; Conerly; Askell; Henighan; Drain; Perez; Schiefer; Hatfield-Dodds; DasSarma; Tran-Johnson; Johnston; El-Showk; Jones; Elhage; Hume; Chen; Bai; Bowman; Fort; Ganguli; Hernandez; Jacobson; Kernion; Kravec; Lovitt; Ndousse; Olsson; Ringer; Amodei; Brown; Clark; Joseph; Mann; McCandlish; Olah; Kaplan | 2022 | arXiv |
| `fawcett2006roc` | `10.1016/j.patrec.2005.10.010` | Crossref | An introduction to ROC analysis | Fawcett | 2006 | Pattern Recognition Letters |
| `davis2006prroc` | `10.1145/1143844.1143874` | Crossref | The relationship between Precision-Recall and ROC curves | Davis; Goadrich | 2006 | Proceedings of the 23rd international conference on Machine learning - ICML '06 |
| `saito2015precisionrecall` | `10.1371/journal.pone.0118432` | Crossref | The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets | Saito; Rehmsmeier | 2015 | PLOS ONE |
| `provost2001robust` | `10.1023/a:1007601015854` | Crossref | Robust Classification for Imprecise Environments | Provost; Fawcett | 2001 | Machine Learning |
| `saerens2002adjusting` | `10.1162/089976602753284446` | Crossref | Adjusting the Outputs of a Classifier to New a Priori Probabilities: A Simple Procedure | Saerens; Latinne; Decaestecker | 2002 | Neural Computation |
| `morenotorres2012shift` | `10.1016/j.patcog.2011.06.019` | Crossref | A unifying view on dataset shift in classification | Moreno-Torres; Raeder; Alaiz-Rodríguez; Chawla; Herrera | 2012 | Pattern Recognition |
| `field2007bootstrapping` | `10.1111/j.1467-9868.2007.00593.x` | Crossref | Bootstrapping Clustered Data | Field; Welsh | 2007 | Journal of the Royal Statistical Society Series B: Statistical Methodology |
| `chen2024changing` | `10.1162/99608f92.5317da47` | Crossref | How Is ChatGPT’s Behavior Changing Over Time? | Chen; Zaharia; Zou | 2024 | Harvard Data Science Review |
| `ouyang2025nondeterminism` | `10.1145/3697010` | Crossref | An Empirical Study of the Non-Determinism of ChatGPT in Code Generation | Ouyang; Zhang; Harman; Wang | 2025 | ACM Transactions on Software Engineering and Methodology |
| `pezeshkpour2024order` | `10.18653/v1/2024.findings-naacl.130` | Crossref | Large Language Models Sensitivity to The Order of Options in Multiple-Choice Questions | Pezeshkpour; Hruschka | 2024 | Findings of the Association for Computational Linguistics: NAACL 2024 |
| `zheng2024robust` | `10.48550/arXiv.2309.03882` | DataCite | Large Language Models Are Not Robust Multiple Choice Selectors | Zheng; Zhou; Meng; Zhou; Huang | 2023 | arXiv |
| `sclar2024formatspread` | `10.48550/arXiv.2310.11324` | DataCite | Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting | Sclar; Choi; Tsvetkov; Suhr | 2023 | arXiv |
| `wang2024fair` | `10.48550/arXiv.2305.17926` | DataCite | Large Language Models are not Fair Evaluators | Wang; Li; Chen; Cai; Zhu; Lin; Cao; Liu; Liu; Sui | 2023 | arXiv |
| `bommasani2023helm` | `10.1111/nyas.15007` | Crossref | Holistic Evaluation of Language Models | Bommasani; Liang; Lee | 2023 | Annals of the New York Academy of Sciences |
| `burnell2023rethink` | `10.1126/science.adf6369` | Crossref | Rethink reporting of evaluation results in AI | Burnell; Schellaert; Burden; Ullman; Martinez-Plumed; Tenenbaum; Rutar; Cheke; Sohl-Dickstein; Mitchell; Kiela; Shanahan; Voorhees; Cohn; Leibo; Hernandez-Orallo | 2023 | Science |

## Acknowledged discrepancies in publisher records

[^wilson2016opp115]: authors: Crossref splits Thomas B. Norton as given 'Thomas', family 'B. Norton'. The bibliography follows the published paper, which lists the family name as Norton.
[^zimmeck2019maps]: authors: Crossref splits N. Cameron Russell as given 'N.', family 'Cameron Russell'. The bibliography follows the published paper, and the same author appears as family 'Russell' in this publisher's own record for wilson2016opp115.
[^sathyendra2017choices]: authors: Crossref gives family 'Mysore Sathyendra' here and family 'Sathyendra' for the same author in wilson2016opp115. The bibliography follows the published paper.
