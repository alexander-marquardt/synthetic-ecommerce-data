"""Each form of the redrawn jewelry and watch types is its own shape, hung where it is held
(gen#1418): a heart from its notch, a moon from its horn, a chain's light on its upper side."""

from __future__ import annotations

import re
from collections.abc import Callable

import pytest

from synthetic_ecommerce_data.domains.retail import (
    jewellery_light,
    kit,
    kit_fine_jewellery,
    kit_watch_straps,
    sheet_extent,
)

DRAWN: dict[str, Callable[..., list[str]]] = {
    "anklet": kit_fine_jewellery.anklet,
    "pendant": kit_fine_jewellery.pendant,
    "jewellery_set": kit_fine_jewellery.jewellery_set,
    "watch_strap": kit_watch_straps.watch_strap,
    "charm": kit_fine_jewellery.charm,
    "kids_watch": kit_watch_straps.kids_watch,
    "brooch": kit_fine_jewellery.brooch,
}
GOLD, SILVER = "#d4af37", "#cfd5da"
SHEET = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400"><path d="{}"/></svg>'


def _box(d: str) -> tuple[float, float, float, float]:
    box = sheet_extent.reach(SHEET.format(d))
    assert box is not None, d
    return box


def _paths(svg: str, cls: str) -> list[str]:
    return re.findall(rf'<path d="([^"]+)"[^>]*class="{cls}"', svg)


def _tags(svg: str, cls: str) -> list[str]:
    return re.findall(rf'<path [^>]*class="{cls}"[^>]*>', svg)


def _motif(motif: str) -> list[str]:
    return kit_fine_jewellery._flat_motif(motif, 200, 200, 100, GOLD, "")


def test_each_motif_has_its_own_outline():
    drawn = {m: _paths("".join(_motif(m)), m) for m in ("heart", "star", "moon", "cross", "disc")}
    assert [len(d) for d in drawn.values()] == [1] * 5
    marks = {m: tuple(d[0].count(c) for c in "CLA") for m, d in drawn.items()}
    assert marks == {
        "heart": (4, 0, 0),
        "star": (0, 9, 0),
        "cross": (0, 11, 0),
        "moon": (0, 0, 2),
        "disc": (0, 0, 2),
    }
    assert "0 1 0" in drawn["moon"][0] and "0 1 0" not in drawn["disc"][0]


def test_each_motif_is_lit_in_its_own_way():
    # a shadow, the metal and its light; then a raised face (2) and a highlight, or the ridges
    assert {m: len(_motif(m)) for m in ("heart", "star", "moon", "cross", "disc")} == {
        "heart": 6,
        "star": 13,
        "moon": 4,
        "cross": 5,
        "disc": 6,
    }
    assert "M124.0,180.0" in _motif("heart")[-1], "the heart is lit on its left lobe"
    assert "M136.0,194.0" in _motif("disc")[-1]
    ridges = _motif("star")[3:]
    light = [k for k, r in enumerate(ridges) if "#ffffff" in r]
    assert light == [0, 3, 5, 7, 9], "the facets beside the top point are lit"


