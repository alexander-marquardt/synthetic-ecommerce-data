"""Every suit, piece of a suit and formal accessory is drawn textured, over half the area (#1204).

Seven product types have a tailoring shape each. Every SKU of every built template is rendered on
the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_textured_looks_1559.py`` does. None of the seven sells a pack of more than one, so a
SKU is a color and a size of a product. ``tests/test_suit_drawings_1204.py`` holds the drawings.
"""

from __future__ import annotations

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
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Suit Jacket", "suit_jacket"): (90, 2300),
    ("Suit Trousers", "suit_trousers"): (45, 1600),
    ("Waistcoat", "waistcoat"): (40, 400),
    ("Dinner Suit", "dinner_suit"): (28, 220),
    ("Formal Accessories", "formal_accessory"): (34, 55),
    ("Trouser Suit", "trouser_suit"): (20, 210),
    ("Boys Suit", "boys_suit"): (18, 180),
}

#: A word of a record's cloth -> the weave its picture is drawn in.
WOVEN = {
    "tweed": "tweed",
    "velvet": "velvet",
    "herringbone": "herringbone",
    "linen": "linen",
    "birdseye": "birdseye",
    "knitted": "knit",
}


@functools.cache
def _records(ptype: str, shape: str) -> list[dict]:
    found = [
        r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == (ptype, shape)
    ]
    assert found, f"no built template is a {ptype} drawn as {shape}"
    return found


def _all() -> list[dict]:
    found = [r for category in FEWEST for r in _records(*category)]
    assert found, "no built template is a suit"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: many SKUs draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


def _svg(rec: dict, sku: dict | None = None) -> str:
    return image_release.render(rec, sku or rec["skus"][0], styled=False).decode()


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category):
    recs = _records(*category)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    products, skus = FEWEST[category]
    assert len(recs) >= products and checked >= skus, (category, len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {category} SKUs: {short[:3]}"


def test_no_other_type_is_drawn_in_these_shapes():
    """Each of the shapes is redrawn whole, so a type that joined one would change with it."""
    shapes = {shape for _, shape in FEWEST}
    drawn = {
        (r["product_type"], r["drawing"]["shape"])
        for r in scale.templates()
        if r["drawing"]["shape"] in shapes
    }
    assert drawn == set(FEWEST)


def test_a_set_shows_each_piece_its_record_counts():
    seen = set()
    for ptype, shape in (("Trouser Suit", "trouser_suit"), ("Boys Suit", "boys_suit")):
        for rec in _records(ptype, shape):
            count = next(str(a["value"]) for a in rec["attributes"] if a["key"] == "piece_count")
            assert _svg(rec).count('class="piece"') == int(count), rec["title"]
            seen.add(count)
    assert seen == {"2", "3"}


def test_the_cloth_a_record_states_is_the_cloth_drawn():
    """A tweed jacket is woven as tweed and a velvet one as velvet, whichever type it is."""
    seen = set()
    for rec in _all():
        stated = {a["key"]: str(a["value"]).lower() for a in rec["attributes"]}
        cloth = stated.get("material") or stated.get("fabric") or ""
        for word, drawn in WOVEN.items():
            if word in cloth:
                assert f"url(#suit-{drawn})" in _svg(rec), rec["title"]
                seen.add(word)
    assert seen == set(WOVEN)


def test_a_named_part_is_colored_on_its_own_outline():
    """A contrast hem follows the fronts, a waistband and cuffs the trousers."""
    seen: dict[str, int] = {}
    for rec in _all():
        detail = rec["drawing"].get("detail")
        if not detail:
            continue
        svg = _svg(rec)
        part = svg[: svg.index(f'data-part="{detail["part"]}"')].rpartition("<")[2]
        assert part.startswith("path ") and f'fill="{detail["color"]}"' in part, rec["title"]
        seen[detail["part"]] = seen.get(detail["part"], 0) + 1
    assert set(seen) == {"hem", "waistband", "cuffs"} and sum(seen.values()) >= 18, seen


def test_every_color_is_painted_in_its_own_hex():
    checked = 0
    for rec in _all():
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in {s.get("color"): s for s in rec["skus"]}.values():
            swatch = export.drawing_spec(rec, sku)["swatch"]
            if swatch["pattern"] == "solid":
                assert _svg(rec, sku).count(f'fill="{swatch["hex"]}"') >= 2, (rec["title"], swatch)
                checked += 1
    assert checked >= 500


def test_every_picture_is_clear_of_its_brands_logo_and_stays_on_the_sheet():
    checked = 0
    for rec in _all():
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        largest = max(
            rec["skus"], key=lambda s: export.drawing_spec(rec, s).get("size_scale") or 1.0
        )
        for styled in (False, True):
            svg = image_release.render(rec, largest, styled=styled).decode()
            x0, y0, x1, y1 = sheet_extent.reach(svg) or (-1, -1, -1, -1)
            assert min(x0, y0) >= 0 and max(x1, y1) <= kit.SIZE, (rec["title"], x0, y0, x1, y1)
        if style.mark == house_styles.NO_MARK:
            continue
        top, bottom = house_styles.reach(style, rec["brand"])
        defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
        product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>')
        assert box is not None
        assert box[1] >= top - 0.06, (rec["title"], box, top)
        assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
        checked += 1
    assert checked >= 200


def test_a_pieces_outline_is_the_kits_ink():
    """A house style redraws the ink in its brand's color, so no outline is taken from the cloth."""
    checked = 0
    for category in FEWEST:
        solid = [r for r in _records(*category) if r["color_options"][0]["pattern"] == "solid"]
        assert solid, category
        rec = solid[0]
        base = export.drawing_spec(rec, rec["skus"][0])["swatch"]["hex"]
        painted = re.findall(rf'<path d="[^"]*" fill="{base}" stroke="([^"]*)"', _svg(rec))
        assert painted and set(painted) == {kit.INK}, (rec["title"], set(painted))
        checked += 1
    assert checked == len(FEWEST)
