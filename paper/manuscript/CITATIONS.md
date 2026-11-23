# Citation verification ledger

Written by `code/verify_citations.py`. Every entry of
`paper/manuscript/popets/references.bib` appears here with the record retrieved from its
publisher. A reference with a DOI was resolved against Crossref and its title, year and author
family names compared; a reference with only a URL had that page fetched and had to contain its
own title. The venue column reports what the publisher calls the venue and is not used as a
pass condition, because venue strings differ legitimately between a bibliography and a
publisher record.

This exists because the venue treats a hallucinated reference as grounds for desk rejection,
and an AI assistant drafted this paper. The check is mechanical so the property does not rest
on an assurance. Re-run it with `python3 code/verify_citations.py`, or check the bibliography
against this file alone with `--offline`.

Checked: 2026-11-23. References: 6.

| Key | Identifier | Retrieved title | Retrieved authors | Year | Venue |
|---|---|---|---|---|---|
| `wilson2016opp115` [^wilson2016opp115] | `10.18653/v1/P16-1126` | The Creation and Analysis of a Website Privacy Policy Corpus | Wilson; Schaub; Dara; Liu; Cherivirala; Giovanni Leon; Schaarup Andersen; Zimmeck; Sathyendra; Russell; B. Norton; Hovy; Reidenberg; Sadeh | 2016 | Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers) |
| `ravichander2019privacyqa` | `10.18653/v1/D19-1500` | Question Answering for Privacy Policies: Combining Computational and Legal Perspectives | Ravichander; Black; Wilson; Norton; Sadeh | 2019 | Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP) |
| `harkous2018polisis` | `https://www.usenix.org/conference/usenixsecurity18/presentation/harkous` | Polisis: Automated Analysis and Presentation of Privacy Policies Using Deep Learning | Harkous; Fawaz; Lebret; Schaub; Shin; Aberer | 2018 | 27th USENIX Security Symposium (USENIX Security 18) |
| `chi2023plue` | `10.18653/v1/2023.acl-short.31` | PLUE: Language Understanding Evaluation Benchmark for Privacy Policies in English | Chi; Ahmad; Tian; Chang | 2023 | Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 2: Short Papers) |
| `cory2026gdpr` | `10.56553/popets-2026-0026` | Word-level Annotation of GDPR Transparency Compliance in Privacy Policies using Large Language Models | Cory; Rieder; Krämer; Raschke; Herbke; Küpper | 2026 | Proceedings on Privacy Enhancing Technologies |
| `fawcett2006roc` | `10.1016/j.patrec.2005.10.010` | An introduction to ROC analysis | Fawcett | 2006 | Pattern Recognition Letters |

## Acknowledged discrepancies in publisher records

[^wilson2016opp115]: authors: Crossref splits Thomas B. Norton as given 'Thomas', family 'B. Norton'. The bibliography follows the published paper, which lists the family name as Norton.
