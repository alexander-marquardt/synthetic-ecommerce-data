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
    kit_lighting,
    scale,
    sheet_extent,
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


@pytest.mark.parametrize("holder", ["loose", "vase"])
@pytest.mark.parametrize(
    ("flower", "count"), [("peony", 8), ("rose", 8), ("pampas", 7), ("eucalyptus", 7)]
)
def test_a_bunch_is_drawn_as_separate_stems_that_meet(flower, count, holder):
    """Each stem runs from its own head to one shared point, then to its foot: splayed below the
    tie when loose, inside the vase when not."""
    found = [re.search(r'class="stem" d="M(\S+) L(\S+) L(\S+)"', p) for p in _stems(flower, holder)]
    runs = [m.groups() for m in found if m]
    assert len(runs) == count
    heads, ties, feet = (set(ends) for ends in zip(*runs, strict=True))
    assert len(heads) == count
    assert len(ties) == 1
    feet_y = [float(foot.split(",")[1]) for foot in feet]
    assert feet_y and all((y > 345) == (holder == "loose") for y in feet_y)


@pytest.mark.parametrize(("flower", "radius"), [("peony", 53), ("rose", 49)])
def test_a_peony_bloom_is_drawn_larger_than_a_rose(flower, radius):
    lit = re.compile(rf'<ellipse class="light" [^>]*rx="{radius}\.0"')
    assert sum(bool(lit.search(part)) for part in _stems(flower)) == 8


@pytest.mark.parametrize(
    ("flower", "plumes", "leaves"),
    [("pampas", 7, 0), ("eucalyptus", 0, 70), ("peony", 0, 0), ("rose", 0, 0)],
)
def test_pampas_has_a_plume_and_eucalyptus_five_leaf_pairs_on_each_stem(flower, plumes, leaves):
    drawn = "".join(_stems(flower))
    assert (drawn.count('class="plume"'), drawn.count('class="leaf"')) == (plumes, leaves)


def _points(d: str) -> list[tuple[float, float]]:
    return [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)]


def _inside(x: float, y: float, ring: list[tuple[float, float]]) -> bool:
    """Whether the convex ``ring`` holds the point."""
    sides = [
        (bx - ax) * (y - ay) - (by - ay) * (x - ax)
        for (ax, ay), (bx, by) in itertools.pairwise([*ring, ring[0]])
    ]
    return all(s >= 0 for s in sides) or all(s <= 0 for s in sides)


@pytest.mark.parametrize("arm", ["adjustable", "clamp-on"])
def test_a_desk_lamp_shows_most_of_its_upper_arm_beside_its_shade(arm):
    """The joints are drawn base, elbow, then the shade's pivot; the shade is the last path in
    the paint."""
    parts = kit_lighting.desk_lamp(_PAINT, _FILL, None, arm=arm)
    light_balls = [p for p in parts if 'class="light"' in p and "toy-ball" in p]
    joints = [
        (float(m[1]), float(m[2]))
        for p in light_balls
        if (m := re.search(r'cx="(\S+)" cy="(\S+)"', p))
    ]
    (ex, ey), (hx, hy) = joints[-2:]
    shade = _points([p for p in parts if p.startswith("<path") and f'fill="{_PAINT}"' in p][-1])
    on_arm = [(ex + (hx - ex) * i / 50, ey + (hy - ey) * i / 50) for i in range(51)]
    shown = sum(not _inside(x, y, shade) for x, y in on_arm) / len(on_arm)
    assert shown > 0.5, shown


@pytest.mark.parametrize("arm", ["adjustable", "clamp-on"])
def test_a_desk_lamps_pool_of_light_lies_under_its_frame(arm):
    parts = kit_lighting.desk_lamp(_PAINT, _FILL, None, arm=arm)
    pool = [i for i, p in enumerate(parts) if kit_lighting.GLOW in p]
    frame = [i for i, p in enumerate(parts) if f'fill="{_PAINT}"' in p]
    assert pool and frame
    assert max(pool) < min(frame)


def test_an_arc_floor_lamps_pool_of_light_lies_under_its_base():
    parts = kit_lighting.floor_lamp(_PAINT, _FILL, None, style="arc", finish="brass")
    metal = kit_lighting.finish_color("brass")
    pool = [i for i, p in enumerate(parts) if kit_lighting.GLOW in p]
    frame = [i for i, p in enumerate(parts) if metal in p]
    assert pool and frame
    assert max(pool) < min(frame)


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_stays_on_the_sheet(shape):
    """A plug-in sconce's plug ran 72 units past the sheet; no SKU sells one, so gen#242's sweep of
    the built records did not see it."""
    forms = [
        dict(zip(PARAMS[shape], values, strict=True))
        for values in itertools.product(*PARAMS[shape].values())
    ]
    assert forms
    over = [(p, by) for p in forms if (by := sheet_extent.overrun(_drawn(shape, **p)))]
    assert over == []
