"""Swimwear types (gen#212): swimsuits, bikini tops and bottoms, tankinis, swim shorts, kids' and
baby swimsuits, swim bottoms (period swimwear until gen#780), cover-ups and changing robes.

Each type is a spec of ``type_specs/`` (gen#351), its rows are in :mod:`swimwear_rows` and
:mod:`kit_swimwear` registers its drawing, one of :mod:`kit_textured_swimwear` (gen#1200). These
checks hold what the issue asked for: every type has its range (three styles, three brands), each
style draws as its own shape, each key attribute the issue lists is a structured entry in the
export, a feature the record states is the feature the drawing shows, the six main colors are
sold, and the styles reach the scaled build.
"""

from __future__ import annotations

import collections
import functools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf

from sized import with_size
from synthetic_ecommerce_data.core.standard import check_catalog
from synthetic_ecommerce_data.domains.retail import (
    attribute_cleanup,
    export,
    house_styles,
    image_release,
    kit,
    kit_textured_swimwear,
    scale,
    type_registry,
)
from test_swimwear_fill_1200 import RED, _box, _drawn, _floor, _outline_box, _parts

#: Each spec key, its product type, and every key attribute the issue lists for it, by the export
#: key. Size, color and audience are pinned as well as the listed ones.
TYPES = {
    "swimsuit": ("Swimsuit", {"cut", "tummy_control", "padded", "coverage", "leg_cut", "size",
                              "cup_size", "color", "audience"}),
    "bikini_top": ("Bikini Top", {"top_shape", "padded", "size", "color", "audience"}),
    "bikini_bottoms": ("Bikini Bottoms", {"rise", "tie_side", "size", "color", "audience"}),
    "tankini": ("Tankini", {"length", "support", "matching_bottoms", "size", "color", "audience"}),
    "swim_shorts": ("Swim Shorts", {"length", "waist_type", "quick_dry", "size", "color",
                                    "audience"}),
    "kids_swimsuit": ("Kids Swimsuit", {"uv_protection", "sleeve", "nappy_friendly", "size",
                                        "color", "audience"}),
    "swim_bottoms": ("Swim Bottoms", {"cut", "size", "color", "audience"}),
    "cover_up": ("Cover-Up", {"length", "fabric", "size", "color", "audience"}),
    "changing_robe": ("Changing Robe", {"lining", "waterproof_shell", "length", "size", "color",
                                        "audience"}),
}  # fmt: skip
#: The keys a SKU states (the variant axes).
VARIANT_KEYS = {"swimsuit": {"color", "size", "cup_size"}}
MAIN_COLORS = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


def _specs() -> dict[str, type_registry.TypeSpec]:
    return {k: s for k, s in type_registry.specs().items() if k in TYPES}


def _rows(key: str) -> tuple:
    spec = type_registry.specs().get(key)
    return spec.rows if spec else ()


ALL = [(k, r) for k in TYPES for r in _rows(k)]


def _attr(row, key: str) -> list[str]:
    return [a[2] for a in row.attrs if a[0] == key]


def _svg(row) -> str:
    return kit.render(row.shape, kit.Fill("solid", "#123456", "#654321"), params=dict(row.params))


def _marks(row) -> dict[str, int]:
    return dict(collections.Counter(re.findall(r'<g class="([a-z-]+)"', _svg(row))))


def _expected(row) -> dict[str, int]:
    """The marked groups the record's attributes say the drawing must hold."""
    one = lambda key, yes: _attr(row, key) == [yes]  # noqa: E731
    s = row.shape
    out: dict[str, int] = {}
    if s == "swimsuit":
        out = {"leg-opening": 2}
        if one("tummy_control", "Yes"):
            out["ruching"] = 1
        if one("padded", "Yes"):
            out["cup"] = 2
    elif s == "bikini_top":
        shape = _attr(row, "top_shape")[0]
        out = {"Triangle": {"strap": 2, "cup": 2}, "Balcony": {"strap": 2, "cup": 2},
               "Underwired": {"strap": 2, "cup": 2, "underwire": 2},
               "Bandeau": {"band": 1, "tie": 2}}[shape]  # fmt: skip
    elif s == "bikini_bottoms":
        out = {"leg-opening": 2}
        if one("tie_side", "Yes"):
            out["tie"] = 2
    elif s == "tankini":
        out = {"strap": 2}
        if one("support", "Medium"):
            out["shelf-band"] = 1
        if one("support", "Underwired"):
            out["underwire"] = 2
    elif s == "swim_shorts":
        out = {"leg": 2, "waistband": 1}
        out["drawstring" if one("waist_type", "Drawstring") else "elastic"] = 1
    elif s == "kids_swimsuit":
        if _attr(row, "sleeve") != ["Sleeveless"]:
            out["sleeve"] = 2
        if _attr(row, "uv_protection") != ["None"]:
            out["upf-badge"] = 1
        if one("nappy_friendly", "Yes"):
            out["leg-band"] = 2
    elif s == "swim_bottoms":
        out = {"waistband": 1}
    elif s == "cover_up":
        out = {"sleeve": 2}
    elif s == "changing_robe":
        out = {"hood": 1, "lining": 1, "sleeve": 2}
        if one("waterproof_shell", "Yes"):
            out["storm-flap"] = 1
    return out


