# goodparts

**Finds defective parts after seeing only good ones, and measures what happens when the light,
focus or camera position changes after setup.** Photos too blurred to judge are refused.

Work in progress. Four circuit boards from [VisA](https://github.com/amazon-science/spot-diff)
(CC BY 4.0) were used for development, VisA's other eight products for a first test and the 15
products of MVTec AD for a second one.

## Short version

| unseen products | as set up: AUROC | after a camera shift: AUROC | after a camera shift: false alarms |
|---|---|---|---|
| VisA, 8 products | **0.93** → 0.89 | 0.88 → 0.87 | 27% → 12% |
| MVTec AD, 15 products | **0.98** → 0.98 | 0.91 → **0.96** | 50% → 38% |

Plain PatchCore → this system. **Under the conditions it was set up for, plain PatchCore is the
better choice on both.** When the camera moves, this system raises fewer false alarms on both,
though 38% is still far too many for a real line.

## Final test: eight products never looked at before

The [protocol](results/final/PROTOCOL.md) was committed before the run, and nothing was changed
afterwards. Baseline → this system, all official test photos, 50 good photos for setup:

| product | AUROC | false alarms | defects caught |
|---|---|---|---|
| candle | 0.94 → **0.97** | 8% → 6% | 66% → 87% |
| cashew | 0.97 → **0.99** | 2% → 2% | 77% → 85% |
| chewinggum | 0.98 → **0.99** | 6% → 6% | 96% → 95% |
| macaroni1 | 0.85 → **0.87** | 4% → 4% | 30% → 31% |
| pipe_fryum | 0.98 → **0.99** | 8% → 8% | 92% → 100% |
| capsules | **0.94** → 0.85 | 2% → 5% | 56% → 41% |
| fryum | **0.95** → 0.89 | 16% → 4% | 95% → 60% |
| macaroni2 | **0.79** → 0.59 | 15% → 10% | 51% → 14% |
| **mean** | **0.93** → 0.89 | 8% → 6% | 70% → 64% |

**On average it does not beat plain PatchCore.** It gains on five products and loses more on
three. Those three are the ones where the part cannot be found: capsules and macaroni lie
loosely, and the fryum fills the photo and touches its border, so the crop cuts pieces off.

**This could have been known at setup, without a single defect.** On those three products
94–100% of the *good* photos have a part of "unusual" size; on the five others 0–2%
([diagnosis](results/final/diagnosis.md)). That led to a setup check, tested next.

Under changed conditions (means over the eight products): after a camera shift false alarms
are 27% → 12%, in brighter light 16% → 11%; 88% of out-of-focus and 83% of motion-blurred
photos are refused, against 1% of normal ones. [All tables](results/final/report.md).

## Second test: does a setup check repair it?

If more than half of the good photos have an unusual part size, the system now inspects whole
photos and says so. The [protocol](results/mvtec/PROTOCOL.md) was again committed first.

| mean over 15 products | baseline | without check | with check |
|---|---|---|---|
| AUROC | **0.984** [0.979, 0.989] | 0.973 [0.965, 0.980] | 0.976 [0.969, 0.982] |
| false alarms | 10% | 8% | 7% |
| defects caught | **93%** | 86% | 83% |

**Mostly no.** The check refused one product of 15 (screw: AUROC 0.86 → 0.90). The losses are
elsewhere, on products where the size is stable: transistor 0.99 → 0.94, grid 1.00 → 0.96,
metal_nut 1.00 → 0.97. So the check catches the failure it was built for, but that failure was
only part of the problem.

A likely cause, not yet tested here: the middle layers were chosen on four circuit boards, where
they won clearly. On the three VisA products inspected as whole photos the last block was much
better ([numbers](results/dev-check/fallback.csv)). [All tables](results/mvtec/report.md).

## Development boards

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
