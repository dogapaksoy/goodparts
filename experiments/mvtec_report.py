"""Tables of the second test (results/mvtec/PROTOCOL.md)."""

from pathlib import Path

from goodparts.report import mean_interval, per_part, read

ROOT = Path("results/mvtec")


def rows(name, setup):
    return [r for r in read(sorted(ROOT.glob(f"{name}-*.csv"))) if r["setup"] == setup]


base, ours, nocheck = rows("baseline", "plain"), rows("ours", "varied"), rows("nocheck", "varied")
skipped = {r["part"] for r in nocheck}  # products the setup check refused to crop
always = [r for r in ours if r["part"] not in skipped] + nocheck
systems = {"baseline": base, "without check": always, "with check": ours}
tables = {n: {t["part"]: t for t in per_part(r)} for n, r in systems.items()}

print("| product | part found | AUROC | false alarms | defects caught |\n|---|---|---|---|---|")
for p in tables["baseline"]:
    cells = [" / ".join(f"{t[p][k]:{f}}" for t in tables.values())
             for k, f in (("auroc", ".3f"), ("false_alarms", ".0%"), ("caught", ".0%"))]
    print(f"| {p} | {'no' if p in skipped else 'yes'} | " + " | ".join(cells) + " |")
print("\nEach cell: baseline / without the setup check / with it.\n")
print("| mean over products [95% interval] | baseline | without check | with check |")
print("|---|---|---|---|")
for key in ("auroc", "false_alarms", "caught"):
    cells = [mean_interval(r, key, draws=300) for r in systems.values()]
    print(f"| {key} | " + " | ".join(f"{m:.3f} [{a:.3f}, {b:.3f}]" for m, a, b in cells) + " |")
print("\n| condition | AUROC | false alarms | caught | not judged |\n|---|---|---|---|---|")
for c in ("clean", "brighter", "camera moved"):
    b, o = per_part(base, c), per_part(ours, c)
    cells = [" → ".join(f"{sum(t[k] for t in x) / len(x):{f}}" for x in (b, o))
             for k, f in (("auroc", ".3f"), ("false_alarms", ".0%"), ("caught", ".0%"))]
    print(f"| {c} | " + " | ".join(cells) + f" | {sum(t['refused'] for t in o) / len(o):.0%} |")
