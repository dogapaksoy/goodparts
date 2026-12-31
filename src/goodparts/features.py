"""Extract features once per backbone, part and image condition, and keep them on disk."""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Sequence
from pathlib import Path

import torch
from PIL import Image

from goodparts.data import Item
from goodparts.detector import Extractor


def extract(extractor: Extractor, items: Sequence[Item], cache: Path | None = None,
            change: Callable[[Image.Image], Image.Image] | None = None, tag: str = "clean",
            batch: int = 16) -> torch.Tensor:  # fmt: skip
    """Half-precision features of ``items``; ``change`` alters each image first (``tag``
    names it in the cache)."""
    path = None
    if cache:
        key = "\n".join([extractor.name, tag, *(str(i.image) for i in items)])
        path = cache / f"{extractor.name}-{hashlib.sha1(key.encode()).hexdigest()[:12]}.pt"
        if path.exists():
            return torch.load(path)
    out = []
    for i in range(0, len(items), batch):
        images = [Image.open(it.image).convert("RGB") for it in items[i : i + batch]]
        if change:
            images = [change(im) for im in images]
        out.append(extractor(images).half())
    features = torch.cat(out)
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.save(features, path)
    return features
