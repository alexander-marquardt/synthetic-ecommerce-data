"""The drawings of puffers, gilets, bombers, utility jackets, shackets, windbreakers, hoodies and
boleros (#1204), without a build: what each cut shows, what a record's title adds to it, and the
picture of every cut as it was looked at.

A cut that is changed fails :func:`test_a_cut_keeps_the_drawing_that_was_looked_at`: look at the new
picture, then write the file again with ``uv run python tests/test_jacket_drawings_1204.py``.
"""

from __future__ import annotations

import hashlib
import inspect
import json
import re
from collections.abc import Callable
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import (
    details,
    jacket_looks,
    kit,
    kit_jacket_parts,
    kit_outerwear,
    sheet_extent,
    size_ladder,
    textured_looks,
)
from synthetic_ecommerce_data.domains.retail import kit_textured_jackets as jackets
from synthetic_ecommerce_data.domains.retail import kit_textured_puffers as puffers

PINS = Path(__file__).parent / "data" / "jacket_forms_1204.json"
SHAPES: dict[str, Callable[..., list[str]]] = {**puffers.SHAPES, **jackets.SHAPES}
BLUE, NAVY, CREAM = "#2f6db5", "#1d2a4a", "#f4f1ea"

#: Every cut a record can ask for, and the cloths and trims that change what is drawn on it.
CUTS: list[tuple[str, dict[str, str]]] = [
    *[
        ("puffer", {"length": length, "hood": hood, "quilt": quilt, "build": build})
        for length in ("regular", "cropped", "longline")
        for hood in ("no", "yes")
        for quilt in ("channel", "diamond")
        for build in puffers.BAFFLES
    ],
    ("puffer", {"collar": "funnel", "cloth": "gloss"}),
    ("puffer", {"cloth": "ripstop"}),
    ("puffer", {"cloth": "matte"}),
    *[("gilet", {"padding": p}) for p in ("padded", "quilted", "fleece")],
    ("gilet", {"padding": "quilted", "cloth": "twill"}),
    *[("bomber_jacket", {"length": a, "hood": b}) for a, b in jackets.BOMBERS],
    *[("bomber_jacket", {"quilt": q, "build": "flight"}) for q in ("none", "channel", "diamond")],
    *[("bomber_jacket", {"trim": t}) for t in ("own", "contrast", "satin")],
    ("bomber_jacket", {"build": "baseball", "cloth": "wool"}),
    *[
        ("utility_jacket", {"pockets": p, "collar": c, "cloth": w})
        for p in ("2", "4")
        for c in ("point", "stand")
        for w in ("twill", "denim", "cord")
    ],
    *[("shacket", {"teddy": t}) for t in ("no", "yes")],
    ("shacket", {"cloth": "cord"}),
    *[("windbreaker", {"zip": z, "hood": h}) for z in ("full", "half") for h in ("no", "yes")],
    *[("hoodie", {"zip": z}) for z in ("pullover", "through")],
    *[
        ("bolero", {"style": s, "sleeve": w})
        for s in ("bolero", "shrug")
        for w in ("long", "three_quarter", "short", "none")
    ],
    ("bolero", {"style": "cape", "sleeve": "none"}),
    *[("bolero", {"sleeve": "short", "cloth": c}) for c in ("lace", "satin", "leather")],
]
FILLS = {
    "blue": kit.Fill("solid", BLUE, "#333333"),
    "navy": kit.Fill("solid", NAVY, "#333333"),
    "cream": kit.Fill("solid", CREAM, "#b9b4a6"),
    "check": kit.Fill("gingham", "#c8322b", "#2a2a2e"),
}


def _name(shape: str, params: dict[str, str]) -> str:
    return " ".join([shape, *(f"{k}={v}" for k, v in params.items())])


IDS = [_name(*cut).replace(" ", "-") for cut in CUTS]