class _Seen:
    """What a drawing hangs, and the loops it hangs it from."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.pieces: list[tuple[str, float, float, float]] = []
        self.loops: list[tuple[float, float, float, float]] = []
        piece, loop = kit_fine_jewellery._piece, kit_fine_jewellery.loop

        def seen_piece(motif, cx, cy, r, *rest):
            self.pieces.append((motif, cx, cy, r))
            return piece(motif, cx, cy, r, *rest)

        def seen_loop(cx, cy, rx, ry, *rest):
            self.loops.append((cx, cy, rx, ry))
            return loop(cx, cy, rx, ry, *rest)

        monkeypatch.setattr(kit_fine_jewellery, "_piece", seen_piece)
        monkeypatch.setattr(kit_fine_jewellery, "loop", seen_loop)


def _held_at(motif: str, cx: float, cy: float, r: float) -> tuple[float, float]:
    """The point of a piece that its bail goes through."""
    if motif == "heart":
        return cx, cy - 0.52 * r
    return (cx + 0.3 * r if motif == "moon" else cx), cy - r


def _holds(loop: tuple[float, float, float, float], at: tuple[float, float]) -> bool:
    x, y, _, ry = loop
    return x == pytest.approx(at[0]) and y - ry < at[1] < y + ry


@pytest.mark.parametrize("charm", kit_fine_jewellery.PENDANTS)
def test_a_pendant_hangs_from_its_bail_below_the_chain(monkeypatch, charm):
    seen = _Seen(monkeypatch)
    kit_fine_jewellery.pendant(GOLD, kit.Fill("solid", GOLD), None, charm=charm, stone="ruby")
    (motif, cx, cy, r), bail = seen.pieces[0], seen.loops[-1]
    assert _holds(bail, _held_at(motif, cx, cy, r))
    top = cy - r * (0.83 if charm == "heart" else 1)
    assert 168 <= top <= 182, "close under the point of the chain"


@pytest.mark.parametrize("motif", ["heart", "star", "moon", "cross", "stone"])
def test_a_charm_hangs_from_its_clasp(monkeypatch, motif):
    seen = _Seen(monkeypatch)
    kit_fine_jewellery.charm(GOLD, kit.Fill("solid", GOLD), None, motif=motif, stone="ruby")
    (name, cx, cy, r), bail = seen.pieces[0], seen.loops[-1]
    assert _holds(bail, _held_at(name, cx, cy, r))
    assert 140 <= cy - r * (0.83 if motif == "heart" else 1) <= 150


@pytest.mark.parametrize("pieces", ["2", "3"])
@pytest.mark.parametrize("motif", kit_fine_jewellery.SET_MOTIFS)
def test_every_piece_of_a_set_hangs_from_a_loop(monkeypatch, pieces, motif):
    seen = _Seen(monkeypatch)
    fill = kit.Fill("solid", GOLD)
    kit_fine_jewellery.jewellery_set(GOLD, fill, None, pieces=pieces, motif=motif, stone="ruby")
    assert len(seen.pieces) == int(pieces) + 1, "the pendant, two earrings and the bracelet's"
    for piece in seen.pieces[:3]:
        assert any(_holds(loop, _held_at(*piece)) for loop in seen.loops), piece
    _, _, cy, r = seen.pieces[0]
    low = 178 if pieces == "3" else 206
    assert low <= cy - r * (0.83 if motif == "heart" else 1) <= low + 12


def test_only_the_charm_anklet_carries_discs_and_they_stay_on_its_pad():
    fill = kit.Fill("solid", GOLD)
    drawn = {
        s: "".join(kit_fine_jewellery.anklet(GOLD, fill, None, style=s))
        for s in ("chain", "beaded", "charm", "double")
    }
    assert {s: len(_paths(d, "disc")) for s, d in drawn.items()} == {
        "chain": 0,
        "beaded": 0,
        "charm": 7,
        "double": 0,
    }
    assert max(_box(d)[3] for d in _paths(drawn["charm"], "disc")) < 342
    wide = {s: _box(_paths(drawn[s], "links")[0]) for s in ("chain", "charm")}
    assert wide["charm"][3] < wide["chain"][3], "the chain is laid higher, for the discs below it"
    size = {s: re.findall(r" A([\d.]+),", _paths(drawn[s], "links")[0])[0] for s in wide}
    assert size == {"chain": "11.0", "charm": "9.0"}


def test_a_chain_is_lit_on_its_upper_side():
    for line in ([(0.0, 0.0), (100.0, 0.0)], [(100.0, 0.0), (0.0, 0.0)]):
        shine = jewellery_light.links(line, GOLD, 10)[3]
        ys = [float(y) for y in re.findall(r"[ML][\d.-]+,([\d.-]+)", shine)]
        assert ys and max(ys) < 0


def test_a_setting_is_round_unless_it_is_told_its_height():
    d, oval = (
        _box(_paths("".join(parts), "setting")[0])
        for parts in (
            jewellery_light.set_stone(200, 200, 50, GOLD, "#aa0000"),
            jewellery_light.set_stone(200, 200, 50, GOLD, "#aa0000", 70),
        )
    )
    assert d[3] - d[1] == pytest.approx(d[2] - d[0], abs=3)
    assert oval[3] - oval[1] == pytest.approx(140, abs=4)


def test_the_light_on_a_frame_leaves_its_window_open():
    frame = "M0,0 H9 V9 H0 Z M3,3 H6 V6 H3 Z"
    open_, solid = (
        jewellery_light.metal(frame, SILVER, 2, extra)[1]
        for extra in (' fill-rule="evenodd"', ' class="plate"')
    )
    assert "evenodd" in open_ and "evenodd" not in solid


def _strap(color: str, **params: str) -> str:
    return "".join(kit_watch_straps.watch_strap(color, kit.Fill("solid", color), None, **params))


def test_a_black_stitch_is_dark_and_a_plain_one_is_lighter_than_the_leather():
    brown = "#7a5230"
    plain, black = (
        _tags(_strap(brown, material="leather", stitch=s), "stitch") for s in ("", "black")
    )
    assert len(plain) == len(black) == 1
    assert kit._tint(brown, 0.45) in plain[0] and kit._shade(brown, 0.7) in black[0]


def test_a_fabric_keeper_is_darker_and_a_leather_lining_is_tan():
    blue = "#3f6fb5"
    for material in ("leather", "silicone", "fabric"):
        svg = _strap(blue, material=material)
        keepers = _tags(svg, "keeper")
        assert len(keepers) == 2, material
        own = kit._shade(blue, 0.1) if material == "fabric" else blue
        assert all(f'fill="{own}"' in k for k in keepers), material
        lining = kit._shade(blue, 0.38)
        assert (f'fill="{lining}"' in svg) == (material != "leather"), material


def _watch(**params: str) -> str:
    fill = kit.Fill("solid", "#3f6fb5")
    return "".join(kit_watch_straps.kids_watch(fill.base, fill, None, **params))


def test_the_teacher_dial_marks_the_hours():
    plain, pink = _watch(face="teacher"), _watch(face="teacher", numbers="pink")
    assert (plain.count("#d6447f"), pink.count("#d6447f")) == (0, 12)
    wedges = re.findall(
        r'<path d="M194[^L"]*L([\d.]+),[\d.]+ L([\d.]+),[^"]*" fill="#dcebf7"', plain
    )
    assert len(wedges) == 6
    assert sum(map(float, wedges[0])) == pytest.approx(388), "the first wedge is behind the 12"
    ticks = re.findall(r"M194\.0,([\d.]+) L194\.0,([\d.]+)", plain)
    assert ticks, "a tick at the 12 and the 6"
    assert all(abs(float(a) - float(b)) == pytest.approx(9) for a, b in ticks), "long at an hour"


def test_a_digital_dial_is_dark_and_a_teacher_dial_is_light():
    light, dark = (_tags(_watch(face=f), "dial") for f in ("teacher", "digital"))
    assert len(light) == len(dark) == 1
    assert 'fill="#fbf8f2"' in light[0] and f'fill="{kit._shade("#3f6fb5", 0.3)}"' in dark[0]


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
    motif = "charm" if shape == "pendant" else "motif"
    for stone in ("emerald", "sapphire"):
        svg = _svg(shape, **{motif: "stone", "stone": stone})
        assert kit._shade(jewellery_light.STONES[stone], 0.3) in svg, stone
    with pytest.raises(ValueError, match="unknown .* stone 'glass'"):
        _svg(shape, **{motif: "stone", "stone": "glass"})


def test_a_facet_to_the_light_is_lighter_than_one_turned_away():
    red = jewellery_light.STONES["ruby"]
    lit, away = jewellery_light._facet(red, -1, -1), jewellery_light._facet(red, 1, 1)
    glow = [sum(int(c[i : i + 2], 16) for i in (1, 3, 5)) for c in (lit, red, away)]
    assert glow[0] > glow[1] > glow[2]


def test_a_chain_is_open_links_each_through_one_on_its_edge():
    drawn = jewellery_light.links([(0, 0), (40, 0), (100, 0)], "#d4af37", 10)
    rings = next(p for p in drawn if 'class="links"' in p)
    edge = drawn[4]
    assert (rings.count("M"), edge.count("M")) == (4, 4)
    xs = [float(x) for x in re.findall(r"M([\d.-]+),", rings)]
    assert [round(b - a) for a, b in zip(xs, xs[1:], strict=False)] == [25, 25, 25]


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


def test_a_chain_keeps_to_its_line_round_a_corner():
    line = [(0.0, 0.0), (30.0, 0.0), (40.0, 0.0), (40.0, 100.0), (40.0, 120.0)]
    drawn = jewellery_light.links(line, GOLD, 10)
    rings = re.findall(r"M([\d.-]+),([\d.-]+) A[^Z]*? 0 1 ([\d.-]+),([\d.-]+) A", drawn[2])
    middles = [((float(a) + float(c)) / 2, (float(b) + float(d)) / 2) for a, b, c, d in rings]
    assert len(middles) >= 6
    for x, y in middles:
        assert abs(y) < 0.2 or abs(x - 40) < 0.2, (x, y)
    assert middles[0][1] == pytest.approx(0, abs=0.2) and middles[-1][1] > 90


def test_a_clover_has_four_leaves_and_a_paw_one_pad_and_four_toes():
    clover, paw = _svg("charm", motif="clover"), _svg("charm", motif="paw")
    assert clover.count('<g class="leaf"') == 4
    assert _of(paw, "paw") == 1 and len(re.findall(r'fill="#d4af37"[^>]*rotate', paw)) == 4


def test_a_plain_set_is_of_discs_and_a_heart_set_of_hearts():
    plain, hearts = (_svg("jewellery_set", motif=m) for m in ("plain", "heart"))
    assert [_of(plain, c) for c in ("disc", "heart", "plain")] == [3, 0, 0]
    assert [_of(hearts, c) for c in ("disc", "heart")] == [0, 3]


def test_every_part_has_its_outline():
    drawn = [_svg("watch_strap", material=m) for m in kit_watch_straps.MATERIALS]
    drawn += [_svg("charm"), _svg("pendant"), _svg("anklet"), _svg("jewellery_set")]
    assert [svg for svg in drawn if "None" in svg] == []
