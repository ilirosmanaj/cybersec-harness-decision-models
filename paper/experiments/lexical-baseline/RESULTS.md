# Supervised lexical baseline across held-out policies

Every prediction comes from a model fitted on other policies in the same corpus. The hosted services did not receive those study labels. [Feature and training specification](DESIGN.md) · [Held-out predictions](predictions.jsonl)

| Cohort | Policies | Correct / assigned | Accuracy | True selections | False selections |
|---|---:|---:|---:|---:|---:|
| PrivacyQA | 8 | 301/512 | 58.8% | 129/256 | 84/256 |
| OPP-115 | 94 | 362/392 | 92.3% | 172/196 | 6/196 |

Reproduce using scikit-learn 1.9.1 with `uv run --with scikit-learn==1.9.1 python code/evidence_lexical.py /path/to/OPP-115_v1_0.zip`. Each fold fits its vocabulary and classifier from scratch.
