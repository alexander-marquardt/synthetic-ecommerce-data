"""The anklet, pendant, jewelry set, watch strap, charm, kids' watch and brooch fill half the
product area, lit and shaded (gen#1418, slice A).

Every SKU of every built template is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``). The built templates draw only some forms of each shape, so every
form is drawn too, at the smallest size of its line.
"""

from __future__ import annotations

import functools
import re
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    kit,
    kit_fine_jewellery,
    kit_watch_straps,
    scale,
    sheet_extent,
    size_ladder,
)

#: The shape of each type of the slice, and the SKUs its built templates hold at least.
TYPES = {
    "anklet": ("Anklet", 40),
    "pendant": ("Pendant", 168),
    "jewellery_set": ("Jewellery Set", 38),
    "watch_strap": ("Watch Strap", 108),
    "charm": ("Charm", 44),
    "kids_watch": ("Kids Watch", 26),
    "brooch": ("Brooch", 32),
}
FLOOR = 0.50
STONED = ("garnet", "sapphire", "pearl", "onyx", "clear crystal")
#: Each form a shape draws.
FORMS: dict[str, tuple[dict[str, str], ...]] = {
    "anklet": tuple({"style": s} for s in ("chain", "beaded", "charm", "double")),
    "pendant": (
        *({"charm": c} for c in ("heart", "star", "moon", "cross", "disc", "pearl")),
        *({"charm": "stone", "stone": s} for s in STONED),
    ),
    "jewellery_set": (
        *({"pieces": n, "motif": m} for n in "23" for m in ("plain", "heart", "pearl")),
        *({"pieces": n, "motif": "stone", "stone": s} for n in "23" for s in STONED),
    ),
    "watch_strap": tuple({"material": m} for m in ("leather", "silicone", "fabric", "mesh")),
    "charm": (
        *({"motif": m} for m in ("heart", "star", "moon", "cross", "clover", "paw", "bead")),
        *({"motif": "stone", "stone": s} for s in STONED),
    ),
    "kids_watch": ({"face": "teacher"}, {"face": "digital"}),
    "brooch": (
        *({"motif": m} for m in ("flower", "bee", "bow", "leaf", "pearl")),
        *({"motif": "stone", "stone": s} for s in STONED),
    ),
}
DRAWN: dict[str, Callable[..., list[str]]] = {
    "anklet": kit_fine_jewellery.anklet,
    "pendant": kit_fine_jewellery.pendant,
    "jewellery_set": kit_fine_jewellery.jewellery_set,
    "watch_strap": kit_watch_straps.watch_strap,
    "charm": kit_fine_jewellery.charm,
    "kids_watch": kit_watch_straps.kids_watch,
    "brooch": kit_fine_jewellery.brooch,
}
GROUND = re.compile(r'<ellipse class="ground"[^>]*/>')
SHEET = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{}</svg>'


def _short(got: pf.Measure) -> bool:
    return got.cover < FLOOR or not got.highlight or not got.shadow or got.flat


@functools.cache
def _templates(shape: str) -> list[dict]:
    return [
        r
        for r in scale.templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape][0]
    ]


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    skus = [(rec, sku) for rec in _templates(shape) for sku in rec["skus"]]
    assert len(skus) >= TYPES[shape][1], (shape, len(skus))
    short = []
    for rec, sku in skus:
        got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
        if _short(got):
            short.append((sku["sku"], got))
    assert short == [], f"{len(short)} of {len(skus)} {shape} SKUs: {short[:3]}"


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_at_its_smallest_size(shape):
    rec = _templates(shape)[0]
    sku = min(rec["skus"], key=lambda s: export.drawing_spec(rec, s).get("size_scale") or 1)
    assert FORMS[shape], shape
    short = []
    for params in FORMS[shape]:
        own = rec | {"drawing": rec["drawing"] | {"params": params}}
        got = pf.measure(image_release.render(own, sku, styled=False), pf.TURN_AREA)
        if _short(got):
            short.append((params, got))
    assert short == []


