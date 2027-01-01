import numpy as np
import torch
from PIL import Image

from goodparts.conditions import CONDITIONS
from goodparts.data import load
from goodparts.detector import Detector, input_size
from goodparts.focus import FocusCheck
from goodparts.locate import PartFinder, part_box
from goodparts.report import summary


def test_conditions_keep_size_and_add_no_artificial_border():
    for size in [(1562, 960), (1070, 1404)]:
        white = Image.new("RGB", size, "white")
        assert np.array(CONDITIONS["camera moved"](white)).min() > 250
        assert all(f(white).size == size for f in CONDITIONS.values() if f)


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


def test_moved_part_is_straightened_and_cropped():
    photo = Image.new("RGB", (1400, 1000), (60, 60, 60))
    photo.paste((20, 80, 200), (400, 350, 1000, 700))
    centre, size, angle = part_box(photo)
    assert abs(angle) < 1 and abs(size[0] - 600) < 20 and abs(size[1] - 350) < 20
    moved = photo.rotate(5, fillcolor=(60, 60, 60))
    (cx, cy), size, angle = part_box(moved)
    assert 4 < abs(angle) < 6 and abs(size[0] - 600) < 20
    before, after = (
        np.array(PartFinder([photo])(im).resize((200, 120)), int) for im in (photo, moved)
    )
    assert abs(before - after).mean() < 6


def test_threshold_uses_good_calibration_parts_only():
    rows = [
        {"part": "p", "role": "calibration", "condition": "clean", "defect": 0, "score": s / 100}
        for s in range(100)
    ]
    rows += [
        {"part": "p", "role": "test", "condition": "clean", "defect": d, "score": s}
        for d, s in [(0, 0.1), (0, 0.99), (1, 0.98), (1, 0.2)]
    ]
    (row,) = summary(rows)
    assert row["false_alarms"] == 0.5 and row["caught"] == 0.5


def test_input_keeps_proportions_at_equal_cost():
    w, h = input_size(Image.new("RGB", (1300, 900)), 448, 14)
    assert w % 14 == h % 14 == 0
    assert abs(w / h - 13 / 9) < 0.08 and abs(w * h / 448**2 - 1) < 0.06


def test_blur_is_noticed_and_darkness_is_not_mistaken_for_it():
    noise = np.random.default_rng(0).integers(0, 255, (75, 100, 3), np.uint8)
    photo = Image.fromarray(noise).resize((1200, 900), Image.Resampling.NEAREST)
    check = FocusCheck([photo])
    assert check.blurred(CONDITIONS["defocus"](photo))
    assert not check.blurred(CONDITIONS["darker"](photo))


def test_region_covers_the_part_without_holes_and_ignores_the_table():
    photo = Image.new("RGB", (1400, 1000), (60, 60, 60))
    photo.paste((20, 80, 200), (400, 350, 1000, 700))
    photo.paste((60, 60, 60), (650, 480, 750, 570))  # a chip as dark as the table
    region = PartFinder([photo]).region(25, 40)
    assert region[12, 20] and not region[0].any() and not region[:, 0].any()
    assert 0.35 < region.mean() < 0.6


def test_setup_check_rejects_products_without_a_stable_size():
    rng = np.random.default_rng(0)
    fixed, loose = [], []
    for _ in range(8):
        for photos, w, h in ((fixed, 600, 350), (loose, *rng.integers(200, 900, 2))):
            photo = Image.new("RGB", (1400, 1000), (60, 60, 60))
            x, y = rng.integers(100, 400), rng.integers(50, 90)
            photo.paste((20, 80, 200), (int(x), int(y), int(x + w), int(y + h)))
            photos.append(photo)
    assert PartFinder(fixed).reliable
    assert not PartFinder(loose).reliable
