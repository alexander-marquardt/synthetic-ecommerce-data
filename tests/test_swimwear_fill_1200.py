"""How much of its picture each swimwear garment fills, and in what proportions (gen#1200).

``tests/test_retail_swimwear_212.py`` measures every picture of the nine types against
:func:`_floor`: half of the product area, or the garment's own floor in :data:`FLOORS`. This module
says why each of those is lower, and refuses a garment stretched or squashed to fill the square.
"""

from __future__ import annotations

import re

import pytest

from synthetic_ecommerce_data.domains.retail import export, kit, sheet_extent

#: (Product type, drawing param) -> value -> the least its pictures fill, where the garment's true
#: proportions leave more of the square bare. Each is long and narrow, or a low-cut brief that is
#: wide and short: stretched to 50% it no longer looks like itself.
FLOORS = {
    ("Swimsuit", "cut"): {"scoop": 0.38, "plunge": 0.38, "halter": 0.38, "one_shoulder": 0.38},
    ("Bikini Bottoms", "rise"): {"mid": 0.48, "low": 0.43},
    ("Cover-Up", "length"): {"maxi": 0.47},
    ("Changing Robe", "length"): {"full": 0.41},
}  # fmt: skip
#: Shape -> param -> value -> its height over its width, ground shadow left out: at least, at most.
PROPORTIONS = {
    "swimsuit": ("cut", {"scoop": (1.4, 1.7), "plunge": (1.4, 1.7), "halter": (1.4, 1.7),
                         "one_shoulder": (1.4, 1.7)}),
    "tankini": ("length", {"crop": (0.85, 1.05), "hip": (1.2, 1.4), "long": (1.35, 1.6)}),
    "cover_up": ("length", {"mini": (0.7, 1.0), "midi": (0.9, 1.1), "maxi": (1.3, 1.6)}),
    "changing_robe": ("length", {"hip": (0.9, 1.1), "knee": (1.05, 1.3), "full": (1.35, 1.6)}),
    "kids_swimsuit": ("sleeve", {"none": (1.3, 1.6), "short": (0.9, 1.05), "long": (0.9, 1.05)}),
    "bikini_bottoms": ("rise", {"high": (0.75, 0.95), "mid": (0.65, 0.8), "low": (0.55, 0.72)}),
}  # fmt: skip
RED = "#cc2222"


def _drawn(shape: str, base: str = RED, **params: str) -> str:
    return kit.render(shape, kit.Fill("solid", base, "#ffffff", "#ffffff"), params=params)


def _parts(cls: str, svg: str) -> list[str]:
    """What is drawn in each group marked ``cls``."""
    return re.findall(rf'<g class="{cls}">(.*?)</g>', svg)


def _floor(ptype: str, rec: dict, sku: dict) -> float:
    params = export.colorway_drawing(rec, sku).get("params", {})
    named = [
        floors[params[param]]
        for (named_type, param), floors in FLOORS.items()
        if named_type == ptype and params.get(param) in floors
    ]
    return min(named, default=0.5)


def _box(svg: str) -> tuple[float, float, float, float]:
    """What the garment covers, without the sheet and its ground shadow."""
    bare = re.sub(r'<rect width="400".*?/>|<rect x="6".*?/>|<ellipse class="ground".*?/>', "", svg)
    box = sheet_extent.reach(bare)
    assert box
    return box


def _outline_box(d: str) -> tuple[float, float, float, float]:
    return _box(f'<svg xmlns="http://www.w3.org/2000/svg"><path d="{d}"/></svg>')


@pytest.mark.parametrize("shape", PROPORTIONS)
def test_a_garment_keeps_its_true_proportions(shape: str) -> None:
    """Neither stretched nor squashed to fill the square, and a longer one is longer to look at."""
    param, bounds = PROPORTIONS[shape]
    drawn = {}
    for value in bounds:
        x0, y0, x1, y1 = _box(_drawn(shape, **{param: value}))
        drawn[value] = round((y1 - y0) / (x1 - x0), 2)
    assert {v: d for v, d in drawn.items() if not bounds[v][0] <= d <= bounds[v][1]} == {}


@pytest.mark.parametrize("length", ["hip", "knee", "full"])
def test_a_robes_hood_stands_up_over_its_shoulders_round_a_deep_opening(length: str) -> None:
    """A hood, not a collar: clear of the shoulders, taller than wide, open for most of its size."""
    svg = _drawn("changing_robe", length=length)

    def box(cls: str) -> tuple[float, float, float, float]:
        first = re.findall(r'<path d="([^"]+)"', _parts(cls, svg)[0])[0]
        return _outline_box(first)

    x0, y0, x1, y1 = box("hood")
    sleeve = box("sleeve")
    assert sleeve[1] - y0 > 0.55 * (y1 - y0), "it stands clear of the shoulders"
    assert y1 - y0 > 0.95 * (x1 - x0)
    ox0, oy0, ox1, oy1 = box("lining")
    assert (oy1 - oy0) > 0.7 * (y1 - y0) and 0.5 < (ox1 - ox0) / (x1 - x0) < 0.85
    assert x0 < ox0 and ox1 < x1 and y0 < oy0
