"""After the final test: does the part finder fit the product? Uses masks, for diagnosis only."""

import multiprocessing as mp
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from goodparts.data import HELD_OUT, PCBS, load
from goodparts.detector import input_size
from goodparts.locate import PartFinder, crop


def job(part):
    cv2.setNumThreads(1)
    s = load(Path("data/visa"), part)
    good = [Image.open(i.image).convert("RGB") for i in s.train[:50]]
    f = PartFinder(good)
    off = [f.locate(im)[1] for im in good]
    w, h = input_size(f(good[0]), 448, 14)
    region = f.region(h // 14, w // 14)
    outside = []
    for i in [i for i in s.test if i.defect][::2]:
        im = Image.open(i.image)
        mask = np.array(Image.open(i.mask).convert("L")) > 0
        (centre, _, angle), _ = f.locate(im)
        m = np.array(crop(Image.fromarray(mask.astype(np.uint8) * 255), (centre, f.size, angle)))
        big = cv2.resize(region.astype(np.uint8), (m.shape[1], m.shape[0]), interpolation=0) > 0
        outside.append(1 - (big & (m[..., 0] > 127)).sum() / max(mask.sum(), 1))
    view = np.array(f(good[1]).resize((w, h))).astype(float)
    big = cv2.resize(region.astype(np.uint8), (w, h), interpolation=0)[..., None]
    view = Image.fromarray((view * (0.35 + 0.65 * big)).astype(np.uint8))
    return part, np.mean(np.array(off) > 0.1), region.mean(), np.mean(np.array(outside) > 0.5), view


if __name__ == "__main__":
    with mp.Pool(4) as pool:
        out = pool.map(job, PCBS + HELD_OUT, chunksize=1)
    sheet = Image.new("RGB", (4 * 330, 3 * 300), "white")
    print("| product | good photos of unusual size | crop inspected | defects mostly outside it |")
    print("|---|---|---|---|")
    for k, (p, off, area, lost, view) in enumerate(out):
        print(f"| {p} | {off:.0%} | {area:.0%} | {lost:.0%} |")
        view.thumbnail((325, 295))
        sheet.paste(view, (k % 4 * 330, k // 4 * 300))
    if len(sys.argv) > 1:
        sheet.save(sys.argv[1])
