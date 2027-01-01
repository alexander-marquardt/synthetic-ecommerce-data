"""Fitness, team-sport and racket-sport products fill half of their picture, drawn textured
(#1202, slice 4).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
it is flat (one solid color over most of it, with gradients painting under a tenth). So every
pack and size each type sells is measured, and every form each is sold in is drawn.

Slice 4 is the nine shapes of ``kit_fitness_team``: an exercise bike, a weight plate, a weight
bench, a basketball, a volleyball, a shin guard, a hockey stick, a pickleball paddle and a table
tennis bat.
"""

from __future__ import annotations

import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import export, image_release, kit, scale  # noqa: E402

#: Each (product type, shape) this test holds, and the fewest SKUs the built templates hold of
#: it, so an emptied type cannot pass unseen.
TYPES = {
    ("Exercise Bike", "exercise_bike"): 48,
    ("Weight Plate", "weight_plate"): 64,
    ("Weight Bench", "weight_bench"): 44,
    ("Basketball", "basketball"): 43,
    ("Volleyball", "volleyball"): 32,
    ("Shin Guard", "shin_guard"): 64,
    ("Hockey Stick", "hockey_stick"): 32,
    ("Pickleball Paddle", "pickleball_paddle"): 40,
    ("Table Tennis Bat", "table_tennis_bat"): 40,
}
#: The drawing param that names each shape's form, and the forms it is sold in: every one is
#: drawn and measured.
FORMS = {
    "exercise_bike": ("bike_style", {"upright", "recumbent", "folding"}),
    "weight_plate": ("material", {"cast iron", "rubber coated", "urethane"}),
    "weight_bench": ("bench_type", {"flat", "adjustable", "decline"}),
    "basketball": ("cover", {"rubber", "composite", "full-grain leather"}),
    "volleyball": ("play", {"indoor", "beach"}),
    "shin_guard": ("guard_type", {"slip-in", "ankle", "sleeve"}),
    "hockey_stick": ("hockey_type", {"ice", "street"}),
    "pickleball_paddle": ("face", {"graphite", "fiberglass", "carbon fiber", "wood"}),
    "table_tennis_bat": ("blade", {"wood", "carbon"}),
}
FLOOR = 0.50
#: The named exceptions, keyed by (shape, form), each held at its measured floor (#1202). A
#: folding bike is an open X frame round its flywheel (44%). A bench is long and low: its side
#: view covers 28% (decline) to 45% (flat). A stick is long and thin: laid on the diagonal at
#: three times its true thickness, it covers 12% to 14%. A paddle's face is about 8 by 11 inches
#: on a 5-inch grip: laid on the diagonal, as large as the product area holds, it covers 42%.
FLOORS = {
    ("exercise_bike", "folding"): 0.43,
    ("weight_bench", "flat"): 0.44,
    ("weight_bench", "adjustable"): 0.34,
    ("weight_bench", "decline"): 0.27,
    ("hockey_stick", "ice"): 0.115,
    ("hockey_stick", "street"): 0.13,
    ("pickleball_paddle", "graphite"): 0.41,
    ("pickleball_paddle", "fiberglass"): 0.41,
    ("pickleball_paddle", "carbon fiber"): 0.41,
    ("pickleball_paddle", "wood"): 0.41,
}


def _templates(pair: tuple[str, str]) -> list[dict]:
    found = [r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == pair]
    assert found, f"no built template is {pair}"
    return found


def _form(rec: dict, sku: dict) -> str:
    params = export.drawing_spec(rec, sku)["drawing"].get("params") or {}
    return str(params.get(FORMS[rec["drawing"]["shape"]][0], "none")).lower()


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_half_textured_with_a_highlight_and_a_shadow(pair):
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


def test_each_named_floor_is_a_form_sold_and_under_the_floor():
    assert FLOORS
    for (shape, form), floor in FLOORS.items():
        assert form in FORMS[shape][1], (shape, form)
        assert floor < FLOOR, (shape, form, floor)


# The forms' own parts, pinned so a swapped branch is caught (#1202).

PAINT = kit.Fill("solid", "#123456", "#654321")


def _count(shape: str, needle: str, **params: str) -> int:
    return kit.render(shape, PAINT, params=params).count(needle)


def _paths(svg: str) -> list[ET.Element]:
    return [el for el in ET.fromstring(svg).iter() if el.tag.endswith("}path")]


def _on(poly: list[tuple[float, float]], x: float, y: float) -> bool:
    """Whether (x, y) is inside ``poly``."""
    inside = False
    for (ax, ay), (bx, by) in zip(poly, [*poly[1:], poly[0]], strict=True):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            inside = not inside
    return inside