def _draw(shape: str, params: dict[str, str] | None = None, color: str = "blue") -> str:
    fill = FILLS[color]
    paint = fill.base if fill.pattern == "solid" else "url(#fill-p)"
    return "".join(SHAPES[shape](paint, fill, None, **(params or {})))


def _box(svg: str) -> tuple[float, float, float, float]:
    box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{svg}</svg>')
    assert box is not None, svg[:200]
    return box


def _group(svg: str, cls: str) -> str:
    """The group marked ``cls``, with what it holds."""
    start = svg.index(f'<g class="{cls}">')
    depth = 0
    for tag in re.finditer(r"<g\b|</g>", svg[start:]):
        depth += 1 if tag.group() == "<g" else -1
        if not depth:
            return svg[start : start + tag.end()]
    raise AssertionError(f"{cls} is not closed")


def _pins() -> dict[str, str]:
    return {
        f"{_name(*cut)} {color}": hashlib.sha1(_draw(*cut, color).encode()).hexdigest()[:12]
        for cut in CUTS
        for color in FILLS
    }


def test_a_cut_keeps_the_drawing_that_was_looked_at():
    looked_at = json.loads(PINS.read_text())
    drawn = _pins()
    assert len(drawn) >= 250
    assert set(drawn) == set(looked_at)
    changed = [name for name, pin in drawn.items() if looked_at[name] != pin]
    assert changed == [], "look at each, then write the pins again (the module's docstring)"


@pytest.mark.parametrize("cut", CUTS, ids=IDS)
def test_a_jacket_is_lit_stands_on_a_shadow_and_stays_on_the_sheet(cut):
    svg = _draw(*cut)
    assert svg.count('class="ground"') == 1
    assert 'stop-color="#ffffff"' in svg and 'stop-color="#000000"' in svg
    x0, y0, x1, y1 = _box(svg)
    assert x0 >= 8 and y0 >= 8 and x1 <= 392 and y1 <= 392, (x0, y0, x1, y1)


@pytest.mark.parametrize("cut", CUTS, ids=IDS)
def test_a_jacket_is_outlined_in_the_kits_ink_and_never_in_its_cloths_color(cut):
    """A house style recolors ink outlines only (gen#849)."""
    pieces = re.findall(rf'<path [^>]*fill="{BLUE}"[^>]*>', _draw(*cut))
    assert len(pieces) >= 3
    strokes = [re.search(r' stroke="([^"]*)"', p) for p in pieces]
    assert {s.group(1) for s in strokes if s} <= {kit.INK, "#000000"}
    assert sum(s is not None and s.group(1) == kit.INK for s in strokes) >= 2


def _body(length: str, hood: str = "no", quilt: str = "channel") -> float:
    """How many times as long as it is wide the body of that puffer is."""
    svg = _draw("puffer", {"length": length, "hood": hood, "quilt": quilt})
    x0, y0, x1, y1 = _box(_group(svg, f"hem-{length}"))
    fit = puffers.FITS[length, hood == "yes"]
    return (y1 - y0) / (2 * fit.skirt) if x1 > x0 else 0.0


@pytest.mark.parametrize("hood", ["no", "yes"])
def test_a_longline_puffer_is_a_coats_length_and_a_cropped_one_ends_at_the_waist(hood):
    regular, long, cropped = (_body(n, hood) for n in ("regular", "longline", "cropped"))
    assert 1.1 <= regular <= 1.4
    assert long >= 1.24 * regular
    assert cropped <= 0.85 * regular


def test_a_longline_puffers_cuffs_end_well_above_its_hem_and_a_cropped_ones_below_it():
    assert puffers.FITS, "the cuts of a puffer"
    for (length, hooded), fit in puffers.FITS.items():
        cuffs = (fit.end - fit.top) / (fit.hem - fit.top)
        wanted = {"longline": (0.55, 0.72), "regular": (0.85, 1.0), "cropped": (1.05, 1.35)}
        low, high = wanted[length]
        assert low <= cuffs <= high, (length, hooded, cuffs)


