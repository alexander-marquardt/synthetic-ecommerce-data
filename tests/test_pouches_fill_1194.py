"""Every product sold in the ``pouch`` shape is drawn as itself and fills half the area (#1194).

Nine product types shared one flat zipped pouch: bags of dishwasher salt, foot peel socks, waist
bags, travel cases and gift sets among them. Every SKU of every built template is rendered on the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_textured_looks_1559.py`` does. None of the nine sells a second size or pack, so a
SKU is a color of a product."""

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
    export,
    house_styles,
    image_release,
    kit,
    pouch_looks,
    scale,
    sheet_extent,
    textured_looks,
)

FLOOR = 0.50
#: Product type -> the (products, SKUs) its built templates hold at least, so an emptied type
#: cannot pass unseen.
FEWEST = {
    "Dish Soap": (1, 1),
    "Foot Cream": (1, 1),
    "Gift Set": (3, 3),
    "Hospital Bag": (1, 1),
    "Make-Up Bag": (4, 9),
    "Travel Cases": (10, 10),
    "Travel Set": (1, 1),
    "Waist Bags": (5, 5),
    "Wash Bag": (2, 8),
}
#: The shape's own flat pouch, which a product type with no look keeps: the digest of its picture.
PLAIN = "54ac18f6c00cb057ff67c7c24490c90b868f85a9b1f9b4b70fff8cd10807de94"
#: Title -> how many items its record says it holds, each drawn as one ``class="item"`` group.
CONTENTS = {
    "Hospital Bag Kit": 8,
    "Glow Make-Up Gift Set with Limited Edition Bag": 3,
    "Lip & Cheek Gift Set with Limited Edition Velvet Bag": 2,
    "Summer Bag Bundle": 3,
    "Weekend Away Travel Bag Set": 6,
    "Memory Card Storage Wallet": 8,
}


@functools.cache
def _pouches() -> dict[str, list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if rec["drawing"]["shape"] == "pouch":
            found[rec["product_type"]].append(rec)
    return found


def _records(*ptypes: str) -> list[dict]:
    """The products of ``ptypes``, or of all nine types when none is named."""
    found = [r for t in ptypes or _pouches() for r in _pouches()[t]]
    assert found, f"no built template of {ptypes or 'any type'}"
    return found


def _record(title: str) -> dict:
    return next(r for r in _records() if r["title"] == title)


def _svg(rec: dict, sku: dict) -> str:
    return image_release.render(rec, sku, styled=False).decode()


def test_the_nine_types_are_the_only_ones_drawn_in_the_shape():
    assert sorted(_pouches()) == sorted(FEWEST)


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype):
    recs = _records(ptype)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    assert (len(recs), checked) >= FEWEST[ptype], (ptype, len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


def test_each_product_has_a_look_and_no_two_types_share_one():
    owners = collections.defaultdict(set)
    for ptype, recs in _pouches().items():
        for rec in recs:
            owners[export.drawing_spec(rec, rec["skus"][0]).get("params", {}).get("look")].add(
                ptype
            )
    assert None not in owners, owners[None]
    assert {look: types for look, types in owners.items() if len(types) > 1} == {}
    assert set(owners) == set(pouch_looks.drawings()), "a drawing no product uses, or the reverse"
    assert len(owners) == sum(len(recs) for recs in _pouches().values()), "one drawing each"


@pytest.mark.parametrize(
    ("ptype", "title", "look"),
    [
        ("Wash Bag", "Orrin Skin Sculpt Waffle Wash Bag", "waffle"),
        ("Make-Up Bag", "Brightwater Botanics Refine Zip Make-Up Bag", "make-up"),
        ("Travel Cases", "Gift Card Holder Case", "gift card case"),
        ("Travel Cases", "Travel Card Holder Case", "card case"),
        ("Waist Bags", "Running Armband Phone Pouch", "armband"),
        ("Waist Bags", "Running Waist Pack", "running pack"),
        ("Waist Bags", "A Waist Bag of No Listed Kind", "festival"),
    ],
)
def test_a_look_is_read_from_the_words_of_the_title(ptype, title, look):
    rec = {"product_type": ptype, "title": title, "drawing": {"shape": "pouch"}}
    assert textured_looks.params(rec) == {"look": look}


def test_a_type_with_no_look_keeps_the_flat_pouch():
    rec = {"product_type": "Pencil Case", "title": "Zip Case", "drawing": {"shape": "pouch"}}
    assert pouch_looks.look(rec) is None
    assert textured_looks.params(rec) == {}
    svg = kit.render("pouch", kit.Fill("solid", "#7fb3a8", "#1c7c7d"), "Wash")
    assert hashlib.sha256(svg.encode()).hexdigest() == PLAIN


def test_a_gift_set_in_a_paper_bag_gets_no_pouch_look():
    rec = {"product_type": "Gift Set", "title": "Gift Set", "drawing": {"shape": "gift_bag"}}
    assert textured_looks.look(rec) != "glow set"


def test_every_picture_is_clear_of_its_brands_logo():
    checked = 0
    for rec in _records():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        if style.mark == house_styles.NO_MARK:
            continue
        top, bottom = house_styles.reach(style, rec["brand"])
        svg = image_release.render(rec, rec["skus"][0]).decode()
        defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
        product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>')
        assert box is not None
        assert box[1] >= top - 0.06, (rec["title"], box, top)
        assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
        checked += 1
    assert checked >= 10


def test_every_picture_stays_on_the_sheet():
    checked = 0
    for rec in _records():
        for styled in (False, True):
            svg = image_release.render(rec, rec["skus"][0], styled=styled)
            box = sheet_extent.reach(svg)
            assert box is not None, rec["title"]
            x0, y0, x1, y1 = box
            assert min(x0, y0) >= 0 and max(x1, y1) <= kit.SIZE, (rec["title"], styled)
            checked += 1
    assert checked >= 56


@pytest.mark.parametrize("title", CONTENTS)
def test_a_set_shows_as_many_items_as_its_record_says(title):
    rec = _record(title)
    stated = [a["value"] for a in rec["attributes"] if a["key"] == "contents"]
    assert stated in ([], [f"{CONTENTS[title]} items"]), stated
    assert _svg(rec, rec["skus"][0]).count('class="item"') == CONTENTS[title]


def test_every_label_is_still_printed():
    labels = {}
    for rec in _records():
        if rec["drawing"].get("label"):
            labels[rec["title"]] = rec["drawing"]["label"]
            assert f">{rec['drawing']['label']}</text>" in _svg(rec, rec["skus"][0])
    assert len(labels) >= 8, labels


def test_the_salt_prints_its_name_and_its_weight():
    svg = _svg(_record("Dishwasher Salt, 2 kg"), {"sku": "x"})
    assert ">SALT</text>" in svg
    assert ">2 kg</text>" in svg


def test_each_color_is_painted_in_its_own_hex():
    seen = 0
    for rec in _records("Wash Bag", "Make-Up Bag"):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            swatch = export.drawing_spec(rec, sku)["swatch"]
            if swatch["pattern"] == "solid":
                assert re.search(rf'<path[^>]* fill="{swatch["hex"]}"', _svg(rec, sku)), sku
                seen += 1
    assert seen >= 16