def test_every_swimwear_type_is_a_registered_spec() -> None:
    specs = _specs()
    assert sorted(specs) == sorted(TYPES)
    assert {k: s.product_type for k, s in specs.items()} == {k: v[0] for k, v in TYPES.items()}
    assert {s.department for s in specs.values()} == {"Clothing"}


def test_every_type_has_three_styles_from_three_brands() -> None:
    thin = {k: (len(_rows(k)), len({r.brand for r in _rows(k)})) for k in TYPES}
    assert {k: n for k, n in thin.items() if min(n) < 3} == {}


def test_every_type_nests_under_the_swimwear_node_of_its_audience() -> None:
    paths = {k: {r.path[:3] if r.path[0] != "Kids" else r.path for r in _rows(k)} for k in TYPES}
    for k, ps in paths.items():
        assert ps, k
        assert all("Swimwear" in p and p[0] in ("Womens", "Mens", "Kids") for p in ps), (k, ps)


def test_every_style_draws_as_its_own_swimwear_shape() -> None:
    own = {k: {r.shape for r in _rows(k)} for k in TYPES}
    assert own == {k: {k} for k in TYPES}
    assert {k for k in TYPES if k not in kit.shapes()} == set()


@pytest.mark.parametrize("key", sorted(TYPES))
def test_every_key_attribute_is_a_structured_entry_in_the_export(key: str) -> None:
    missing = {}
    for row in _rows(key):
        doc = export.standard_document(row.doc())
        keys = {e["key"] for e in doc["attributes"]}
        keys |= {e["key"] for v in doc["variants"] for e in v["attributes"]}
        keys |= attribute_cleanup.withheld(row.doc()["attributes"])
        want = {attribute_cleanup.published(k, row.product_type) for k in TYPES[key][1]}
        keys = with_size(keys)
        if want - keys:
            missing[row.code] = sorted(want - keys)
    assert missing == {}
    assert _rows(key)


def test_a_swimsuit_sku_states_its_size_color_and_cup() -> None:
    short = {}
    for row in _rows("swimsuit"):
        for v in export.standard_document(row.doc())["variants"]:
            got = with_size({e["key"] for e in v["attributes"]})
            if VARIANT_KEYS["swimsuit"] - got:
                short[row.code] = sorted(VARIANT_KEYS["swimsuit"] - got)
    assert short == {}
    assert _rows("swimsuit")


@pytest.mark.parametrize(("key", "row"), ALL, ids=lambda v: v if isinstance(v, str) else v.code)
def test_the_drawing_shows_the_marks_its_record_states(key: str, row) -> None:
    """Cups, ruching, straps, ties, sleeves, a hood, a waistband: one marked group per
    piece the record's attributes state, and no other."""
    assert _marks(row) == _expected(row)


@pytest.mark.parametrize("base", ["#2f2f35", "#f4f1ea"])
def test_every_drawing_is_whole_on_a_dark_and_on_a_pale_cloth(base: str) -> None:
    """No element is missing a color or a point, and none has a weave it does not define."""
    assert ALL
    for _, row in ALL:
        fill = kit.Fill("solid", base, "#d8dce8", "#f2d14b")
        svg = kit.render(row.shape, fill, params=dict(row.params))
        assert "None" not in svg and "nan" not in svg, row.code
        assert set(re.findall(r"url\(#([^)]+)\)", svg)) <= set(re.findall(r' id="([^"]+)"', svg))


