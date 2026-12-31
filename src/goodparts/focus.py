"""Notice blurred photos instead of judging them.

Blur makes good parts look defective, and no threshold repairs that. It is also easy to
measure: fine detail disappears relative to coarse detail. The ratio does not depend on
brightness, and the limit comes from good photos only.
"""

from __future__ import annotations

from collections.abc import Sequence

import cv2
import numpy as np
from PIL import Image

WIDTH = 800


def sharpness(image: Image.Image) -> float:
    """Energy of fine detail relative to coarser detail (higher = sharper)."""
    size = (WIDTH, round(image.height * WIDTH / image.width))
    grey = np.array(image.convert("L").resize(size, Image.Resampling.BOX), np.float32)
    fine = grey - cv2.GaussianBlur(grey, (0, 0), 1)
    coarse = cv2.GaussianBlur(grey, (0, 0), 2) - cv2.GaussianBlur(grey, (0, 0), 4)
    return float(fine.std() / max(coarse.std(), 1e-6))


class FocusCheck:
    def __init__(self, good: Sequence[Image.Image], slack: float = 0.9) -> None:
        self.limit = slack * float(np.quantile([sharpness(im) for im in good], 0.02))

    def blurred(self, image: Image.Image) -> bool:
        return sharpness(image) < self.limit
