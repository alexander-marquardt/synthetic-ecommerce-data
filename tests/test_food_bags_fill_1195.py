"""Every food sold in a bag is drawn as itself and fills half the area (#1195).

Rice, pasta, flour, granola, frozen vegetables and sweets shared one flat ``bag``; crisps and
battered fish had flat bags of their own. The bags are rendered on the plain sheet and measured
with #1129's sweep (``picture_fill_1129.measure``). A bag's outline is set by its look, its food,
its scale and its count (:func:`_outline`), so one SKU of each outline is measured for all the SKUs
that share it."""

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
    orientation,
    scale,
    sheet_extent,
)

FLOOR = 0.50
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Rice & Grains", "bag"): (70, 210),
    ("Pasta", "bag"): (130, 260),
    ("Flour", "bag"): (12, 42),
    ("Frozen Vegetables", "bag"): (65, 130),
    ("Granola", "bag"): (17, 46),
    ("Sweets", "bag"): (80, 400),
    ("Battered Fish", "fish_bag"): (36, 72),
    ("Crisps", "crisps_bag"): (35, 360),
}
SHAPES = {shape for _, shape in FEWEST}


@functools.cache
def _bags() -> dict[tuple[str, str], list[dict]]:
    found: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    for rec in scale.templates():
        if rec["drawing"]["shape"] in SHAPES:
            found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _records(*ptypes: str) -> list[dict]:
    """The products of ``ptypes``, or of all eight types when none is named."""
    found = [r for (t, _), recs in _bags().items() if not ptypes or t in ptypes for r in recs]
    assert found, f"no built template of {ptypes or 'any type'}"
    return found


def _svg(rec: dict, sku: dict) -> str:
    return image_release.render(rec, sku, styled=False).decode()


def _params(rec: dict, sku: dict) -> dict:
    own: dict = export.drawing_spec(rec, sku).get("params", {})
    return own


def _outline(rec: dict, sku: dict) -> tuple:
    """What a SKU's fill depends on: not its brand, its range or how its pile fell."""
    spec = export.drawing_spec(rec, sku)
    own = spec.get("params", {})
    keys = ("look", "food", "film", "pack", "seal", "flavor", "name")
    return (*(own.get(k) for k in keys), spec.get("pack_scale"), spec.get("pack_count"))


def _of(ptype: str, **stated: str) -> tuple[dict, dict]:
    """A product of ``ptype`` and its SKU that states each of ``stated``."""
    return next(
        (rec, sku)
        for rec in _records(ptype)
        for sku in rec["skus"]
        if all(str(sku.get(key)) == value for key, value in stated.items())
    )


def test_the_eight_types_are_the_only_ones_drawn_in_the_shapes():
    assert sorted(_bags()) == sorted(FEWEST)


