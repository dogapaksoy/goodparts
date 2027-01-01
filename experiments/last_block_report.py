"""Tables of the last attempt (results/last-block/PROTOCOL.md)."""

from pathlib import Path

from goodparts.data import PCBS
from goodparts.report import mean_interval, per_part, read

R = Path("results")


def rows(folder, pattern, setup, skip=()):
    found = read(sorted((R / folder).glob(pattern)))
    return [r for r in found if r["setup"] == setup and r["part"] not in skip]


KEYS = (("auroc", ".3f"), ("false_alarms", ".0%"), ("caught", ".0%"))
for data, first in (("visa", "final"), ("mvtec", "mvtec")):
    systems = {
        "PatchCore": rows(first, "baseline-*.csv", "plain"),
        "crop + middle": rows(first, "ours-*.csv", "varied"),
        "crop + last": rows("last-block", f"{data}-*.csv", "varied", PCBS),
    }
    head = " | ".join(f"AUROC, caught: {n}" for n in systems)
    print(f"\n## {data}\n\n| product | {head} |")
    print("|---|---|---|---|")
    tables = {n: {t["part"]: t for t in per_part(r)} for n, r in systems.items()}
    for p in tables["PatchCore"]:
        cells = [f"{t[p]['auroc']:.3f}, {t[p]['caught']:.0%}" for t in tables.values()]
        print(f"| {p} | " + " | ".join(cells) + " |")
    print("\n| condition, mean | " + " | ".join(systems) + " |\n|---|---|---|---|")
    for c in ("clean", "brighter", "camera moved"):
        for k, f in KEYS:
            cells = []
            for r in systems.values():
                m, lo, hi = mean_interval(r, k, c, draws=200)
                cells.append(f"{m:{f}} [{lo:{f}}, {hi:{f}}]")
            print(f"| {c}: {k} | " + " | ".join(cells) + " |")
print("\n## development boards (crop + last)\n")
boards = [r for r in rows("last-block", "visa-pcb*.csv", "varied")]
for t in per_part(boards):
    print("-", t["part"], *(f"{k} {t[k]:{f}}" for k, f in KEYS))
