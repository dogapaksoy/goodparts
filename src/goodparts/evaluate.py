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
from goodparts.focus import FocusCheck
from goodparts.locate import PartFinder

FIELDS = ("setup", "part", "role", "condition", "image", "defect", "score", "refused")

# For products the part finder cannot handle (chosen in experiments/fallback.py): the last block
# copes better with items lying anywhere, and small defects need a score from few patches.
WHOLE_PHOTO_BACKBONE = "dinov2-s-last"
WHOLE_PHOTO_TOP = 0.002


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
    top: float = 0.05,
    conditions: Sequence[str] = tuple(CONDITIONS),
    always_find: bool = False,
) -> list[dict]:
    """Scores of two detectors with equally large banks: ``plain`` knows the good photos,
    ``varied`` also knows mildly altered copies of them."""
    split = load(root, part)
    train, calib = split.train[:good], split.calibration[:calibration]
    test = spread([i for i in split.test if not i.defect], per_class)
    test += spread([i for i in split.test if i.defect], per_class)
    everything = [i for i in split.test if not i.defect] + [i for i in split.test if i.defect]
    finder, focus = None, None
    if find:
        photos = [Image.open(i.image).convert("RGB") for i in train]
        finder = PartFinder(photos)
        if not (finder.reliable or always_find):
            print(
                f"{part}: part not found reliably ({finder.unusual:.0%} of good photos "
                "have an unusual size), inspecting whole photos",
                flush=True,
            )
            finder, top = None, WHOLE_PHOTO_TOP
            extractor = Extractor(WHOLE_PHOTO_BACKBONE, keep_shape=True)
        focus = FocusCheck([finder(im) for im in photos] if finder else photos)
    refused: dict[tuple[str, Path], int] = {}
    region = slice(None)
    if finder:
        size = input_size(finder(Image.open(train[0].image)), extractor.spec.size, 14)
        region = torch.from_numpy(finder.region(*grid_of(size)).ravel())

    def features(items, name):
        change = {**CONDITIONS, **SETUP_VARIANTS}[name]

        blurred = []

        def prepare(im):
            im = change(im) if change else im
            im = finder(im) if finder else im
            blurred.append(int(focus.blurred(im)) if focus else 0)
            return im

        f = extract(extractor, items, None, prepare)
        refused.update({(name, i.image): b for i, b in zip(items, blurred, strict=True)})
        return f[:, region]

    known = {"plain": ["clean"], "varied": ["clean", *SETUP_VARIANTS]}
    seen = {n: features(train, n) for n in known["varied"]}
    detectors = {
        s: Detector(bank, top).fit(torch.cat([seen[n] for n in ns])) for s, ns in known.items()
    }
    jobs = [("calibration", calib, n) for n in known["varied"]]
    jobs += [("test", everything if n == "clean" else test, n) for n in conditions]
    rows = []
    for role, items, name in jobs:
        f = features(items, name)
        for setup, det in detectors.items():
            if role == "calibration" and name not in known[setup]:
                continue
            for it, score in zip(items, det.score(det.distances(f)), strict=True):
                image = f"{it.image.parent.name}/{it.image.stem}"
                values = (
                    setup,
                    part,
                    role,
                    name,
                    image,
                    int(it.defect),
                    round(float(score), 5),
                    refused[name, it.image],
                )
                rows.append(dict(zip(FIELDS, values, strict=True)))
        print(part, role, name, flush=True)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, default=Path("data/visa"))
    ap.add_argument("--parts", nargs="+", default=list(PCBS))
    ap.add_argument("--backbone", default="dinov2-s-last")
    ap.add_argument("--conditions", nargs="+", default=list(CONDITIONS))
    ap.add_argument("--top", type=float, default=0.02, help="share of patches in the score")
    ap.add_argument("--find", action="store_true", help="locate and straighten the part first")
    ap.add_argument("--always-find", action="store_true", help="skip the setup check")
    ap.add_argument("--good", type=int, default=50, help="photos of good parts to compare with")
    ap.add_argument("--per-class", type=int, default=30, help="test images per class; 0 = all")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    ex = Extractor(a.backbone, keep_shape=a.find)
    rows = [
        r
        for p in a.parts
        for r in run(
            a.data,
            p,
            ex,
            a.find,
            a.good,
            per_class=a.per_class or None,
            conditions=a.conditions,
            top=a.top,
            always_find=a.always_find,
        )
    ]
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
