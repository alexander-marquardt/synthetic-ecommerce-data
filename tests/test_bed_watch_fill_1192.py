"""Beds, mattresses, bodysuits, watches, keyrings, key clips, wireless chargers and trophies are
drawn textured and fill half of the product area (gen#1192).

Each was a small flat line drawing that filled 11% to 56% of the product area. Every SKU of every
built template is rendered on the plain sheet and measured with #1129's sweep. None of the eight is
sold in packs; the beds, mattresses and bodysuits are sold in sizes."""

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
    bed_watch_looks,
    export,
    image_release,
    kit,
    kit_beds,
    kit_bodysuits,
    kit_keyrings,
    kit_more,
    kit_watches,
    scale,
    sheet_extent,
)

#: (product type, shape) -> the SKUs its built templates hold at least, so an emptied category
#: cannot pass unseen.
FEWEST = {
    ("Bed", "bed_frame"): 55,
    ("Mattress", "mattress"): 36,
    ("Bodysuit", "bodysuit"): 152,
    ("Watch", "watch"): 5,
    ("Keyring", "keyring"): 15,
    ("Key Clips", "keyring"): 4,
    ("Wireless Charger", "charging_pad"): 7,
    ("Trophy", "trophy"): 1,
}
FLOOR = 0.50
#: A bodysuit with no sleeves is one and a half times as long as it is wide, with bare shoulders
#: and legs: stretched to half of the square area it reads as a tank top. One on thin straps has a
#: barer neck still. The swimsuits (#1200) have the same floor for the same reason.
SLEEVELESS_FLOOR = 0.40
CAMI_FLOOR = 0.36
#: The brand's tag on the plain sheet (``kit._brand_tag``), under the product area on purpose.
TAG = re.compile(rb'<rect x="16" y="364"[^>]*/>')


@functools.cache
def _pictures(category: tuple[str, str]) -> tuple[tuple[dict, dict, bytes], ...]:
    recs = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == category]
    return tuple((r, s, image_release.render(r, s, styled=False)) for r in recs for s in r["skus"])


@functools.cache
def _measured(svg: bytes, box: pf.Box) -> pf.Measure:
    return pf.measure(svg, box)


def _floor(rec: dict) -> float:
    if rec["product_type"] != "Bodysuit":
        return FLOOR
    if "Cami" in rec["title"]:
        return CAMI_FLOOR
    bare = rec["drawing"]["params"]["sleeve"] == "sleeveless"
    return SLEEVELESS_FLOOR if bare else FLOOR


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_every_sku_is_textured_and_fills_its_floor(category: tuple[str, str]) -> None:
    pictures = _pictures(category)
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    short = []
    for rec, sku, svg in pictures:
        got = _measured(svg, pf.TURN_AREA)
        if got.cover < _floor(rec) or not got.highlight or not got.shadow or got.flat:
            short.append((rec["title"], sku["sku"], got))
    assert short == [], f"{len(short)} of {len(pictures)} {category} SKUs: {short[:3]}"


def _painted(svg: bytes, box: pf.Box) -> float:
    return _measured(svg, box).cover * (box[2] - box[0]) * (box[3] - box[1])


@pytest.mark.parametrize("category", FEWEST, ids=lambda c: c[0])
def test_no_picture_paints_past_the_product_area(category: tuple[str, str]) -> None:
    pictures = _pictures(category)
    assert len(pictures) >= FEWEST[category], (category, len(pictures))
    past = []
    for rec, _, svg in pictures:
        figure = TAG.sub(b"", svg)
        over = _painted(figure, pf.IMAGE) - _painted(figure, pf.TURN_AREA)
        if over > 2 * pf.STEP**2:
            past.append((rec["title"], round(over)))
    assert past == [], f"{category}: px painted past the product area: {past[:3]}"


def _box(svg: bytes) -> tuple[float, float, float, float]:
    """What the product covers, without the sheet, its tag and its ground shadow."""
    bare = re.sub(
        r'<rect width="400".*?/>|<rect x="6".*?/>|<rect x="16" y="364".*?</text>'
        r'|<ellipse class="ground".*?/>',
        "",
        svg.decode(),
    )
    box = sheet_extent.reach(bare)
    assert box
    return box


@pytest.mark.parametrize(
    "category", [("Bed", "bed_frame"), ("Mattress", "mattress")], ids=lambda c: c[0]
)
def test_a_wider_bed_size_is_drawn_wider(category: tuple[str, str]) -> None:
    """Each size is at least 10 px wider than the one under it, and no two share a picture."""
    by: dict[str, list[bytes]] = {}
    for rec, _, svg in _pictures(category):  # a product's sizes are listed smallest first
        by.setdefault(rec["product_id"], []).append(svg)
    assert len(by) >= 9
    for pid, sizes in by.items():
        widths = [_box(svg)[2] - _box(svg)[0] for svg in sizes]
        assert len(widths) >= 2, pid
        assert all(b - a >= 10 for a, b in zip(widths, widths[1:], strict=False)), (pid, widths)
        assert len(set(sizes)) == len(sizes), pid


