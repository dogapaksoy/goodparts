"""Turn recorded scores into decisions a line manager can read.

The threshold comes from good calibration parts only. Two limits instead of one give three
outcomes: pass, reject, and "a person should look".
"""

from __future__ import annotations

import csv
from collections.abc import Iterable
from pathlib import Path

import numpy as np
from sklearn.metrics import roc_auc_score


def read(paths: Iterable[Path]) -> list[dict]:
    rows = []
    for p in paths:
        with p.open(encoding="utf-8") as f:
            rows += [
                {**r, "defect": int(r["defect"]), "score": float(r["score"])}
                for r in csv.DictReader(f)
            ]
    return rows


def threshold(rows: list[dict], part: str, false_alarms: float = 0.05) -> float:
    """The score that a share of ``false_alarms`` of the good calibration parts exceed."""
    scores = [r["score"] for r in rows if r["part"] == part and r["role"] == "calibration"]
    return float(np.quantile(scores, 1 - false_alarms))


def summary(rows: list[dict], false_alarms: float = 0.05) -> list[dict]:
    """Per condition: mean AUROC over parts, pooled false alarms and defects caught."""
    parts = sorted({r["part"] for r in rows})
    limit = {p: threshold(rows, p, false_alarms) for p in parts}
    test = [r for r in rows if r["role"] == "test"]
    out = []
    for c in dict.fromkeys(r["condition"] for r in test):
        rs = [r for r in test if r["condition"] == c]
        auc = [
            roc_auc_score(
                [r["defect"] for r in rs if r["part"] == p],
                [r["score"] for r in rs if r["part"] == p],
            )
            for p in parts
        ]
        flagged = {
            d: [r["score"] > limit[r["part"]] for r in rs if r["defect"] == d] for d in (0, 1)
        }
        out.append(
            {
                "condition": c,
                "auroc": float(np.mean(auc)),
                "false_alarms": float(np.mean(flagged[0])),
                "caught": float(np.mean(flagged[1])),
                "good": len(flagged[0]),
                "defective": len(flagged[1]),
            }
        )
    return out


def review(rows: list[dict], share: float, false_rejects: float = 0.01) -> dict:
    """Let a person look at the ``share`` of parts with the highest scores that are not
    rejected outright, assuming they judge correctly. Limits come from good parts only."""
    parts = {r["part"] for r in rows}
    reject = {p: threshold(rows, p, false_rejects) for p in parts}
    look = {p: threshold(rows, p, share) for p in parts}
    test = [r for r in rows if r["role"] == "test"]
    good = [r for r in test if not r["defect"]]
    bad = [r for r in test if r["defect"]]

    def rate(rs, test_):
        return float(np.mean([test_(r["score"], r["part"]) for r in rs]))

    return {
        "good_rejected": rate(good, lambda s, p: s > reject[p]),
        "good_reviewed": rate(good, lambda s, p: look[p] < s <= reject[p]),
        "missed": rate(bad, lambda s, p: s <= look[p]),
    }


def per_part(rows: list[dict], condition: str = "clean", false_alarms: float = 0.05) -> list[dict]:
    """One line per product. Refused photos are neither false alarms nor caught defects."""
    out = []
    for p in sorted({r["part"] for r in rows}):
        limit = threshold(rows, p, false_alarms)
        rs = [r for r in rows if (r["part"], r["role"], r["condition"]) == (p, "test", condition)]
        flagged = [r["score"] > limit and not int(r.get("refused") or 0) for r in rs]
        by = {d: [f for f, r in zip(flagged, rs, strict=True) if r["defect"] == d] for d in (0, 1)}
        out.append(
            {
                "part": p,
                "auroc": float(roc_auc_score([r["defect"] for r in rs], [r["score"] for r in rs])),
                "false_alarms": float(np.mean(by[0])),
                "caught": float(np.mean(by[1])),
                "refused": float(np.mean([int(r.get("refused") or 0) for r in rs])),
            }
        )
    return out


def mean_interval(
    rows: list[dict], key: str, condition: str = "clean", draws: int = 1000, seed: int = 0
) -> tuple[float, float, float]:
    """Mean over products with a 95% bootstrap interval over photos (calibration included)."""
    rng = np.random.default_rng(seed)
    groups: dict[tuple, list[dict]] = {}
    for r in rows:
        if r["role"] == "calibration" or r["condition"] == condition:
            groups.setdefault((r["part"], r["role"], r["condition"], r["defect"]), []).append(r)

    def value(rs):
        return float(np.mean([t[key] for t in per_part(rs, condition)]))

    samples = [
        value([g[i] for g in groups.values() for i in rng.integers(0, len(g), len(g))])
        for _ in range(draws)
    ]
    return value(rows), *(float(q) for q in np.quantile(samples, [0.025, 0.975]))


def markdown(table: list[dict]) -> str:
    lines = ["| condition | AUROC | false alarms | defects caught |", "|---|---|---|---|"]
    lines += [
        f"| {t['condition']} | {t['auroc']:.2f} | {t['false_alarms']:.0%} | {t['caught']:.0%} |"
        for t in table
    ]
    return "\n".join(lines)
