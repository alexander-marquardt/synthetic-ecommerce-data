"""A carrot product draws its own bunch (gen#1387): its roots' thickness, its top and how they
lie come from its id, and the kind its title names (rainbow, Chantenay, baby, large) sets the
ranges. Read from the drawn SVG: each root's ``data-root`` (girth, length and width in its own
units), ``data-top`` and ``data-lay``, the fit's ``scale`` and the root's paint.

Before gen#1387 every carrot pack was one bunch fitted whole to its room: the fit undid #1311's
size and shape levers and the bunch took no seed, so 23 carrot products drew one picture."""

from __future__ import annotations

import dataclasses
import functools
import math
import re
import statistics
import xml.etree.ElementTree as ET
from collections.abc import Callable

import pytest

from synthetic_ecommerce_data.domains.retail import (
    grocery,
    kit_carrot,
    kit_produce,
    sheet_cover,
    sheet_extent,
)
from synthetic_ecommerce_data.domains.retail.house_styles import TURN_AREA
from synthetic_ecommerce_data.domains.retail.kit import Fill

ORANGE = "#e08a30"
IDS = [f"GRC-CAR-{i:04d}" for i in range(1, 21)]
KINDS = ("", "rainbow", "chantenay", "baby", "large")
#: The #1111 floor: the fruits' own share of the product area (tests/test_produce_fill_1111.py).
FLOOR = 0.5


@dataclasses.dataclass(frozen=True)
class Root:
    length: float  # on the sheet: its own length times the fit's scale
    width: float
    paint: str
    key: tuple[str, str, str]  # data-root, data-top, data-lay


def _tile(seed: str, kind: str = "", count: int = 5, pack: str = "bag") -> str:
    parts = kit_produce.produce_pile(
        ORANGE, Fill("solid", ORANGE, "#ffffff"), "Carrots", fruit="carrot", count=count,
        seed=seed, pack=pack, kind=kind,
    )  # fmt: skip
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{"".join(parts)}</svg>'


def _roots(svg: str) -> list[Root]:
    """Each drawn carrot's root, back first."""
    out = []
    for fruit in ET.fromstring(svg):
        fit = re.search(r"scale\(([\d.]+)\)", fruit.get("transform", ""))
        own = next((el for el in fruit.iter() if el.get("data-root")), None)
        if fruit.get("class") != "fruit" or fit is None or own is None:
            continue
        _, length, width = map(float, own.get("data-root", "").split())
        body = next(el for el in own if el.get("transform", "").startswith("matrix"))
        paint = next(el.get("fill", "") for el in body if el.get("fill", "").startswith("#"))
        s = float(fit.group(1))
        key = (own.get("data-root", ""), own.get("data-top", ""), own.get("data-lay", ""))
        out.append(Root(s * length, s * width, paint, key))
    assert out, "no carrot root drawn with its own data-root"
    return out


def test_twenty_carrot_ids_draw_twenty_different_bunches() -> None:
    keys = [_roots(_tile(pid))[0].key for pid in IDS]
    assert len(set(keys)) == len(IDS), keys
    girths = {root.split()[0] for root, _, _ in keys}
    tops = {top.split()[0] for _, top, _ in keys}
    lays = {lay.split()[0] for _, _, lay in keys}
    assert len(girths) >= 4, girths
    assert tops == set(kit_carrot.TOPS), tops
    assert lays == set(kit_carrot.ARRANGEMENTS), lays


def _ends(svg: str, point: tuple[float, float]) -> list[tuple[float, float]]:
    """Where ``point`` of each root's own shape lands on the sheet."""
    return [
        sheet_extent._apply(sheet_extent._transform(el.get("transform")), point)
        for el in ET.fromstring(svg)
        if el.get("class") == "fruit"
    ]


def _span(points: list[tuple[float, float]]) -> float:
    return max(math.dist(p, q) for p in points for q in points)


