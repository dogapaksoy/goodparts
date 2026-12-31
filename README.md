# goodparts

**Finds defective parts after seeing only good ones, and measures what happens when the
light, focus or camera position changes after setup.**

Work in progress. First look at four circuit boards from
[VisA](https://github.com/amazon-science/spot-diff) (CC BY 4.0): 50 photos of good parts
per board as reference, DINOv2-small patch features, threshold set on 40 other good parts,
30 good and 30 defective test images per board and condition.

| condition | AUROC | false alarms | defects caught |
|---|---|---|---|
| as set up | 0.92 | 6% | 67% |
| 40% darker | 0.93 | 6% | 67% |
| 40% brighter | 0.91 | 12% | 73% |
| slightly out of focus | 0.85 | 34% | 80% |
| camera rotated 4° and shifted 2% | 0.80 | 32% | 79% |

Per board: [`results/first-look-conditions.csv`](results/first-look-conditions.csv).
