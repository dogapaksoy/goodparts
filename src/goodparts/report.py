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


def markdown(table: list[dict]) -> str:
    lines = ["| condition | AUROC | false alarms | defects caught |", "|---|---|---|---|"]
    lines += [
        f"| {t['condition']} | {t['auroc']:.2f} | {t['false_alarms']:.0%} | {t['caught']:.0%} |"
        for t in table
    ]
    return "\n".join(lines)
