"""Sports and outdoor products fill half of their picture, drawn textured (#1202).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
it is flat (one solid color over most of it, with gradients painting under a tenth). So every
pack and size each type sells is measured, and every form each is sold in is drawn.

Slice 1 is ``kit_cycling`` (chain lube, a bike bottle, a saddle and pedals) and
``kit_fishing_golf`` (a fishing rod and reel, a tackle box, a golf club, ball and glove).
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, kit, scale  # noqa: E402
from synthetic_ecommerce_data.domains.retail import kit_fishing_golf as kfg  # noqa: E402

#: Each (product type, shape) this test holds, and the fewest SKUs the built templates hold of
#: it, so an emptied type cannot pass unseen.
TYPES = {
    ("Chain Lube", "chain_lube"): 6,
    ("Bike Bottle", "bike_bottle"): 9,
    ("Bike Saddle", "bike_saddle"): 8,
    ("Bike Pedals", "bike_pedals"): 8,
    ("Fishing Rod", "fishing_rod"): 36,
    ("Fishing Reel", "fishing_reel"): 36,
    ("Tackle Box", "tackle_box"): 32,
    ("Golf Club", "golf_club"): 40,
    ("Golf Ball", "golf_ball"): 48,
    ("Golf Glove", "golf_glove"): 64,
}
#: The drawing param that names each shape's form, and the forms it is sold in: every one is
#: drawn and measured. "none": a SKU that names no form draws the shape's default.
FORMS = {
    "chain_lube": ("style", {"drip", "spray"}),
    "bike_bottle": ("style", {"squeeze", "insulated", "none"}),
    "bike_saddle": ("style", {"road", "comfort"}),
    "bike_pedals": ("style", {"flat", "clipless"}),
    "fishing_rod": ("rod_type", {"spinning", "casting", "fly"}),
    "fishing_reel": ("reel_type", {"spinning", "baitcasting", "spincast"}),
    "tackle_box": ("tackle_type", {"cantilever", "drawer", "hip roof"}),
    "golf_club": ("club_type", {"driver", "fairway wood", "7 iron", "sand wedge", "putter"}),
    "golf_ball": ("construction", {"2-piece", "3-piece", "4-piece"}),
    "golf_glove": ("material", {"cabretta leather", "synthetic", "hybrid"}),
}
FLOOR = 0.50
#: The named exceptions, keyed by (shape, form), each held at its measured floor (#1202).
#: A road saddle is about twice as long as it is wide: drawn from above as tall as the product
#: area, it covers 43%. A rod and a club are long and thin: laid across the diagonal, a rod's
#: grips at five times their true thickness, they cover 6% to 8% and 10% to 15%.
FLOORS = {
    ("bike_saddle", "road"): 0.42,
    ("fishing_rod", "spinning"): 0.065,
    ("fishing_rod", "casting"): 0.065,
    ("fishing_rod", "fly"): 0.055,
    ("golf_club", "driver"): 0.15,
    ("golf_club", "fairway wood"): 0.115,
    ("golf_club", "7 iron"): 0.10,
    ("golf_club", "sand wedge"): 0.115,
    ("golf_club", "putter"): 0.10,
}


def _templates(pair: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == pair]
    assert found, f"no built template is {pair}"
    return found


def _form(rec: dict, sku: dict) -> str:
    params = export.drawing_spec(rec, sku)["drawing"].get("params") or {}
    return str(params.get(FORMS[rec["drawing"]["shape"]][0], "none")).lower()


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_textured_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked, forms = [], 0, set()
    for rec in _templates(pair):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            form = _form(rec, sku)
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            forms.add(form)
            floor = FLOORS.get((shape, form), FLOOR)
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], form, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert forms == FORMS[shape][1], (pair, forms)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_every_named_exception_is_a_form_the_test_holds_and_under_the_floor():
    assert FLOORS
    for (shape, form), floor in FLOORS.items():
        assert form in FORMS[shape][1], (shape, form)
        assert floor < FLOOR, (shape, form, floor)


# The forms' own parts, pinned so a swapped branch is caught (#1202).

PAINT = kit.Fill("solid", "#123456", "#654321")


def _rings(svg: str) -> list[tuple[float, float, float]]:
    """The line guides' rings: (cx, cy, rx) of each open ellipse at the guide stroke."""
    ring = r'<ellipse cx="([-\d.]+)" cy="([-\d.]+)" rx="([-\d.]+)" ry="[-\d.]+" fill="none"'
    found = re.findall(ring + r'[^>]*stroke-width="2.4"', svg)
    return [(float(x), float(y), float(r)) for x, y, r in found]


def _side(x: float, y: float) -> float:
    """Below zero when (x, y) is above the rod's line, over zero when below it."""
    x0, y0, x1, y1 = kfg.ROD
    return (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0)


