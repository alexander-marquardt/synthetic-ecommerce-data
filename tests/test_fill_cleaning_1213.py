"""Cleaning packs are drawn large and lit, each at its own measured floor (#1213, slice 1).

Every SKU of every built template that draws one of the six (product type, shape) pairs of
``kit_cleaning`` the sweep of #1129 measured under half is rendered as the plain sheet and measured
with #1129's sweep (``picture_fill_1129.measure``): the share of the product area
(``house_styles.TURN_AREA``) it paints, its highlight and its shadow. Each shape is measured too in
each params value a row sells and each main color, since a new row may sell any of them.

Two pairs keep a named floor under half. A dish-soap squeeze bottle stands about three times as
tall as it is wide, and a toilet cleaner's bottle is a narrow body with its bent neck open beside
it: at the full height of the product area, each outline is narrower than half its width, so it
cannot paint half of it. Each one's floor is its measure, less a point for panel marks.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit,
    scale,
)
from synthetic_ecommerce_data.domains.retail.main_color_hex import MAIN_COLORS  # noqa: E402

FLOOR = 0.50
#: (product type, shape, kind) -> its floor; a kind of "-" is a shape that takes none.
PAIRS: dict[tuple[str, str, str], float] = {
    ("Dish Soap", "squeeze_bottle", "-"): 0.33,  # a 1:3 bottle, narrower than half the area
    ("Toilet Cleaner", "angled_bottle", "-"): 0.39,  # a narrow body, its neck open beside it
    ("Laundry Detergent", "angled_bottle", "machine"): FLOOR,
    ("Toilet Cleaner", "rim_block", "-"): FLOOR,
    ("Laundry Detergent", "jug", "-"): FLOOR,
    ("Fabric Softener", "jug", "softener"): FLOOR,
}
#: The kinds each shape with a ``kind`` param draws.
KINDS = {"angled_bottle": ("toilet", "machine"), "jug": ("detergent", "softener")}
#: (shape, the params a row sells) -> its floor, for every main color.
SOLD: dict[tuple[str, tuple[tuple[str, str], ...]], float] = {
    ("squeeze_bottle", ()): 0.33,
    ("angled_bottle", (("kind", "toilet"),)): 0.39,
    ("angled_bottle", (("kind", "machine"),)): FLOOR,
    ("rim_block", (("units", "2"),)): FLOOR,
    ("jug", (("kind", "detergent"),)): FLOOR,
    ("jug", (("kind", "softener"),)): FLOOR,
}


def _bad(svg: str, floor: float) -> pf.Measure | None:
    got = pf.measure(svg, pf.TURN_AREA)
    ok = got.cover >= floor and got.highlight and got.shadow and not got.flat
    return None if ok else got


def _skus() -> dict[tuple[str, str, str], list[tuple[dict, dict]]]:
    out: dict[tuple[str, str, str], list[tuple[dict, dict]]] = {key: [] for key in PAIRS}
    for rec in scale.templates():
        drawing = rec["drawing"]
        kind = dict(drawing.get("params") or {}).get("kind", "-")
        key = (rec["product_type"], drawing["shape"], kind)
        if key in out:
            out[key] += [(rec, sku) for sku in rec["skus"]]
    return out


@pytest.fixture(scope="module")
def skus() -> dict[tuple[str, str, str], list[tuple[dict, dict]]]:
    return _skus()


@pytest.mark.parametrize("pair", PAIRS, ids=lambda p: "-".join(p).replace(" ", "_"))
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair, skus):
    short = [
        (sku["sku"], got)
        for rec, sku in skus[pair]
        if (got := _bad(image_release.render(rec, sku, styled=False), PAIRS[pair]))
    ]
    assert skus[pair], f"no built SKU draws {pair}"
    assert short == [], f"{len(short)} of {len(skus[pair])} {pair} SKUs: {short[:3]}"


@pytest.mark.parametrize("sold", SOLD, ids=lambda s: s[0] + "".join(f"-{v}" for _, v in s[1]))
def test_every_sold_param_and_main_color_fills_its_floor(sold):
    shape, params = sold
    short = []
    for name, color in MAIN_COLORS.items():
        svg = kit.render(shape, kit.Fill("solid", color, "#333333"), params=dict(params))
        if got := _bad(svg, SOLD[sold]):
            short.append((name, got))
    assert short == [], short[:3]


@pytest.mark.parametrize("sold", SOLD, ids=lambda s: s[0] + "".join(f"-{v}" for _, v in s[1]))
def test_the_pack_stands_on_a_ground_shadow_inside_the_product_area(sold):
    from synthetic_ecommerce_data.domains.retail import sheet_extent

    shape, params = sold
    body = "".join(
        kit.shapes()[shape]("#d9342b", kit.Fill("solid", "#d9342b"), None, **dict(params))
    )
    assert 'class="ground"' in body
    x0, y0, x1, y1 = pf.TURN_AREA
    a0, b0, a1, b1 = sheet_extent.reach(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{body}</svg>'
    )
    assert (x0 <= a0, y0 <= b0, a1 <= x1, b1 <= y1) == (True,) * 4, (params, a0, b0, a1, b1)


@pytest.mark.parametrize("shape", KINDS)
def test_the_two_kinds_of_a_shape_are_two_drawings(shape):
    fill = kit.Fill("solid", "#2a7fd4")
    drawn = {kind: kit.render(shape, fill, params={"kind": kind}) for kind in KINDS[shape]}
    assert len(set(drawn.values())) == len(drawn) == 2


def test_an_unknown_kind_is_refused():
    with pytest.raises(ValueError, match="no jug of kind"):
        kit.render("jug", kit.Fill("solid", "#2a7fd4"), params={"kind": "bucket"})


def test_the_washing_machine_cleaner_and_every_softener_jug_draw_their_own_kind(skus):
    assert len(skus[("Laundry Detergent", "angled_bottle", "machine")]) >= 1
    assert len(skus[("Fabric Softener", "jug", "softener")]) >= 5
    plain = [
        rec["title"]
        for rec in scale.templates()
        if rec["product_type"] == "Fabric Softener"
        and rec["drawing"]["shape"] == "jug"
        and dict(rec["drawing"].get("params") or {}).get("kind") != "softener"
    ]
    assert plain == []
