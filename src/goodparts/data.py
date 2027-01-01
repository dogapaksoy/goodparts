"""VisA (Zou et al., 2022, CC BY 4.0) with its official one-class split.

Training images are all good parts. A share of them is held out for calibration, so the
decision threshold never sees a defect: in a factory there are few or none to look at.
"""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from pathlib import Path

PCBS = ("pcb1", "pcb2", "pcb3", "pcb4")  # used for development
HELD_OUT = (
    "candle",
    "capsules",
    "cashew",
    "chewinggum",
    "fryum",
    "macaroni1",
    "macaroni2",
    "pipe_fryum",
)


@dataclass(frozen=True)
class Item:
    image: Path
    defect: bool
    mask: Path | None = None


@dataclass(frozen=True)
class Split:
    train: list[Item]
    calibration: list[Item]
    test: list[Item]


def load(root: Path, part: str, calibration: float = 0.2, seed: int = 0) -> Split:
    good, test = [], []
    with (root / "1cls.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["object"] != part:
                continue
            mask = root / row["mask"] if row["mask"] else None
            item = Item(root / row["image"], row["label"] == "anomaly", mask)
            (good if row["split"] == "train" else test).append(item)
    if not good:
        raise ValueError(f"no training images for {part!r} in {root}")
    random.Random(seed).shuffle(good)
    n = round(len(good) * calibration)
    return Split(good[n:], good[:n], test)


def index_mvtec(root: Path) -> None:
    """Write the same kind of split file for MVTec AD (folders ``part/train``, ``part/test``)."""
    rows = []
    for image in sorted(root.glob("*/t*/*/*.png")):
        part, split, kind = image.relative_to(root).parts[:3]
        good = kind == "good"
        mask = "" if good else f"{part}/ground_truth/{kind}/{image.stem}_mask.png"
        rows.append((part, split, "normal" if good else "anomaly", image.relative_to(root), mask))
    with (root / "1cls.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(("object", "split", "label", "image", "mask"))
        writer.writerows(rows)