def test_only_the_eight_types_draw_with_these_shapes_and_looks() -> None:
    """No other type is drawn with the redrawn shapes, and none gets a param from their words."""
    shapes = {shape for _, shape in FEWEST}
    others = [r for r in scale.templates() if r["product_type"] not in {t for t, _ in FEWEST}]
    assert len(others) > 1000
    assert [r["title"] for r in others if r["drawing"]["shape"] in shapes] == []
    assert [r["title"] for r in others if bed_watch_looks.params(r, r["skus"][0])] == []


def _params(title: str) -> dict[str, str]:
    """The drawing params of the first SKU of the one built template with this title."""
    found = [r for r in scale.templates() if r["title"] == title]
    assert found, title
    return dict(export.colorway_drawing(found[0], found[0]["skus"][0])["params"])


def _svg(title: str) -> str:
    found = [
        svg
        for category in FEWEST
        for rec, _, svg in _pictures(category)
        if rec["title"] == title
    ]  # fmt: skip
    assert found, title
    return found[0].decode()


def _drawn(shape: str, color: str = "#3c8d4f", **params: str) -> str:
    return kit.render(shape, kit.Fill("solid", color), params=params)


#: Title -> what the picture shows of its record, as drawing params.
READ = {
    "Solid Oak Bed Frame": {"head": "shaker", "finish": "natural", "size": "single"},
    "White Painted Shaker Bed": {"head": "shaker", "finish": "painted", "size": "single"},
    "Grey Velvet Upholstered Bed": {
        "head": "upholstered", "finish": "velvet", "size": "small double",
    },
    "Cream Boucle Sleigh Bed": {"head": "sleigh", "finish": "boucle", "size": "king"},
    "Pocket Sprung Mattress": {"depth": "25cm", "make": "pocket", "size": "single"},
    "Open Coil Mattress": {"depth": "20cm", "make": "coil", "size": "single"},
    "Memory Foam Mattress": {"depth": "21cm", "make": "foam", "size": "single"},
    "Orthopaedic Mattress": {"depth": "23cm", "make": "orthopedic", "size": "single"},
    "Hybrid Mattress": {"depth": "24cm", "make": "hybrid", "size": "single"},
    "Rolled Mattress": {"depth": "25cm", "make": "rolled", "size": "single"},
    "Cool Gel Mattress": {"depth": "27cm", "make": "gel", "size": "single"},
    "Womens Square Neck Bodysuit": {
        "neckline": "square", "sleeve": "sleeveless", "fabric": "cotton",
    },
    "Womens Boat Neck Ribbed Sleeveless Bodysuit": {
        "neckline": "boat", "sleeve": "sleeveless", "fabric": "ribbed",
    },
    "Womens Slash Neck Modal Long Sleeve Bodysuit": {
        "neckline": "boat", "sleeve": "long", "fabric": "modal",
    },
    "Slim Mesh Strap Watch": {"strap": "mesh", "dial": "slim"},
    "Link Bracelet Watch": {"strap": "link", "dial": "sunray"},
    "Mesh Watch, 50m Water Resistance": {"strap": "mesh", "dial": "diver"},
    "Gift Boxed Brass Keyring": {"kind": "fob"},
    "Enamel Fox Charm Keyring": {"kind": "fox"},
    "Pewter Hare Charm Keyring": {"kind": "hare"},
    "Wooden Owl Charm Keyring": {"kind": "wooden owl"},
    "Ceramic Owl Charm Keyring": {"kind": "owl"},
    "Sterling Silver Bee Charm Keyring": {"kind": "bee"},
    "Brass Hedgehog Charm Keyring": {"kind": "hedgehog"},
    "Leather Belt Keyring, Brown": {"kind": "belt clip"},
    "Leather Key Clip": {"kind": "leather clip"},
    "Carabiner Key Clip": {"kind": "carabiner"},
    "Brass Key Clip": {"kind": "brass clip"},
}  # fmt: skip


@pytest.mark.parametrize("title", READ)
def test_a_picture_shows_what_its_record_says(title: str) -> None:
    assert _params(title) == READ[title]


@pytest.mark.parametrize(
    ("word", "fabric"),
    [("Corset", "corset"), ("Cami", "cami"), ("Leather-Look", "leather"),
     ("Suede-Look", "suede"), ("Cashmere-Feel", "cashmere")],
)  # fmt: skip
def test_a_bodysuits_style_is_read_from_its_title(word: str, fabric: str) -> None:
    rec = {"product_type": "Bodysuit", "title": f"Brown {word} Bodysuit"}
    assert bed_watch_looks.params(rec, {}) == {"fabric": fabric}


