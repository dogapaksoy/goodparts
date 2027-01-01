# Second test, on MVTec AD: written before running it

- **Question:** does the setup check repair what failed in the [first final test](../final/PROTOCOL.md)?
- **Products:** all 15 of MVTec AD (CC BY-NC-SA 4.0, photos not included here). Ten objects and
  five textures. No score or photo of them has been used for any choice. They are a well-known
  benchmark, and some are textures or fill the photo, where the check should refuse to crop.
- **System:** the code of this commit, setup `varied`, `--find`: crops if at most half of the
  good photos have an unusual part size, otherwise inspects whole photos with other settings
  (chosen on capsules, fryum and macaroni2 from VisA).
- **Baseline:** PatchCore on whole photos, last DINOv2 block, `--top 0.01`, setup `plain`.
- **Without the check:** `--always-find`, run only on products the check refuses (on the others
  it is the same system).
- **Photos:** 50 good for setup and 40 for the threshold (toothbrush: 48 and 12); all official
  test photos as set up, up to 30 good and 30 defective when brighter or with a moved camera.
- It is run once. Only a crash may be fixed, and the fix will be listed here.