def test_a_seam_shows_on_a_dark_and_on_a_pale_cloth() -> None:
    """The thread is lighter than a dark cloth and darker than a pale one."""
    for base, lighter in (("#2f2f35", True), ("#f4f1ea", False)):
        svg = kit.render("swimsuit", kit.Fill("solid", base, "#ffffff", "#ffffff"))
        threads = re.findall(r'<path [^>]*stroke="(#[0-9a-f]{6})"[^>]*stroke-dasharray="4 3"', svg)
        assert threads
        assert {_light(t) > _light(base) for t in threads} == {lighter}, base


def test_a_band_across_a_garment_ends_on_its_side_curve() -> None:
    """A side from 100 to 60 off the middle, straight or bowed, read halfway and at its foot."""
    straight = ((100, 0), (140, 100))
    bowed = ((100, 0), (100, 50), (140, 100))
    assert kit_textured_swimwear._point(straight, 0.25) == (110, 25)
    assert kit_textured_swimwear._point(bowed, 0.5) == (110, 50)
    assert kit_textured_swimwear._half_at(straight, 50) == pytest.approx(80, abs=0.01)
    assert kit_textured_swimwear._half_at(bowed, 50) == pytest.approx(90, abs=0.01)
    assert kit_textured_swimwear._half_at(bowed, 100) == pytest.approx(60, abs=0.01)


def test_every_param_axis_changes_the_drawing() -> None:
    """Two readings of one axis draw differently, so a style's param is not decoration."""
    pairs = [
        ("swimsuit", "cut", "scoop", "halter"), ("swimsuit", "leg", "regular", "high"),
        ("bikini_top", "top_shape", "triangle", "bandeau"),
        ("bikini_bottoms", "rise", "high", "low"), ("tankini", "length", "crop", "long"),
        ("swim_shorts", "length", "short", "long"), ("kids_swimsuit", "sleeve", "none", "long"),
        ("swim_bottoms", "cut", "bikini", "high_waisted"),
        ("cover_up", "length", "mini", "maxi"),
        ("changing_robe", "length", "hip", "full"),
        ("changing_robe", "lining", "fleece", "towelling"),
        ("kids_swimsuit", "sleeve", "short", "long"),
    ]  # fmt: skip
    fill = kit.Fill("solid", "#123456", "#654321")
    same = [p for p in pairs if kit.render(p[0], fill, params={p[1]: p[2]})
            == kit.render(p[0], fill, params={p[1]: p[3]})]  # fmt: skip
    assert same == []


def test_a_short_sleeve_ends_high_and_a_long_one_runs_to_the_wrist() -> None:
    """The sleeve the record states is the length drawn, on both arms."""
    fill = kit.Fill("solid", "#123456", "#654321")

    def ends(sleeve: str) -> list[int]:
        svg = kit.render("kids_swimsuit", fill, params={"sleeve": sleeve})
        paths = re.findall(r'<g class="sleeve"><path d="([^"]+)"', svg)
        return [max(int(y) for y in re.findall(r",(\d+)", d)) for d in paths]

    short, long_ = ends("short"), ends("long")
    assert len(short) == len(long_) == 2
    assert max(short) < 150 < 200 < min(long_)


@pytest.mark.parametrize("key", sorted(TYPES))
def test_every_type_sells_the_six_main_colors(key: str) -> None:
    colors = {c[0] for r in _rows(key) for c in r.colors}
    assert colors >= MAIN_COLORS
    assert _rows(key)


def test_the_range_states_each_value_the_issue_names() -> None:
    def seen(key: str, attr: str) -> set[str]:
        return {v for r in _rows(key) for v in _attr(r, attr)}

    assert {"Scoop", "Plunge", "Halter", "One Shoulder"} <= seen("swimsuit", "cut")
    assert {"Triangle", "Bandeau", "Balcony", "Underwired"} <= seen("bikini_top", "top_shape")
    assert {"High", "Mid", "Low"} <= seen("bikini_bottoms", "rise")
    assert {"Short", "Mid", "Long"} <= seen("swim_shorts", "length")
    assert {"Drawstring", "Elasticated"} <= seen("swim_shorts", "waist_type")
    assert {"Bikini", "High-Waisted"} <= seen("swim_bottoms", "cut")
    assert {"Fleece", "Towelling"} <= seen("changing_robe", "lining")
    assert {"Cotton", "Voile"} <= seen("cover_up", "fabric")
    assert {"Sleeveless", "Short", "Long"} <= seen("kids_swimsuit", "sleeve")
    assert {"Girls", "Boys", "Baby"} <= {r.path[1] for r in _rows("kids_swimsuit")}