def test_a_casting_rod_has_small_guides_on_top_and_a_spinning_rod_large_ones_beneath():
    casting = _rings(kit.render("fishing_rod", PAINT, params={"rod_type": "casting"}))
    spinning = _rings(kit.render("fishing_rod", PAINT, params={"rod_type": "spinning"}))
    assert len(casting) == len(spinning) == 5, (casting, spinning)
    assert all(_side(x, y) < 0 for x, y, _ in casting), casting
    assert all(_side(x, y) > 0 for x, y, _ in spinning), spinning
    assert max(r for *_, r in casting) < 8 < max(r for *_, r in spinning), (casting, spinning)


def test_only_a_casting_rod_has_a_trigger_under_its_grip():
    tx, ty = kfg._at(*kfg.ROD, 0.3)
    trigger = f"M{tx:.1f},{ty:.1f} Q"
    assert trigger in kit.render("fishing_rod", PAINT, params={"rod_type": "casting"})
    assert trigger not in kit.render("fishing_rod", PAINT, params={"rod_type": "spinning"})


@pytest.mark.parametrize("club", ["driver", "fairway wood", "7 iron", "sand wedge", "putter"])
def test_an_iron_and_a_wedge_have_grooves_and_only_a_putter_a_sight_line(club):
    svg = kit.render("golf_club", PAINT, params={"club_type": club})
    assert ("M70,300 L158,300" in svg) == (club in ("7 iron", "sand wedge")), club
    assert ("M110,290 L110,342" in svg) == (club == "putter"), club


def _points(path: str) -> list[tuple[float, float]]:
    """Points along a path of M, L, Q and Z commands, each curve sampled at 20 steps."""
    out: list[tuple[float, float]] = []
    for command, body in re.findall(r"([A-Za-z])([^A-Za-z]*)", path):
        n = [float(v) for v in re.findall(r"-?[\d.]+", body)]
        assert command in "MLQZ", path
        if command == "Q":
            (x0, y0), ts = out[-1], [i / 20 for i in range(1, 21)]
            for cx, cy, x1, y1 in zip(n[::4], n[1::4], n[2::4], n[3::4], strict=True):
                for t in ts:
                    a, b, c = (1 - t) ** 2, 2 * t * (1 - t), t * t
                    out.append((a * x0 + b * cx + c * x1, a * y0 + b * cy + c * y1))
                x0, y0 = x1, y1
        else:
            out += zip(n[::2], n[1::2], strict=True)
    return out


def _depth(point: tuple[float, float], outline: list[tuple[float, float]]) -> float:
    """How far ``point`` lies inside the closed ``outline``: below zero when it is outside."""
    x, y = point
    inside, nearest = False, float("inf")
    for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1], strict=True):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0)))
        nearest = min(nearest, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return nearest if inside else -nearest


@pytest.mark.parametrize("club", ["driver", "fairway wood", "7 iron", "sand wedge", "putter"])
def test_every_part_drawn_on_a_club_head_lies_inside_that_head(club):
    parts = kfg.golf_club(PAINT.base, PAINT, None, club)
    # The shaft and the grip are lit before the head, so the head is the last lit part.
    at = max(i for i, part in enumerate(parts) if f'url(#{kfg.LIGHT})"/>' in part)
    head, drawn = parts[at], parts[at + 1 :]

    def value(attribute: str, part: str) -> str:
        found = re.search(rf' {attribute}="([^"]+)"', part)
        assert found, (attribute, part)
        return found[1]

    outline = _points(value("d", head))
    gloss = [part for part in drawn if 'stroke="#ffffff"' in part and "stroke-opacity" in part]
    assert len(gloss) == 1 and len(drawn) >= 2, drawn
    for part in drawn:
        # A shared edge may stray by less than the head's own half outline; a gloss stroke has
        # no outline to hide under, so its whole width stays on the head.
        least = float(value("stroke-width", part)) / 2 if part in gloss else -1.5
        drawing = _points(value("d", part))
        depth = min(_depth(point, outline) for point in drawing)
        assert depth >= least, (club, round(depth, 1), part)


def test_a_tapered_piece_is_its_given_width_at_each_end():
    piece = "".join(kfg._along(0, 0, 100, 0, 10, 4, "#fff"))
    assert "M0.0,5.0 L100.0,2.0 L100.0,-2.0 L0.0,-5.0 Z" in piece, piece


@pytest.mark.parametrize(("style", "pins"), [("flat", 28), ("clipless", 0)])
def test_a_flat_pedal_pair_has_traction_pins_and_a_clipless_pair_none(style, pins):
    svg = kit.render("bike_pedals", PAINT, params={"style": style})
    assert svg.count('rx="5.0" ry="5.0"') == pins, style
