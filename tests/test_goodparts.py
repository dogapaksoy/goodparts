import numpy as np
import torch
from PIL import Image

from goodparts.conditions import CONDITIONS
from goodparts.data import load
from goodparts.detector import Detector


def test_conditions_keep_size_and_add_no_artificial_border():
    for size in [(1562, 960), (1070, 1404)]:
        white = Image.new("RGB", size, "white")
        moved = CONDITIONS["camera moved"](white)
        assert moved.size == size
        assert np.array(moved).min() > 250


def test_patch_unlike_any_good_patch_raises_the_score():
    good = torch.nn.functional.normalize(torch.randn(4, 100, 8), dim=-1)
    d = Detector(bank_size=1000).fit(good)
    odd = good[:1].clone()
    odd[0, 0] = -odd[0].mean(0) / odd[0].mean(0).norm()
    clean, defect = d.score(d.distances(torch.cat([good[:1], odd])))
    assert clean < 1e-5 < defect


def test_calibration_images_are_good_and_disjoint_from_training(tmp_path):
    rows = ["object,split,label,image,mask"]
    rows += [f"p,train,normal,{i}.jpg," for i in range(10)] + ["p,test,anomaly,x.jpg,x.png"]
    (tmp_path / "1cls.csv").write_text("\n".join(rows))
    s = load(tmp_path, "p")
    assert (len(s.train), len(s.calibration), len(s.test)) == (8, 2, 1)
    assert not {i.image for i in s.train} & {i.image for i in s.calibration}
    assert s.test[0].defect and s.test[0].mask.name == "x.png"