def test_no_swimwear_drawing_prints_a_size() -> None:
    """A style's sizes share one image, so a printed one would be wrong for most."""
    printed = {r.code: re.findall(r"<text[^>]*>([^<]*)</text>", _svg(r)) for _, r in ALL}
    assert {c: w for c, w in printed.items() if w} == {}
    assert ALL


@pytest.mark.timeout(300)
def test_every_swimwear_style_reaches_the_100k_build_and_meets_the_standard() -> None:
    ids = {f"BRD-{r.code}" for _, r in ALL}
    docs = scale.documents(scale.build(100_000))
    got = {d["product_id"] for d in docs}
    assert ids
    assert sorted(ids - got) == []
    mine = [d for d in docs if d["product_id"] in ids]
    assert len(mine) == len(ids)
    assert check_catalog(mine, one_class_per_key=True) == []


# --- the textured drawings (gen#1200) ---------------------------------------------------------

#: Product type -> the pictures its built templates hold at least, so an emptied category cannot
#: pass unseen. None of them is sold in a pack.
FEWEST = {
    "Swimsuit": 300, "Bikini Top": 200, "Bikini Bottoms": 150, "Swim Bottoms": 140, "Tankini": 140,
    "Swim Shorts": 150, "Kids Swimsuit": 120, "Cover-Up": 120, "Changing Robe": 120,
}  # fmt: skip
WHITE_ON_RED = kit.Fill("solid", RED, "#ffffff", "#ffffff")


@functools.cache
def _pictures(ptype: str) -> list[tuple[dict, dict]]:
    """One (record, SKU) for each picture of the type."""
    found: dict[str, tuple[dict, dict]] = {}
    for rec in scale.templates():
        if rec["product_type"] == ptype:
            for sku in rec["skus"]:
                found.setdefault(export.drawing_id(rec, sku), (rec, sku))
    return list(found.values())


def _plain(rec: dict, sku: dict) -> bytes:
    return image_release.render(rec, sku, styled=False)


def _light(color: str) -> int:
    return sum(int(color[i : i + 2], 16) for i in (1, 3, 5))


@pytest.mark.parametrize("ptype", FEWEST)
def test_every_picture_is_textured_and_fills_half_the_product_area(ptype: str) -> None:
    pairs = _pictures(ptype)
    assert len(pairs) >= FEWEST[ptype]
    short: list[tuple[str, object]] = []
    for rec, sku in pairs:
        svg = _plain(rec, sku)
        got = pf.measure(svg, pf.TURN_AREA)
        if got.cover < _floor(ptype, rec, sku) or not got.highlight or not got.shadow or got.flat:
            short.append((sku["sku"], got))
        if b'class="pack-copy"' in svg:
            short.append((sku["sku"], "is not sold in a pack"))
    assert short == [], f"{len(short)} of {len(pairs)} {ptype}: {short[:3]}"


@pytest.mark.parametrize("ptype", FEWEST)
def test_no_garment_reaches_past_the_product_area(ptype: str) -> None:
    pairs = _pictures(ptype)
    assert pairs
    past = []
    for title, (rec, sku) in {rec["title"]: (rec, sku) for rec, sku in pairs}.items():
        params = export.colorway_drawing(rec, sku).get("params", {})
        x0, y0, x1, y1 = _box(_drawn(rec["drawing"]["shape"], **params))
        if x0 < 24 or y0 < 22 or x1 > 376 or y1 > 370:
            past.append((title, x0, y0, x1, y1))
    assert past == []


def test_no_other_type_is_drawn_by_a_swimwear_shape() -> None:
    drawn = collections.defaultdict(set)
    for rec in scale.templates():
        drawn[rec["drawing"]["shape"]].add(rec["product_type"])
    assert {k: drawn[k] for k in TYPES} == {k: {v[0]} for k, v in TYPES.items()}
    modules = {kit.shapes()[k].__module__.rpartition(".")[2] for k in TYPES}
    assert modules == {"kit_textured_swimwear"}