def test_a_word_is_read_whole() -> None:
    """A "share" holds no hare, and a product whose words name no kind gets its type's own."""
    rec = {"product_type": "Keyring", "title": "Keyring to Share", "description": "been foxed"}
    assert bed_watch_looks.params(rec, {}) == {"kind": "fob"}
    assert bed_watch_looks.params({"product_type": "Watch"}, {"bed_size": "x"}) == {"dial": "slim"}


def test_a_larger_bed_has_more_pillows() -> None:
    sizes = ("single", "small double", "double", "king", "super king")
    drawn = [_drawn("bed_frame", size=size).count('<g class="pillow">') for size in sizes]
    assert drawn == [1, 2, 2, 4, 5]


def test_a_mattress_prints_its_size_and_depth_and_draws_the_depth_to_scale() -> None:
    def sides(depth: str) -> float:
        svg = _drawn("mattress", depth=depth, size="super king")
        assert ">SUPER KING</text>" in svg and f">{depth[:2]} cm</text>" in svg
        border = re.findall(r'<path d="([^"]+)"', svg.split('data-part="border"')[1])[0]
        ys = [float(p.split(",")[1]) for p in re.findall(r"[\d.]+,[\d.]+", border)]
        return max(ys) - min(ys)

    assert sides("27cm") - sides("20cm") == pytest.approx(7 * kit_beds.PX_PER_CM, abs=0.3)


def test_painted_timber_shows_no_grain_and_a_clear_finish_does() -> None:
    for head in ("shaker", "panel"):
        assert 'class="grain"' not in _drawn("bed_frame", head=head, finish="painted")
        assert _drawn("bed_frame", head=head, finish="natural").count('class="grain"') > 5


def test_a_watchs_strap_dial_and_rating_are_drawn() -> None:
    mesh, link = (_drawn("watch", strap=s, dial="sunray") for s in kit_watches.STRAPS)
    assert ('class="mesh"' in mesh, 'class="link"' in mesh) == (True, False)
    assert ('class="mesh"' in link, 'class="link"' in link) == (False, True)
    marks = ('class="sunray"', 'class="bezel"', ">50 M</text>")
    shown = {d: tuple(m in _drawn("watch", dial=d) for m in marks) for d in kit_watches.DIALS}
    assert shown == {
        "slim": (False, False, False),
        "sunray": (True, False, False),
        "diver": (False, True, True),
    }


def test_a_part_the_kit_cannot_draw_is_refused() -> None:
    for shape, params in (
        ("bed_frame", {"head": "round"}),
        ("mattress", {"make": "straw"}),
        ("watch", {"strap": "rope"}),
        ("watch", {"dial": "square"}),
    ):
        with pytest.raises(ValueError, match="unknown"):
            _drawn(shape, **params)


def test_a_bodysuits_colored_hem_is_its_leg_binding_and_gusset() -> None:
    svg = _svg("Bodysuit with Green Hem")
    assert svg.count('fill="#3c8d4f"') == 2
    assert svg.count('data-part="hem"') >= 2


#: Name -> (shape, color, params, digest) of each form the four kits draw.
PINNED = Path(__file__).parent / "data" / "bed_watch_drawings_1192.json"


def test_each_drawing_is_the_one_that_was_looked_at() -> None:
    """A digest of every form. One that changes on purpose is looked at again, and then its digest
    is replaced with the one this test prints."""
    pinned = json.loads(PINNED.read_text("utf-8"))
    now = {
        name: hashlib.sha256(_drawn(shape, color, **params).encode()).hexdigest()[:16]
        for name, (shape, color, params, _) in pinned.items()
    }
    assert len(set(now.values())) == len(pinned) >= 40
    assert {n: d for n, d in now.items() if pinned[n][3] != d} == {}


@pytest.mark.parametrize("kind", kit_keyrings.CLIPS)
def test_the_keyring_shape_draws_a_key_clip_for_a_clip_kind(kind: str) -> None:
    fill = kit.Fill("solid", "#a8502e")
    drawn = kit_more.keyring(fill.base, fill, None, kind=kind)
    assert drawn == kit_keyrings.key_clip(fill.base, fill, kind)
    assert drawn != kit_more.keyring(fill.base, fill, None)


def test_every_kind_a_kit_names_is_pinned() -> None:
    forms = [params for _, _, params, _ in json.loads(PINNED.read_text("utf-8")).values()]
    named = {
        "head": kit_beds.HEADS,
        "make": kit_beds.MAKES,
        "fabric": tuple(kit_bodysuits.WEAVES),
        "strap": kit_watches.STRAPS,
        "dial": kit_watches.DIALS,
        "kind": (*kit_keyrings.KINDS, *kit_keyrings.CLIPS),
    }
    for key, values in named.items():
        assert {p[key] for p in forms if key in p} == set(values), key
