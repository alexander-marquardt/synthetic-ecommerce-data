"""Bouquets, Christmas puddings, panettones, earrings, face powder, highlighter and gel socks are
drawn textured and fill half of the product area (gen#1192).

Each was a flat line drawing that filled 30% to 44% of the product area. Every SKU of every built
template is rendered on the plain sheet and measured with #1129's sweep. None of them is sold in
packs or in sizes."""

from __future__ import annotations

import functools
import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    image_release,
    kit,
    kit_bouquets,
    kit_earrings,
    kit_festive_bakes,
    kit_more,
    kit_powders,
    scale,
    treats_beauty_looks,
)

#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Bouquet", "bouquet"): 5,
    ("Christmas Pudding", "pudding"): 1,
    ("Earrings", "earrings"): 4,
    ("Face Powder", "compact"): 1,
    ("Foot Cream", "socks"): 1,
    ("Highlighter", "compact"): 1,
    ("Panettone", "panettone"): 1,
}
FLOOR = 0.50
#: The brand's tag on the plain sheet (``kit._brand_tag``), under the product area on purpose.
TAG = re.compile(rb'<rect x="16" y="364"[^>]*/>')


@functools.cache
def _pictures(category: tuple[str, str]) -> tuple[tuple[dict, dict, bytes], ...]:
    recs = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    return tuple((r, s, image_release.render(r, s, styled=False)) for r in recs for s in r["skus"])


@functools.cache
def _measured(svg: bytes, box: pf.Box) -> pf.Measure:
    return pf.measure(svg, box)


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_half_the_product_area(category: tuple[str, str]) -> None:
    pictures = _pictures(category)
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    short = []
    for rec, sku, svg in pictures:
        got = _measured(svg, pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((rec["title"], sku["sku"], got))
    assert short == [], f"{len(short)} of {len(pictures)} {category} SKUs: {short[:3]}"


def _painted(svg: bytes, box: pf.Box) -> float:
    return _measured(svg, box).cover * (box[2] - box[0]) * (box[3] - box[1])


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_no_picture_paints_far_past_the_product_area(category: tuple[str, str]) -> None:
    """A leaf's tip may pass the product area's edge a little; nothing leaves the sheet's frame."""
    pictures = _pictures(category)
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    frame = (8, 8, kit.SIZE - 8, kit.SIZE - 8)
    for rec, _, svg in pictures:
        figure = TAG.sub(b"", svg)
        whole = _painted(figure, pf.IMAGE)
        assert whole - _painted(figure, frame) <= pf.STEP**2, rec["title"]
        assert whole - _painted(figure, pf.TURN_AREA) <= 0.03 * whole, rec["title"]


def test_only_these_types_draw_with_these_shapes_and_looks() -> None:
    """No other type is drawn with the redrawn shapes, and none gets a param from their words."""
    shapes = {shape for _, shape in FEWEST} - {"socks"}
    others = [
        r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) not in FEWEST
    ]
    assert len(others) > 1000
    assert [r["title"] for r in others if r["drawing"]["shape"] in shapes] == []
    assert [r["title"] for r in others if treats_beauty_looks.params(r)] == []


def _params(title: str) -> dict[str, str]:
    """The drawing params of the first SKU of the one built template with this title."""
    found = [r for r in scale.templates() if r["title"] == title]
    assert found, title
    return dict(export.colorway_drawing(found[0], found[0]["skus"][0]).get("params", {}))


#: Title -> what the picture shows of its record, as drawing params.
READ = {
    "Classic Red Rose Bouquet": {"stems": "12", "ribbon": "gold"},
    "Orange Rose Bouquet": {
        "wrap": "collar", "flowers": "rose, gerbera", "leaves": "eucalyptus",
        "foliage": treats_beauty_looks.EUCALYPTUS,
    },
    "Blush Rose & Gold Eucalyptus Bouquet": {
        "wrap": "collar", "leaves": "eucalyptus", "foliage": "#d4af37",
    },
    "White Rose Bouquet with Gold Foliage": {
        "wrap": "gift box", "leaves": "ruscus", "foliage": "#d4af37", "ribbon": "gold",
    },
    "Fresh Rose Stems Bouquet": {"wrap": "water"},
    "Cubic Zirconia Stud Earrings": {"kind": "stud"},
    "Gold Plated Rose Quartz Hoop Earrings": {"kind": "hoop", "stone": "#f3c6cf"},
    "Mottled Resin Earrings": {"material": "resin"},
    "Loose Face Powder": {"form": "loose"},
    "Glow Powder Highlighter": {"shimmer": "yes"},
    "Moisturising Gel Socks": {"pairs": "1", "lining": "gel"},
}  # fmt: skip


@pytest.mark.parametrize("title", READ)
def test_a_picture_shows_what_its_record_says(title: str) -> None:
    assert _params(title) == READ[title]


def test_a_word_is_read_whole_and_the_first_row_wins() -> None:
    rec = {"product_type": "Bouquet", "drawing": {"shape": "bouquet"}}
    assert treats_beauty_looks.params(rec | {"title": "Eucalyptuses"}) == {}
    boxed = rec | {"description": "Hand tied roses in a gift box."}
    assert treats_beauty_looks.params(boxed) == {"wrap": "gift box", "ribbon": "gold"}
    assert treats_beauty_looks.params({}) == {}


def _drawn(shape: str, color: str = "#b0182f", label: str | None = None, **params: str) -> str:
    return kit.render(shape, kit.Fill("solid", color), label, params=params)


