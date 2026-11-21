# External experiment on evidence relevance

Frozen on November 20, 2026 before any requests on these cases. The estimand is agreement between a decision service and a majority of the available expert ratings about whether a specific policy sentence provides information relevant to a user question. The original harness study concerns completion evidence. This external experiment measures one related documentary skill.

Use the unmodified PrivacyQA public test TSV at Git revision 5178ff3eaf61cbdaea03d85ff23b676b3fea451f. Use the six individual vote columns and ignore missing votes. Require at least two substantive votes and a strict majority. Normalize case and whitespace only for duplicate detection. Drop duplicate groups with conflicting or unresolved verdicts. For concordant duplicates use the lexically first sentence ID. Preserve the original wording of the retained question and sentence, trimming exterior whitespace. [Authors' data](https://github.com/AbhilashaRavichander/PrivacyQA_EMNLP/tree/5178ff3eaf61cbdaea03d85ff23b676b3fea451f) · [Ravichander et al., EMNLP-IJCNLP 2019](https://aclanthology.org/D19-1500/)

Select 256 relevant and 256 irrelevant pairs in ascending SHA-256 order of the fixed salt plus the input hash within reference class. This gives both classes enough observations to measure missed evidence and false positives. Preserve the natural eligible class counts for a secondary prevalence-weighted estimate. No model output enters eligibility or sampling. The primary population is the balanced sample. Public benchmark material could have appeared in model training.

Give each hosted service the same two labels and question/sentence pair. Reuse the four pilot endpoints, the pinned Claude route, the within-case option shuffle, and one retry only on transport failure. Use a local always-irrelevant baseline. Twelve fixed shards permit concurrent collection. Costs and latency from this concurrency pattern describe this experiment. Keep missing prices explicit. Score every sampled case. Refusals, invalid outputs and missing valid decisions receive zero accuracy credit. Track accuracy, both class recalls, false positives, validity, and paired disagreement on jointly valid answers. Preserve case-level results and original votes.

Compare the four hosted arms in all six pairings. Report right-only counts in both directions and case-weighted paired accuracy differences. Resample whole policies with replacement for 10,000 marginal percentile intervals and report the leave-one-policy-out range. The small number of policies limits generalization. Contrast performance descriptively on unanimous and divided expert panels. Do not select cases, omit arms, or expand the sample based on observed differences. The design is a sentence-level binary benchmark with a majority-vote reference. The original PrivacyQA evaluation also reports question-level evidence retrieval.

## Reproduction

The source revision and SHA-256 are in population.json. The frozen sample contains inputs in cases.jsonl and expert votes in manifest.jsonl, joined by case ID. The public authors' sentence ID and policy are preserved in the manifest. The four model services only received the two text fields. To regenerate accuracy tables and per-case predictions from the finished journals, run this command from the project root.

```sh
python3 code/privacy_evidence.py report
```

To independently verify selection against all 62,150 upstream rows, use the published test split. The freeze command verifies existing files byte-for-byte.

```sh
curl -fsSL https://raw.githubusercontent.com/AbhilashaRavichander/PrivacyQA_EMNLP/5178ff3eaf61cbdaea03d85ff23b676b3fea451f/data/policy_test_data.csv -o /tmp/privacyqa-heldout.tsv
python3 code/privacy_evidence.py freeze /tmp/privacyqa-heldout.tsv
```

The sampled question and policy text originates from PrivacyQA. [Source README](https://github.com/AbhilashaRavichander/PrivacyQA_EMNLP/blob/5178ff3eaf61cbdaea03d85ff23b676b3fea451f/README.md) · [Upstream license](SOURCE-LICENSE.txt)