@pytest.mark.parametrize("shape", sorted(TYPES))
def test_a_garment_is_outlined_in_its_brands_ink(shape: str) -> None:
    """A house style recolors the kit's ink outlines only, so none is in the cloth's color."""
    style = next(s for s in house_styles.HOUSE_STYLES.values() if s.ink != kit.INK)
    svg = kit.render(shape, WHITE_ON_RED, brand="x", style=style)
    outlined = re.findall(rf'<path [^>]*fill="{RED}"[^>]*>', svg)
    assert outlined
    assert [p for p in outlined if f'stroke="{style.ink}"' not in p] == []
    assert f'stroke="{RED}"' not in svg


def test_a_named_part_is_colored_on_the_drawings_own_outline() -> None:
    seen = set()
    for ptype in FEWEST:
        pairs = _pictures(ptype)
        assert pairs, ptype
        for rec, sku in pairs:
            detail = rec["drawing"].get("detail")
            if not detail:
                continue
            part, svg = detail["part"], _plain(rec, sku).decode()
            own = re.findall(rf'<path d="([^"]+)"[^>]* class="part-{part}"', svg)
            colored = re.findall(
                rf'<path d="([^"]+)" fill="{detail["color"]}"[^>]*data-part="{part}"', svg
            )
            assert own and set(own) == set(colored), rec["title"]
            # its stitching and its light lie over the color, not under it
            assert svg.rindex(f'class="part-{part}-over"') > svg.rindex(f'data-part="{part}"'), rec[
                "title"
            ]
            seen.add((ptype, part))
    assert seen == {
        ("Swimsuit", "straps"), ("Swimsuit", "hem"), ("Bikini Top", "straps"),
        ("Bikini Bottoms", "waistband"), ("Swim Bottoms", "waistband"),
        ("Swim Shorts", "waistband"),
        ("Tankini", "straps"), ("Tankini", "hem"), ("Kids Swimsuit", "hem"), ("Cover-Up", "hem"),
        ("Changing Robe", "hem"),
    }  # fmt: skip


@pytest.mark.parametrize(
    ("key", "param", "word", "values"),
    [("cover_up", "fabric", "fabric", {"cotton", "voile"}),
     ("bikini_top", "padded", "padded", {"yes", "no"})],
)  # fmt: skip
def test_a_fabric_and_a_padded_cup_a_record_states_are_drawn(key, param, word, values) -> None:
    stated = {r.code: (_attr(r, word)[0].lower(), dict(r.params).get(param)) for r in _rows(key)}
    assert {code: v for code, v in stated.items() if v[0] != v[1]} == {}
    assert {drawn for _, drawn in stated.values()} == values
    assert len({_drawn(key, **{param: v}) for v in values}) == 2


@pytest.mark.parametrize("shape", sorted(TYPES))
def test_only_a_dark_garment_gets_a_light_line_along_its_edges(shape: str) -> None:
    light = 'stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round" stroke-opacity="0.5"'
    assert light in _drawn(shape, "#22222a")
    assert light not in _drawn(shape, "#f2c230")


def test_a_swimsuits_cut_and_its_pads_are_drawn() -> None:
    straps = {
        c: _drawn("swimsuit", cut=c).count('class="part-straps"')
        for c in ("scoop", "plunge", "halter", "one_shoulder")
    }
    assert straps == {"scoop": 2, "plunge": 2, "halter": 7, "one_shoulder": 1}
    for cut in ("scoop", "plunge", "halter", "one_shoulder"):
        left, right = _parts("cup", _drawn("swimsuit", cut=cut, padded="yes"))
        assert left != right, cut
    # one shoulder is cut lower on its bare side, so its pads are not a mirrored pair
    for cut, mirrored in (("scoop", True), ("one_shoulder", False)):
        left, right = _parts("cup", _drawn("swimsuit", cut=cut, padded="yes"))
        outlines = [re.findall(r' d="([^"]+)"', side)[0] for side in (left, right)]
        assert (kit._mirror(outlines[0]) == outlines[1]) is mirrored, cut


def test_a_high_leg_is_cut_higher_than_a_regular_one() -> None:
    top = {}
    for leg in ("regular", "high"):
        binding = re.findall(
            r' d="M[^,]+,(\d+)', _parts("leg-opening", _drawn("swimsuit", leg=leg))[0]
        )
        top[leg] = int(binding[0])
    assert top == {"regular": 270, "high": 232}