def _svg(title: str) -> str:
    found = [
        svg
        for category in FEWEST
        for rec, _, svg in _pictures(category)
        if rec["title"] == title
    ]  # fmt: skip
    assert found, title
    return found[0].decode()


def test_the_twelve_roses_are_twelve() -> None:
    assert _svg("Classic Red Rose Bouquet").count('class="bloom"') == 12
    assert _svg("Classic Red Rose Bouquet").count("#4a3018") == 0  # no gerbera's eye


def test_the_bouquet_of_roses_and_gerberas_holds_both() -> None:
    svg = _svg("Orange Rose Bouquet")
    assert svg.count('class="bloom"') == 9
    assert svg.count('fill="#4a3018"') == 4


def test_only_the_bouquet_sent_in_water_stands_in_it() -> None:
    wet = [rec["title"] for rec, _, svg in _pictures(("Bouquet", "bouquet")) if b"water" in svg]
    assert wet == ["Fresh Rose Stems Bouquet"]


def test_a_stud_shows_a_stone_or_its_resin_and_a_hoop_its_drop() -> None:
    marks = ('class="facet"', 'class="claw"', 'class="mottle"', 'class="post"')
    titles = ("Cubic Zirconia Stud Earrings", "Mottled Resin Earrings")
    stone, resin = (tuple(_svg(t).count(m) for m in marks) for t in titles)
    assert stone[0] > 50 and stone[1:] == (8, 0, 2)
    assert resin == (0, 0, 2 * 12, 2)
    hoop = _svg("Gold Plated Rose Quartz Hoop Earrings")
    assert tuple(hoop.count(m) for m in marks) == (2 * 32, 0, 0, 0)
    assert 'class="facet"' not in _drawn("earrings", kind="hoop")


def test_a_bake_shows_the_fruit_its_record_names() -> None:
    pudding = _svg("Cherry & Orange Christmas Pudding")
    panettone = _svg("Cranberry & Orange Panettone")
    for svg, fruit in ((pudding, "cherry"), (panettone, "cranberry")):
        assert svg.count(f'class="{fruit}"') >= 5
        assert svg.count('class="peel"') >= 5
    assert pudding.count('class="holly"') == 3


def test_only_a_shimmering_powder_glints() -> None:
    assert "shimmer" in _svg("Glow Powder Highlighter")
    assert "shimmer" not in _drawn("compact", "#e8d2bd")
    assert 'class="mirror"' in _drawn("compact", "#e8d2bd")
    assert 'class="hole"' in _svg("Loose Face Powder")


def test_one_gel_sock_is_turned_to_show_its_lining() -> None:
    svg = _svg("Moisturising Gel Socks")
    assert (svg.count('class="sock"'), svg.count('class="gel"')) == (2, 1)
    assert 'class="gel"' not in _drawn("socks")


def test_a_part_the_kit_cannot_draw_is_refused() -> None:
    for shape, params, why in (
        ("bouquet", {"stems": "4"}, "5 to 12 stems, not 4"),
        ("bouquet", {"wrap": "foil"}, "unknown wrap"),
        ("bouquet", {"leaves": "fern"}, "unknown wrap"),
        ("earrings", {"kind": "drop"}, "unknown earring kind"),
        ("compact", {"form": "liquid"}, "unknown compact form"),
    ):
        with pytest.raises(ValueError, match=why):
            _drawn(shape, **params)


def test_kit_more_names_the_shapes_and_these_kits_draw_them() -> None:
    drawn = {
        "bouquet": kit_bouquets.bouquet,
        "compact": kit_powders.compact,
        "earrings": kit_earrings.earrings,
        "panettone": kit_festive_bakes.panettone,
        "pudding": kit_festive_bakes.pudding,
        "socks": kit_more.socks,
    }
    assert {shape: kit.shapes()[shape] for shape in drawn} == drawn


#: Name -> (shape, color, label, params, digest) of each form the four kits draw.
PINNED = Path(__file__).parent / "data" / "treats_beauty_drawings_1192.json"


def _digest(shape: str, color: str, label: str | None, params: dict[str, str]) -> str:
    """The digest of one form, or the error its kit draws it with."""
    try:
        svg = _drawn(shape, color, label, **params)
    except (KeyError, TypeError, ValueError) as error:
        return f"{shape} {params}: {error!r}"
    return hashlib.sha256(svg.encode()).hexdigest()[:16]


def test_each_drawing_is_the_one_that_was_looked_at() -> None:
    """A digest of every form. One that changes on purpose is looked at again, and then its digest
    is replaced with the one this test prints."""
    pinned = json.loads(PINNED.read_text("utf-8"))
    now = {
        name: _digest(shape, color, label, params)
        for name, (shape, color, label, params, _) in pinned.items()
    }
    assert len(set(now.values())) == len(pinned) >= 20
    assert {n: d for n, d in now.items() if pinned[n][4] != d} == {}


def test_every_kind_a_kit_names_is_pinned() -> None:
    forms = [params for _, _, _, params, _ in json.loads(PINNED.read_text("utf-8")).values()]
    named = {
        "stems": tuple(str(n) for n in kit_bouquets.ROWS),
        "wrap": kit_bouquets.WRAPS,
        "leaves": kit_bouquets.LEAVES,
        "kind": kit_earrings.KINDS,
        "form": kit_powders.FORMS,
    }
    for key, values in named.items():
        assert {p[key] for p in forms if key in p} == set(values), key
