"""Find the part, straighten it and crop to it before inspecting it.

Half of a typical photo is empty table. Cropping spends the network's resolution on the
part, and straightening undoes a camera that has moved since setup. The part is whatever
differs in colour from the image border. Its size is learned from the good photos, which
is what tells the part from a bright patch of table when the light changes.
"""

from __future__ import annotations

from collections.abc import Sequence

import cv2
import numpy as np
from PIL import Image

WORK = 512  # width at which the part is searched for
LIGHTNESS = (0.5, 0.25, 0.1, 1.0)  # how much lightness counts next to colour; first = default

Box = tuple[tuple[float, float], tuple[float, float], float]


def _foreground(image: Image.Image, lightness: float, blur: int) -> np.ndarray:
    """0/255 mask, ``WORK`` pixels wide, of what differs in colour from the image border."""
    small = image.convert("RGB").resize((WORK, round(image.height * WORK / image.width)))
    lab = cv2.cvtColor(cv2.GaussianBlur(np.array(small), (blur, blur), 0), cv2.COLOR_RGB2LAB)
    lab = lab.astype(np.float32)
    lab[..., 0] *= lightness
    e = max(4, WORK // 50)
    sides = (lab[:e], lab[-e:], lab[:, :e], lab[:, -e:])
    border = np.concatenate([side.reshape(-1, 3) for side in sides])
    distance = np.linalg.norm(lab - np.median(border, axis=0), axis=2)
    distance = np.clip(distance * 2, 0, 255).astype(np.uint8)
    return cv2.threshold(distance, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]


def part_box(image: Image.Image, lightness: float = LIGHTNESS[0]) -> Box:
    """(centre, size, angle) of the part in image pixels; the angle is within ±45°."""
    scale = WORK / image.width
    mask = _foreground(image, lightness, blur=5)
    closing, opening = (cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)) for k in (25, 61))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, closing)
    # drops dust and scratches, and pin rows, which would come and go with the light
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, opening)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    keep = [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] > 0.005 * mask.size]
    if not keep:
        return (image.width / 2, image.height / 2), (image.width, image.height), 0.0
    points = cv2.findNonZero(np.isin(labels, keep).astype(np.uint8))
    (cx, cy), (w, h), angle = cv2.minAreaRect(points)
    if abs(angle) > 45:  # OpenCV versions differ in the range they report
        angle, w, h = angle - np.sign(angle) * 90, h, w
    return (cx / scale, cy / scale), (w / scale, h / scale), angle


def crop(image: Image.Image, box: Box, margin: float = 0.18) -> Image.Image:
    """The straightened part with a margin for pins and other thin pieces."""
    centre, (w, h), angle = box
    pad = margin * max(w, h)
    w, h = round(w + 2 * pad), round(h + 2 * pad)
    m = cv2.getRotationMatrix2D(centre, angle, 1.0)
    m[0, 2] += w / 2 - centre[0]
    m[1, 2] += h / 2 - centre[1]
    out = cv2.warpAffine(
        np.array(image.convert("RGB")),
        m,
        (w, h),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REFLECT,
    )
    return Image.fromarray(out)


class PartFinder:
    """Knows the part's size from good photos; every crop has that size."""

    def __init__(self, good: Sequence[Image.Image]) -> None:
        w, h = np.median([part_box(im)[1] for im in good], axis=0)
        self.size = (float(w), float(h))
        self.unusual = float(np.mean([self.locate(im)[1] > 0.1 for im in good]))
        masks = [_foreground(self(im), LIGHTNESS[0], blur=3) for im in good]
        self.presence = np.mean(masks, axis=0, dtype=np.float32) / 255

    @property
    def reliable(self) -> bool:
        """Whether cropping makes sense for this product, judged from good photos alone.

        Loose items, textures and parts that leave the photo have no stable size.
        """
        return self.unusual <= 0.5

    def locate(self, image: Image.Image) -> tuple[Box, float]:
        """The box whose size fits best, and by what share its size is off."""
        best, best_off = None, float("inf")
        for lightness in LIGHTNESS:
            box = part_box(image, lightness)
            off = max(abs(a / b - 1) for a, b in zip(box[1], self.size, strict=True))
            if off < best_off:
                best, best_off = box, off
            if off < 0.03:
                break
        return best, best_off

    def __call__(self, image: Image.Image) -> Image.Image:
        (centre, _, angle), _ = self.locate(image)
        return crop(image, (centre, self.size, angle))

    def region(self, rows: int, columns: int, at_least: float = 0.1) -> np.ndarray:
        """Which cells of a grid over the crop ever contain the part, pins included.

        Everything else is table, where dust would otherwise look like a defect.
        """
        share = cv2.resize(self.presence, (columns, rows), interpolation=cv2.INTER_AREA)
        cells = (share > at_least).astype(np.uint8)
        outlines, _ = cv2.findContours(cells, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        return cv2.drawContours(cells, outlines, -1, 1, cv2.FILLED).astype(bool)