def test_a_fans_roots_splay_wider_at_their_tips_than_at_their_crowns() -> None:
    fans = [pid for pid in IDS if kit_carrot.look(pid).arrangement == "fan"]
    assert len(fans) >= 3
    for pid in fans:
        svg = _tile(pid)
        assert _roots(svg)[0].key[2].startswith("fan"), pid
        tip = (kit_carrot.CROWN[0], kit_carrot.CROWN[1] + kit_carrot.look(pid).length)
        assert _span(_ends(svg, kit_carrot.CROWN)) < _span(_ends(svg, tip)), pid


@functools.cache
def _build_carrots() -> tuple[tuple[str, dict], ...]:
    return tuple(
        (rec["title"], rec["drawing"]["params"])
        for rec in grocery.build(20000)
        if rec["drawing"]["shape"] == "produce_pile"
        and rec["drawing"]["params"].get("fruit") == "carrot"
    )


def test_the_builds_carrots_each_draw_their_own_bunch_of_their_titles_kind() -> None:
    carrots = _build_carrots()
    assert len(carrots) >= 20
    keys = {}
    for title, params in carrots:
        drawn = _tile(params["seed"], params.get("kind", ""), params["count"])
        keys[params["seed"]] = _roots(drawn)[0].key
        assert params.get("kind", "") == kit_carrot.kind_of("carrot", title), title
    assert len(set(keys.values())) == len(keys)
    assert {"rainbow", "chantenay", "baby", "large"} <= {p.get("kind") for _, p in carrots}


def test_a_kind_is_read_from_the_titles_words() -> None:
    assert kit_carrot.kind_of("carrot", "Hearty Just Picked Crunchy Rainbow Carrots") == "rainbow"
    assert kit_carrot.kind_of("carrot", "Chantenay Carrots, Class 1") == "chantenay"
    assert kit_carrot.kind_of("carrot", "Sweet Baby Carrots") == "baby"
    assert kit_carrot.kind_of("carrot", "Hearty Seasonal Large Loose Carrots") == "large"
    assert kit_carrot.kind_of("carrot", "Organic Carrots") == ""
    assert kit_carrot.kind_of("carrot", "Enlarged Carrots") == ""  # a word, never a substring


def _rgb(color: str) -> tuple[int, int, int]:
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def _nearest_rainbow(paint: str) -> str:
    r, g, b = _rgb(paint)
    return min(
        kit_carrot.RAINBOW,
        key=lambda c: sum((x - y) ** 2 for x, y in zip(_rgb(c), (r, g, b), strict=True)),
    )


def test_rainbow_carrots_draw_three_or_more_rainbow_colors_and_plain_ones_one() -> None:
    for pid in IDS:
        rainbow = {_nearest_rainbow(r.paint) for r in _roots(_tile(pid, "rainbow"))}
        assert len(rainbow) >= 3, (pid, rainbow)
        assert len({r.paint for r in _roots(_tile(pid))}) == 1, pid


def _median(kind: str, count: int, measure: Callable[[Root], float]) -> float:
    return statistics.median([measure(_roots(_tile(pid, kind, count))[0]) for pid in IDS])


@pytest.mark.parametrize("count", [5, 7])
def test_chantenay_is_short_and_broad_baby_the_shortest_and_large_the_biggest(count: int) -> None:
    """On the sheet, by the median over 20 ids: Chantenay's root is the least long for its width
    of the carrots that lie whole (a baby heap lies two to a tier), a baby's the shortest, and a
    large one's the biggest (length times width) and stouter than a plain or rainbow one."""
    slim = {k: _median(k, count, lambda r: r.length / r.width) for k in KINDS}
    long = {k: _median(k, count, lambda r: r.length) for k in KINDS}
    big = {k: _median(k, count, lambda r: r.length * r.width) for k in KINDS}
    wide = {k: _median(k, count, lambda r: r.width) for k in KINDS}
    assert slim["chantenay"] < min(slim[k] for k in ("", "rainbow", "large")), slim
    assert long["baby"] < min(long[k] for k in KINDS if k != "baby"), long
    assert big["large"] > max(big[k] for k in KINDS if k != "large"), big
    assert wide["large"] > max(wide[""], wide["rainbow"]), wide