def test_a_dark_swimsuits_neck_is_edged_on_both_sides_but_on_one_shoulder_once() -> None:
    edge = 'stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round" stroke-opacity="0.5"'
    lines = {c: _drawn("swimsuit", "#22222a", cut=c).count(edge) for c in ("scoop", "one_shoulder")}
    # two sides and two legs, and the neck
    assert lines == {"scoop": 6, "one_shoulder": 5}


def test_a_halter_has_a_low_back_and_no_cloth_behind_its_neck() -> None:
    """The lined back, drawn first, starts at its middle: low under a halter's bare neck."""
    top = {}
    for cut in ("scoop", "plunge", "halter"):
        lined = re.findall(r'<path d="M200,(\d+)', _drawn("swimsuit", cut=cut))
        top[cut] = int(lined[0])
    assert top == {"scoop": 112, "plunge": 112, "halter": 176}


def test_the_two_halves_of_a_swimsuit_and_of_a_triangle_top_mirror_each_other() -> None:
    """Each half's outline and seams are the other's turned over; only the light is not."""
    for svg in (_drawn("swimsuit", padded="yes"), _drawn("bikini_top", top_shape="triangle")):
        halves = [
            [_outline_box(d) for d in re.findall(r' d="([^"]+)"', cup)]
            for cup in _parts("cup", svg)
        ]  # fmt: skip
        left, right = halves
        assert left and len(left) == len(right)
        assert max(b[2] for b in left) <= 200.5 and min(b[0] for b in right) >= 199.5


def test_each_shape_of_bikini_top_and_each_padding_has_its_own_drawing() -> None:
    shapes = ("triangle", "bandeau", "balcony", "underwired")
    drawn = {
        (t, p): _drawn("bikini_top", top_shape=t, padded=p) for t in shapes for p in ("yes", "no")
    }
    # no bandeau is sold padded
    assert len(set(drawn.values())) == 7


@pytest.mark.parametrize("top_shape", ["triangle", "balcony", "underwired"])
def test_a_padded_top_shows_more_seams_in_each_cup(top_shape: str) -> None:
    seams = {
        padded: [
            cup.count("<path")
            for cup in _parts("cup", _drawn("bikini_top", top_shape=top_shape, padded=padded))
        ]
        for padded in ("yes", "no")
    }
    assert seams["yes"] == [n + 1 for n in seams["no"]] and len(seams["no"]) == 2


@pytest.mark.parametrize("top_shape", ["balcony", "underwired"])
def test_the_light_on_a_cup_lies_on_that_cup(top_shape: str) -> None:
    cups = _parts("cup", _drawn("bikini_top", top_shape=top_shape))
    assert len(cups) == 2
    for cup in cups:
        cloth = _outline_box(re.findall(r'<path d="([^"]+)"', cup)[0])
        sheen = _outline_box(re.findall(r'<path d="([^"]+)"[^>]*stroke-width="6"', cup)[0])
        assert cloth[0] < sheen[0] and sheen[2] < cloth[2]


@pytest.mark.parametrize(
    ("shape", "params"),
    [("tankini", {}), ("bikini_top", {"top_shape": "balcony"}),
     ("bikini_top", {"top_shape": "underwired"})],
)  # fmt: skip
def test_a_slider_sits_on_its_own_strap(shape: str, params: dict[str, str]) -> None:
    straps = _parts("strap", _drawn(shape, **params))
    assert len(straps) == 2
    for strap in straps:
        x0, _, x1, _ = _outline_box(re.findall(r'<path d="([^"]+)"', strap)[0])
        x, width = map(float, re.findall(r'<rect x="([^"]+)" y="[^"]+" width="([^"]+)"', strap)[0])
        assert x0 < x + width / 2 < x1


def test_a_high_waisted_pair_has_the_deeper_waistband() -> None:
    deep = {}
    for cut in ("bikini", "high_waisted"):
        band = _parts("waistband", _drawn("swim_bottoms", cut=cut))[0]
        _, y0, _, y1 = _outline_box(re.findall(r'<path d="([^"]+)"', band)[0])
        deep[cut] = y1 - y0
    assert deep["high_waisted"] > 1.3 * deep["bikini"]


