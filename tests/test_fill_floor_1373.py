"""Every retail product type fills half its product area, or is a named exception (gen#1373).

Each in-scope retail (product type, shape) of the built templates is drawn at its most common
pack as the plain sheet and measured with #1111's method (``picture_fill_1129.measure`` over
``house_styles.TURN_AREA``), as #1129's sweep does. A row under 50% passes only when
``tests/data/picture_fill_exceptions_1373.json`` lists it: under ``redraw`` with its measured
area and the open issue that owns its redraw, or under ``named_floor`` with the fill test that
names its own measured floor, or under ``technical`` when the type is bought on its specification
and so gets no redraw (gen#1516). A new type drawn small and unlisted fails here.

A listed row may not fall below its listed area, and one that reaches 50% leaves the file, so
the list only shrinks: docs/retail-prototype/fill-floor-1373.md.

The second half holds the outdoor and winter-sports kit (gen#1202) at every SKU, not only the
common pack: docs/retail-prototype/outdoor-fill-1202.md.
"""

from __future__ import annotations

import collections
import functools
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data import picture_styles  # noqa: E402
from synthetic_ecommerce_data.domains.retail import export, image_release, kit, scale  # noqa: E402

EXCEPTIONS = ROOT / "tests" / "data" / "picture_fill_exceptions_1373.json"
FLOOR = pf.FLOOR
#: A listed row may measure this much under its listed area before the test calls it a drop,
#: so a shared helper's rounding does not red a type nobody redrew.
SLACK = 0.01

PARTS = ("redraw", "named_floor", "technical")

Unit = tuple[str, str]


def load(path: Path = EXCEPTIONS) -> dict[str, dict[Unit, dict]]:
    """The exceptions file's lists, each keyed by ``(type, shape)``."""
    data = json.loads(path.read_text())
    return {part: {(e["type"], e["shape"]): e for e in data.get(part, [])} for part in PARTS}


def problems(measured: dict[Unit, dict], listed: dict[str, dict[Unit, dict]]) -> list[str]:
    """What the build and the exceptions file disagree on, one line each."""
    out = []
    every = {unit: e for part in PARTS for unit, e in listed[part].items()}
    held = collections.Counter(unit for part in PARTS for unit in listed[part])
    for unit in sorted(u for u, n in held.items() if n > 1):
        out.append(f"{unit}: listed under more than one of {', '.join(PARTS)}")
    for unit, row in sorted(measured.items()):
        entry = every.get(unit)
        if row["area"] >= FLOOR:
            if entry:
                out.append(f"{unit}: fills {row['area']:.0%} now, so it leaves the exceptions file")
        elif entry is None:
            out.append(
                f"{unit} ({row['kit']}, {row['sku']}): fills {row['area']:.0%} of the product area,"
                f" under {FLOOR:.0%}; draw it larger, or list it in {EXCEPTIONS.name} with its"
                " area and the open issue that owns its redraw"
            )
        elif row["area"] < entry["area"] - SLACK:
            out.append(f"{unit}: fills {row['area']:.0%}, under its listed {entry['area']:.0%}")
    for unit in sorted(set(every) - set(measured)):
        out.append(f"{unit}: listed, but the build draws no such (type, shape)")
    return out


@functools.cache
def _measured() -> dict[Unit, dict]:
    listed = frozenset(unit for part in load().values() for unit in part)
    return pf.common_rows(scale.templates(), listed)


def test_every_type_fills_half_its_area_or_is_a_listed_exception():
    got = problems(_measured(), load())
    assert got == [], f"{len(got)} rows:\n" + "\n".join(got[:40])


def test_the_build_still_draws_hundreds_of_types():
    """An emptied build (no templates, no renders) cannot pass the test above unseen."""
    assert len(_measured()) >= 700


def test_a_new_type_drawn_small_and_unlisted_fails():
    listed = load()
    new = {"kit": "kit_test", "sku": "T-1", "area": 0.2}
    measured = {**_measured(), ("Test Gadget", "test_gadget"): new}
    got = problems(measured, listed)
    assert len(got) == 1 and got[0].startswith("('Test Gadget', 'test_gadget')"), got


def test_a_listed_type_that_drops_or_reaches_half_fails():
    listed = load()
    unit, entry = next(iter(listed["redraw"].items()))
    row = {"kit": entry["kit"], "sku": "T-1"}
    dropped = problems({unit: {**row, "area": entry["area"] - 0.05}}, listed)
    reached = problems({unit: {**row, "area": FLOOR}}, listed)
    assert any("under its listed" in p for p in dropped), dropped
    assert any("leaves the exceptions file" in p for p in reached), reached


def test_every_redraw_entry_names_an_issue_and_its_measured_area():
    for unit, e in load()["redraw"].items():
        assert isinstance(e.get("issue"), int) and e["issue"] > 1129, unit
        assert 0 <= e["area"] < FLOOR, unit


def test_a_technical_type_has_no_redraw_issue_and_a_realistic_one_is_not_excused():
    styles = picture_styles.stored()
    listed = load()
    assert [u for u in listed["redraw"] if styles[u[0]].style == "technical"] == []
    assert [u for u in listed["technical"] if styles[u[0]].style != "technical"] == []
    assert [u for u, e in listed["technical"].items() if "issue" in e] == []


@pytest.mark.parametrize("unit", sorted(load()["named_floor"]), ids=lambda u: f"{u[0]}-{u[1]}")
def test_a_named_floor_is_named_in_its_fill_test(unit):
    e = load()["named_floor"][unit]
    test = ROOT / e["test"]
    assert test.name.startswith("test_") and "fill" in test.name, e["test"]
    assert f'"{unit[1]}"' in test.read_text(), f"{e['test']} names no floor for {unit}"


