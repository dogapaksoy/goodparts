# Last attempt: crop, but use the last block. Written before running it

- **Change:** `--backbone dinov2-s-last --top 0.02` with `--find` and the setup check; nothing
  else. 2% of the inspected half of a photo is about as many patches as the baseline's 1% of a
  whole photo. One setting is tried, not several.
- **Products:** the 8 VisA and 15 MVTec AD products of the two tests, and the four boards.
- **This is not a clean test.** The idea came from those tests' results, so a gain is a strong
  hint, not proof. The README has to say so.
- **Success:** mean AUROC as set up at least equal to plain PatchCore on both datasets, and
  better after a camera shift. Otherwise the project ends with the results it has.
