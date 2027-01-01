"""Lights, clocks, flowers, trays and door stops are lit, shaded and fill half the area (#1205).

Slice 1 of gen#1205: the four light fittings of ``kit_lighting`` (floor lamp, desk lamp, ceiling
light, wall light) and four shapes of ``kit_decor`` (clock, artificial flowers, decorative tray,
door stop). Every SKU of every built template that draws one of them is rendered on the plain
sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_plants_fill_1372.py`` does for the house plants: it fills half the product area, with
a highlight and a shadow, and is not flat (#1516). The built templates draw only some forms of
each shape, so every other combination of its params is drawn and measured too. A light that is a
pole or an arm with a shade cannot fill half its frame in its true outline, so it holds its own
measured floor (:data:`FLOORS`)."""

from __future__ import annotations

import functools
import itertools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    kit_decor,
    scale,
)

#: The shape each type of the slice draws, and the type.
TYPES = {
    "ceiling_light": "Ceiling Light",
    "clock": "Clock",
    "desk_lamp": "Desk Lamp",
    "door_stop": "Door Stop",
    "floor_lamp": "Floor Lamp",
    "stems": "Artificial Flowers",
    "trinket_tray": "Decorative Tray",
    "wall_light": "Wall Light",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "ceiling_light": 40, "clock": 40, "desk_lamp": 12, "door_stop": 8, "floor_lamp": 40,
    "stems": 30, "trinket_tray": 25, "wall_light": 18,
}  # fmt: skip
FLOOR = 0.50
#: A shape's own measured floor, under :data:`FLOOR`, with its reason in the comment above it.
FLOORS: dict[str, float] = {
    # A floor lamp is a pole on a base under one shade: the task lamp (a cone on an angled arm)
    # paints 39.5%, the arc and the uplighter about 41.5%, with the shade drawn as large as its
    # pole allows and its pool of light.
    "floor_lamp": 0.39,
    # A desk lamp is a base, a thin neck and a head: the gooseneck's slim head paints 34.7%, the
    # adjustable and the clamp-on arms about 41%.
    "desk_lamp": 0.34,
    # A ceiling light with one spotlight is one can on a bar (40.0%), and a five-arm chandelier is
    # five small shades on open arms (43.2%); every pendant, flush and semi-flush light fills half.
    "ceiling_light": 0.40,
    # A swing-arm wall light is a back plate, two thin arms and a cone (33.0%); the sconce and the
    # picture light fill half.
    "wall_light": 0.33,
}
#: Every value of every param each shape draws (a finish only colors the metal: one is drawn).
PARAMS: dict[str, dict[str, tuple[str, ...]]] = {
    "ceiling_light": {
        "kind": ("pendant", "flush", "semi-flush", "chandelier", "spotlight bar"),
        "lights": ("1", "2", "3", "4", "5"),
    },
    "clock": {"type": ("wall", "mantel", "alarm")},
    "desk_lamp": {"arm": ("adjustable", "gooseneck", "clamp-on"), "base": ("round", "pad")},
    "door_stop": {"kind": ("wedge", "weighted")},
    "floor_lamp": {"style": ("arc", "tripod", "uplighter", "task", "mother-and-child")},
    "stems": {
        "flower": ("eucalyptus", "peony", "rose", "pampas"),
        "holder": ("loose", "vase"),
    },
    "trinket_tray": {"outline": ("round", "rectangular")},
    "wall_light": {
        "kind": ("sconce", "swing arm", "picture light"),
        "power": ("hardwired", "plug-in", "rechargeable"),
    },
}


def _short(shape: str, got: pf.Measure) -> bool:
    return got.cover < FLOORS.get(shape, FLOOR) or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape]
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked, recs = [], 0, _templates(shape)
    assert recs, f"the built templates draw no {shape}"
    for rec in recs:
        # NON-EMPTY-BY: a built template holds at least one SKU, and FEWEST counts them below.
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(shape, got):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, forms = [], list(itertools.product(*PARAMS[shape].values()))
    assert forms
    for values in forms:
        params = dict(zip(PARAMS[shape], values, strict=True))
        got = pf.measure(_drawn(shape, **params), pf.TURN_AREA)
        if _short(shape, got):
            short.append((params, got))
    assert short == []


def test_a_named_floor_is_under_the_floor_and_names_a_shape_of_the_slice():
    assert set(FLOORS) <= set(TYPES)
    assert all(0 < floor < FLOOR for floor in FLOORS.values())


#: The fill floor does not see a wrong flower or holder, so the tests below read the bunch's parts.
_PAINT = "#c8312e"
_FILL = kit.Fill("solid", _PAINT, "#ffffff", "#f2d14b")


def _stems(flower: str, holder: str = "loose") -> list[str]:
    return kit_decor.stems(_PAINT, _FILL, None, flower=flower, holder=holder)


def test_only_a_vase_is_drawn_in_glass():
    glass = 'fill="#dfe8ea"'
    assert any(glass in part for part in _stems("rose", "vase"))
    assert not any(glass in part for part in _stems("rose", "loose"))


@pytest.mark.parametrize(("flower", "radius"), [("peony", 46), ("rose", 40)])
def test_a_peony_bloom_is_drawn_larger_than_a_rose(flower, radius):
    x, y = kit_decor.BLOOMS[0]
    dark = kit_decor._shade(_PAINT, 0.3)
    bloom = kit_decor._bloom(flower, x, y, radius, _PAINT, dark)
    drawn = _stems(flower)
    at = drawn.index(bloom[0]) if bloom[0] in drawn else None
    assert at is not None, f"no {flower} bloom of radius {radius} at {x}, {y}"
    assert drawn[at : at + len(bloom)] == bloom


@pytest.mark.parametrize(("flower", "plumes"), [("pampas", 10), ("eucalyptus", 0)])
def test_only_pampas_is_drawn_with_plume_lines(flower, plumes):
    assert sum('stroke-opacity=".45"' in part for part in _stems(flower)) == plumes


def test_eucalyptus_leaves_grow_inside_the_head_and_not_at_its_corners():
    leaf = re.compile(r'<ellipse cx="([\d.]+)" cy="([\d.]+)" rx="19(?:\.0)?"')
    leaves = {(float(m[1]), float(m[2])) for m in map(leaf.match, _stems("eucalyptus")) if m}
    # The middle and the left end of the two top rows: the head is round, so its corners are bare.
    assert {(224.0, 60.0), (210.0, 94.0)} <= leaves
    assert not {(86.0, 60.0), (72.0, 94.0)} & leaves
