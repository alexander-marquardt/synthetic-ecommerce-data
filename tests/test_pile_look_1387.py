"""A potato or onion product draws its own pile (gen#1387, slice 2): its body, its skin or neck
and how it lies come from its id, and the kind its title names (baby, baking, red; shallot,
red, Spanish) sets the ranges, its paint and one fruit's weight. Read from the drawn SVG: each
fruit's ``data-body``, ``data-skin`` and ``data-lay``, its box on the sheet and its paint.

Before gen#1387 every potato pack in the build was a bag of 6 and every onion pack a bag of 3,
each one fixed motif on one fixed grid, so every potato product drew one picture and every
onion product another: #1311's levers were too small to see at tile size."""

from __future__ import annotations

import colorsys
import dataclasses
import functools
import re
import statistics
import xml.etree.ElementTree as ET

import pytest

from synthetic_ecommerce_data.domains.retail import (
    grocery,
    kit_pile_look,
    kit_produce,
    pack_copies,
    sheet_cover,
    sheet_extent,
)
from synthetic_ecommerce_data.domains.retail.house_styles import TURN_AREA
from synthetic_ecommerce_data.domains.retail.kit import Fill, _shade

#: A potato's tan and an onion's gold: neither is red.
BASE = {"potato": "#c8a064", "onion": "#d9a441"}
CODE = {"potato": "POT", "onion": "ONI"}
#: The #1111 floor: the fruits' own share of the product area (tests/test_produce_fill_1111.py).
FLOOR = 0.5


def _ids(fruit: str, n: int = 20) -> list[str]:
    return [f"GRC-{CODE[fruit]}-{i:04d}" for i in range(1, n + 1)]


def _tile(fruit: str, seed: str, kind: str = "", count: int = 5, pack: str = "bag") -> str:
    base = BASE[fruit]
    parts = kit_produce.produce_pile(
        base, Fill("solid", base, "#ffffff"), fruit.title(), fruit=fruit, count=count,
        seed=seed, pack=pack, kind=kind,
    )  # fmt: skip
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{"".join(parts)}</svg>'


def _fruits(svg: str) -> list[ET.Element]:
    return [el for el in ET.fromstring(svg) if el.get("class") == "fruit"]


def _own(fruit: ET.Element) -> ET.Element:
    own = next((el for el in fruit.iter() if el.get("data-body")), None)
    assert own is not None, "no potato or onion drawn with its own data-body"
    return own


def _key(svg: str) -> tuple[str, str, str]:
    own = _own(_fruits(svg)[0])
    return own.get("data-body", ""), own.get("data-skin", ""), own.get("data-lay", "")


def _paint(svg: str) -> str:
    own = _own(_fruits(svg)[0])
    return next(el.get("fill", "") for el in own.iter() if el.get("fill", "").startswith("#"))