def _fill(svg: str) -> float:
    """The fruits' own share of the product area, as tests/test_produce_fill_1111.py measures it."""
    root = ET.fromstring(svg)
    fruits = [ET.tostring(el, encoding="unicode") for el in root if el.get("class") == "fruit"]
    alone = f'<svg xmlns="http://www.w3.org/2000/svg">{"".join(fruits)}</svg>'
    return sheet_cover.cover(alone, TURN_AREA, step=4.0)


@pytest.mark.parametrize("kind", KINDS)
def test_every_carrot_look_fills_half_its_product_area(kind: str) -> None:
    """Every id's bunch of the kind, at every count a bunch is drawn at, holds the #1111 floor
    (the fruits alone are measured, so the pack does not change it)."""
    under = {
        (pid, count): round(share, 3)
        for pid in IDS
        for count in range(3, 8)
        if (share := _fill(_tile(pid, kind, count))) < FLOOR
    }
    assert not under, f"{kind or 'plain'}: under {FLOOR:.0%}: {under}"


def test_a_kind_and_a_look_are_frozen() -> None:
    lk = kit_carrot.look(IDS[0])
    for obj, field in ((lk, "girth"), (kit_carrot.KINDS[""], "girths")):
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(obj, field, obj)


def test_a_cut_top_records_no_spread_and_any_other_top_its_spread() -> None:
    seen = set()
    for pid in IDS:
        _, top, _ = _roots(_tile(pid))[0].key
        name, _, spread = top.split()
        seen.add(name)
        assert (float(spread) == 0.0) == (name == "none"), top
    assert seen == set(kit_carrot.TOPS), seen


def test_a_fans_root_is_wider_than_a_rows_by_its_stoutness_and_shape() -> None:
    """Same root, five of them: a fan's room is ASPECT times as long across as a row's is
    short, and its roots are stouter (STOUT)."""
    base = dataclasses.replace(kit_carrot.look(IDS[0]), girth=1.0, length=100.0, top_height=0.0)
    fan = kit_carrot.width(dataclasses.replace(base, arrangement="fan"), 5)
    row = kit_carrot.width(dataclasses.replace(base, arrangement="row"), 5)
    spaced = (1 + 4 / kit_carrot.OVERLAP) * kit_carrot.OVERLAP
    assert fan == pytest.approx(kit_carrot.STOUT["fan"] * 100 * kit_carrot.ASPECT / spaced)
    assert row == pytest.approx(kit_carrot.STOUT["row"] * 100 / kit_carrot.ASPECT / spaced)


def _lobe_xs(teeth: int) -> list[float]:
    path = kit_carrot._lobe(0.0, 100.0, 0.0, 100.0, 20.0, teeth)
    return [float(x) for x in re.findall(r"L(-?[\d.]+),", path)]


def test_a_smooth_blade_is_not_notched_and_a_feathery_one_is() -> None:
    smooth = _lobe_xs(0)
    assert smooth[0] == pytest.approx(10 * math.sin(math.pi / 4) ** 0.8, abs=0.01)
    feathery = _lobe_xs(5)
    assert feathery[0] == pytest.approx(0.45 * 10 * math.sin(math.pi / 12) ** 0.8, abs=0.01)


def test_each_top_draws_its_own_parts() -> None:
    """None: a stub. Stalks: five stems and two leaflets each. Tuft: five smooth blades.
    Fern: five feathery blades and a rib line."""
    base = dataclasses.replace(kit_carrot.look(IDS[0]), top_height=0.4, top_spread=34.0)
    parts = {t: kit_carrot.tops(dataclasses.replace(base, top=t), 60.0) for t in kit_carrot.TOPS}
    assert [len(parts[t]) for t in ("none", "stalks", "tuft", "fern")] == [1, 15, 5, 6]
    assert parts["fern"][0].count(" L") > parts["tuft"][0].count(" L")


def test_a_bunch_places_every_root_or_refuses() -> None:
    assert "translate(" in kit_carrot._place([(0.0, 0.0, 0.0)], ["<g/>"])
    with pytest.raises(ValueError):
        kit_carrot._place([(0.0, 0.0, 0.0), (1.0, 1.0, 0.0)], ["<g/>"])
