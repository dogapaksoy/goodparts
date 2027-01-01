#!/usr/bin/env bash
# The final test, four products at a time. See results/final/PROTOCOL.md.
set -u
export OMP_NUM_THREADS=1
run() { python -m goodparts.evaluate --parts "$1" "${@:3}" --out "results/final/$2-$1.csv" > "results/final-$2-$1.log" 2>&1; }
for group in "candle capsules cashew chewinggum" "fryum macaroni1 macaroni2 pipe_fryum"; do
  for p in $group; do run "$p" ours --find --backbone dinov2-s --top 0.05 & done; wait
  for p in $group; do run "$p" baseline --backbone dinov2-s-last --top 0.01 --conditions clean darker brighter "camera moved" & done; wait
done
