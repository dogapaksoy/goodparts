# goodparts

**Finds defective parts after seeing only good ones, and measures what happens when the light,
focus or camera position changes after setup.** Photos too blurred to judge are refused.

Setup takes 50 photos of good parts and no training. Tested on 23 products from
[VisA](https://github.com/amazon-science/spot-diff) and MVTec AD that were not used to build it.

## Result

Mean over the 23 products, plain PatchCore (DINOv2-small, whole photo) → this system:

| condition | AUROC | false alarms | defects caught |
|---|---|---|---|
| as set up | 0.964 → 0.968 | 10% → **7%** | **85%** → 82% |
| 40% brighter | 0.945 → 0.955 | 18% → **8%** | **85%** → 76% |
| camera rotated 4° and shifted 2% | 0.902 → **0.929** | 42% → **31%** | **90%** → 86% |

- **As set up it is a tie.** It is ahead on VisA (0.926 → 0.950) and slightly behind on MVTec AD
  (0.984 → 0.978), where PatchCore is already close to perfect.
- **Under change it ranks parts better and raises fewer false alarms**, but also flags fewer
  defects. 31% false alarms after a camera shift is still too many for a real line.
- **Read this with care:** the final choice of network layer was made after seeing two tests on
  these same products. It is a strong hint, not proof. The two clean tests are below.

[Tables per product, with intervals](results/last-block/report.md).

## How it works

1. **Find the part** (`locate.py`). Its size is learned from the good photos; each photo is
   straightened and cropped to it. Dust on the table is ignored, because only cells that ever
   contain the part are inspected.
2. **Setup check.** If more than half of the good photos have an unusual part size (loose
   capsules, parts that leave the photo), it inspects whole photos instead and says so.
3. **Compare** (`detector.py`). Patch features of the photo are matched against a bank of patches
   from good parts, including mildly darker, brighter and blurred copies. Distance = suspicion.
4. **Check the focus** (`focus.py`). Blurred photos are refused, not judged: 88% of out-of-focus
   and 83% of motion-blurred VisA photos, against 1% of normal ones.

## How the tests went, including the ones that failed

Each protocol was committed before its run.

| step | what was learned |
|---|---|
| Four circuit boards (development) | Cropping, ignoring the table and using middle network layers cut missed defects from 25% to 8%. |
| [Test 1](results/final/PROTOCOL.md): 8 unseen VisA products | **Worse than PatchCore** (0.926 → 0.894). On three products the part could not be found. |
| [Test 2](results/mvtec/PROTOCOL.md): 15 unseen MVTec products, with the new setup check | **Still worse as set up** (0.984 → 0.976). The check repaired one product; the losses were elsewhere. |
| [Last attempt](results/last-block/PROTOCOL.md): last network layer instead of the middle ones | Ahead on VisA, slightly behind on MVTec. Its own criterion, at least equal on both, was **not met**. |

The main lesson: the middle layers won clearly on four circuit boards and lost on most other
products. Four similar products were too few to choose on.

**Limits:** lighting, blur and camera changes are simulated on real photos. Thresholds rest on 40
good photos, so the false alarm rate varies between products. Transistor, zipper and the small
defects on `pcb2` and `macaroni2` remain weak.

## Run it

```bash
pip install -e ".[dev]"
python -m goodparts.evaluate --parts candle --find --out results/candle.csv
```

Expects VisA in `data/visa`, with the official `split_csv/1cls.csv` next to the products. For
MVTec AD, call `goodparts.data.index_mvtec` once on its folder and pass `--data`.

Code: MIT. VisA is CC BY 4.0, MVTec AD is CC BY-NC-SA 4.0; neither is included here.
