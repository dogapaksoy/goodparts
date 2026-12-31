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


def motion_blur(length_share: float) -> Callable[[Image.Image], Image.Image]:
    """The part moved sideways during the exposure."""

    def change(im: Image.Image) -> Image.Image:
        n = max(1, round(length_share * im.width)) | 1
        a = np.pad(np.array(im, np.float32), ((0, 0), (n // 2 + 1, n // 2), (0, 0)), mode="edge")
        c = a.cumsum(axis=1, dtype=np.float64)
        return Image.fromarray(((c[:, n:] - c[:, :-n]) / n).round().clip(0, 255).astype(np.uint8))

    return change


def sensor_noise(sigma: float) -> Callable[[Image.Image], Image.Image]:
    def change(im: Image.Image) -> Image.Image:
        a = np.array(im, np.float32)
        a += np.random.default_rng(0).normal(0, sigma, a.shape)
        return Image.fromarray(a.round().clip(0, 255).astype(np.uint8))

    return change


def warm_light(share: float) -> Callable[[Image.Image], Image.Image]:
    gain = np.array([1 + share, 1, 1 - share], np.float32)
    return lambda im: Image.fromarray(
        (np.array(im, np.float32) * gain).round().clip(0, 255).astype(np.uint8)
    )


CONDITIONS: dict[str, Callable[[Image.Image], Image.Image] | None] = {
    "clean": None,
    "darker": light(0.6),
    "brighter": light(1.4),
    "defocus": defocus(0.003),
    "camera moved": camera_moved(4, 0.02),
    "motion blur": motion_blur(0.008),
    "sensor noise": sensor_noise(15),
    "warm light": warm_light(0.15),
}

# Altered copies of the good photos that can be added at setup. All are milder than the test
# conditions; motion blur, noise, colour and camera position are left out on purpose, to see
# whether the benefit carries over to changes nobody thought of.
SETUP_VARIANTS: dict[str, Callable[[Image.Image], Image.Image]] = {
    "setup darker": light(0.8),
    "setup brighter": light(1.2),
    "setup defocus": defocus(0.0015),
}
