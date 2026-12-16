"""Electronics and office products fill their picture: each SKU covers half its area (#1210).

Every SKU of every built template that draws one of these (type, shape) pairs is rendered as the
plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): the share of the
product area (``house_styles.TURN_AREA``) it paints, its highlight and its shadow, and whether
one solid color paints most of it (flat). Slice 1 holds ``kit_audio``, ``kit_gaming`` and
``kit_gadgets``; slice 2 ``kit_smart_home``, ``kit_office`` and ``kit_printers``; slice 3
``kit_electronics``: docs/retail-prototype/electronics-fill-1210.md."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import image_release, scale  # noqa: E402

#: Each (product type, shape) of the issue's list this test holds, and the fewest SKUs the
#: built templates hold of it, so an emptied type cannot pass unseen.
TYPES = {
    ("Portable Speaker", "portable_speaker"): 100,
    ("Headphones", "headphones"): 50,
    ("Soundbar", "soundbar"): 50,
    ("Gaming Headset", "gaming_headset"): 50,
    ("Game Console", "game_console"): 32,
    ("Game Controller", "game_controller"): 50,
    ("Webcam", "webcam"): 50,
    ("Smartwatch", "smartwatch"): 50,
    ("Power Bank", "power_bank"): 50,
    # slice 2: kit_smart_home, kit_office and kit_printers
    ("Smart Plug", "smart_plug"): 50,
    ("Smart Bulb", "smart_bulb"): 84,
    ("Doorbell Camera", "doorbell_camera"): 50,
    ("Pencil", "pencil"): 78,
    ("Pen", "pen"): 60,
    ("School Backpack", "school_backpack"): 26,
    ("Calculator", "calculator"): 78,
    ("Desk Organizer", "desk_organizer"): 78,
    ("Ink Cartridge", "ink_cartridge"): 50,
    ("Printer", "printer"): 50,
    # slice 3: kit_electronics
    ("Smartphone", "smartphone"): 686,
    ("Phone Case", "phone_case"): 690,
    ("Screen Protector", "screen_protector"): 176,
    ("Cable", "cable"): 141,
    ("Laptop", "laptop"): 118,
    ("Charger", "charger"): 98,
    ("Desktop Computer", "desktop"): 88,
    ("TV", "tv"): 75,
    ("Laptop Sleeve", "laptop_sleeve"): 61,
    ("Car Charger", "charger"): 52,
    ("Memory Card", "memory_card"): 47,
    ("Monitor", "monitor"): 46,
    ("Keyboard", "keyboard"): 33,
    ("Earbuds", "earbuds"): 29,
    ("E-reader", "e_reader"): 28,
    ("Computer Mouse", "mouse"): 26,
    ("Basic Phone", "basic_phone"): 12,
    ("Dish Soap", "dishwasher_tablets"): 2,
}
FLOOR = 0.50
#: The named exceptions, each one drawing (its type, shape, and the param and value that draw it)
#: at its measured floor. A soundbar sold alone (``2.0``) is a bar about five times as wide as it
#: is deep seen from above, and covers 34.8% across the product area's full width; a set with a
#: subwoofer is held to 50% (``docs/retail-prototype/electronics-fill-1210.md``). A keyboard is
#: about three times as wide as it is deep: a full layout covers 40.6% and a compact one 45.1%
#: across the product area's full width.
FLOORS = {
    ("Soundbar", "soundbar", "channels", "2.0"): 0.34,
    ("Keyboard", "keyboard", "layout", "full"): 0.40,
    ("Keyboard", "keyboard", "layout", "compact"): 0.45,
}


def _floor(rec: dict) -> float:
    params = rec["drawing"].get("params", {})
    for (kind, shape, key, value), floor in FLOORS.items():
        if (rec["product_type"], rec["drawing"]["shape"], params.get(key)) == (kind, shape, value):
            return floor
    return FLOOR


@pytest.mark.parametrize("pair", TYPES, ids=lambda p: f"{p[0]}-{p[1]}")
def test_every_sku_fills_its_floor_with_a_highlight_and_a_shadow(pair):
    kind, shape = pair
    short, checked = [], 0
    for rec in scale.templates():
        if rec["product_type"] != kind or rec["drawing"]["shape"] != shape:
            continue
        floor = _floor(rec)
        for sku in rec["skus"]:
            got = pf.measure(image_release.render(rec, sku, styled=False), pf.TURN_AREA)
            checked += 1
            if got.cover < floor or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], floor, got))
    assert checked >= TYPES[pair], (pair, checked)
    assert short == [], f"{len(short)} of {checked} {kind} SKUs: {short[:3]}"


def test_an_exception_names_a_drawing_the_catalogue_sells():
    sold = {
        (rec["product_type"], rec["drawing"]["shape"], key, value)
        for rec in scale.templates()
        for key, value in rec["drawing"].get("params", {}).items()
    }
    assert set(FLOORS) <= sold


#: An ellipse drawn as two arcs (``kit_appliances._ellipse_d``): its radii.
ARC = re.compile(r"a(\d+(?:\.\d+)?),(\d+(?:\.\d+)?) 0 1,")


def _tallest_ellipse(fit: str) -> tuple[float, float]:
    """The (rx, ry) of the tallest ellipse in the first SKU drawn with ``fit``: the cup, with its
    cushion when one rings it."""
    for rec in scale.templates():
        if rec["drawing"]["shape"] == "headphones" and rec["drawing"]["params"]["fit"] == fit:
            svg = image_release.render(rec, rec["skus"][0], styled=False)
            svg = svg.decode() if isinstance(svg, bytes) else svg
            return max(((float(a), float(b)) for a, b in ARC.findall(svg)), key=lambda r: r[1])
    raise AssertionError(f"no headphones drawn with fit={fit}")


def test_on_ear_cups_are_small_and_round_beside_tall_over_ear_cups():
    """A search that returns both fits tells them apart (gen#512): an over-ear cup is a tall oval,
    an on-ear cup with its cushion round and at most three quarters as tall."""
    (orx, ory), (nrx, nry) = _tallest_ellipse("over-ear"), _tallest_ellipse("on-ear")
    assert ory / orx >= 1.3, (orx, ory)
    assert nry / nrx <= 1.1, (nrx, nry)
    assert nry <= 0.75 * ory, (nry, ory)


#: The outer band (``kit_audio._band``): its outer curve's control y, then its inner curve's.
BAND = re.compile(r"M62,[\d.]+ C62,([\d.-]+) 338,[\d.-]+ 338,[\d.]+ L302,[\d.]+ C302,([\d.-]+) ")


def _band_thickness(fit: str) -> float:
    """The band's thickness at its peak in the first SKU drawn with ``fit``."""
    for rec in scale.templates():
        if rec["drawing"]["shape"] == "headphones" and rec["drawing"]["params"]["fit"] == fit:
            svg = image_release.render(rec, rec["skus"][0], styled=False)
            svg = svg.decode() if isinstance(svg, bytes) else svg
            c_out, c_in = (float(v) for v in BAND.search(svg).groups())
            return 0.75 * (c_in - c_out)
    raise AssertionError(f"no headphones drawn with fit={fit}")


def test_an_on_ear_band_is_no_heavier_than_an_over_ear_band():
    """An on-ear pair sold with "a slim band" (AUH008) draws a band no thicker than an over-ear
    pair's: the fits differ by their cups, not by a heavier band."""
    assert _band_thickness("on-ear") <= _band_thickness("over-ear")


def _kit():
    from synthetic_ecommerce_data.domains.retail import kit_electronics as ke
    from synthetic_ecommerce_data.domains.retail.kit import Fill

    return ke, Fill(base="#336699")


def test_a_budget_phone_has_a_wide_bezel_and_the_others_a_thin_one(monkeypatch):
    ke, fill = _kit()
    seen = []
    real = ke._glass

    def spy(x, y, w, h, r):
        seen.append((x, w))
        return real(x, y, w, h, r)

    monkeypatch.setattr(ke, "_glass", spy)
    ke.smartphone("#336699", fill, None, "budget")
    ke.smartphone("#336699", fill, None, "flagship")
    assert seen == [(92.0 + 18, 204.0 - 36), (92.0 + 9, 204.0 - 18)]


def test_a_workstation_laptop_has_wider_key_rows_than_a_clamshell():
    ke, fill = _kit()
    keys = {f: sum(ke.PAPER2 in s for s in ke.laptop("#336699", fill, None, f))
            for f in ("clamshell", "workstation")}  # fmt: skip
    assert keys == {"clamshell": 4 * 12, "workstation": 4 * 14}


def test_a_phone_case_shows_the_phone_only_when_clear_and_a_cover_only_when_wallet():
    ke, fill = _kit()
    phone = "#2a2a2e"
    cases = {s: ke.phone_case("#336699", fill, None, s) for s in ("clear", "rugged", "wallet")}
    has_phone = {s: any(phone in e for e in o) for s, o in cases.items()}
    assert has_phone == {"clear": True, "rugged": False, "wallet": False}
    assert len(cases["wallet"]) - len(cases["rugged"]) == 21 - 19
    assert len(cases["clear"]) == 17
    clear_cam, wallet_cam = ke._shade(phone, 0.3), ke._shade(fill.base, 0.4)

    def has(style: str, color: str) -> bool:
        return any(color in e for e in cases[style])

    assert has("clear", clear_cam) and not has("wallet", clear_cam)
    assert has("wallet", wallet_cam) and not has("clear", wallet_cam)


def test_a_power_bank_lights_three_of_its_four_lamps():
    ke, fill = _kit()
    out = ke.charger("#336699", fill, None, "power_bank")
    assert sum(ke.LIGHT in e for e in out) == 3
    assert sum(ke.PAPER2 in e for e in out) == 1
