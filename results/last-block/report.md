
## visa

| product | AUROC, caught: PatchCore | AUROC, caught: crop + middle | AUROC, caught: crop + last |
|---|---|---|---|
| candle | 0.937, 66% | 0.973, 87% | 0.966, 79% |
| capsules | 0.944, 56% | 0.851, 41% | 0.971, 56% |
| cashew | 0.968, 77% | 0.987, 85% | 0.985, 88% |
| chewinggum | 0.983, 96% | 0.990, 95% | 0.987, 98% |
| fryum | 0.954, 95% | 0.893, 60% | 0.946, 95% |
| macaroni1 | 0.850, 30% | 0.873, 31% | 0.907, 54% |
| macaroni2 | 0.793, 51% | 0.595, 14% | 0.838, 41% |
| pipe_fryum | 0.981, 92% | 0.991, 100% | 0.999, 100% |

| condition, mean | PatchCore | crop + middle | crop + last |
|---|---|---|---|
| clean: auroc | 0.926 [0.913, 0.940] | 0.894 [0.880, 0.909] | 0.950 [0.939, 0.961] |
| clean: false_alarms | 8% [5%, 13%] | 6% [4%, 8%] | 7% [5%, 10%] |
| clean: caught | 70% [65%, 78%] | 64% [60%, 69%] | 76% [73%, 80%] |
| brighter: auroc | 0.882 [0.853, 0.911] | 0.887 [0.856, 0.913] | 0.920 [0.899, 0.942] |
| brighter: false_alarms | 16% [10%, 23%] | 11% [8%, 20%] | 9% [6%, 15%] |
| brighter: caught | 68% [60%, 76%] | 66% [61%, 73%] | 71% [65%, 77%] |
| camera moved: auroc | 0.881 [0.849, 0.909] | 0.866 [0.839, 0.893] | 0.896 [0.868, 0.922] |
| camera moved: false_alarms | 28% [21%, 36%] | 12% [9%, 18%] | 18% [13%, 24%] |
| camera moved: caught | 78% [70%, 86%] | 71% [65%, 77%] | 82% [76%, 88%] |

## mvtec

| product | AUROC, caught: PatchCore | AUROC, caught: crop + middle | AUROC, caught: crop + last |
|---|---|---|---|
| bottle | 1.000, 100% | 1.000, 97% | 1.000, 97% |
| cable | 0.967, 89% | 0.961, 70% | 0.957, 83% |
| capsule | 0.978, 95% | 0.991, 94% | 0.976, 94% |
| carpet | 1.000, 100% | 0.994, 94% | 1.000, 100% |
| grid | 1.000, 100% | 0.962, 81% | 0.987, 96% |
| hazelnut | 1.000, 99% | 1.000, 71% | 1.000, 71% |
| leather | 1.000, 100% | 1.000, 99% | 1.000, 99% |
| metal_nut | 1.000, 100% | 0.969, 92% | 0.984, 95% |
| pill | 0.983, 89% | 0.962, 83% | 0.973, 93% |
| screw | 0.872, 32% | 0.898, 20% | 0.898, 20% |
| tile | 1.000, 100% | 1.000, 100% | 1.000, 99% |
| toothbrush | 0.986, 100% | 1.000, 100% | 1.000, 100% |
| transistor | 0.985, 88% | 0.940, 52% | 0.928, 48% |
| wood | 0.996, 100% | 0.979, 100% | 0.995, 100% |
| zipper | 0.994, 99% | 0.984, 95% | 0.970, 72% |

| condition, mean | PatchCore | crop + middle | crop + last |
|---|---|---|---|
| clean: auroc | 0.984 [0.979, 0.989] | 0.976 [0.969, 0.982] | 0.978 [0.971, 0.984] |
| clean: false_alarms | 10% [8%, 17%] | 7% [5%, 11%] | 7% [4%, 11%] |
| clean: caught | 93% [90%, 97%] | 83% [81%, 88%] | 84% [82%, 89%] |
| brighter: auroc | 0.979 [0.968, 0.986] | 0.975 [0.966, 0.984] | 0.974 [0.965, 0.984] |
| brighter: false_alarms | 18% [16%, 28%] | 10% [7%, 14%] | 8% [6%, 12%] |
| brighter: caught | 94% [92%, 99%] | 79% [77%, 82%] | 78% [75%, 81%] |
| camera moved: auroc | 0.913 [0.894, 0.932] | 0.964 [0.951, 0.975] | 0.947 [0.930, 0.961] |
| camera moved: false_alarms | 50% [45%, 57%] | 38% [34%, 46%] | 39% [33%, 44%] |
| camera moved: caught | 96% [94%, 100%] | 88% [85%, 93%] | 88% [86%, 93%] |

## development boards (crop + last)

- pcb1 auroc 0.960 false_alarms 15% caught 91%
- pcb2 auroc 0.913 false_alarms 1% caught 54%
- pcb3 auroc 0.963 false_alarms 7% caught 90%
- pcb4 auroc 0.992 false_alarms 4% caught 91%
