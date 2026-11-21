#!/usr/bin/env python3
"""Core analysis: calibration (ECE, Brier), accuracy vs gold, error-cost sensitivity.

Verdict rule (ADR-000): no single-number winners — for each decision point we
report the winning arm as a function of the FP:FN (or per-class error) cost
ratio, i.e. sensitivity curves builders can read with their own costs.
Stdlib only.
"""
from __future__ import annotations

from decision_instance import DecisionInstance


def probabilities(instance: DecisionInstance, arm: str) -> dict[str, float]:
    stored = instance.arm_outputs[arm]["probabilities"]
    if instance.kind == "predicate":
        p = stored["true"]
        return {"true": p, "false": 1 - p}
    return stored


def accuracy(instances: list[DecisionInstance], arm: str) -> float | None:
    scored = [i for i in instances if i.gold and arm in i.arm_outputs]
    if not scored:
        return None
    return sum(i.arm_outputs[arm].get("choice") == i.gold or
               (i.kind == "predicate" and (i.arm_outputs[arm]["probabilities"]["true"] >= 0.5) == (i.gold == "true"))
               for i in scored) / len(scored)


def brier(instances: list[DecisionInstance], arm: str) -> float | None:
    """Binary event Brier score or multiclass sum of squared probability errors."""
    scored = [i for i in instances if i.gold and arm in i.arm_outputs]
    if not scored:
        return None
    total = 0.0
    for i in scored:
        probs = probabilities(i, arm)
        if i.kind == "predicate":
            total += (probs["true"] - (i.gold == "true")) ** 2
        else:
            total += sum((probs.get(v, 0.0) - (1.0 if v == i.gold else 0.0)) ** 2 for v in i.options)
    return total / len(scored)


def ece(instances: list[DecisionInstance], arm: str, bins: int = 10) -> float | None:
    """Expected calibration error on the chosen option's probability."""
    scored = [i for i in instances if i.gold and arm in i.arm_outputs]
    if not scored:
        return None
    buckets: list[list[tuple[float, int]]] = [[] for _ in range(bins)]
    for i in scored:
        out = i.arm_outputs[arm]
        probs = probabilities(i, arm)
        pred = out.get("choice") or max(probs, key=probs.get)
        p = probs.get(pred, 0.0)
        buckets[min(int(p * bins), bins - 1)].append((p, 1 if pred == i.gold else 0))
    n = len(scored)
    return sum(len(b) / n * abs(sum(p for p, _ in b) / len(b) - sum(c for _, c in b) / len(b))
               for b in buckets if b)


def cost_sensitivity(instances: list[DecisionInstance], arms: list[str],
                     ratios: list[float], err_costs: dict[str, dict[str, float]]) -> dict:
    """For predicate DPs: expected cost per arm across FP:FN cost ratios.

    err_costs[dp] = {"fn": 1.0}; FP cost = ratio * fn cost. Returns
    {ratio: {arm: mean_cost}} so the winner can flip along the axis.
    """
    out: dict[float, dict[str, float]] = {}
    scored = [i for i in instances if i.gold]
    for ratio in ratios:
        out[ratio] = {}
        for arm in arms:
            costs = []
            for i in scored:
                if arm not in i.arm_outputs:
                    continue
                p = i.arm_outputs[arm]["probabilities"].get("true", 0.0)
                pred_true = p >= 0.5
                fn = err_costs.get(i.dp, {}).get("fn", 1.0)
                if pred_true and i.gold != "true":
                    costs.append(ratio * fn)
                elif not pred_true and i.gold == "true":
                    costs.append(fn)
                else:
                    costs.append(0.0)
            out[ratio][arm] = sum(costs) / len(costs) if costs else float("nan")
    return out
