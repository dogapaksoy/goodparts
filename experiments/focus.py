import multiprocessing as mp, cv2, sys, csv
from PIL import Image
from pathlib import Path
from goodparts.data import load, PCBS
from goodparts.locate import PartFinder
from goodparts.focus import FocusCheck
from goodparts.conditions import CONDITIONS
from goodparts.evaluate import spread


def job(p):
    cv2.setNumThreads(1)
    s = load(Path("data/visa"), p)
    g = [Image.open(i.image).convert("RGB") for i in s.train[:50]]
    f = PartFinder(g)
    c = FocusCheck([f(x) for x in g])
    out = []
    t = spread([i for i in s.test if not i.defect], 30) + spread(
        [i for i in s.test if i.defect], 30
    )
    for i in t:
        im = Image.open(i.image).convert("RGB")
        for n, k in CONDITIONS.items():
            out.append(
                (
                    p,
                    n,
                    f"{i.image.parent.name}/{i.image.stem}",
                    int(i.defect),
                    int(c.blurred(f(k(im) if k else im))),
                )
            )
    return out


with mp.Pool(4) as P:
    R = sum(P.map(job, PCBS), [])
with open("results/dev-after/blurred.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["part", "condition", "image", "defect", "blurred"])
    w.writerows(R)
for n in CONDITIONS:
    print(f"{n:13s}", *[f"{p} {sum(r[4] for r in R if r[0] == p and r[1] == n)}/60" for p in PCBS])
from goodparts.report import read, threshold

rows = [r for r in read(sorted(Path("results/dev-after").glob("find-*.csv"))) if r["setup"] == "varied"]
lim = {p: threshold(rows, p) for p in PCBS}
B = {(r[0], r[1], r[2]): r[4] for r in R}
for n in CONDITIONS:
    t = [r for r in rows if r["role"] == "test" and r["condition"] == n]
    a = [
        sum(
            B[r["part"], n, r["image"]] == 0 and r["score"] > lim[r["part"]] and r["defect"] == d
            for r in t
        )
        / 120
        for d in (0, 1)
    ]
    b = sum(B[r["part"], n, r["image"]] for r in t) / 240
    print(f"{n:13s} not judged {b:.0%}  false alarms {a[0]:.0%}  caught {a[1]:.0%}")
