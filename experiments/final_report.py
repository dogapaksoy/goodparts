"""Tables of the final test (results/final/PROTOCOL.md)."""

from pathlib import Path

from goodparts.report import mean_interval, per_part, read

ROOT = Path("results/final")
ours = [r for r in read(sorted(ROOT.glob("ours-*.csv"))) if r["setup"] == "varied"]
base = [r for r in read(sorted(ROOT.glob("baseline-*.csv"))) if r["setup"] == "plain"]

print("| product | AUROC | false alarms | defects caught |\n|---|---|---|---|")
for b, o in zip(per_part(base), per_part(ours), strict=True):
    print(f"| {o['part']} | {b['auroc']:.2f} → {o['auroc']:.2f} | {b['false_alarms']:.0%} → "
          f"{o['false_alarms']:.0%} | {b['caught']:.0%} → {o['caught']:.0%} |")
for key in ("auroc", "false_alarms", "caught"):
    for name, rows in (("baseline", base), ("ours", ours)):
        m, lo, hi = mean_interval(rows, key, draws=300)
        print(f"{key} {name}: {m:.3f} [{lo:.3f}, {hi:.3f}]")
print("\n| condition | AUROC | false alarms | caught | not judged |\n|---|---|---|---|---|")
for c in dict.fromkeys(r["condition"] for r in ours if r["role"] == "test"):
    cells = []
    old = per_part(base, c) if any(r["condition"] == c for r in base) else None
    for key in ("auroc", "false_alarms", "caught", "refused"):
        new = sum(t[key] for t in per_part(ours, c)) / 8
        text = f"{new:.2f}" if key == "auroc" else f"{new:.0%}"
        if old and key != "refused":
            was = sum(t[key] for t in old) / 8
            text = (f"{was:.2f}" if key == "auroc" else f"{was:.0%}") + " → " + text
        cells.append(text)
    print(f"| {c} | " + " | ".join(cells) + " |")