# Outdoor and winter-sports products fill half of their picture, drawn textured (#1202, slice 2).
#
# Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
# plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
# product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
# it is flat (one solid color over most of it, with gradients painting under a tenth). So every
# pack and size each type sells is measured, and every form each is sold in is drawn.
#
# Slice 2 is ``kit_outdoor_winter``: a hiking backpack, a cooler, an insulated water bottle, a
# bike light and lock, a sled, a snowboard and ski goggles.

#: Each (product type, shape) this test holds, and the fewest SKUs the built templates hold of
#: it, so an emptied type cannot pass unseen.
TYPES = {
    ("Hiking Backpack", "hiking_backpack"): 44,
    ("Cooler", "cooler"): 44,
    ("Insulated Water Bottle", "bottle_insul"): 44,
    ("Bike Light", "bike_light"): 40,
    ("Bike Lock", "bike_lock"): 40,
    ("Sled", "sled"): 32,
    ("Snowboard", "snowboard"): 52,
    ("Ski Goggles", "ski_goggles"): 48,
}
#: The drawing param that names each shape's form, and the forms it is sold in: every one is
#: drawn and measured.
FORMS = {
    "hiking_backpack": ("pack_frame", {"internal frame", "external frame", "frameless"}),
    "cooler": ("cooler_type", {"hard", "soft", "wheeled"}),
    "bottle_insul": ("bottle_lid", {"straw lid", "chug lid", "screw cap"}),
    "bike_light": ("light_position", {"front", "rear", "twin-pack"}),
    "bike_lock": ("lock_type", {"shackle", "chain", "folding", "cable"}),
    "sled": ("sled_type", {"toboggan", "saucer", "steerable"}),
    "snowboard": ("board_profile", {"camber", "rocker", "flat"}),
    "ski_goggles": ("lens_shape", {"spherical", "cylindrical", "toric"}),
}
#: The named exceptions, each held at its measured floor (#1202). A snowboard is about six times
#: as long as it is wide: laid across the diagonal, drawn twice its true width so its bindings
#: show, it covers 31% to 34% at every profile.
FLOORS = {"snowboard": 0.30}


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
            floor = FLOORS.get(shape, FLOOR)
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], form, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert forms == FORMS[shape][1], (pair, forms)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_every_named_exception_is_a_shape_the_test_holds_and_under_the_floor():
    assert FLOORS
    for shape, floor in FLOORS.items():
        assert shape in FORMS, shape
        assert floor < FLOOR, (shape, floor)


# The forms' own parts, pinned so a swapped branch is caught (#1202): each mark is drawn by
# exactly the forms named beside it.

PAINT = kit.Fill("solid", "#123456", "#654321")
#: An open steel link of the chain lock, between the sleeve's lower end and the padlock.
CHAIN_LINK = "M178,312 A24,33"
#: The toboggan's deck, 196 wide and 302 long below its nose.
TOBOGGAN_DECK = "M102,60 L298,60 L298,316 Q298,362 252,362 L148,362 Q102,362 102,316 Z"
MARKS = [
    ("hiking_backpack", "M48,276 L104,266", {"internal frame"}),
    ("hiking_backpack", "M82,40 L88,40", {"external frame"}),
    ("hiking_backpack", "M130,30 L270,30", {"frameless"}),
    ("cooler", "M92,140 Q200,20 308,140", {"soft"}),
    ("cooler", 'cx="96.0" cy="334.0" rx="30.0"', {"wheeled"}),
    ("bottle_insul", "M188,40 L196,30", {"straw lid"}),
    ("bottle_insul", "M172,52 L228,52", {"chug lid"}),
    ("bottle_insul", "M168,42 Q200,0 232,42", {"screw cap"}),
    ("bike_light", 'fill="#d84a3a"', {"rear", "twin-pack"}),
    ("bike_light", 'fill="#dfe7ee"', {"front", "twin-pack"}),
    ("bike_lock", "M44,262 L44,186", {"shackle"}),
    ("bike_lock", "M264,262 Q306,186 348,262", {"chain"}),
    ("bike_lock", CHAIN_LINK, {"chain"}),
    ("bike_lock", "M260,254 L352,254", {"chain"}),  # the padlock, right of that link
    ("bike_lock", "M56,96 L300,96", {"folding"}),
    ("bike_lock", 'x="290.0" y="270.0"', {"cable"}),
    ("sled", "M118,70 C98,150 106,236 130,298", {"toboggan"}),  # the rope, nose to deck
    ("sled", "M94,62 Q94,28 128,28", {"toboggan"}),  # the curled nose
    ("sled", TOBOGGAN_DECK, {"toboggan"}),
    ("sled", "M33.0,195.0 a167.0", {"saucer"}),
    ("sled", "M69,96 L331,96", {"steerable"}),  # the steering bar
    ("sled", "M89,330 L89,92 Q89,32 150,27", {"steerable"}),  # a runner and its curled tip
    ("snowboard", "M292,90 Q274,96", {"camber"}),
    ("snowboard", "M276,90 Q300,200", {"rocker"}),
    ("snowboard", "M286,90 Q280,94", {"flat"}),
    ("ski_goggles", "M82,142 Q200,76", {"spherical"}),
    ("ski_goggles", "M82,128 L318,128", {"cylindrical"}),
    ("ski_goggles", "M82,132 Q200,100", {"toric"}),
]


@pytest.mark.parametrize(
    ("shape", "mark", "drawn_by"), MARKS, ids=lambda v: v if isinstance(v, str) else ""
)
def test_each_form_draws_its_own_parts(shape, mark, drawn_by):
    param, forms = FORMS[shape]
    got = {form for form in forms if mark in kit.render(shape, PAINT, params={param: form})}
    assert got == drawn_by, (shape, mark, got)
