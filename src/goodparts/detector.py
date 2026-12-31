"""Defect detection by comparison with good parts (PatchCore, Roth et al., 2022).

A pretrained network turns an image into a grid of patch features. The patches of good
parts form a memory bank; a new patch is suspicious if nothing in the bank looks like it.
Nothing is trained, so a new part needs only photos of good examples.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import timm
import torch
import torch.nn.functional as F
from PIL import Image

MEAN = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)


@dataclass(frozen=True)
class Backbone:
    model: str
    size: int
    layers: tuple[int, ...] = ()  # feature stages of a CNN; empty for a ViT


BACKBONES = {
    "wrn50": Backbone("wide_resnet50_2.tv_in1k", 224, (2, 3)),
    "wrn50-448": Backbone("wide_resnet50_2.tv_in1k", 448, (2, 3)),
    "resnet18": Backbone("resnet18.a1_in1k", 224, (2, 3)),
    "dinov2-s": Backbone("vit_small_patch14_dinov2.lvd142m", 448),
}


def to_tensor(image: Image.Image, size: int) -> torch.Tensor:
    image = image.convert("RGB").resize((size, size), Image.Resampling.BICUBIC)
    x = torch.from_numpy(np.array(image)).permute(2, 0, 1).float() / 255
    return (x - MEAN) / STD


class Extractor:
    """Images -> L2-normalised patch features of shape (n, h * w, d)."""

    def __init__(self, name: str) -> None:
        self.name, self.spec = name, BACKBONES[name]
        kw = {"features_only": True, "out_indices": self.spec.layers} if self.spec.layers else {
            "img_size": self.spec.size
        }  # fmt: skip
        self.net = timm.create_model(self.spec.model, pretrained=True, **kw).eval()

    @torch.inference_mode()
    def __call__(self, images: Sequence[Image.Image]) -> torch.Tensor:
        x = torch.stack([to_tensor(im, self.spec.size) for im in images])
        if not self.spec.layers:
            f = self.net.forward_features(x)[:, self.net.num_prefix_tokens :]
            return F.normalize(f, dim=-1)
        # local average pooling makes patch features robust to small shifts
        maps = [F.avg_pool2d(m, 3, 1, 1) for m in self.net(x)]
        grid = maps[0].shape[-2:]
        maps = [F.interpolate(m, size=grid, mode="bilinear", align_corners=False) for m in maps]
        f = torch.cat([F.normalize(m, dim=1) for m in maps], dim=1)
        return F.normalize(f.flatten(2).transpose(1, 2), dim=-1)


class Detector:
    def __init__(self, bank_size: int = 60_000, top: float = 0.01, seed: int = 0) -> None:
        self.bank_size, self.top, self.seed = bank_size, top, seed
        self.bank = torch.empty(0)

    def fit(self, features: torch.Tensor) -> Detector:
        """``features``: (images, patches, d) of good parts."""
        flat = features.reshape(-1, features.shape[-1]).float()
        if len(flat) > self.bank_size:
            g = torch.Generator().manual_seed(self.seed)
            flat = flat[torch.randperm(len(flat), generator=g)[: self.bank_size]]
        self.bank = flat
        return self

    @torch.inference_mode()
    def distances(self, features: torch.Tensor) -> torch.Tensor:
        """Cosine distance of every patch to its nearest good patch: (images, patches)."""
        return torch.stack([1 - (f.float() @ self.bank.T).max(dim=1).values for f in features])

    def score(self, distances: torch.Tensor) -> torch.Tensor:
        """One score per image: the mean of its most suspicious patches."""
        k = max(1, round(distances.shape[1] * self.top))
        return distances.topk(k, dim=1).values.mean(dim=1)
