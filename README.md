# goodparts

**Finds defective parts after seeing only good ones, and keeps working when the light or the
camera position changes after setup. When a photo is too blurred to judge, it says so.**

Work in progress. Four circuit boards from [VisA](https://github.com/amazon-science/spot-diff)
(CC BY 4.0) are used for development. The other eight products have not been looked at yet and
are kept for the final test.

## Where it stands

Setup uses 50 photos of good parts per board; the threshold is set on 40 other good parts.
Each row is 120 good and 120 defective test photos. "Before" compares whole photos with a bank
of DINOv2-small patch features (PatchCore). "Now" adds the five steps below.

| condition | false alarms: before → now | defects caught: before → now | not judged: now |
|---|---|---|---|
| as set up | 15% → 9% | 78% → **92%** | 0% |
| 40% darker | 13% → 10% | 74% → **92%** | 0% |
| 40% brighter | 18% → 17% | 77% → **96%** | 0% |
| camera rotated 4° and shifted 2% | **38% → 9%** | 84% → **91%** | 0% |
| out of focus | **38% → 0%** | 82% → – | 100% |
| motion blur | – → 12% | – → 45% | 60% |
| sensor noise | – → 8% | – → 88% | 0% |
| warm light | – → 10% | – → 95% | 0% |

1. **Find the part** (`locate.py`): its size is learned from the good photos; each photo is
   straightened and cropped to it.
2. **Ignore the table** (`PartFinder.region`): most missed defects *were* visible in the
   distance map, but dust and lint on the table scored higher and pushed the threshold up. The
   cells that ever contain the part, pins included, are learned from the good photos.
3. **Use middle layers** (`detector.py`): blocks 6 and 9 of the network separate defects better
   than the last one, which describes what a thing is more than its condition.
4. **Vary the setup photos** (`conditions.py`): mildly darker, brighter and blurred copies of
   the good photos join the bank. The last three conditions in the table and camera movement
   are not among them.
5. **Check the focus** (`focus.py`): blurred photos are refused, not judged. It refused all 240
   out-of-focus photos and 1 of 240 clean ones.

**Tried and not kept** ([numbers](results/dev-choices.csv)): comparing each patch only with the
same place on good boards (no real gain), and 2.25× more input pixels (no real gain, 2–3× slower).

**Open problems:** a quarter of the defects on `pcb2` are still missed. False alarms differ
between boards (0% to 20% as set up) because 40 photos pin down a threshold only roughly, and
they rise to 17% in brighter light. Motion blur is noticed on two boards but mostly not on the
other two. These settings were chosen on these four boards, so expect lower numbers on new
products. Conditions are simulated on real photos, not recorded on a line.

Every score is in [`results/`](results).

## Run it

```bash
pip install -e ".[dev]"
python -m goodparts.evaluate --parts pcb1 --find --out results/pcb1.csv
```

Expects VisA in `data/visa`, with the official `split_csv/1cls.csv` placed next to the products.