@pytest.mark.timeout(900)
@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    recs = _bags()[category]
    short, checked = [], 0
    measured: dict[tuple, pf.Measure] = {}
    assert recs, category
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            outline = _outline(rec, sku)
            if outline not in measured:
                measured[outline] = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            got = measured[outline]
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    fewest = FEWEST[category]
    assert len(recs) >= fewest[0] and checked >= fewest[1], (category, len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


def test_each_type_has_a_look_and_no_two_types_share_one():
    owners = collections.defaultdict(set)
    for (ptype, _), recs in _bags().items():
        for rec in recs:
            owners[_params(rec, rec["skus"][0]).get("look")].add(ptype)
    assert None not in owners, owners[None]
    assert {look: types for look, types in owners.items() if len(types) > 1} == {}
    assert len(owners) == 9, "long pasta has a bag of its own"


def test_a_sku_draws_its_own_flavor_in_its_own_color():
    rec = next(r for r in _records("Sweets") if len({s.get("flavor") for s in r["skus"]}) >= 4)
    one_size = {s["flavor"]: s for s in rec["skus"]}
    colors = {f: _params(rec, s)["tone"] for f, s in one_size.items()}
    assert len(set(colors.values())) == len(one_size) >= 4
    assert set(colors.values()) <= set(rec["drawing"]["params"]["chips"].split(","))
    for flavor, sku in one_size.items():
        svg = _svg(rec, sku)
        assert f">{flavor}</text>" in svg
        assert re.search(rf'<path[^>]* fill="{colors[flavor]}"', svg)


@pytest.mark.parametrize(
    ("ptype", "stated", "packs", "unit"),
    [
        ("Crisps", {"pack_size": "6 x 25g"}, 6, "25g"),
        ("Crisps", {"size": "6 x 25g"}, 6, "25g"),
        ("Crisps", {"size": "150g"}, 0, "150g"),
        ("Battered Fish", {"pack_size": "4 x 140g"}, 4, "140g"),
        ("Battered Fish", {"pack_size": "280g"}, 0, "280g"),
        ("Rice & Grains", {"pack_size": "2kg"}, 0, "2kg"),
        ("Flour", {"net_weight_g": "1500"}, 0, "1.5kg"),
        ("Granola", {"net_weight_g": "750"}, 0, "750g"),
    ],
)
def test_a_pack_shows_its_count_and_prints_its_weight(ptype, stated, packs, unit):
    svg = _svg(*_of(ptype, **stated))
    assert svg.count('class="pack-copy"') == packs
    assert f">{unit}</text>" in svg


def test_a_bag_of_280_g_shows_two_fillets_and_one_of_140_g_one():
    assert _svg(*_of("Battered Fish", pack_size="280g")).count('class="fish"') == 2
    assert _svg(*_of("Battered Fish", pack_size="4 x 140g")).count('class="fish"') == 1


def test_only_a_pouch_whose_record_says_so_has_a_press_seal():
    seals = {r["title"]: _params(r, r["skus"][0]).get("seal") for r in _records("Granola")}
    said = {r["title"] for r in _records("Granola") if "resealable" in r["description"]}
    assert said and len(said) < len(seals)
    assert {title for title, seal in seals.items() if seal} == said


def test_every_label_or_name_is_still_printed():
    checked = 0
    for rec in _records():
        sku = rec["skus"][0]
        svg = _svg(rec, sku)
        printed = " ".join(re.findall(r">([^<>]+)</text>", svg)).replace("&amp;", "&")
        words = rec["drawing"].get("label") or rec["title"].split(",")[0]
        words = words.removeprefix(rec["brand"]).strip()
        assert words in printed.replace("&#x27;", "'"), (rec["title"], printed)
        checked += 1
    assert checked >= 450


@pytest.mark.timeout(900)
def test_every_picture_stays_on_the_sheet_and_clear_of_its_brands_logo():
    checked, seen = 0, set()
    for rec in _records():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        packs = {str(export.drawing_spec(rec, s).get("pack_count")): s for s in rec["skus"]}
        assert packs, rec["title"]
        for count, sku in packs.items():
            look = _params(rec, sku).get("look")
            placed = (rec["brand"], look, count, orientation.drawn_angle(rec))
            if placed in seen:  # its brand, its outline and its turn are what place it
                continue
            seen.add(placed)
            svg = image_release.render(rec, sku).decode()
            x0, y0, x1, y1 = sheet_extent.reach(svg) or (-1, -1, -1, -1)
            assert min(x0, y0) >= 0 and max(x1, y1) <= kit.SIZE, rec["title"]
            checked += 1
            if style.mark == house_styles.NO_MARK:
                continue
            top, bottom = house_styles.reach(style, rec["brand"])
            defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
            product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
            box = sheet_extent.reach(
                f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'
            )
            assert box is not None
            assert box[1] >= top - 0.06, (rec["title"], box, top)
            assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
    assert checked >= 150


def test_two_brands_and_two_ranges_of_one_food_are_told_apart():
    recs = [r for r in _records("Pasta") if _params(r, r["skus"][0])["food"] == "penne"]
    seen = collections.Counter(_svg(r, r["skus"][0]) for r in recs)
    assert len(recs) >= 40
    assert len(seen) == len(recs), "two products of penne share one picture"
