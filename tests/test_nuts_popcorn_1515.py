"""A bag of nuts or popcorn is drawn filled, lit and showing what it holds (gen#1515).

Before gen#1515 every Nuts & Popcorn product was ``kit_grocery.bag`` (one was ``kit_round4.pouch``):
a flat outline with a label, 29% of the product area, with no nut in sight. ``snack_bag`` draws a
shaded bag with a window onto the pile and pieces spilled in front. Every product of the type in
the built templates is held to it here, so a product added later is too.
"""

from __future__ import annotations

import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402
from synthetic_ecommerce_data.domains.retail.house_styles import HOUSE_STYLES, MARKS  # noqa: E402

TYPE = "Nuts & Popcorn"
FLOOR = 0.5
#: What each product draws, by the words its title names it in: its pieces, and its coats.
DRAWN = {
    "Salted Peanuts": ({"peanut"}, {"salt"}),
    "Honey Roast Cashews": ({"cashew"}, {"honey"}),
    "Mixed Nuts": ({"peanut", "almond", "cashew", "hazelnut", "brazil"}, set()),
    "Sweet & Salty Popcorn": ({"popcorn"}, {"sugar", "salt"}),
    "Toffee Popcorn": ({"popcorn"}, {"toffee"}),
    "Coconut Chips": ({"coconut"}, set()),
    "Roasted Almonds": ({"almond"}, set()),
}
COATS = {"salt", "honey", "sugar", "toffee"}


@functools.cache
def _records() -> tuple[dict, ...]:
    return tuple(r for r in scale.templates() if r["product_type"] == TYPE)


def _name(rec: dict) -> str:
    return next(name for name in DRAWN if name in rec["title"])


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    out = image_release.render(rec, sku, styled=styled)
    return out.decode() if isinstance(out, bytes) else out


def _one(name: str) -> str:
    rec = next(r for r in _records() if _name(r) == name)
    return _svg(rec, rec["skus"][-1])


def test_every_product_of_the_type_is_drawn_as_the_snack_bag() -> None:
    recs = _records()
    assert len(recs) >= 100
    other = {r["product_id"]: r["drawing"]["shape"] for r in recs}
    assert set(other.values()) == {"snack_bag"}, other


def test_every_bag_fills_half_the_product_area_lit_and_shaded() -> None:
    packs, short = set(), []
    for name in DRAWN:
        rec = next(r for r in _records() if _name(r) == name)
        assert rec["skus"], "a product is sold in at least one pack"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            packs.add(sku.get("pack_size"))
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert {"100g", "200g"} <= packs
    assert short == []


@pytest.mark.parametrize("name", DRAWN)
def test_a_bag_shows_its_own_pieces_and_coat_in_the_window_and_in_front(name: str) -> None:
    pieces, coats = DRAWN[name]
    svg = _one(name)
    drawn = re.findall(r'<g class="piece (\w+)"', svg)
    assert set(drawn) == pieces
    window, _, front = svg.partition('class="weight"') if "200g" in svg else (svg, "", svg)
    assert len(re.findall('class="piece', window)) >= 30
    assert len(re.findall('class="piece', front)) >= 5
    assert {c for c in COATS if f'class="{c}"' in svg} == coats


def test_a_bag_prints_its_product_its_pack_size_and_its_brands_mark() -> None:
    checked = set()
    recs = _records()[:40]
    assert recs, "the built templates hold nuts and popcorn"
    for rec in recs:
        assert rec["skus"], "a product is sold in at least one pack"
        for sku in rec["skus"]:
            svg = _svg(rec, sku)
            words = re.findall(r"<text[^>]*>([^<]*)</text>", svg)
            assert rec["drawing"]["label"].replace("&", "&amp;") in words
            if pack := sku.get("pack_size"):
                assert words.count(pack) == 1, (sku["sku"], words)
            house = HOUSE_STYLES[rec["brand"]]
            mark = svg.partition('<g class="brand-mark">')[2]
            shape = "".join(MARKS[house.mark]("#000000"))
            first = re.search(r' (?:d|points|width|r)="[^"]+"', shape)
            assert first and first[0] in mark, (sku["sku"], house.mark)
            checked.add(rec["brand"])
    assert len(checked) >= 4


