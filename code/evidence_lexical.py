"""Evaluate one fixed supervised lexical baseline on held-out policy documents."""

import argparse
import json
import re
from collections import Counter
from itertools import pairwise
from pathlib import Path

import numpy as np
import opp_security
import privacy_evidence
import sklearn
from sklearn.feature_extraction import DictVectorizer
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline

TOKEN = re.compile(r"\b\w{2,}\b")
OUT = opp_security.OUT.parent / "lexical-baseline"
SECURITY_QUESTION = opp_security.TASK.question.partition("?")[0] + "?"


def features(question, passage):
    tokens = TOKEN.findall(passage.lower())
    result = Counter("word:" + token for token in tokens)
    result.update("pair:" + left + " " + right for left, right in pairwise(tokens))
    result.update(
        "shared:" + token for token in set(tokens).intersection(TOKEN.findall(question.lower()))
    )
    return result


def predict(dataset, refs, cards, positive):
    x = []
    for row in refs:
        body = cards[row["case_id"]]
        passage = body["sentence"] if "sentence" in body else body["passage"]
        x.append(features(body.get("question", SECURITY_QUESTION), passage))
    y = np.array([r["reference"] == positive for r in refs])
    groups = np.array([r["policy"] for r in refs])
    scores = np.full(len(y), np.nan)
    for train, test in LeaveOneGroupOut().split(x, y, groups):
        model = make_pipeline(
            DictVectorizer(),
            TfidfTransformer(sublinear_tf=True),
            LogisticRegression(
                C=1, class_weight="balanced", solver="liblinear", max_iter=1000, random_state=21031
            ),
        )
        model.fit([x[i] for i in train], y[train])
        scores[test] = model.predict_proba([x[i] for i in test])[:, 1]
    if not np.isfinite(scores).all():
        raise ValueError("Missing held-out prediction")
    return [
        {
            "cohort": dataset,
            "case_id": r["case_id"],
            "held_out_policy": r["policy"],
            "reference_positive": bool(label),
            "score": float(score),
            "selected": bool(score >= 0.5),
        }
        for r, label, score in zip(refs, y, scores, strict=True)
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    pr, pc, _ = privacy_evidence.frozen()
    op, oc = opp_security.inputs(args.archive)
    lines = [
        "# Supervised lexical baseline across held-out policies",
        "",
        "Every prediction comes from a model fitted on other policies in the same corpus. The hosted services did not receive those study labels. [Feature and training specification](DESIGN.md) · [Held-out predictions](predictions.jsonl)",
        "",
        "| Cohort | Policies | Correct / assigned | Accuracy | True selections | False selections |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    all_rows = []
    for cohort, refs, cards, label in (("PrivacyQA", pr, pc, "relevant"), ("OPP-115", op, oc, "yes")):
        rows = predict(cohort, refs, cards, label)
        all_rows.extend(rows)
        pos = sum(r["reference_positive"] for r in rows)
        tp = sum(r["selected"] and r["reference_positive"] for r in rows)
        fp = sum(r["selected"] and not r["reference_positive"] for r in rows)
        neg = len(rows) - pos
        correct = tp + neg - fp
        lines.append(
            f"| {cohort} | {len({r['held_out_policy'] for r in rows})} | {correct}/{len(rows)} | {correct / len(rows):.1%} | {tp}/{pos} | {fp}/{neg} |"
        )
    lines += [
        "",
        f"Reproduce using scikit-learn {sklearn.__version__} with `uv run --with scikit-learn=={sklearn.__version__} python code/evidence_lexical.py /path/to/OPP-115_v1_0.zip`. Each fold fits its vocabulary and classifier from scratch.",
        "",
    ]
    (OUT / "RESULTS.md").write_text("\n".join(lines))
    (OUT / "predictions.jsonl").write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in all_rows)
    )
