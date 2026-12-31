"""Every product sold in a tub, a pot or a butter wrapper is drawn as itself and fills half the
area (#1195).

Spreads, ice creams and laundry pods shared the flat ``lidded_tub``, and laundry pods, a car wax,
an air freshener and yogurts the flat ``tub``. Every SKU of every built template is rendered on the
plain sheet, at the pack it sells, and measured with #1129's sweep (``picture_fill_1129.measure``),
as ``tests/test_pouches_fill_1194.py`` does."""

from __future__ import annotations

import collections
import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    house_styles,
    image_release,
    kit,
    scale,
    sheet_extent,
)

FLOOR = 0.50
SHAPES = ("butter_block", "lidded_tub", "tub", "yogurt")
#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied type cannot
#: pass unseen, and the packs they sell; None is a product of one size.
SOLD: dict[tuple[str, str], tuple[int, set]] = {
    ("Air Freshener", "tub"): (1, {None}),
    ("Butter & Spreads", "butter_block"): (60, {"250g", "500g"}),
    ("Butter & Spreads", "lidded_tub"): (50, {"250g", "500g"}),
    ("Car Wax", "tub"): (8, {"200", "400"}),
    ("Ice Cream", "lidded_tub"): (200, {None, "150ml", "500ml", "900ml"}),
    ("Laundry Detergent", "lidded_tub"): (1, {None}),
    ("Laundry Detergent", "tub"): (2, {None}),
    ("Yogurt", "tub"): (2, {None}),
    ("Yogurt", "yogurt"): (240, {"4 x 125g", "500g"}),
}


@functools.cache
def _tubs() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if rec["drawing"]["shape"] in SHAPES:
            found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _records(*kinds: tuple[str, str]) -> list[dict]:
    """The products of ``kinds``, or of all nine when none is named."""
    found = [r for kind in kinds or _tubs() for r in _tubs()[kind]]
    assert found, f"no built template of {kinds or 'any kind'}"
    return found


def _skus(*kinds: tuple[str, str]) -> list[tuple[dict, dict]]:
    found = [(rec, sku) for rec in _records(*kinds) for sku in rec["skus"]]
    assert found, f"no SKU of {kinds or 'any kind'}"
    return found


def _record(title: str) -> dict:
    return next(r for r in _records() if r["title"] == title)


_DRAWN: dict[tuple[str, bool], str] = {}


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    """The SKU's picture, drawn once for the module."""
    key = (sku["sku"], styled)
    if key not in _DRAWN:
        _DRAWN[key] = image_release.render(rec, sku, styled=styled).decode()
    return _DRAWN[key]


def _look(rec: dict) -> str | None:
    look: str | None = export.drawing_spec(rec, rec["skus"][0]).get("params", {}).get("look")
    return look


def _printed(svg: str) -> set[str]:
    """Every text printed on a picture."""
    return {text.replace("&amp;", "&") for text in re.findall(r">([^<>]+)</text>", svg)}


def _words(svg: str) -> set[str]:
    return set(" ".join(_printed(svg)).split())


def test_the_nine_kinds_are_the_only_ones_drawn_in_these_shapes():
    assert sorted(_tubs()) == sorted(SOLD)


@pytest.mark.parametrize("kind", SOLD, ids=" ".join)
def test_every_sku_is_textured_and_fills_half_the_product_area(kind):
    short, packs = [], set()
    for rec, sku in _skus(kind):
        got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
        packs.add(sku.get("pack_size", sku.get("net_weight_g")))
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((rec["title"], sku["sku"], got))
    fewest, sold = SOLD[kind]
    checked = len(_skus(kind))
    assert checked >= fewest, checked
    assert packs == sold
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_no_two_types_share_a_drawing():
    owners = collections.defaultdict(set)
    for rec in _records():
        owners[_look(rec)].add(rec["product_type"])
    assert None not in owners, owners[None]
    assert {look: types for look, types in owners.items() if len(types) > 1} == {}
    assert len(owners) == 10


def test_an_ice_cream_shows_the_skus_own_flavor():
    """The carton is in the flavor's color of the record, and names it."""
    seen: dict[str, set[str]] = collections.defaultdict(set)
    for rec, sku in _skus(("Ice Cream", "lidded_tub")):
        if "flavor" not in sku:
            continue
        svg = _svg(rec, sku)
        assert sku["flavor"] in _printed(svg), sku["sku"]
        flavors = [a["value"] for a in rec["attributes"] if a["key"] == "flavor"]
        own = rec["drawing"]["params"]["chips"].split(",")[flavors.index(sku["flavor"])]
        carton = re.search(r'<path [^>]*fill="(#\w+)"[^>]*class="carton"', svg)
        assert carton and carton[1] == own, (sku["sku"], sku["flavor"])
        seen[sku["flavor"]].add(own)
    assert len(seen) == 6 and len(set().union(*seen.values())) == 6, seen


@pytest.mark.parametrize(
    ("title", "part"),
    [
        ("Strawberries & Cream Ice Cream", "fruit"),
        ("Fruit Yogurt, 4 Pack", "fruit"),
        ("Strawberries and Cream Yogurt, 4 Pack", "yogurt"),
        ("Glossmere Carnauba Paste Car Wax Pot", "wax"),
        ("Vanilla Gel Air Freshener Pot", "gel"),
        ("Lavender Laundry Pods, 30 Washes", "lavender"),
        ("Ocean Breeze Laundry Capsules", "wave"),
        ("Laundry Pods for Washing Machines", "drum"),
        ("Supreme Traditional Salted Butter", "butter"),
        ("Finest Farmhouse Plant Spread", "sunflower"),
    ],
)
def test_a_pack_shows_what_is_in_it(title, part):
    rec = _record(title)
    assert f'class="{part}"' in _svg(rec, rec["skus"][0])