def test_a_smaller_pack_is_a_smaller_bag_of_the_same_pile() -> None:
    rec = next(r for r in _records() if len(r["skus"]) == 2)
    small, large = (_svg(rec, s) for s in sorted(rec["skus"], key=lambda s: s["pack_size"]))
    at = re.compile(r'<g class="piece \w+" transform="[^"]*"')
    assert at.findall(small) == at.findall(large) != []
    assert (
        pf.measure(small, pf.TURN_AREA).cover < pf.measure(large, pf.TURN_AREA).cover - 0.03
    )


def test_two_ranges_of_one_flavor_do_not_show_one_pile() -> None:
    at = re.compile(r'<g class="piece \w+" transform="[^"]*"')
    recs = [r for r in _records() if _name(r) == "Salted Peanuts"][:12]
    piles = {tuple(at.findall(_svg(r, r["skus"][0]))) for r in recs}
    assert len(recs) == 12 and () not in piles
    assert len(piles) == 12


def test_a_new_flavor_draws_its_piece_by_name_and_an_unknown_one_is_refused() -> None:
    from synthetic_ecommerce_data.domains.retail import kit_snacks

    pieces, coats = kit_snacks.contents("Salted Caramel Hazelnuts")
    assert [draw.__name__ for draw, _ in pieces] == ["_hazelnut"]
    assert set(coats) == {"caramel", "salt"}
    with pytest.raises(ValueError, match="Rice Crackers"):
        kit_snacks.contents("Rice Crackers")


def _bag(paint: str = "url(#p)", pattern: str = "solid", label: str | None = None, **own) -> str:
    from synthetic_ecommerce_data.domains.retail import kit, kit_snacks

    fill = kit.Fill(base="#c98a2b", pattern=pattern)
    return "".join(kit_snacks.snack_bag(paint, fill, label, **own))


def _pieces(svg: str) -> set[str]:
    return set(re.findall(r'<g class="piece (\w+)"', svg))


def test_a_bag_holds_what_its_row_names_else_its_label_else_mixed_nuts() -> None:
    assert _pieces(_bag(label="Coconut Chips", snack="Roasted Almonds")) == {"almond"}
    assert _pieces(_bag(label="Coconut Chips")) == {"coconut"}
    assert _pieces(_bag()) == DRAWN["Mixed Nuts"][0]


def test_a_bag_with_no_brand_keeps_its_own_color_or_pattern_and_has_no_mark() -> None:
    plain, striped = _bag(), _bag(pattern="stripe")
    assert "brand-mark" not in plain + striped
    assert "url(#p)" not in plain
    assert "url(#p)" in striped
    branded = _bag(pattern="stripe", brand="Crunchworth")
    assert "url(#p)" not in branded and "brand-mark" in branded


def test_the_teeth_of_both_seals_point_away_from_the_bag() -> None:
    from synthetic_ecommerce_data.domains.retail import kit_snacks

    for y, edge in ((58, 32), (332, 352)):
        outline = kit_snacks._seal(y, edge, "#aa0000")[0]
        teeth = {float(v) for v in re.findall(r"L[\d.]+,([\d.]+)", outline)}
        farthest = max(teeth, key=lambda v: abs(v - y))
        assert abs(farthest - y) > abs(edge - y), (y, edge, teeth)


def test_only_a_snack_bag_takes_its_brand_and_contents_from_its_record() -> None:
    from synthetic_ecommerce_data.domains.retail import snack_packs

    drawing = {"shape": "snack_bag", "label": "Almonds"}
    rec = {"brand": "Blue Heddon", "drawing": drawing}
    assert snack_packs.params(rec) == {"brand": "Blue Heddon", "snack": "Almonds"}
    named = rec | {"drawing": drawing | {"params": {"snack": "Roasted Almonds"}}}
    assert snack_packs.params(named)["snack"] == "Roasted Almonds"
    assert snack_packs.params(rec | {"drawing": drawing | {"shape": "bag"}}) == {}