def _hue(color: str) -> float:
    r, g, b = (int(color[i : i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hsv(r, g, b)[0] * 360


def _size(svg: str) -> float:
    """The median drawn fruit's box on the sheet, in square units."""
    areas = []
    for el in _fruits(svg):
        one = ET.tostring(el, encoding="unicode")
        box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{one}</svg>')
        assert box is not None
        areas.append((box[2] - box[0]) * (box[3] - box[1]))
    return statistics.median(areas)


def _fill(svg: str) -> float:
    """The fruits' own share of the product area, as tests/test_produce_fill_1111.py reads it."""
    fruits = "".join(ET.tostring(el, encoding="unicode") for el in _fruits(svg))
    alone = f'<svg xmlns="http://www.w3.org/2000/svg">{fruits}</svg>'
    return sheet_cover.cover(alone, TURN_AREA, step=4.0)


@pytest.mark.parametrize("fruit", ["potato", "onion"])
def test_twenty_ids_draw_twenty_different_piles(fruit: str) -> None:
    keys = [_key(_tile(fruit, pid)) for pid in _ids(fruit)]
    assert len(set(keys)) == len(keys), keys
    skins = {skin.split()[0] for _, skin, _ in keys}
    lays = {lay.split()[0] for _, _, lay in keys}
    assert skins == set(kit_pile_look.SKINS if fruit == "potato" else kit_pile_look.NECKS)
    assert lays == set(kit_pile_look.LAYS)


def test_a_kind_is_read_from_the_titles_words() -> None:
    kind_of = kit_pile_look.kind_of
    assert kind_of("potato", "Baby New Potatoes") == "baby"
    assert kind_of("potato", "Large Baking Potatoes") == "baking"
    assert kind_of("potato", "King Edward Potatoes") == ""
    assert kind_of("onion", "Sweet Red Onions") == "red"
    assert kind_of("onion", "Mild Spanish Onions") == "large"
    assert kind_of("onion", "Shallots") == "shallot"
    assert kind_of("onion", "Redcurrant Onions") == ""  # a word, never a substring
    assert kind_of("carrot", "Sweet Baby Carrots") == "baby"


@functools.cache
def _build_piles() -> tuple[tuple[str, str, dict], ...]:
    return tuple(
        (rec["drawing"]["params"]["fruit"], rec["title"], rec["drawing"]["params"])
        for rec in grocery.build(20000)
        if rec["drawing"]["shape"] == "produce_pile"
        and rec["drawing"]["params"].get("fruit") in ("potato", "onion")
    )


def test_the_builds_potatoes_and_onions_draw_their_titles_kind() -> None:
    piles = _build_piles()
    kinds: dict[str, set[str]] = {"potato": set(), "onion": set()}
    for fruit, title, params in piles:
        assert params.get("kind", "") == kit_pile_look.kind_of(fruit, title), title
        kinds[fruit].add(params.get("kind", ""))
    assert {"baby", "baking"} <= kinds["potato"], kinds
    assert {"red", "large"} <= kinds["onion"], kinds


@pytest.mark.parametrize(
    ("fruit", "grams", "small", "big"),
    [("potato", 1000, "baby", "baking"), ("onion", 500, "shallot", "large")],
)
def test_a_small_kind_draws_smaller_fruit_and_a_large_kind_bigger(
    fruit: str, grams: float, small: str, big: str
) -> None:
    for pid in _ids(fruit, 6):
        size = {}
        for kind in ("", small, big):
            count = kit_produce.fruit_count(fruit, grams, kind=kind)
            size[kind] = _size(_tile(fruit, pid, kind, count))
        assert size[small] < size[""] < size[big], (pid, size)


def test_a_baking_potato_is_long_and_a_shallot_tall() -> None:
    for pid in _ids("potato"):
        assert kit_pile_look.look(pid, "potato", "baking").aspect >= 1.26, pid
    for pid in _ids("onion"):
        assert kit_pile_look.look(pid, "onion", "shallot").aspect < 0.8, pid


@pytest.mark.parametrize("fruit", ["potato", "onion"])
def test_a_red_kind_draws_red_and_a_plain_one_does_not(fruit: str) -> None:
    for pid in _ids(fruit, 6):
        red = _hue(_paint(_tile(fruit, pid, "red")))
        plain = _hue(_paint(_tile(fruit, pid)))
        assert red < 16 or red > 300, (pid, red)
        assert 16 <= plain <= 300, (pid, plain)


@pytest.mark.parametrize(
    ("fruit", "kind"),
    [(f, k) for f in ("potato", "onion") for k in kit_pile_look.KINDS[f]],
)
def test_every_kind_and_count_fills_half_the_product_area(fruit: str, kind: str) -> None:
    most = kit_pile_look.most(fruit, kind, kit_produce.MAX_FRUIT)
    for pid in _ids(fruit, 4):
        for count in range(1, most + 1):
            f = _fill(_tile(fruit, pid, kind, count))
            assert f >= FLOOR, (pid, kind, count, round(f, 3))


def test_a_kilo_of_baby_potatoes_is_more_than_a_kilo_of_plain_ones() -> None:
    baby = kit_produce.weight_counts("potato", [2000, 1000, 500], "baby")
    assert baby[2000] > baby[1000] > baby[500], baby
    plain = kit_produce.weight_counts("potato", [2000, 1000, 500])
    assert baby[1000] > plain[1000], (baby, plain)


def test_a_second_sku_keeps_its_kinds_count() -> None:
    pack = {"pack_size": "1kg", "net_weight_g": 1000}
    other = {"pack_size": "2kg", "net_weight_g": 2000}
    params = kit_produce.sku_pile("potato", "GRC-POT-0001", pack, [1000, 2000], "baby")
    rec = {
        "drawing": {"shape": "produce_pile", "params": params},
        "skus": [pack, other],
    }
    want = kit_produce.weight_counts("potato", [1000, 2000], "baby")[2000]
    assert pack_copies.pile_count(rec, other).get("count", params["count"]) == want
    assert want > kit_produce.weight_counts("potato", [1000, 2000])[2000]


def _looks(fruit: str, n: int = 20) -> list[kit_pile_look.Look]:
    return [kit_pile_look.look(pid, fruit) for pid in _ids(fruit, n)]


def test_a_kind_cannot_be_changed_after_it_is_made() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        kit_pile_look.KINDS["potato"]["baby"].grams = 1.0  # type: ignore[misc]


@pytest.mark.parametrize("fruit", ["potato", "onion"])
def test_a_looks_fields_belong_to_its_fruit_and_its_lay(fruit: str) -> None:
    looks = _looks(fruit)
    for lk in looks:
        if fruit == "potato":
            assert lk.eyes in kit_pile_look.EYES and lk.root == "", lk
        else:
            assert lk.eyes == 0 and lk.root in kit_pile_look.ROOTS, lk
        if lk.lay == "turned":
            assert lk.turn in kit_pile_look.TURNS, lk
        else:
            assert lk.turn == 0.0, lk
        body = lk.body()
        assert (body.kind, body.lay, body.turn, body.mirror) == ("", "tidy", 0.0, False), body
        assert (body.form, body.aspect, body.skin) == (lk.form, lk.aspect, lk.skin), body
    assert {lk.mirror for lk in looks} == {False, True}


@pytest.mark.parametrize("fruit", ["potato", "onion"])
def test_each_step_keeps_or_rounds_the_body_as_it_says(fruit: str) -> None:
    onion = fruit == "onion"
    for lk in _looks(fruit):
        tidy = kit_pile_look.stepped(lk, "tidy")
        assert (tidy.lay, tidy.turn, tidy.aspect, tidy.skin) == ("tidy", 0.0, lk.aspect, lk.skin)
        rounder = kit_pile_look.stepped(lk, "rounder")
        assert rounder.aspect == round(1 + (lk.aspect - 1) / 2, 3), rounder
        assert rounder.skin == ("short" if onion and lk.skin == "long" else lk.skin), rounder
        rnd = kit_pile_look.stepped(lk, "round")
        assert (rnd.aspect, rnd.skin) == (1.0, "trimmed" if onion else lk.skin), rnd


def _pairs(d: str) -> list[tuple[float, float]]:
    return [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)]


def _ends(d: str) -> list[tuple[float, float]]:
    """A closed curve's on-curve points: its M point and each C's end."""
    pairs = _pairs(d)
    return pairs[0:1] + pairs[3::3]


def test_only_a_kidney_potato_is_dented_along_its_top(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(kit_pile_look, "LUMPS", dict.fromkeys(kit_pile_look.LUMPS, 0.0))
    cy = kit_pile_look.CENTER[1]
    base = kit_pile_look.look("GRC-POT-0001", "potato")
    for form, aspect, low, high in (("kidney", 1.46, 0.8, 0.9), ("oval", 1.34, 0.99, 1.01)):
        ys = [
            y
            for _, y in _ends(
                kit_pile_look.potato_outline(dataclasses.replace(base, form=form, aspect=aspect))
            )
        ]
        ratio = (cy - min(ys)) / (max(ys) - cy)
        assert low < ratio < high, (form, ratio)


def _attrs(part: str) -> dict[str, str]:
    return ET.fromstring(part).attrib


def test_a_potatos_skin_draws_its_own_specks_patches_or_flakes() -> None:
    paint = BASE["potato"]
    base = kit_pile_look.look("GRC-POT-0001", "potato")
    drawn: dict[str, tuple[int, int, set[str], float, float]] = {}
    for skin in kit_pile_look.SKINS:
        parts = [
            _attrs(p) for p in kit_pile_look.parts(dataclasses.replace(base, skin=skin), paint)
        ]
        specks = [p for p in parts if p.get("stroke-width") == "3.2"]
        blots = [p for p in parts if p.get("fill-opacity") == ".7"]
        widths = [max(xs) - min(xs) for xs in ([x for x, _ in _pairs(p["d"])] for p in blots)]
        fills = {p["fill"] for p in blots}
        drawn[skin] = (
            len(specks),
            len(blots),
            fills,
            min(widths, default=0.0),
            max(widths, default=0.0),
        )
    assert drawn["smooth"][:2] == (0, 0), drawn
    assert drawn["russet"][:2] == (1, 0), drawn
    assert drawn["patched"][:3] == (0, 3, {_shade(paint, 0.22)}), drawn
    assert drawn["flaky"][:3] == (0, 5, {"#f4e8cc"}), drawn
    assert drawn["patched"][3] > drawn["flaky"][4], drawn  # a patch is larger than any flake


def test_an_onions_neck_and_root_draw_their_own_cut_and_tuft() -> None:
    paint = BASE["onion"]
    base = kit_pile_look.look("GRC-ONI-0001", "onion")
    cut = re.compile(r"^M[\d.,-]+ L[\d.,-]+$")
    for neck in kit_pile_look.NECKS:
        for root in kit_pile_look.ROOTS:
            parts = [
                _attrs(p)
                for p in kit_pile_look.parts(dataclasses.replace(base, skin=neck, root=root), paint)
            ]
            cuts = [p for p in parts if p.get("fill") == "none" and cut.match(p["d"])]
            tufts = [p for p in parts if p["d"].count("L") == 5]
            trimmed_roots = [p for p in parts if p.get("fill") == _shade(paint, 0.35)]
            assert len(cuts) == (neck == "trimmed"), (neck, root)
            assert (len(tufts), len(trimmed_roots)) == ((1, 0) if root == "tuft" else (0, 1)), (
                neck,
                root,
            )


@pytest.mark.parametrize("fruit", ["potato", "onion"])
def test_a_drawings_skin_names_a_potatos_eyes_or_an_onions_root(fruit: str) -> None:
    for lk in _looks(fruit, 4):
        top = f"{lk.skin} {lk.eyes}" if fruit == "potato" else f"{lk.skin} {lk.root}"
        assert f'data-skin="{top}"' in kit_pile_look.attrs(lk), lk
