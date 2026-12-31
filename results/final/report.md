| product | AUROC | false alarms | defects caught |
|---|---|---|---|
| candle | 0.94 → 0.97 | 8% → 6% | 66% → 87% |
| capsules | 0.94 → 0.85 | 2% → 5% | 56% → 41% |
| cashew | 0.97 → 0.99 | 2% → 2% | 77% → 85% |
| chewinggum | 0.98 → 0.99 | 6% → 6% | 96% → 95% |
| fryum | 0.95 → 0.89 | 16% → 4% | 95% → 60% |
| macaroni1 | 0.85 → 0.87 | 4% → 4% | 30% → 31% |
| macaroni2 | 0.79 → 0.59 | 15% → 10% | 51% → 14% |
| pipe_fryum | 0.98 → 0.99 | 8% → 8% | 92% → 100% |
auroc baseline: 0.926 [0.913, 0.940]
auroc ours: 0.894 [0.880, 0.909]
false_alarms baseline: 0.076 [0.050, 0.128]
false_alarms ours: 0.056 [0.039, 0.085]
caught baseline: 0.704 [0.649, 0.776]
caught ours: 0.641 [0.606, 0.698]

| condition | AUROC | false alarms | caught | not judged |
|---|---|---|---|---|
| clean | 0.93 → 0.89 | 8% → 6% | 70% → 64% | 1% |
| darker | 0.92 → 0.92 | 10% → 4% | 71% → 63% | 1% |
| brighter | 0.88 → 0.89 | 16% → 11% | 68% → 66% | 1% |
| defocus | 0.90 | 1% | 9% | 88% |
| camera moved | 0.88 → 0.87 | 27% → 12% | 78% → 71% | 1% |
| motion blur | 0.88 | 13% | 18% | 83% |
| sensor noise | 0.90 | 4% | 61% | 0% |
| warm light | 0.90 | 5% | 61% | 1% |
