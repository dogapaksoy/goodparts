"""Which settings suit whole photos? Run on the three products the setup check refuses."""

import csv
import multiprocessing as mp
import sys
from pathlib import Path

import torch
from PIL import Image

from goodparts.conditions import SETUP_VARIANTS
from goodparts.data import load
from goodparts.detector import Detector, Extractor
from goodparts.features import extract
from goodparts.report import per_part


def job(part):
    torch.set_num_threads(1)
    s, out = load(Path("data/visa"), part), []
    test = s.test
    for backbone in ("dinov2-s", "dinov2-s-last"):
        ex = Extractor(backbone, keep_shape=True)
        plain = extract(ex, s.train[:50])
        more = [extract(ex, s.train[:50], change=c) for c in SETUP_VARIANTS.values()]
        c, t = extract(ex, s.calibration[:40]), extract(ex, test)
        for bank, feats in (("plain", plain), ("varied", torch.cat([plain, *more]))):
            d = Detector(20_000).fit(feats)
            dc, dt = d.distances(c), d.distances(t)
            for top in (0.002, 0.01, 0.05):
                d.top = top
                rows = [{"part": part, "role": "calibration", "condition": "clean", "defect": 0,
                         "score": float(v)} for v in d.score(dc)]
                rows += [{"part": part, "role": "test", "condition": "clean",
                          "defect": int(i.defect), "score": float(v)}
                         for i, v in zip(test, d.score(dt), strict=True)]
                out.append({"backbone": backbone, "bank": bank, "top": top, **per_part(rows)[0]})
    return out


if __name__ == "__main__":
    with mp.Pool(3) as pool:
        rows = sum(pool.map(job, ("capsules", "fryum", "macaroni2")), [])
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)
    keys = dict.fromkeys((r["backbone"], r["bank"], r["top"]) for r in rows)
    for k in keys:
        rs = [r for r in rows if (r["backbone"], r["bank"], r["top"]) == k]
        print(*k, "| AUROC", *(f"{r['auroc']:.3f}" for r in rs),
              *(f"{n} {sum(r[n] for r in rs) / 3:.3f}" for n in ("auroc", "false_alarms", "caught")))
