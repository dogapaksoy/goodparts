#!/usr/bin/env bash
# The second test, four products at a time. See results/mvtec/PROTOCOL.md.
export OMP_NUM_THREADS=1
parts="bottle cable capsule carpet grid hazelnut leather metal_nut pill screw tile toothbrush transistor wood zipper"
one() {
  name=$1; part=$2; shift 2
  python -m goodparts.evaluate --data data/mvtec --parts "$part" "$@" \
    --out "results/mvtec/$name-$part.csv" > "results/mvtec-$name-$part.log" 2>&1
}
export -f one
changed="--conditions clean brighter camera\ moved"
echo $parts | tr ' ' '\n' | xargs -P 4 -I{} bash -c "one ours {} --find --backbone dinov2-s --top 0.05 $changed"
echo $parts | tr ' ' '\n' | xargs -P 4 -I{} bash -c \
  "one baseline {} --backbone dinov2-s-last --top 0.01 $changed"
grep -l "whole photos" results/mvtec-ours-*.log | sed 's/.*ours-//; s/.log//' |
  xargs -P 4 -I{} bash -c "one nocheck {} --find --always-find --backbone dinov2-s --top 0.05 --conditions clean"
