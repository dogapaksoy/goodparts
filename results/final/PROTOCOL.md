# Final test: written before running it

- **Products:** the eight VisA products not used for development: candle, capsules, cashew,
  chewinggum, fryum, macaroni1, macaroni2, pipe_fryum. Neither their scores nor their photos
  have been looked at. Several show more than one item per photo, which the system was not
  designed for; a drop is expected there.
- **System:** the code of this commit, setup `varied`, `--find`, threshold at 5% false alarms on
  40 good calibration photos. No setting changes after seeing results.
- **Baseline:** PatchCore on whole photos with the last DINOv2 block (`--backbone dinov2-s-last
  --top 0.01`, setup `plain`).
- **Photos:** all official test photos as set up; 30 good and 30 defective per product under
  each changed condition.
- **Reported:** AUROC, false alarms, defects caught, share not judged, per product and pooled.
- It is run once. Only a crash may be fixed, and the fix will be listed here.
