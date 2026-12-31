"""Creams are drawn in the pack each is sold in and fill half the product area (#1196).

Seven types shared the ``moisturiser_jar`` shape. Every SKU of every built template is rendered and
measured with #1129's sweep (``picture_fill_1129.measure``), as
``tests/test_textured_looks_1559.py`` does. None sells a multipack, so
a type's packs are the sizes of its lines."""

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
    kit_cream_jars,
    kit_packs,
    pack_scale,
    scale,
    sheet_extent,
    textured_looks,
)

SHAPE = "moisturiser_jar"
FLOOR = 0.50
#: Product type -> the SKUs its built templates hold at least, so no emptied type passes.
FEWEST = {
    "Body Cream": 40,
    "Eye Cream": 40,
    "Face Cream": 70,
    "Foot Cream": 40,
    "Hand Cream": 65,
    "Moisturiser": 8,
    "Travel Set": 2,
}
#: The flat jar, which a type of the shape with no look keeps: the digest of its picture.
PLAIN = "b6f3e7ef5db470f6c4ad13673ec3146a82b95788231e0ad2e980ec98fdc5d3dc"
#: The lids and the forms a face cream's line picks from.
FORMS, LIDS = tuple(kit_packs.JARS), tuple(kit_packs.LIDS)


@functools.cache
def _jars() -> dict[str, list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        if rec["drawing"]["shape"] == SHAPE:
            found[rec["product_type"]].append(rec)
    return found


def _records(ptype: str) -> list[dict]:
    recs = _jars()[ptype]
    assert recs, f"no built template of {ptype}"
    return recs


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


def _travel(title: str) -> str:
    rec = next(r for r in _records("Travel Set") if r["title"] == title)
    return _svg(rec, rec["skus"][0])


def test_the_seven_types_are_the_only_ones_drawn_in_the_shape():
    assert sorted(t for t, recs in _jars().items() if recs) == sorted(FEWEST)


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype):
    short, checked = [], 0
    for rec in _records(ptype):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(_svg(rec, sku).encode(), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST[ptype], (ptype, checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_picture_stays_on_the_sheet_and_clear_of_its_brands_logo(ptype):
    looks = 0
    for rec in _records(ptype):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            assert export.drawing_spec(rec, sku)["params"]["look"], rec["title"]
            assert sheet_extent.overrun(_svg(rec, sku)) == 0, sku["sku"]
            svg = _svg(rec, sku, styled=True)
            assert sheet_extent.overrun(svg) == 0, sku["sku"]
            looks += 1
            if style.mark == house_styles.NO_MARK:
                continue
            top, bottom = house_styles.reach(style, rec["brand"])
            product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
            defs = "".join(re.findall(r"<defs>.*?</defs>", svg.split('<g class="product"')[0]))
            box = sheet_extent.reach(
                f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'
            )
            assert box is not None
            assert box[1] >= top - 0.06, (sku["sku"], box, top)
            assert box[3] <= kit.SIZE - bottom + 0.06, (sku["sku"], box, bottom)
    assert looks >= FEWEST[ptype]


def test_no_two_types_share_a_drawing():
    drawn = collections.defaultdict(list)
    for ptype in FEWEST:
        rec = _records(ptype)[0]
        look = export.drawing_spec(rec, rec["skus"][0]).get("params", {}).get("look")
        drawn[look].append(ptype)
    assert None not in drawn
    assert {k: v for k, v in drawn.items() if len(v) > 1} == {}
    assert set(drawn) == set(kit_cream_jars.DRAWINGS)


def test_a_type_with_no_look_keeps_the_flat_jar():
    rec = {"product_type": "Lip Mask", "title": "Lip Mask", "drawing": {"shape": SHAPE}}
    assert textured_looks.params(rec) == {}
    svg = kit.render(SHAPE, kit.Fill("solid", "#e8dcc0", "#ffffff"), "Mask")
    assert hashlib.sha256(svg.encode()).hexdigest() == PLAIN


def test_a_foot_cream_and_a_travel_set_in_another_shape_take_no_cream_look():
    others = [
        r
        for r in scale.templates()
        if r["product_type"] in ("Foot Cream", "Travel Set") and r["drawing"]["shape"] != SHAPE
    ]
    assert len(others) >= 2
    assert not {textured_looks.look(r) for r in others} & set(kit_cream_jars.DRAWINGS)


@pytest.mark.parametrize("ptype", FEWEST)
def test_the_color_and_the_label_still_show_and_each_size_has_its_own_scale(ptype):
    ladders = 0
    for rec in _records(ptype):
        label, line = rec["drawing"].get("label"), rec["drawing"].get("params", {}).get("line")
        scales = {}
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            svg = _svg(rec, sku)
            base = image_release.colorway_drawing(rec, sku)["base"]
            if ptype != "Travel Set":  # its clear plastic is tinted from the record's color
                assert f'fill="{base}"' in svg, (sku["sku"], base)
            assert all(f">{word}</text>" in svg for word in (label, line) if word), sku["sku"]
            if "net_volume_ml" in sku:
                scales[float(sku["net_volume_ml"])] = pack_scale.factor(rec, sku) or 1.0
        drawn = [scales[v] for v in sorted(scales)]
        assert drawn == sorted(set(drawn)), (rec["title"], scales)
        ladders += len(drawn) > 1
    assert ladders >= (0 if ptype in ("Moisturiser", "Travel Set") else 20), ptype


def test_a_face_creams_jar_keeps_its_lines_lid_color_and_trim():
    for rec in _records("Face Cream"):
        params = export.drawing_spec(rec, rec["skus"][0])["params"]
        svg = _svg(rec, rec["skus"][0])
        assert f'fill="{params["top_color"]}"' in svg, rec["title"]
        assert f'stroke="{params["trim"]}"' in svg, rec["title"]
        assert ">FACE CREAM</text>" in svg, rec["title"]


@pytest.mark.parametrize("look", ["face", "tint"])
def test_each_form_and_each_lid_of_a_line_draws_an_outline_of_its_own(look):
    fill = kit.Fill("solid", "#f3eee4", "#e9e4dc")

    def drawn(form: str, top: str) -> str:
        params = {"look": look, "form": form, "top": top}
        return kit.render(SHAPE, fill, "Word", params=params)

    assert len({drawn(form, "low") for form in FORMS}) == len(FORMS) == 7
    assert len({drawn("wide", top) for top in LIDS}) >= 5


def test_the_print_on_a_dark_jar_is_light_and_on_a_pale_jar_dark():
    assert kit_cream_jars._ink_on("#2f3a4a") == "#f7f3ea"
    assert kit_cream_jars._ink_on("#f3eee4") == kit.INK
    assert kit_cream_jars._ink_on("#6d6d6d") == "#f7f3ea"
    assert kit_cream_jars._ink_on("#6e6e6e") == kit.INK


def test_a_tinted_moisturisers_shade_is_swiped_beside_its_tube_and_printed_on_it():
    rec = _records("Moisturiser")[0]
    shades = set()
    for sku in rec["skus"]:
        base = image_release.colorway_drawing(rec, sku)["base"]
        assert _svg(rec, sku).count(f'fill="{base}"') == 2, sku["sku"]
        shades.add(base)
    assert len(shades) == 8


def test_a_travel_set_draws_the_pots_its_record_counts_and_no_cream():
    jars, pots = _travel("Face Cream Travel Jars"), _travel("Face Cream Sample Pots")
    assert jars.count('class="pot"') == 3
    assert jars.count('class="pot-lid"') == 2, "the open jar's lid leans beside it"
    leaning = f"scale({kit_cream_jars.TURNED:g} 1)"
    assert (jars.count(leaning), pots.count(leaning)) == (1, 0)
    assert pots.count('class="pot"') == pots.count('class="pot-lid"') == 10
    assert kit_cream_jars.CREAM not in jars + pots


def test_a_packs_outline_mirrors_its_side_and_bows_at_the_foot():
    side = (((40.0, 60.0),), ((40.0, 100.0), (30.0, 100.0)))
    assert kit_cream_jars._wall(200, (35.0, 50.0), side) == (
        "M235,50 L240,60 Q240,100 230,100 Q200,106.6 170,100 Q160,100 160,60 L165,50 Z"
    )


#: A lid's colors in the two tests below: its own and its trim's.
OWN, TRIM = "#336699", "#cc9933"


def test_each_lid_shows_the_marks_of_its_own_top():
    def marks(top: str) -> tuple[int, ...]:
        svg = "".join(kit_cream_jars._leaning_lid(top, 374, 348, 100, OWN, TRIM))
        return (
            svg.count(f'fill="{OWN}"'),  # its disk, and a step on it
            svg.count(f'stroke="{TRIM}"'),  # a ring of the trim
            svg.count(f'fill="{TRIM}"'),  # a knob
            svg.count("<circle"),
            svg.count(" L"),  # a notch each
        )

    assert {top: marks(top) for top in LIDS} == {
        "ribbed": (1, 0, 0, 1, 48),
        "smooth": (1, 1, 0, 2, 0),
        "dome": (1, 1, 0, 1, 0),
        "low": (1, 0, 0, 1, 0),
        "tiered": (2, 0, 0, 0, 0),
        "knob": (1, 0, 1, 0, 0),
    }


def test_each_tube_cap_has_the_outline_of_its_own_top():
    def cap(top: str) -> tuple[int, int, float, int, int]:
        parts = kit_cream_jars._tube_cap(top, 200, 280, 60, OWN, TRIM)
        outline = parts[0].split(' d="')[1].split('"')[0]
        foot = max(float(x) for x, y in re.findall(r"([\d.]+),([\d.]+)", outline) if y == "340")
        svg = "".join(parts)  # a rib each, and a flip cap's seam
        return outline.count("Q"), outline.count("L"), foot, svg.count(" M"), svg.count("<path")

    assert {top: cap(top) for top in LIDS} == {
        "ribbed": (0, 3, 257.0, 18, 5),
        "smooth": (0, 3, 257.0, 0, 4),
        "dome": (2, 2, 260.0, 0, 4),
        "low": (0, 3, 257.0, 0, 5),
        "tiered": (0, 7, 244.4, 0, 4),
        "knob": (0, 3, 260.0, 0, 4),
    }


@pytest.mark.parametrize(("half", "mouth"), [(80.0, "207.2"), (50.0, "235")])
def test_a_sample_pot_is_taller_for_its_width_than_a_travel_jar(half, mouth):
    wall = kit_cream_jars._pot(200, 300, half, "#e3eef0", True)[0]
    assert f'd="M{200 + 0.9 * half:g},{mouth} ' in wall, wall