def _strokes(d: str) -> list[list[tuple[float, float]]]:
    """The strokes of ``d``, one per move, each as points at most a twentieth of a segment apart.
    It reads the commands this kit draws with: M, L, l, Q, Z and the half ellipses of ``_disk``."""
    out: list[list[tuple[float, float]]] = []
    for cmd, body in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        n = [float(v) for v in re.findall(r"-?\d*\.?\d+", body)]
        if cmd == "M":
            out.append([(n[0], n[1])])
            continue
        x, y = out[-1][-1]
        steps = [i / 20 for i in range(1, 21)]
        if cmd == "Q":
            bx, by, ex, ey = n
            new = [
                (
                    (1 - t) ** 2 * x + 2 * t * (1 - t) * bx + t * t * ex,
                    (1 - t) ** 2 * y + 2 * t * (1 - t) * by + t * t * ey,
                )
                for t in steps
            ]
        elif cmd == "a":
            rx, ry, _, _, sweep, dx, dy = n
            assert (abs(dx), dy) == (2 * rx, 0), body  # half an ellipse, end to end
            side = math.copysign(1, dx)
            turn = side if sweep else -side
            new = [
                (
                    x + dx / 2 - side * rx * math.cos(math.pi * t),
                    y - turn * ry * math.sin(math.pi * t),
                )
                for t in steps
            ]
        else:
            ex, ey = {"L": n, "l": [x + n[0], y + n[1]] if n else n, "Z": out[-1][0]}[cmd]
            new = [(x + (ex - x) * t, y + (ey - y) * t) for t in steps]
        out[-1] += new
    return out


def _lit_parts(svg: str) -> list[list[tuple[float, float]]]:
    """The outline of every part the light is laid over: never the shadow or the background."""
    lit = [p.attrib["d"] for p in _paths(svg) if p.get("fill") == "url(#fitness-light)"]
    return [poly for d in lit for poly in _strokes(d)]


@pytest.mark.parametrize(
    ("shape", "form"), [(s, f) for s, (_, forms) in FORMS.items() for f in sorted(forms)]
)
def test_every_highlight_lies_on_the_product(shape, form):
    """Each white gloss stroke is on a lit part, and on a bike or a bench on one part alone: one
    stroke shared by every form floats beside the forms it was not drawn for."""
    svg = kit.render(shape, PAINT, params={FORMS[shape][0]: form})
    parts = _lit_parts(svg)
    gloss = [
        p.attrib["d"]
        for p in _paths(svg)
        if p.get("stroke") == "#ffffff"
        and float(p.get("stroke-opacity", 1)) >= 0.35
        and not p.get("stroke-dasharray")
        and p.get("class") is None
    ]
    assert gloss, (shape, form)
    for d in gloss:
        points = [q for line in _strokes(d) for q in line]
        off = [q for q in points if not any(_on(part, *q) for part in parts)]
        assert off == [], (shape, form, d, off[:3])
        if shape in ("exercise_bike", "weight_bench") and d.count("M") == 1:
            assert any(all(_on(part, *q) for q in points) for part in parts), (shape, form, d)


@pytest.mark.parametrize(
    ("shape", "form", "key", "value"),
    [
        ("pickleball_paddle", "graphite", "class", "weave"),
        ("pickleball_paddle", "carbon fiber", "class", "weave"),
        ("pickleball_paddle", "wood", "class", "grain"),
        ("table_tennis_bat", "wood", "stroke", "#000000"),
        ("table_tennis_bat", "carbon", "stroke", "#000000"),
    ],
)
def test_the_lines_of_a_face_stay_on_the_face(shape, form, key, value):
    """The weave, the grain and the rubber's lines end inside the face's outline."""
    svg = kit.render(shape, PAINT, params={FORMS[shape][0]: form})
    [lines] = [p.attrib["d"] for p in _paths(svg) if p.get(key) == value]
    face = max(_lit_parts(svg), key=lambda part: max(x for x, _ in part) - min(x for x, _ in part))
    # half the paddle's 9-wide edge guard covers the face's rim, so its lines end before it
    rim = 4.5 if shape == "pickleball_paddle" else 0.0
    around = [(0, 0), (rim, 0), (-rim, 0), (0, rim), (0, -rim)]
    off = [
        (x, y)
        for x, y in [q for line in _strokes(lines) for q in line]
        if not all(_on(face, x + dx, y + dy) for dx, dy in around)
    ]
    assert off == [], (shape, form, len(off), off[:3])


@pytest.mark.parametrize(
    ("material", "holes"), [("cast iron", 0), ("rubber coated", 3), ("urethane", 0)]
)
def test_only_a_rubber_coated_plate_has_grip_holes(material, holes):
    assert _count("weight_plate", 'class="grip-hole"', material=material) == holes


