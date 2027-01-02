"""Pet product pictures fill half the product area, lit and shaded (gen#1199, slice 1).

The pet food bags and trays, the treat pouch, the small-pet supply pack, the litter bag and the
bed. Every SKU of every built template that draws one of these shapes is rendered on the plain
sheet and measured with #1129's sweep (``picture_fill_1129.measure``): it fills half the product
area, with a highlight and a shadow, and no one solid color paints most of it. The built templates
draw only some forms of each shape, so every form a shape draws is measured too."""

from __future__ import annotations

import functools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    kit_pet_gear,
    kit_pets,
    pack_scale,
    scale,
)

#: The shape each type of the slice draws, and its types.
TYPES = {
    "dry_pet_food": {"Cat Food", "Dog Food"},
    "wet_pet_food": {"Cat Food", "Dog Food"},
    "dog_treats": {"Dog Treats"},
    "small_pet_supply": {"Small Pet Supply"},
    "cat_litter": {"Cat Litter"},
    "pet_bed": {"Pet Bed"},
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = {
    "dry_pet_food": 50,
    "wet_pet_food": 20,
    "dog_treats": 40,
    "small_pet_supply": 35,
    "cat_litter": 35,
    "pet_bed": 120,
}
#: The shapes drawn as a bag, whose smaller sizes are drawn smaller.
BAGS = ("dry_pet_food", "dog_treats", "small_pet_supply", "cat_litter")
FLOOR = 0.50
#: The tag of a bed's cover, drawn over the bed, with 4 units of air round it.
COVER_TAG = (296, 36, 368, 108)
#: Each form a shape draws: one param and its values (the first word of each table).
FORMS: dict[str, tuple[str, tuple[str, ...]]] = {
    "dry_pet_food": ("animal", ("dog", "cat")),
    "wet_pet_food": ("pack_format", tuple(kit_pets.WET)),
    "dog_treats": ("treat_form", ("dental stick", "dental twist", "biscuit", "training bite")),
    "small_pet_supply": (
        "supply_kind",
        ("flakes", "pellets", "gravel", "hay", "nuggets", "bedding"),
    ),
    "cat_litter": ("litter_type", ("clumping clay", *kit_pets.GRAINS)),
    "pet_bed": ("bed_style", tuple(kit_pet_gear.BEDS)),
}


def pytest_generate_tests(metafunc):
    """One test per shape. A hook, not ``pytest.mark``: the dependency review table counts the
    files that import pytest, and that line conflicts with every other PR that adds one."""
    if "shape" not in metafunc.fixturenames:
        return
    bags_only = metafunc.function is test_a_smaller_bag_is_still_drawn_smaller_than_the_largest
    metafunc.parametrize("shape", BAGS if bags_only else tuple(TYPES))


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] in TYPES[shape]
    ]


def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    templates = _templates(shape)
    assert templates, shape
    for rec in templates:
        assert rec["skus"], f"a {shape} template with no SKU"
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if _short(got):
                short.append((sku["sku"], got))
    assert checked >= FEWEST[shape], (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with ``params``, over its first built template's
    largest SKU (drawn at its natural size)."""
    rec = _templates(shape)[0]
    rec = rec | {"drawing": rec["drawing"] | {"params": rec["drawing"]["params"] | params}}
    sku = next(s for s in rec["skus"] if pack_scale.factor(rec, s) is None)
    return image_release.render(rec, sku, styled=False).decode()


def test_every_form_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    param, values = FORMS[shape]
    assert values, shape
    short = []
    for value in values:
        got = pf.measure(_drawn(shape, **{param: value}), pf.TURN_AREA)
        if _short(got):
            short.append((value, got))
    assert short == []


def test_a_smaller_bag_is_still_drawn_smaller_than_the_largest(shape):
    factors = {
        f
        for rec in _templates(shape)
        for sku in rec["skus"]
        if (f := pack_scale.factor(rec, sku)) is not None
    }
    assert factors, f"no {shape} line sells two sizes"
    assert all(0.85 <= f < 1 for f in factors), sorted(factors)[:3]


def test_only_dry_food_is_closed_by_a_crimped_seal():
    """A treat or supply bag has a zip strip there and a litter bag its carry handle."""
    first_crimp = "M88,44 L88,66"
    lines = [rec for shape in BAGS for rec in _templates(shape)]
    assert {rec["drawing"]["shape"] for rec in lines} == set(BAGS)
    for rec in lines:
        sku = next(s for s in rec["skus"] if pack_scale.factor(rec, s) is None)
        crimped = first_crimp in image_release.render(rec, sku, styled=False).decode()
        assert crimped == (rec["drawing"]["shape"] == "dry_pet_food"), rec["title"]


def test_no_bed_reaches_under_its_cover_tag():
    """The tag is drawn last, so a part of the bed behind it is hidden (a radiator bed's hook)."""
    paint = "#c8302c"
    assert kit_pet_gear.BEDS
    under = {}
    for style in kit_pet_gear.BEDS:
        bed = "".join(kit_pet_gear.pet_bed(paint, kit.Fill(base=paint), None, bed_style=style))
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400">{bed}</svg>'
        assert pf.measure(svg, pf.TURN_AREA).cover > FLOOR, style
        if cover := pf.measure(svg, COVER_TAG).cover:
            under[style] = round(cover, 3)
    assert under == {}
