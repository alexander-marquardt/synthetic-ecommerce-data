"""Every food of #1195 sold in a carton, a roll or a wrapper is drawn as itself, over half the area.

Cereal, porridge, free from snacks, pasta, chips and snack bars shared one flat ``box``; biscuits,
cereal bars and juice each had a flat pack. Every SKU of every built template is rendered on the
plain sheet, at the pack it sells, and measured with #1129's sweep (``picture_fill_1129.measure``),
as ``tests/test_pouches_fill_1194.py`` does."""

from __future__ import annotations

import collections
import functools
import hashlib
import re
import sys
from html import unescape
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
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Biscuits", "sleeve"): (55, 400),
    ("Cereal Bar", "bar"): (45, 250),
    ("Juice", "carton"): (120, 240),
    ("Cereal", "box"): (85, 260),
    ("Porridge", "box"): (60, 180),
    ("Free From Snack", "box"): (40, 85),
    ("Pasta", "box"): (11, 14),
    ("Chips", "box"): (15, 15),
    ("Snack Bar", "box"): (3, 3),
}
#: The packs each type sells; None is a product of one size.
PACKS = {
    "Biscuits": {"150g", "200g", "250g", "300g", "3 x 150g"},
    "Cereal Bar": {"3 x 40g", "5 x 30g"},
    "Juice": {None, "330ml", "1L", "1.75L", "2L"},
    "Cereal": {None, "375g", "500g", "750g"},
    "Porridge": {None, "500g", "1kg", "8 x 36g"},
    "Free From Snack": {"150g", "4 x 30g"},
    "Pasta": {None, "500g", "1kg"},
    "Chips": {None},
    "Snack Bar": {None},
}
#: Product type -> the digest of its first picture, plain and in its house style, on main before
#: this redraw: three types drawn in the flat ``box`` that #1195 does not list.
KEPT = {
    "Coffee Pods": "83b7a26b9e6f77ea",
    "Tea": "a8c9281193e05a47",
    "Toilet Cleaner": "9205f148448cbad6",
}


@functools.cache
def _foods() -> dict[str, list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if (rec["product_type"], rec["drawing"]["shape"]) in FEWEST:
            found[rec["product_type"]].append(rec)
    return found


def _records(*ptypes: str) -> list[dict]:
    """The products of ``ptypes``, or of all nine types when none is named."""
    found = [r for t in ptypes or _foods() for r in _foods()[t]]
    assert found, f"no built template of {ptypes or 'any type'}"
    return found


_DRAWN: dict[tuple[str, bool], str] = {}


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    """The SKU's picture, drawn once for the module."""
    key = (sku["sku"], styled)
    if key not in _DRAWN:
        _DRAWN[key] = image_release.render(rec, sku, styled=styled).decode()
    return _DRAWN[key]


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
@pytest.mark.timeout(600)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype, shape):
    recs = _records(ptype)
    rows = [(rec, sku) for rec in recs for sku in rec["skus"]]
    least = FEWEST[ptype, shape]
    assert len(recs) >= least[0] and len(rows) >= least[1], (len(recs), len(rows))
    assert {sku.get("pack_size") or sku.get("size") for _, sku in rows} == PACKS[ptype]
    short = []
    for rec, sku in rows:
        got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((rec["title"], sku["sku"], got))
    assert short == [], f"{len(short)} of {len(rows)} {ptype} SKUs: {short[:3]}"


def _words(svg: str) -> set[str]:
    """Every word printed on a picture."""
    return set(unescape(" ".join(re.findall(r">([^<>]+)</text>", svg))).lower().split())


def _food(rec: dict, sku: dict) -> str:
    """The food the build tells the drawing of ``sku``."""
    food: str = export.drawing_spec(rec, sku)["params"]["food"]
    return food


def _one_of_each() -> list[tuple[dict, dict]]:
    """One SKU of each food at each pack it sells, for each brand."""
    found = {}
    for rec in _records():
        for sku in rec["skus"]:
            pack = sku.get("pack_size") or sku.get("size")
            food = _food(rec, sku)
            found[rec["product_type"], food, pack, rec["brand"]] = (rec, sku)
    assert len(found) >= 200, "a picture for each food, pack and brand"
    return list(found.values())


def test_every_pack_names_its_food_its_range_and_its_size():
    """Each SKU of a product of several flavors shows its own flavor, not the first one."""
    checked, own = 0, collections.defaultdict(set)
    for rec, sku in _one_of_each():
        words = _words(_svg(rec, sku))
        drawing = rec["drawing"]
        line = (drawing.get("params") or {}).get("line", "")
        stated = f"{sku.get('flavor', '')} {line} {drawing['label'] or ''}".lower().split()
        assert set(stated) <= words, (rec["title"], sku.get("flavor"), set(stated) - words)
        size = str(sku.get("pack_size") or sku.get("size") or "").split(" x ")[-1]
        assert not size or size.lower() in words, (rec["title"], size)
        own[rec["product_id"]].add(_food(rec, sku))
        checked += 1
    assert checked >= 200
    assert max(len(foods) for foods in own.values()) >= 2


