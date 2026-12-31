"""Every food sold in a bag is drawn as itself and fills half the area (#1195).

Rice, pasta, flour, granola, frozen vegetables and sweets shared one flat ``bag``; crisps and
battered fish had flat bags of their own. Every SKU of every built template is rendered on the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_textured_looks_1559.py`` does."""

from __future__ import annotations

import collections
import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    bag_looks,
    export,
    house_styles,
    image_release,
    kit,
    scale,
    sheet_extent,
    textured_looks,
)

FLOOR = 0.50
#: The kinds of pasta sold as long strands, which have a bag of their own.
LONG = {"spaghetti", "linguine", "pepper linguine"}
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
#: Each shape's own flat picture, which a product type with no look keeps: its digest.
PLAIN = {
    "bag": "33db140601e78e298248cc38c573cb5f87e092ce95256a10e39d53226e2cd234",
    "fish_bag": "07ef5f42adab788339b8094f88c117fbf7b35eba16471c736641c3b85ba352d1",
    "crisps_bag": "d3a2037ea6e9da11a6069c1c58d5e429c6ff9a05eb65603184bc79762a7fa337",
}


@functools.cache
def _bags() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if rec["drawing"]["shape"] in PLAIN:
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
    return export.drawing_spec(rec, sku).get("params", {})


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
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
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
    assert set(owners) == set(bag_looks.drawings()), "a drawing no product uses, or the reverse"
    assert set(bag_looks.PACK_BOTTOMS) == set(owners)


def test_every_kind_of_food_is_drawn_and_no_two_are_drawn_alike():
    """The food alone changes the picture: one label, one brand, one weight, every kind."""
    fill = kit.Fill("solid", "#c9a34a", "#ffffff")
    seen = 0
    for (ptype, _), rows in bag_looks.LOOKS.items():
        foods = {own for _, own in bag_looks.KINDS[ptype]}
        assert foods, ptype
        drawn = set()
        for food in foods:
            own = rows[0 if food in LONG else -1][1]
            draw = bag_looks.drawings()[own]
            drawn.add("".join(draw(fill.base, fill, "Food", food=food)))
            seen += 1
        assert len(drawn) == len(foods), ptype
    assert seen >= 60


@pytest.mark.parametrize(
    ("ptype", "title", "food", "look"),
    [
        ("Pasta", "Fair Spaghetti", "spaghetti", "long pasta bag"),
        ("Pasta", "Fair Lemon & Pepper Linguine", "pepper linguine", "long pasta bag"),
        ("Pasta", "Fair Gluten Free Penne", "penne", "pasta bag"),
        ("Rice & Grains", "Fair Coconut Jasmine Rice", "jasmine", "grain bag"),
        ("Flour", "Fine Milled Buckwheat Flour", "buckwheat", "flour bag"),
        ("Flour", "Fine Milled Plain Flour", "wheat", "flour bag"),
        ("Frozen Vegetables", "Fries Cooked in Olive Oil", "fries", "frozen bag"),
        ("Granola", "Oat Granola with Mixed Seed", "seed", "granola pouch"),
        ("Sweets", "Sherbet Lemons, 200g", "sherbet", "sweets bag"),
        ("Sweets", "Sour Wine Gums", "sour gums", "sweets bag"),
        ("Battered Fish", "Beer Battered Cod Fillets", "beer batter", "fish bag"),
        ("Crisps", "Cheese & Onion Crinkle Cut Crisps", "crinkle", "crisps bag"),
    ],
)
def test_the_food_is_read_from_the_words_of_its_name(ptype, title, food, look):
    shape = next(s for t, s in FEWEST if t == ptype)
    rec = {"product_type": ptype, "title": title, "brand": "Pantry Mill", "product_id": "X",
           "drawing": {"shape": shape, "label": None}}  # fmt: skip
    assert textured_looks.params(rec) == {"look": look}
    assert bag_looks.params(rec, {})["food"] == food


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


def test_a_weight_is_read_from_the_title_or_the_description():
    rec = {"title": "Sherbet Lemons, 200g", "description": ""}
    assert bag_looks.weight(rec, {}) == "200g"
    assert bag_looks.weight({"title": "Potatoes", "description": "A 600g bag."}, {}) == "600g"
    assert bag_looks.weight({"title": "Fries", "description": "Frozen."}, {}) == ""


def test_a_cushions_size_is_not_a_pack():
    from synthetic_ecommerce_data.domains.retail import pack_copies

    rec = {"title": "Cushion", "drawing": {"shape": "cushion"}}
    assert pack_copies.count(rec, {"size": "45 x 45cm"}) == 1
    assert pack_copies.count(rec, {"size": "6 x 25g"}) == 6


def test_only_a_pouch_whose_record_says_so_has_a_press_seal():
    seals = {r["title"]: _params(r, r["skus"][0]).get("seal") for r in _records("Granola")}
    said = {r["title"] for r in _records("Granola") if "resealable" in r["description"]}
    assert said and len(said) < len(seals)
    assert {title for title, seal in seals.items() if seal} == said
    fill = kit.Fill("solid", "#c9a34a", "#ffffff")
    pouch = bag_looks.drawings()["granola pouch"]
    assert len(pouch("#c9a34a", fill, "Oat", seal="yes")) > len(pouch("#c9a34a", fill, "Oat"))


@pytest.mark.parametrize("shape", PLAIN)
def test_a_type_with_no_look_keeps_the_shapes_flat_drawing(shape):
    rec = {"product_type": "Bird Food", "title": "Seed", "drawing": {"shape": shape}}
    assert textured_looks.params(rec) == {}
    assert bag_looks.params(rec, {}) == {}
    svg = kit.render(shape, kit.Fill("solid", "#7fb3a8", "#1c7c7d"), "Food")
    assert hashlib.sha256(svg.encode()).hexdigest() == PLAIN[shape]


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
    checked = 0
    for rec in _records():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        packs = {str(export.drawing_spec(rec, s).get("pack_count")): s for s in rec["skus"]}
        for sku in packs.values():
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
    assert checked >= 500


def test_two_brands_and_two_ranges_of_one_food_are_told_apart():
    recs = [r for r in _records("Pasta") if bag_looks.kind(r) == "penne"]
    seen = collections.Counter(_svg(r, r["skus"][0]) for r in recs)
    assert len(recs) >= 40
    assert len(seen) == len(recs), "two products of penne share one picture"
