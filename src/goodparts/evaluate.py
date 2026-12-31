"""Set the system up on good parts, change the conditions, and record every image's score.

    python -m goodparts.evaluate --parts pcb1 pcb2 --find --out results/scores.csv

One row per test image and condition, so thresholds, false alarms and "ask a person" rules
can be worked out afterwards without running a network again.
"""

from __future__ import annotations

import argparse
import csv
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import torch
from PIL import Image

from goodparts.conditions import CONDITIONS, SETUP_VARIANTS
from goodparts.data import PCBS, Item, load
from goodparts.detector import Detector, Extractor, grid_of, input_size
from goodparts.features import extract
from goodparts.locate import PartFinder

FIELDS = ("setup", "part", "role", "condition", "image", "defect", "score")


def spread(items: Sequence[Item], n: int | None) -> list[Item]:
    """``n`` items evenly spread over the list (defect types are stored in blocks)."""
    if n is None or n >= len(items):
        return list(items)
    return [items[int(i)] for i in np.linspace(0, len(items) - 1, n)]


def run(
    root: Path,
    part: str,
    extractor: Extractor,
    find: bool,
    good: int = 50,
    calibration: int = 40,
    per_class: int | None = 30,
    bank: int = 20_000,
    conditions: Sequence[str] = tuple(CONDITIONS),
    cache: Path | None = None,
) -> list[dict]:
    """Scores of two detectors with equally large banks: ``plain`` knows the good photos,
    ``varied`` also knows mildly altered copies of them."""
    split = load(root, part)
    train, calib = split.train[:good], split.calibration[:calibration]
    test = spread([i for i in split.test if not i.defect], per_class)
    test += spread([i for i in split.test if i.defect], per_class)
    finder = PartFinder([Image.open(i.image) for i in train]) if find else None

    region = slice(None)
    if finder:
        size = input_size(finder(Image.open(train[0].image)), extractor.spec.size, 14)
        region = torch.from_numpy(finder.region(*grid_of(size)).ravel())

    def features(items, name):
        change = {**CONDITIONS, **SETUP_VARIANTS}[name]

        def prepare(im):
            im = change(im) if change else im
            return finder(im) if finder else im

        f = extract(extractor, items, cache, prepare, f"{name}-find{int(find)}")
        return f[:, region]

    known = {"plain": ["clean"], "varied": ["clean", *SETUP_VARIANTS]}
    seen = {n: features(train, n) for n in known["varied"]}
    detectors = {s: Detector(bank).fit(torch.cat([seen[n] for n in ns])) for s, ns in known.items()}
    jobs = [("calibration", calib, n) for n in known["varied"]]
    jobs += [("test", test, n) for n in conditions]
    rows = []
    for role, items, name in jobs:
        f = features(items, name)
        for setup, det in detectors.items():
            if role == "calibration" and name not in known[setup]:
                continue
            for it, score in zip(items, det.score(det.distances(f)), strict=True):
                image = f"{it.image.parent.name}/{it.image.stem}"
                values = (setup, part, role, name, image, int(it.defect), round(float(score), 5))
                rows.append(dict(zip(FIELDS, values, strict=True)))
        print(part, role, name, flush=True)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path("data/visa"))
    ap.add_argument("--parts", nargs="+", default=list(PCBS))
    ap.add_argument("--backbone", default="dinov2-s")
    ap.add_argument("--find", action="store_true", help="locate and straighten the part first")
    ap.add_argument("--good", type=int, default=50, help="photos of good parts to compare with")
    ap.add_argument("--per-class", type=int, default=30, help="test images per class; 0 = all")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--cache", type=Path)
    a = ap.parse_args()
    ex = Extractor(a.backbone, keep_shape=a.find)
    rows = [
        r
        for p in a.parts
        for r in run(a.data, p, ex, a.find, a.good, per_class=a.per_class or None, cache=a.cache)
    ]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