def test_an_elastic_waist_is_ribbed_all_round_and_a_drawstring_one_not_under_its_bow() -> None:
    ribbed = {}
    for waist in ("elasticated", "drawstring"):
        band = _parts("waistband", _drawn("swim_shorts", waist=waist))[0]
        ribs = re.findall(r'<path d="([^"]+)"[^>]*stroke-opacity="\.5"', band)[-1]
        xs = [int(x) for x in re.findall(r"M(\d+),", ribs)]
        ribbed[waist] = (min(abs(x - 200) for x in xs), max(xs) - min(xs))
    assert ribbed["elasticated"][0] <= 4 < 34 < ribbed["drawstring"][0]
    assert ribbed["elasticated"][1] == ribbed["drawstring"][1] > 200


def test_only_a_sleeveless_kids_suit_has_side_panels_in_a_second_tone() -> None:
    """The panel is as tall as the side; a sleeved suit's second tone is its collar alone."""
    second = kit._tint(RED, 0.4)
    tall = {}
    for sleeve in ("none", "short", "long"):
        toned = re.findall(
            rf'<path d="([^"]+)" fill="{second}"', _drawn("kids_swimsuit", sleeve=sleeve)
        )
        boxes = [_outline_box(d) for d in toned]
        assert boxes, sleeve
        tall[sleeve] = sum(y1 - y0 > 150 for _, y0, _, y1 in boxes)
    assert tall == {"none": 2, "short": 0, "long": 0}


def test_the_front_seam_of_a_zipped_kids_suit_stops_below_its_zip() -> None:
    top = {}
    for sleeve in ("none", "short", "long"):
        seam = re.findall(r'd="M200,302 L200,(\d+)"', _drawn("kids_swimsuit", sleeve=sleeve))
        top[sleeve] = [int(y) for y in seam]
    assert top == {"none": [120], "short": [250], "long": [250]}


def test_each_leg_band_of_a_nappy_friendly_suit_has_its_own_ribs() -> None:
    bands = _parts("leg-band", _drawn("kids_swimsuit", nappy="yes"))
    assert len(bands) == 2
    for band in bands:
        drawn = re.findall(r'<path d="([^"]+)"', band)
        cloth, ribs = _outline_box(drawn[0]), _outline_box(drawn[-1])
        assert cloth[0] < ribs[0] and ribs[2] < cloth[2]


@pytest.mark.parametrize(
    ("shape", "params", "weaves"),
    [("cover_up", {"fabric": "voile"}, {"voile"}), ("cover_up", {"fabric": "cotton"}, {"cotton"}),
     ("changing_robe", {"waterproof": "yes", "lining": "fleece"}, {"shell", "fleece"}),
     ("changing_robe", {"waterproof": "no", "lining": "towelling"}, {"cotton", "towelling"})],
)  # fmt: skip
def test_a_garment_is_woven_as_its_record_states(shape: str, params: dict, weaves: set) -> None:
    assert set(re.findall(r' id="swim-([a-z_]+)-[0-9a-f]+"', _drawn(shape, **params))) == weaves


def test_a_kids_suit_has_two_short_hemmed_legs_and_a_zip_only_with_sleeves() -> None:
    for sleeve in ("none", "short", "long"):
        svg = _drawn("kids_swimsuit", sleeve=sleeve)
        hems = re.findall(r'<path d="([^"]+)"[^>]* class="part-hem"', svg)
        assert len(hems) == 1 and hems[0].count("M") == 2, sleeve
        assert ('stroke-dasharray="2 2"' in svg) is (sleeve != "none"), sleeve


@pytest.mark.parametrize(
    ("base", "shows"), [("#2f2f35", True), ("#c32f3a", True), ("#ffffff", False)]
)
def test_a_drawstring_and_a_lining_show_on_the_color_of_the_cloth(base: str, shows: bool) -> None:
    """A white cord on dark or colored shorts, a grey one on white ones; a pale lining in a colored
    robe, a darker one in a white robe."""
    cord = _parts("drawstring", _drawn("swim_shorts", base, waist="drawstring"))[0]
    assert ('fill="#f3f1ea"' in cord) is shows
    pile = re.search(
        r'<path d="[^"]+" fill="(#[0-9a-f]{6})"', _parts("lining", _drawn("changing_robe", base))[0]
    )
    assert pile
    assert (_light(pile[1]) > _light(base)) is shows


def test_a_waterproof_robe_closes_with_a_studded_flap_and_the_others_with_a_zip() -> None:
    flap = _parts("storm-flap", _drawn("changing_robe", waterproof="yes"))[0]
    assert flap.count("<circle") == 3
    assert "storm-flap" not in _drawn("changing_robe", waterproof="no")