@pytest.mark.parametrize(
    ("shape", "params"),
    [
        ("puffer", {"hood": "yes"}),
        ("puffer", {"hood": "yes", "length": "longline"}),
        ("bomber_jacket", {"hood": "yes"}),
        ("windbreaker", {"hood": "yes"}),
        ("hoodie", {}),
    ],
)
def test_a_hood_stands_up_behind_the_neck_round_a_dark_face_opening(shape, params):
    """A hood, not a collar: far taller than one, about as tall as it is wide, and open."""
    svg = _draw(shape, params)
    hood = _group(svg, "hood")
    x0, y0, x1, y1 = _box(hood)
    collar = _box("".join(kit_jacket_parts.stand(jackets.HOODIE, BLUE, "", BLUE, 25)))
    assert y1 - y0 >= 2.2 * (collar[3] - collar[1])
    assert 0.8 <= (y1 - y0) / (x1 - x0) <= 1.3
    lining = re.findall(r'd="([^"]*)" fill="(#\w{6})" stroke="[^"]*" stroke-width="2.6"', hood)
    assert len(lining) == 1 and lining[0][1] != BLUE
    fx0, fy0, fx1, fy1 = _box(f'<path d="{lining[0][0]}" fill="#000"/>')
    assert fy1 - fy0 >= 0.55 * (y1 - y0) and fx1 - fx0 >= 0.5 * (x1 - x0)
    assert svg.count('class="eyelet"') == 2, "its drawcord"


def test_a_jacket_without_a_hood_draws_none():
    for shape in ("puffer", "bomber_jacket", "windbreaker"):
        svg = _draw(shape)
        assert 'class="hood"' not in svg and 'class="eyelet"' not in svg, shape


def test_the_three_types_of_the_puffer_shape_are_three_drawings():
    seams = {b: _draw("puffer", {"build": b}).count('class="channel"') for b in puffers.BAFFLES}
    assert seams["coat"] > seams["jacket"] > seams["puffer"] >= 12
    assert len({_draw("puffer", {"build": b}) for b in puffers.BAFFLES}) == 3


def test_a_quilting_is_its_own_seams():
    for shape, param in (("puffer", "quilt"), ("gilet", "padding")):
        own = {"quilt": ("channel", "diamond"), "padding": ("padded", "quilted")}[param]
        channel, diamond = (_draw(shape, {param: value}) for value in own)
        assert 'class="channel"' in channel and 'class="diamond"' not in channel
        assert 'class="diamond"' in diamond and 'class="channel"' not in diamond


def test_diamond_seams_end_at_the_edge_of_the_piece():
    square = "M100,100 L200,100 L200,200 L100,200 Z"
    x0, y0, x1, y1 = _box(kit_jacket_parts.diamonds(square, "#000000", 20))
    assert 98 <= x0 <= 102 and 98 <= y0 <= 102 and 198 <= x1 <= 202 and 198 <= y1 <= 202
    ring = kit_jacket_parts.outline(square)
    assert ring == [(100, 100), (200, 100), (200, 200), (100, 200)]
    assert kit_jacket_parts.holds(ring, 150, 151)
    assert not kit_jacket_parts.holds(ring, 99, 151) and not kit_jacket_parts.holds(ring, 201, 151)


@pytest.mark.parametrize(
    ("shape", "params", "pockets"),
    [
        ("puffer", {}, 2), ("gilet", {}, 2), ("bomber_jacket", {}, 2),
        ("utility_jacket", {"pockets": "2"}, 2), ("utility_jacket", {"pockets": "4"}, 4),
        ("windbreaker", {"zip": "full"}, 2), ("windbreaker", {"zip": "half"}, 1),
        ("shacket", {}, 2), ("hoodie", {}, 1),
    ],
)  # fmt: skip
def test_a_jacket_has_its_pockets(shape, params, pockets):
    assert _draw(shape, params).count('class="pocket"') == pockets


