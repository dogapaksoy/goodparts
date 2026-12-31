"""What changes on a real line after the system was set up: light, focus, camera position."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


def light(factor: float) -> Callable[[Image.Image], Image.Image]:
    return lambda im: ImageEnhance.Brightness(im).enhance(factor)


def defocus(radius_share: float) -> Callable[[Image.Image], Image.Image]:
    """Gaussian blur; the radius is a share of the image width."""
    return lambda im: im.filter(ImageFilter.GaussianBlur(radius_share * im.width))


def camera_moved(degrees: float, shift: float) -> Callable[[Image.Image], Image.Image]:
    """Rotate and shift at the same scale. The background is mirrored outwards first, so no
    black corner enters the image: a detector would report the corner, not the movement."""

    def change(im: Image.Image) -> Image.Image:
        w, h = im.size
        m = round(0.12 * max(w, h))
        wide = Image.fromarray(np.pad(np.array(im), ((m, m), (m, m), (0, 0)), mode="reflect"))
        moved = wide.rotate(degrees, Image.Resampling.BICUBIC)
        x, y = m + round(shift * w), m + round(shift * h)
        return moved.crop((x, y, x + w, y + h))

    return change


CONDITIONS: dict[str, Callable[[Image.Image], Image.Image] | None] = {
    "clean": None,
    "darker": light(0.6),
    "brighter": light(1.4),
    "defocus": defocus(0.003),
    "camera moved": camera_moved(4, 0.02),
}