@pytest.mark.parametrize("shape", TYPES)
def test_no_form_draws_past_the_product_area(shape):
    fill = kit.Fill("solid", "#d4af37")
    x0, y0, x1, y1 = pf.TURN_AREA
    assert FORMS[shape], shape
    for params in FORMS[shape]:
        parts = GROUND.sub("", "".join(DRAWN[shape](fill.base, fill, None, **params)))
        box = sheet_extent.reach(SHEET.format(parts))
        assert box is not None
        assert box[0] >= x0 and box[1] >= y0 and box[2] <= x1 and box[3] <= y1, (params, box)


@pytest.mark.parametrize("shape", ["anklet", "pendant", "watch_strap"])
def test_a_smaller_size_is_still_drawn_smaller_than_the_largest(shape):
    scales = {
        export.drawing_spec(rec, sku).get("size_scale")
        for rec in _templates(shape)
        for sku in rec["skus"]
    }
    smaller = {s / size_ladder.TOP for s in scales if s is not None and s < size_ladder.TOP}
    assert smaller, f"no {shape} line sells two sizes"
    assert all(0.9 <= f < 1 for f in smaller), sorted(smaller)


def _svg(shape: str, base: str = "#d4af37", **params: str) -> str:
    return "".join(DRAWN[shape](base, kit.Fill("solid", base), None, **params))


def _of(svg: str, cls: str) -> int:
    return len(re.findall(rf'class="{cls}"', svg))


def test_each_piece_shows_the_parts_its_record_names():
    flower, cluster = _svg("brooch", motif="flower"), _svg("brooch", motif="pearl")
    assert (_of(flower, "petal"), _of(cluster, "pearl")) == (6, 7)
    for motif in ("flower", "bee", "bow", "leaf", "pearl"):
        brooch = _svg("brooch", motif=motif)
        assert (_of(brooch, "pin"), _of(brooch, "catch")) == (1, 1), motif
    assert _of(_svg("charm", motif="heart"), "clasp") == 1
    bead = _svg("charm", motif="bead")
    assert (_of(bead, "clasp"), _of(bead, "barrel"), _of(bead, "groove")) == (0, 1, 2)
    assert (_of(_svg("pendant", charm="star"), "clasp"), _of(_svg("anklet"), "clasp")) == (1, 1)
    assert _of(_svg("anklet", style="double"), "chain") == 2


def test_a_jewellery_set_lays_out_each_of_its_pieces():
    two, three = (_svg("jewellery_set", pieces=n, motif="stone", stone="ruby") for n in "23")
    assert [_of(two, c) for c in ("necklace", "earring", "bracelet", "stone")] == [1, 2, 0, 3]
    assert [_of(three, c) for c in ("necklace", "earring", "bracelet", "stone")] == [1, 2, 1, 4]


def test_a_strap_shows_its_material_and_its_fastening():
    parts = {
        "leather": ("stitch", "buckle", "prong"),
        "silicone": ("rib", "buckle", "prong"),
        "fabric": ("weave", "stripe", "buckle"),
        "mesh": ("mesh", "slide"),
    }
    for material, named in parts.items():
        assert named, material
        svg = _svg("watch_strap", material=material)
        assert all(_of(svg, part) == 1 for part in named), material
        assert _of(svg, "spring-bar") == 2, material
        assert _of(svg, "hole") == (0 if material == "mesh" else 4), material
    light, dark = (
        _svg("watch_strap", c, material="silicone", grain="leather") for c in ("#f4f1ea", "#2d2d33")
    )
    ink = [re.findall(r'stroke="(#\w+)"[^>]*class="grain"', svg) for svg in (light, dark)]
    assert ink[0] == [kit.INK] != ink[1] and len(ink[1]) == 1, "a dark strap's grain is light"