def test_a_tub_of_pods_is_one_tub_with_its_pods_showing():
    for title in ("Lavender Laundry Pods, 30 Washes", "Laundry Pods for Washing Machines"):
        rec = _record(title)
        svg = _svg(rec, rec["skus"][0])
        assert svg.count('class="pod"') == 9, title
        assert svg.count('class="pot"') == 1, title


def test_a_pack_of_yogurts_shows_its_count_of_pots():
    fours = 0
    for rec, sku in _skus(("Yogurt", "tub"), ("Yogurt", "yogurt")):
        svg = _svg(rec, sku)
        if rec["drawing"]["shape"] == "tub":
            assert svg.count('class="pack-copy"') == 4, rec["title"]
            assert svg.count('class="foil"') == 1, rec["title"]
        else:
            want = 4 if sku["pack_size"] == "4 x 125g" else 0
            assert svg.count('class="pot"') == svg.count('class="foil"') == want, sku["sku"]
            fours += want == 4
    assert fours >= 100


def test_every_label_flavor_range_and_size_is_printed():
    checked = 0
    for rec, sku in _skus():
        svg = _svg(rec, sku)
        words = _words(svg)
        params = rec["drawing"].get("params") or {}
        stated = [rec["drawing"]["label"] or "", params.get("line", ""), sku.get("flavor", "")]
        stated += [a["value"] for a in rec["attributes"] if a["key"] in ("scent", "wax_type")]
        assert set(" ".join(stated).split()) <= words, (rec["title"], stated)
        size = sku.get("pack_size") or (f"{sku['net_weight_g']}g" if "net_weight_g" in sku else "")
        assert not size or size in _printed(svg), (rec["title"], size)
        checked += bool(size)
    assert checked >= 600
    pods = _record("Lavender Laundry Pods, 30 Washes")
    assert "30 Washes" in _printed(_svg(pods, pods["skus"][0]))
    tub = _record("Strawberries & Cream Ice Cream")
    assert "500ml" in _printed(_svg(tub, tub["skus"][0])), "its description's size"
    capsules = _record("Ocean Breeze Laundry Capsules")
    assert "Washes" not in _words(_svg(capsules, capsules["skus"][0])), "no count is made up"


def test_a_plain_yogurt_shows_no_fruit():
    natural = [(r, s) for r, s in _skus(("Yogurt", "yogurt")) if s["flavor"] == "Natural"]
    assert len(natural) >= 40
    for rec, sku in natural:
        svg = _svg(rec, sku)
        assert not re.search(r'class="(fruit|honey|flower)"', svg), sku["sku"]


def test_flavors_ranges_and_brands_can_be_told_apart():
    """Two SKUs with one picture are the same flavor, range and size of one product line."""
    drawn = collections.defaultdict(set)
    trims = collections.defaultdict(set)
    for rec, sku in _skus():
        params = rec["drawing"].get("params") or {}
        line = params.get("line") or rec["title"]
        flavor = sku.get("flavor", "")
        size = sku.get("pack_size", sku.get("net_weight_g"))
        drawn[_svg(rec, sku)].add((rec["brand"], line, flavor, size))
        trims[rec["brand"]].add(export.drawing_spec(rec, sku).get("params", {}).get("trim"))
    assert [owners for owners in drawn.values() if len(owners) > 1] == []
    assert len(drawn) >= 550
    assert len(trims) >= 9 and all(len(own) == 1 and None not in own for own in trims.values())
    assert len(set().union(*trims.values())) == len(trims)


def test_a_smaller_size_is_drawn_smaller():
    checked = 0
    for rec in _records():
        by_size = {s["pack_size"]: s for s in rec["skus"] if s.get("units_per_pack") == 1}
        if rec["drawing"]["shape"] == "yogurt" or len(by_size) < 2:
            continue
        order = sorted(by_size, key=lambda size: int(re.sub(r"\D", "", size)))
        got = [pf.measure(_svg(rec, by_size[z]), pf.TURN_AREA).cover for z in order]
        assert got == sorted(got) and len(set(got)) == len(got), (rec["title"], got)
        checked += 1
    assert checked >= 90


def _product(svg: str) -> str:
    """A styled picture without its brand's frame and logo."""
    defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
    product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
    return f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'


def test_every_picture_stays_on_the_sheet_and_clear_of_its_brands_logo():
    checked = 0
    for rec in _records():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = 0.0, 0.0
        if style.mark != house_styles.NO_MARK:
            top, bottom = house_styles.reach(style, rec["brand"])
        assert rec["skus"], rec["title"]
        for sku in rec["skus"]:
            plain = sheet_extent.reach(_svg(rec, sku))
            styled = sheet_extent.reach(_product(_svg(rec, sku, styled=True)))
            assert plain is not None and styled is not None, rec["title"]
            for box in (plain, styled):
                assert min(box[0], box[1]) >= 0, (rec["title"], box)
                assert max(box[2], box[3]) <= kit.SIZE, (rec["title"], box)
            assert styled[1] >= top - 0.06, (rec["title"], styled, top)
            assert styled[3] <= kit.SIZE - bottom + 0.06, (rec["title"], styled, bottom)
            checked += 1
    assert checked >= 600


def test_an_open_pack_stands_level_and_some_closed_tubs_are_turned():
    turned = {
        (r["product_type"], r["drawing"]["shape"])
        for r in _records()
        if 'class="turn"' in _svg(r, r["skus"][0], True)
    }
    assert turned == {("Butter & Spreads", "lidded_tub"), ("Ice Cream", "lidded_tub")}
