#!/usr/bin/env bash
# See results/last-block/PROTOCOL.md. Screw is not rerun: the setup check sends it to the same
# whole-photo settings as before.
export OMP_NUM_THREADS=1
one() {
  python -m goodparts.evaluate --data "data/$1" --parts "$2" --find --backbone dinov2-s-last \
    --top 0.02 --conditions clean brighter "camera moved" \
    --out "results/last-block/$1-$2.csv" > "results/last-$1-$2.log" 2>&1
}
export -f one
{
  printf 'mvtec %s\n' bottle cable capsule carpet grid hazelnut leather metal_nut pill tile \
    toothbrush transistor wood zipper
  printf 'visa %s\n' candle capsules cashew chewinggum fryum macaroni1 macaroni2 pipe_fryum \
    pcb1 pcb2 pcb3 pcb4
} | xargs -P 4 -L 1 bash -c 'one "$0" "$1"'
cp results/mvtec/ours-screw.csv results/last-block/mvtec-screw.csv