def test_a_field_jacket_has_shoulder_straps_and_a_chore_jacket_none():
    field, chore = (_draw("utility_jacket", {"pockets": p}) for p in "42")
    assert field.count('class="epaulette"') == 2 and 'class="epaulette"' not in chore
    assert field.count('class="button"') == chore.count('class="button"') == 5


def test_a_half_zip_stops_on_the_chest_and_a_full_one_runs_to_the_hem():
    ends = {}
    for kind in ("full", "half"):
        svg = _draw("windbreaker", {"zip": kind})
        ends[kind] = _box(_group(svg, f"zip zip-{kind}"))[3]
    fit = jackets.SHELLS["no"]
    assert ends["full"] >= fit.hem > ends["half"] + 60


def test_only_a_zip_through_hoodie_has_a_zip():
    assert 'class="zip zip-through"' in _draw("hoodie", {"zip": "through"})
    assert "zip" not in _draw("hoodie")


def test_a_teddy_shacket_and_a_fleece_gilet_have_a_pile():
    assert 'class="pile"' in _draw("shacket", {"teddy": "yes"})
    assert 'class="pile"' not in _draw("shacket")
    assert 'class="pile"' in _draw("gilet", {"padding": "fleece"})
    assert 'class="pile"' not in _draw("gilet")


def test_a_bolero_a_shrug_and_a_cape_are_three_garments():
    bolero, shrug, cape = (_draw("bolero", {"style": s}) for s in ("bolero", "shrug", "cape"))
    assert 'class="hem-bolero"' in bolero and 'id="jk-knit"' not in bolero
    assert 'class="hem-shrug"' in shrug and 'id="jk-knit"' in shrug
    assert 'class="cape"' in cape and cape.count('class="clasp" cx') == 2
    assert "sleeve" not in cape and bolero.count('class="sleeve sleeve-long"') == 2
    assert "sleeve" not in _draw("bolero", {"sleeve": "none"})


def test_a_baseball_bombers_sleeves_are_pale_and_dark_on_a_pale_one():
    dark, pale = (_draw("bomber_jacket", {"build": "baseball"}, c) for c in ("navy", "cream"))
    assert dark.count('fill="#efe9dc"') == 2 and pale.count('fill="#3d4654"') == 2


def test_a_check_bombers_ribs_are_the_checks_second_color():
    accent = FILLS["check"].accent
    assert _draw("bomber_jacket", {}, "check").count(f'fill="{accent}"') >= 5
    assert _draw("bomber_jacket", {}, "blue").count('fill="#333333"') == 0
    assert _draw("bomber_jacket", {"trim": "contrast"}, "blue").count('fill="#333333"') >= 4


def test_a_dark_jackets_seams_are_lighter_than_it():
    assert kit_jacket_parts.dark(NAVY) and not kit_jacket_parts.dark(BLUE)
    light = sum(int(kit_jacket_parts.seam(NAVY)[i : i + 2], 16) for i in (1, 3, 5))
    deep = sum(int(kit_jacket_parts.seam(BLUE)[i : i + 2], 16) for i in (1, 3, 5))
    assert light > 0x1D + 0x2A + 0x4A and deep < 0x2F + 0x6D + 0xB5


@pytest.mark.parametrize("shape", SHAPES)
def test_a_named_hem_is_the_jackets_own_and_keeps_its_ribs(shape):
    fill = kit.Fill("solid", BLUE, detail=("hem", "#c8322b"))
    params = {"style": "cape"} if shape == "bolero" else {}
    drawn = SHAPES[shape](BLUE, fill, None, **params)
    colored = details.overlay(shape, fill, drawn, BLUE, "t")
    assert colored.count('data-part="hem"') >= 1 and "mask" not in colored
    ribs = colored.count('stroke="#000000"')
    assert (ribs >= 20) == (shape in ("bomber_jacket", "hoodie", "windbreaker")), (shape, ribs)


