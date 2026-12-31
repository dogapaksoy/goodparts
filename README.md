# goodparts

**Finds defective parts after seeing only good ones, and keeps working when the light or the
camera position changes after setup. When a photo is too blurred to judge, it says so.**

Work in progress. Four circuit boards from [VisA](https://github.com/amazon-science/spot-diff)
(CC BY 4.0) are used for development. The other eight products have not been looked at yet and
are kept for the final test.

## Where it stands

Setup uses 50 photos of good parts per board; the threshold is set on 40 other good parts.
Each row is 120 good and 120 defective test photos. "Before" compares whole photos with a bank
of DINOv2-small patch features (PatchCore). "Now" adds the three steps below.

| condition | false alarms: before → now | defects caught: before → now | not judged: now |
|---|---|---|---|
| as set up | 15% → 11% | 78% → 75% | 0% |
| 40% darker | 13% → 11% | 74% → 74% | 0% |
| 40% brighter | 18% → 10% | 77% → 76% | 0% |
| camera rotated 4° and shifted 2% | **38% → 9%** | 84% → 76% | 0% |
| out of focus | **38% → 0%** | 82% → – | 100% |
| motion blur | – → 15% | – → 45% | 60% |
| sensor noise | – → 10% | – → 75% | 0% |
| warm light | – → 12% | – → 82% | 0% |

1. **Find the part** (`locate.py`): its size is learned from the good photos; each photo is
   straightened and cropped to it.
2. **Vary the setup photos** (`conditions.py`): mildly darker, brighter and blurred copies of
   the good photos join the bank. The last three conditions in the table and camera movement
   are not among them.
3. **Check the focus** (`focus.py`): blurred photos are refused, not judged. It refused all 240
   out-of-focus photos and 1 of 240 clean ones.

**Open problems:** a quarter of the defects are still missed as set up, most of them on `pcb2`
(40% caught). Motion blur is noticed on two boards but mostly not on the other two.
Conditions are simulated on real photos, not recorded on a line.

Every score is in [`results/`](results).

## Run it

```bash
pip install -e ".[dev]"
python -m goodparts.evaluate --parts pcb1 --find --out results/pcb1.csv
```

Expects VisA in `data/visa`, with the official `split_csv/1cls.csv` placed next to the products.