def test_a_multipack_draws_its_true_count_and_a_box_of_five_holds_five_bars():
    seen: collections.Counter[str] = collections.Counter()
    for rec, sku in _one_of_each():
        pack = sku.get("pack_size", "")
        copies = _svg(rec, sku).count('class="pack-copy"')
        assert copies == (int(pack.split(" x ")[0]) if " x " in pack else 0), (rec["title"], pack)
        seen[pack] += 1
    assert min(seen[p] for p in ("3 x 150g", "3 x 40g", "5 x 30g", "4 x 30g", "8 x 36g")) >= 5
    boxed = [r for r in _records("Snack Bar") if "box of 5" in r["description"]]
    assert len(boxed) == 2
    for rec in boxed:
        assert _svg(rec, rec["skus"][0]).count('foodbox-flavor-0"') == 5, rec["title"]


def test_no_two_foods_ranges_or_brands_of_one_type_share_a_picture():
    seen: dict[str, set[tuple]] = collections.defaultdict(set)
    for rec, sku in _one_of_each():
        line = (rec["drawing"].get("params") or {}).get("line", "")
        food = sku.get("flavor") or rec["title"]
        pack = sku.get("pack_size") or sku.get("size")
        seen[_svg(rec, sku)].add((rec["product_type"], rec["brand"], line, food, pack))
    assert len(seen) >= 200
    assert {svg: who for svg, who in seen.items() if len(who) > 1} == {}


def test_each_pack_is_in_the_color_of_its_record():
    seen = 0
    for rec, sku in _one_of_each():
        assert f'fill="{rec["drawing"]["base"]}"' in _svg(rec, sku), rec["title"]
        seen += 1
    assert seen >= 200


def _product(svg: str) -> str:
    """A styled picture without its brand's frame and logo."""
    product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
    return f'<svg xmlns="http://www.w3.org/2000/svg">{product}</svg>'


@pytest.mark.timeout(600)
def test_every_picture_stays_on_the_sheet_and_clear_of_its_brands_logo():
    checked = 0
    for rec, sku in _one_of_each():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = 0.0, 0.0
        if style.mark != house_styles.NO_MARK:
            top, bottom = house_styles.reach(style, rec["brand"])
        plain = sheet_extent.reach(_svg(rec, sku))
        styled = sheet_extent.reach(_product(_svg(rec, sku, styled=True)))
        assert plain is not None and styled is not None, rec["title"]
        for box in (plain, styled):
            assert min(box[0], box[1]) >= 0, (rec["title"], box)
            assert max(box[2], box[3]) <= kit.SIZE, (rec["title"], box)
        assert styled[1] >= top - 0.06, (rec["title"], styled, top)
        assert styled[3] <= kit.SIZE - bottom + 0.06, (rec["title"], styled, bottom)
        checked += 1
    assert checked >= 200


def test_what_stands_loose_is_level_and_a_closed_carton_may_be_turned():
    turned: set[tuple[str, str]] = set()
    level: set[tuple[str, str]] = set()
    for rec, sku in _one_of_each():
        food = _food(rec, sku)
        (turned if 'class="turn"' in _svg(rec, sku, styled=True) else level).add(
            (rec["product_type"], food)
        )
    assert {t for t, _ in turned} >= {"Juice", "Cereal", "Pasta", "Chips"}
    assert not {t for t, _ in turned} & {"Biscuits", "Cereal Bar", "Free From Snack"}
    assert turned.isdisjoint(("Pasta", food) for food in ("spaghetti", "linguine"))
    assert ("Snack Bar", "banana") in level


def test_an_id_is_used_once_in_a_picture_and_no_definitions_hold_others():
    checked = 0
    for rec, sku in _one_of_each():
        svg = _svg(rec, sku)
        ids = re.findall(r'\bid="([^"]+)"', svg)
        assert ids and len(ids) == len(set(ids)), rec["title"]
        assert not re.search(r"<defs>(?:(?!</defs>).)*<defs>", svg), rec["title"]
        checked += 1
    assert checked >= 200


def test_the_other_types_of_these_shapes_keep_their_pictures():
    """Their drawings as they were on main before this redraw, by digest."""
    digests: dict[str, str] = {}
    for rec in scale.templates():
        if rec["product_type"] in KEPT and rec["drawing"]["shape"] in ("box", "carton"):
            sku = rec["skus"][0]
            svg = _svg(rec, sku) + _svg(rec, sku, styled=True)
            digest = hashlib.sha256(svg.encode()).hexdigest()[:16]
            digests.setdefault(rec["product_type"], digest)
    assert digests == KEPT