def test_the_kits_draw_the_shapes_from_here():
    kit.register_all()
    for shape, draw in SHAPES.items():
        assert kit.shapes()[shape] is draw, shape
    assert kit_outerwear.bomber_jacket is jackets.bomber_jacket


# --------------------------------------------------------------------------
# What a record adds
# --------------------------------------------------------------------------


def _rec(ptype: str, shape: str, title: str, **params: str) -> dict:
    drawing: dict = {"shape": shape}
    if params:
        drawing["params"] = params
    return {"product_type": ptype, "title": title, "drawing": drawing}


@pytest.mark.parametrize(
    ("rec", "own"),
    [
        (_rec("Coat", "puffer", "Womens Glossy Nylon Relaxed Fit Longline Puffer Jacket"),
         {"length": "longline", "cloth": "gloss", "build": "coat"}),
        (_rec("Coat", "puffer", "Womens Matte Nylon Funnel Neck Puffer Jacket"),
         {"collar": "funnel", "cloth": "matte", "build": "coat"}),
        (_rec("Jacket", "puffer", "Mens Hooded Puffer Jacket"), {"hood": "yes", "build": "jacket"}),
        (_rec("Puffer Jacket", "puffer", "Cropped Diamond Quilted Puffer Jacket",
              length="cropped", hood="no", quilt="channel"), {"build": "puffer"}),
        (_rec("Gilet", "gilet", "Quilted Gilet", padding="quilted"), {"cloth": "twill"}),
        (_rec("Gilet", "gilet", "Padded Gilet", padding="padded"), {}),
        (_rec("Jacket", "bomber_jacket", "Mens Satin Finish Bomber Jacket"),
         {"cloth": "satin", "build": "flight"}),
        (_rec("Bomber Jacket", "bomber_jacket", "Baseball Bomber Jacket"),
         {"cloth": "wool", "build": "baseball"}),
        (_rec("Bomber Jacket", "bomber_jacket", "Hooded Check Bomber Jacket"), {"hood": "yes"}),
        (_rec("Bomber Jacket", "bomber_jacket", "Check Bomber Jacket with Contrast Collar"),
         {"trim": "contrast"}),
        (_rec("Utility Jacket", "utility_jacket", "Denim Chore Jacket"), {"cloth": "denim"}),
        (_rec("Shacket", "shacket", "Corduroy Shacket"), {"cloth": "cord"}),
        (_rec("Windbreaker", "windbreaker", "Packable Windbreaker"), {"cloth": "ripstop"}),
        (_rec("Hoodie", "hoodie", "Mens Fleece Pullover Hoodie"), {"cloth": "fleece"}),
        (_rec("Hoodie", "hoodie", "Brown Denim Hoodie"), {}),
        (_rec("Bolero", "bolero", "Lace Bolero"), {"cloth": "lace"}),
        (_rec("Tee", "tshirt", "Hooded Longline Tee"), {}),
        ({"title": "Longline Puffer Jacket"}, {}),
    ],
)  # fmt: skip
def test_a_record_is_cut_as_its_title_and_type_say(rec, own):
    assert jacket_looks.params(rec) == own
    assert textured_looks.params(rec) == own


def test_every_value_of_the_tables_is_one_its_drawing_takes():
    checked = 0
    assert jacket_looks.CUTS, "the words of a title that are read"
    for shape, cuts in jacket_looks.CUTS.items():
        assert cuts, shape
        plain, own = _draw(shape), inspect.signature(SHAPES[shape]).parameters
        for param, rows in cuts.items():
            assert rows, (shape, param)
            for _, value in rows:
                same = _draw(shape, {param: value}) == plain
                assert same == (value == own[param].default), (shape, param, value)
                checked += 1
    assert checked >= 50


def test_the_smallest_jacket_is_drawn_near_the_size_of_the_largest():
    assert {shape: size_ladder.BOTTOMS[shape] for shape in SHAPES} == dict.fromkeys(SHAPES, 0.88)


if __name__ == "__main__":
    PINS.write_text(json.dumps(_pins(), indent=1) + "\n")