@pytest.mark.parametrize(
    ("cover", "pebbled"), [("rubber", True), ("composite", True), ("full-grain leather", False)]
)
def test_a_leather_basketball_has_no_pebble(cover, pebbled):
    assert (_count("basketball", 'class="pebble"', cover=cover) == 1) is pebbled


@pytest.mark.parametrize(
    ("cover", "width"), [("rubber", 8.0), ("composite", 5.0), ("full-grain leather", 3.0)]
)
def test_a_basketball_channel_narrows_from_rubber_to_leather(cover, width):
    needle = (
        f'stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" class="channel"'
    )
    assert _count("basketball", needle, cover=cover) == 4


@pytest.mark.parametrize(("play", "stitches", "seams"), [("indoor", 0, 5), ("beach", 5, 0)])
def test_a_beach_volleyball_is_stitched_and_an_indoor_one_glued(play, stitches, seams):
    assert (
        _count("volleyball", 'class="stitch"', play=play),
        _count("volleyball", 'class="seam"', play=play),
    ) == (stitches, seams)


@pytest.mark.parametrize(
    ("guard_type", "knit", "cups"), [("slip-in", 0, 0), ("ankle", 0, 2), ("sleeve", 2, 0)]
)
def test_each_shin_guard_of_the_pair_shows_its_own_parts(guard_type, knit, cups):
    svg = kit.render("shin_guard", PAINT, params={"guard_type": guard_type})
    assert svg.count('class="knit"') == knit, guard_type
    # each cup is a lit path: its paint and its light
    assert svg.count("M50,240 L178,240") + svg.count("M222,240 L350,240") == 2 * cups, guard_type


@pytest.mark.parametrize(("hockey_type", "tape", "ribs"), [("ice", 1, 0), ("street", 0, 1)])
def test_an_ice_blade_is_taped_and_a_street_blade_ribbed(hockey_type, tape, ribs):
    svg = kit.render("hockey_stick", PAINT, params={"hockey_type": hockey_type})
    assert (svg.count('class="tape"'), svg.count('class="rib"')) == (tape, ribs), hockey_type


@pytest.mark.parametrize(
    ("face", "weave", "twill", "grain"),
    [("graphite", 1, 0, 0), ("carbon fiber", 1, 1, 0), ("wood", 0, 0, 1), ("fiberglass", 0, 0, 0)],
)
def test_each_paddle_face_shows_its_own_surface(face, weave, twill, grain):
    svg = kit.render("pickleball_paddle", PAINT, params={"face": face})
    assert svg.count('class="weave"') == weave, face
    assert svg.count('class="weave" stroke-dasharray') == twill, face
    assert svg.count('class="grain"') == grain, face


@pytest.mark.parametrize(("face", "second"), [("graphite", 130), ("carbon fiber", 126)])
def test_a_graphite_weave_is_wider_spaced_than_a_carbon_twill(face, second):
    svg = kit.render("pickleball_paddle", PAINT, params={"face": face})
    [weave] = [p.attrib["d"] for p in _paths(svg) if p.get("class") == "weave"]
    # the weave's second line: 14 apart on graphite, 10 on carbon fiber
    assert re.findall(r"M(\d+),", weave)[:2] == ["116", str(second)], face


@pytest.mark.parametrize(("blade", "dark"), [("wood", False), ("carbon", True)])
def test_a_carbon_bat_shows_dark_weave_layers(blade, dark):
    svg = kit.render("table_tennis_bat", PAINT, params={"blade": blade})
    assert svg.count('class="ply"') == 1, blade
    assert ('stroke="#33363c" stroke-width="3"' in svg) is dark, blade


#: A path each bike style's frame alone draws.
BIKE_FRAMES = {
    "upright": "M86,330 L150,330",
    "recumbent": "M48,330 L356,330",
    "folding": "M70,104 Q130,82",
}
#: A path each bench type's pad alone draws.
BENCH_PADS = {
    "flat": "M54,192 L346,192",
    "adjustable": "M38,80 L84,40",
    "decline": "M36,246 L48,226",
}


@pytest.mark.parametrize("bike_style", BIKE_FRAMES)
def test_each_bike_style_draws_its_own_frame(bike_style):
    svg = kit.render("exercise_bike", PAINT, params={"bike_style": bike_style})
    assert [d in svg for d in BIKE_FRAMES.values()] == [k == bike_style for k in BIKE_FRAMES]


@pytest.mark.parametrize("bench_type", BENCH_PADS)
def test_each_bench_type_draws_its_own_pad(bench_type):
    svg = kit.render("weight_bench", PAINT, params={"bench_type": bench_type})
    assert [d in svg for d in BENCH_PADS.values()] == [k == bench_type for k in BENCH_PADS]