def test_a_kids_watch_prints_its_numbers_or_reads_the_time():
    teacher, digital = (_svg("kids_watch", "#3f6fb5", face=f) for f in ("teacher", "digital"))
    printed = re.findall(r">(\d+)</text>", teacher)
    assert sorted(map(int, printed)) == sorted([*range(1, 13), *range(5, 61, 5)])
    assert (_of(teacher, "button"), _of(digital, "button")) == (1, 2)
    assert (_of(digital, "digit"), _of(digital, "lcd"), _of(teacher, "lcd")) == (4, 1, 0)


@pytest.mark.parametrize("shape", ["pendant", "charm", "brooch", "jewellery_set"])
def test_a_stone_is_cut_in_its_own_color_and_an_unknown_one_is_refused(shape):
    from synthetic_ecommerce_data.domains.retail import jewellery_light

    motif = "charm" if shape == "pendant" else "motif"
    for stone in ("emerald", "sapphire"):
        svg = _svg(shape, **{motif: "stone", "stone": stone})
        assert kit._shade(jewellery_light.STONES[stone], 0.3) in svg, stone
    with pytest.raises(ValueError, match="unknown .* stone 'glass'"):
        _svg(shape, **{motif: "stone", "stone": "glass"})


def test_a_facet_to_the_light_is_lighter_than_one_turned_away():
    from synthetic_ecommerce_data.domains.retail import jewellery_light

    red = jewellery_light.STONES["ruby"]
    lit, away = jewellery_light._facet(red, -1, -1), jewellery_light._facet(red, 1, 1)
    glow = [sum(int(c[i : i + 2], 16) for i in (1, 3, 5)) for c in (lit, red, away)]
    assert glow[0] > glow[1] > glow[2]


def test_a_chain_is_open_links_each_through_one_on_its_edge():
    from synthetic_ecommerce_data.domains.retail import jewellery_light

    drawn = jewellery_light.links([(0, 0), (40, 0), (100, 0)], "#d4af37", 10)
    rings = next(p for p in drawn if 'class="links"' in p)
    edge = drawn[4]
    assert (rings.count("M"), edge.count("M")) == (4, 4)
    xs = [float(x) for x in re.findall(r"M([\d.-]+),", rings)]
    assert [round(b - a) for a, b in zip(xs, xs[1:], strict=False)] == [25, 25, 25]


def test_a_record_that_says_more_than_its_style_shows_it():
    from synthetic_ecommerce_data.domains.retail import jewellery_looks

    told: dict[str, set[str]] = {}
    for shape in TYPES:
        templates = _templates(shape)
        assert templates, shape
        for rec in templates:
            own = jewellery_looks.params(rec)
            if not own:
                continue
            told.setdefault(rec["product_type"], set()).update(own)
            sku = rec["skus"][0]
            spec = export.drawing_spec(rec, sku)
            assert own.items() <= spec["params"].items(), rec["title"]
            plain = rec | {"title": "", "description": ""}
            assert image_release.render(rec, sku) != image_release.render(plain, sku), rec["title"]
    said = {
        kind: {k for _, own in rows for k in own} for kind, rows in jewellery_looks.SAID.items()
    }
    assert told == said, "each row is said by a product the store sells"
    other = {"product_type": "Necklace", "title": "Necklace with a thin gold tone edge"}
    assert jewellery_looks.params(other) == {}


@pytest.mark.parametrize(
    ("shape", "params", "gold"),
    [
        ("pendant", {"charm": "heart"}, {"edge": "gold"}),
        ("charm", {"motif": "heart"}, {"edge": "gold"}),
        ("jewellery_set", {"motif": "heart"}, {"edge": "gold"}),
        ("brooch", {"motif": "bee"}, {"wings": "gold"}),
        ("anklet", {"style": "chain"}, {"clasp_tone": "gold"}),
    ],
)
def test_a_gold_tone_part_is_gold_on_a_silver_piece(shape, params, gold):
    silver = "#cfd5da"
    assert 'fill="#d4af37"' not in _svg(shape, silver, **params)
    toned = _svg(shape, silver, **params, **gold)
    assert 'fill="#d4af37"' in toned and f'"{silver}"' in toned
