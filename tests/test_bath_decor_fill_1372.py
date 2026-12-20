"""Bathroom, decor and bench pictures fill their frame: each covers half the product area (#1372).

The second round of gen#1372: the faucet, canister, bathroom storage and vanity of
``kit_bath_kitchen``, the artificial flowers, water feature, decorative accessory and garden statue
of ``kit_decor_pieces``, and the bench and vanity light of ``kit_home_variants``. Every SKU of every
built template that draws one of these shapes is rendered as the plain sheet and measured with
#1129's sweep (``picture_fill_1129.measure``), as ``tests/test_home_furniture_fill_1372.py`` does
for the first round. The built templates draw each shape in one form only, so every other
combination of its params is drawn and measured too, and each form's geometry is checked."""

from __future__ import annotations

import functools
import itertools
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    image_release,
    kit_bath_kitchen,
    kit_decor_pieces,
    kit_home_variants,
    scale,
)

#: The shape each type of the slice draws, and the type.
TYPES = {
    "sink_faucet": "Faucet",
    "canister": "Storage Canister",
    "bath_storage": "Bathroom Storage",
    "vanity": "Vanity Unit",
    "faux_floral": "Artificial Flowers",
    "fountain": "Water Feature",
    "decor_object": "Decorative Accessory",
    "garden_statue": "Garden Statue",
    "bench": "Bench",
    "vanity_light": "Vanity Light",
}
#: The SKUs a shape's built templates hold at least, so an emptied shape cannot pass unseen.
FEWEST = 150
FLOOR = 0.50
#: Every value of every param of the ten shapes; a light's finish changes its color alone.
PARAMS = {**kit_bath_kitchen.PARAMS, **kit_decor_pieces.PARAMS, **kit_home_variants.PARAMS}
PARAMS["vanity_light"] = PARAMS["vanity_light"] | {"finish": ("chrome",)}
#: What hangs on a wall or is drawn on its own worktop or shelf, so it throws no shadow on a floor:
#: the param value that says so, or ``None`` for every form of the shape.
NO_GROUND = {
    "sink_faucet": None,
    "decor_object": None,
    "vanity_light": None,
    "vanity": ("mount", "wall"),
    "bath_storage": ("form", "wall"),
    "faux_floral": ("form", "wreath"),
}


@pytest.mark.parametrize("shape", TYPES)
def test_every_sku_fills_half_the_product_area_with_a_highlight_and_a_shadow(shape):
    short, checked = [], 0
    for rec in _templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False)
            got = pf.measure(svg, pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((sku["sku"], got))
    assert checked >= FEWEST, (shape, checked)
    assert short == [], f"{len(short)} of {checked} {shape} SKUs: {short[:3]}"


def _combinations(shape: str) -> list[dict[str, str]]:
    return [
        dict(zip(PARAMS[shape], vs, strict=True))
        for vs in itertools.product(*PARAMS[shape].values())
    ]


@functools.cache
def _templates() -> list[dict]:
    return list(scale.templates())


def _first_template(shape: str) -> dict:
    """The first built template of ``shape``; the catalogue is built once."""
    return next(
        r
        for r in _templates()
        if r["drawing"]["shape"] == shape and r["product_type"] == TYPES[shape]
    )


def _drawn(shape: str, **params: str) -> str:
    """``shape`` drawn on the plain sheet with exactly ``params``, over its first built template."""
    rec = _first_template(shape)
    rec = rec | {"drawing": rec["drawing"] | {"params": params}}
    return image_release.render(rec, rec["skus"][0], styled=False).decode()


def _stands(shape: str, params: dict[str, str]) -> bool:
    if shape not in NO_GROUND:
        return True
    only = NO_GROUND[shape]
    return only is not None and params[only[0]] != only[1]


@pytest.mark.parametrize("shape", TYPES)
def test_every_form_fills_half_the_product_area_and_only_a_standing_one_has_a_ground_shadow(shape):
    """The shadow on the floor is drawn and shows past the piece, and the fill does not count it."""
    short, ground = [], []
    for params in _combinations(shape):
        svg = _drawn(shape, **params)
        got = pf.measure(svg, pf.TURN_AREA)
        if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
            short.append((params, got))
        counted = pf.measure(svg, pf.TURN_AREA, skip=()).cover
        shown = 'class="ground"' in svg and counted > got.cover
        if shown != _stands(shape, params):
            ground.append(params)
    assert short == []
    assert ground == []


def _rects(svg: str, cls: str) -> list[dict[str, float]]:
    """The numeric attributes of every ``<rect class=cls>``, in drawing order."""
    out = []
    for tag in re.findall(rf'<rect [^>]*class="{cls}"[^>]*>', svg):
        out.append({k: float(v) for k, v in re.findall(r'(?<![-\w])(\w+)="(-?[\d.]+)"', tag)})
    return out


def _paths(svg: str, cls: str) -> list[list[tuple[float, float]]]:
    """The points of every ``<path class=cls>``, curve controls too, in drawing order."""
    out = []
    for tag in re.findall(rf'<path [^>]*class="{cls}"[^>]*>', svg):
        (d,) = re.findall(r' d="([^"]+)"', tag)
        out.append([(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)])
    return out


def _across(points: list[tuple[float, float]]) -> tuple[float, float]:
    xs = [x for x, _ in points]
    return min(xs), max(xs)


def _groups(svg: str, cls: str) -> list[str]:
    return re.findall(rf'<g class="{cls}">(.*?)</g>', svg, flags=re.DOTALL)


# ------------------------------------------------------------------ bath and kitchen


@pytest.mark.parametrize(
    ("count", "width"), [("1", 216.0), ("2", 160.0), ("3", 108.0), ("4", 80.0)]
)
def test_canisters_stand_in_a_row_tallest_first_and_fewer_are_drawn_wider(count, width):
    cans = _paths(_drawn("canister", count=count, body="metal", lid="flat"), "canister")
    spans = [_across(c) for c in cans]
    assert [round(b - a, 1) for a, b in spans] == [width] * int(count)
    assert [c[0][1] for c in cans] == [88.0, 126.0, 162.0, 194.0][: int(count)]  # each one's top
    assert len({max(y for _, y in c) for c in cans}) == 1  # one floor
    assert [round(b[0] - a[1], 1) for a, b in itertools.pairwise(spans)] == [4.0] * (len(cans) - 1)
    assert spans[0][0] + spans[-1][1] == 400.0  # the row is centered


@pytest.mark.parametrize(("mount", "water"), [("deck", (260.0, 296.0)), ("wall", (282.0, 246.0))])
def test_only_a_waterfall_spout_pours_water_and_it_ends_in_the_basin(mount, water):
    svg = _drawn("sink_faucet", handles="1", spout="waterfall", mount=mount)
    (sheet,) = _rects(svg, "water")
    assert (sheet["x"], sheet["y"] + sheet["height"]) == water
    for spout in ("arc", "straight"):
        assert not _rects(_drawn("sink_faucet", handles="1", spout=spout, mount=mount), "water")


@pytest.mark.parametrize(
    ("mount", "lever", "pair"), [("deck", 118.0, [44.0, 222.0]), ("wall", 106.0, [62.0, 226.0])]
)
def test_two_handles_stand_either_side_of_the_column_and_one_lever_by_it(mount, lever, pair):
    """The left edge of each handle's foot: 36 wide under a lever, 52 under a cross."""

    def feet(handles: str) -> list[float]:
        svg = _drawn("sink_faucet", handles=handles, spout="arc", mount=mount)
        return [
            float(re.findall(r'<rect [^>]*?\bx="([\d.]+)"', g)[0]) for g in _groups(svg, "handle")
        ]

    assert feet("1") == [lever]
    assert feet("2") == pair


def test_one_basin_is_drawn_wider_than_each_of_two_and_a_wall_vanity_hangs_higher():
    def basins(**over: str) -> list[list[tuple[float, float]]]:
        base = {"sinks": "1", "doors": "2", "drawers": "0", "mount": "floor"}
        return _paths(_drawn("vanity", **(base | over)), "basin")

    assert [_across(b) for b in basins()] == [(100.0, 284.0)]
    assert [_across(b) for b in basins(sinks="2")] == [(50.5, 190.5), (193.5, 333.5)]
    assert [b[0][1] for b in basins() + basins(mount="wall")] == [86.0, 66.0]


def test_a_vanitys_doors_start_below_its_drawers():
    def doors(drawers: str) -> list[dict[str, float]]:
        return _rects(
            _drawn("vanity", sinks="1", doors="2", drawers=drawers, mount="floor"), "door"
        )

    plain, under = doors("0"), doors("2")
    assert len(plain) == len(under) == 2
    assert [u["y"] - p["y"] for u, p in zip(under, plain, strict=True)] == [46.0, 46.0]
    assert [p["height"] - u["height"] for u, p in zip(under, plain, strict=True)] == [46.0, 46.0]


def test_a_bathroom_units_shelves_share_what_its_cabinet_leaves():
    def shelves(cabinet: str) -> list[float]:
        svg = _drawn("bath_storage", form="tower", shelves="3", cabinet=cabinet)
        return [s["y"] for s in _rects(svg, "shelf")]

    assert shelves("none") == [139.7, 230.3, 321.0]
    assert shelves("door") == shelves("mirror") == [212.3, 266.7, 321.0]


def test_towels_lie_folded_on_a_shelf_too_low_for_a_roll():
    rolled = _drawn("bath_storage", form="over_toilet", shelves="3", cabinet="none")
    folded = _drawn("bath_storage", form="over_toilet", shelves="4", cabinet="none")
    assert rolled.count("<circle") - folded.count("<circle") >= 9  # three shelves of rolls


# ------------------------------------------------------------------ decor


def test_each_next_piece_of_a_set_is_smaller_and_stands_a_quarter_in_front_of_the_last():
    (alone,) = _paths(_drawn("decor_object", form="bowl", material="wood", pieces="1"), "piece")
    assert _across(alone) == (42.0, 358.0)
    bowls = _paths(_drawn("decor_object", form="bowl", material="wood", pieces="3"), "piece")
    assert [_across(b) for b in bowls] == [(34.0, 210.6), (166.4, 304.2), (260.0, 366.0)]


@pytest.mark.parametrize("pieces", ["1", "2", "3"])
def test_every_piece_stands_on_the_shelf(pieces):
    svg = _drawn("decor_object", form="box", material="wood", pieces=pieces)
    feet = [round(r["y"] + r["height"]) for r in _rects(svg, "piece")]
    assert feet == [334] * int(pieces)


def test_a_statue_on_a_plinth_is_smaller_and_stands_on_the_plinths_top():
    def sphere(base: str) -> tuple[str, tuple[float, float]]:
        svg = _drawn("garden_statue", form="sphere", base=base, material="resin")
        ((cy, r),) = re.findall(r'<circle cx="200.0" cy="([\d.]+)" r="([\d.]+)"', svg)
        return svg, (float(cy), float(r))

    svg, on_plinth = sphere("plinth")
    (plinth,) = _rects(svg, "plinth")
    assert (plinth["y"], plinth["height"], plinth["width"]) == (264.0, 88.0, 284.0)
    assert on_plinth == (144.0, 96.0)
    assert sphere("none")[1] == (178.0, 132.0)


@pytest.mark.parametrize(
    ("form", "pot", "top", "flowers"),
    [
        ("arrangement", (105.0, 295.0), 262.0, 7),
        ("topiary", (105.0, 295.0), 268.0, 7),
        ("tree", (122.0, 278.0), 264.0, 5),
    ],
)
def test_a_potted_floral_stands_in_its_pot_under_its_flowers(form, pot, top, flowers):
    svg = _drawn("faux_floral", form=form, bloom="flower")
    (body,) = _paths(svg, "pot")
    assert (_across(body), body[0][1]) == (pot, top)
    assert len(_groups(svg, "flower")) == flowers
    assert svg.rindex('class="flower"') < svg.index('class="pot"')  # the pot is in front


def test_a_wreath_is_a_ring_of_leaves_tied_by_a_bow_and_has_no_pot():
    svg = _drawn("faux_floral", form="wreath", bloom="berry")
    assert 'class="pot"' not in svg
    (ring,) = re.findall(r'<circle class="ring" cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', svg)
    (bow,) = _rects(svg, "bow")
    assert ring == ("200.0", "186.0", "118.0")
    assert (bow["x"] + bow["width"] / 2, bow["y"] + bow["height"] / 2) == (200.0, 308.0)
    assert len(_groups(svg, "berry")) == 6


@pytest.mark.parametrize(
    ("form", "rims", "falls"),
    [
        ("tiered", [222.0, 152.0, 90.0], [300.0, 224.0, 154.0]),  # each into the one below it
        ("wall", [240.0, 186.0, 134.0], [312.0, 242.0, 188.0]),
        ("tabletop", [92.0, 160.0, 226.0], [288.0, 288.0, 288.0]),  # each into the tray
    ],
)
def test_a_fountains_water_falls_from_each_basin_into_the_next(form, rims, falls):
    svg = _drawn("fountain", form=form, basins="3", material="stone")
    assert [b[0][1] for b in _paths(svg, "basin")] == rims
    sheets = [w for w in _paths(svg, "water") if len(w) == 7]  # a curtain, not the jet at the top
    assert [(w[0][1], w[2][1]) for w in sheets] == list(zip(rims, falls, strict=True))


# ------------------------------------------------------------------ bench and vanity light


@pytest.mark.parametrize(("back", "tall"), [("no", 52.0), ("yes", 32.0)])
def test_a_bench_with_a_back_has_a_lower_seat_and_so_lower_baskets(back, tall):
    svg = _drawn("bench", back=back, seat="wood", storage="shelf")
    heights = re.findall(
        rf'<rect [^>]*height="([\d.]+)"[^>]*fill="{kit_home_variants.WICKER}"', svg
    )
    assert [float(h) for h in heights] == [tall, tall]


def test_a_padded_seat_is_buttoned_and_stitched_and_a_wooden_one_is_neither():
    button = re.compile(r'<ellipse cx="([\d.]+)" cy="([\d.]+)" rx="6.0" ry="4.0"')
    padded = _drawn("bench", back="no", seat="upholstered", storage="none")
    wooden = _drawn("bench", back="no", seat="wood", storage="none")
    assert button.findall(padded) == [(f"{72 + 64 * k}.0", "163.0") for k in range(5)]
    assert padded.count("stroke-dasharray") == 1
    assert not button.findall(wooden) and "stroke-dasharray" not in wooden


def _shades(**over: str) -> list[list[tuple[float, float]]]:
    """The points of each shade's body: its neck's two corners, then its mouth's."""
    base = {"lights": "3", "shade": "cone", "aim": "up", "finish": "chrome"}
    svg = _drawn("vanity_light", **(base | over))
    out = []
    for group in _groups(svg, "shade"):
        d = re.findall(r'<path d="([^"]+)"', group)[0]
        out.append([(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", d)])
    return out


@pytest.mark.parametrize(("lights", "width"), [("1", 156.0), ("3", 98.7), ("5", 56.0)])
def test_a_vanity_lights_shades_share_its_bar_and_do_not_touch(lights, width):
    shades = [_across(s) for s in _shades(lights=lights)]
    assert len(shades) == int(lights)
    assert [b - a for a, b in shades] == pytest.approx([width] * int(lights), abs=0.11)
    assert all(b[0] - a[1] >= 7.8 for a, b in itertools.pairwise(shades))
    assert shades[0][0] + shades[-1][1] == pytest.approx(400.0)


def test_a_shade_aimed_up_opens_above_the_plate_and_one_aimed_down_below_it():
    assert {(s[0][1], s[2][1]) for s in _shades(aim="up")} == {(188.0, 42.0)}
    assert {(s[0][1], s[2][1]) for s in _shades(aim="down")} == {(78.0, 224.0)}


def test_small_globes_aimed_down_hang_close_over_the_mirror():
    """A globe is as tall as it is wide, so the bar drops by what the globes are shorter."""
    svg = _drawn("vanity_light", lights="5", shade="globe", aim="down", finish="chrome")
    feet = set()
    for group in _groups(svg, "shade"):
        cy, r = re.findall(r'<circle cx="[\d.]+" cy="([\d.]+)" r="([\d.]+)"', group)[0]
        feet.add((float(cy) + float(r), float(r)))
    assert feet == {(224.0, 28.0)}


# ------------------------------------------------------------------ what one branch decides


def _calls(monkeypatch, module, name: str) -> list[tuple]:
    """Every call of ``module.name`` from now on, which still draws."""
    real, seen = getattr(module, name), []

    def spy(*args, **kwargs):
        seen.append(args)
        return real(*args, **kwargs)

    monkeypatch.setattr(module, name, spy)
    return seen


@pytest.mark.parametrize(
    ("spout", "top", "columns"),
    [("arc", 128.0, 1), ("straight", 168.0, 0), ("waterfall", 172.0, 0)],
)
def test_only_a_wall_taps_arc_spout_rises_on_a_column(monkeypatch, spout, top, columns):
    tubes = _calls(monkeypatch, kit_bath_kitchen, "_tube")
    _drawn("sink_faucet", handles="1", spout=spout, mount="wall")
    assert [t[:4] for t in tubes].count((144.0, top, 52.0, 40)) == columns


def test_a_tower_stands_on_three_legs_and_a_wall_unit_on_none(monkeypatch):
    legs = _calls(monkeypatch, kit_bath_kitchen, "_legs")
    _drawn("bath_storage", form="wall", shelves="3", cabinet="none")
    assert legs == []
    _drawn("bath_storage", form="tower", shelves="3", cabinet="none")
    assert [x for call in legs for x in call[0]] == [308.0, 94.0, 270.0]


def test_towels_and_bottles_take_turns_on_a_tall_shelf_and_a_low_one_holds_towels(monkeypatch):
    towels = _calls(monkeypatch, kit_bath_kitchen, "_towel")
    bottles = _calls(monkeypatch, kit_bath_kitchen, "_bottle")
    _drawn("bath_storage", form="tower", shelves="3", cabinet="none")
    assert [t[0] for t in towels] == [126.0, 238.0] * 3
    assert [b[0] for b in bottles] == [182.0] * 3
    bottles.clear()
    _drawn("bath_storage", form="over_toilet", shelves="3", cabinet="none")
    assert bottles == []


@pytest.mark.parametrize(("lid", "height", "wooden"), [("flat", 22.0, 0), ("wood", 30.0, 1)])
def test_a_wood_lid_is_thicker_than_a_flat_one_and_grained(monkeypatch, lid, height, wooden):
    rects = _calls(monkeypatch, kit_bath_kitchen, "_rect")
    grain = _calls(monkeypatch, kit_bath_kitchen, "_grain")
    _drawn("canister", count="1", body="ceramic", lid=lid)
    assert [(r[3], r[4] == kit_bath_kitchen.WOOD_LID) for r in rects] == [(height, bool(wooden))]
    assert len(grain) == wooden


def test_wood_grain_runs_across_a_pieces_foot_and_another_texture_up_its_left_side(monkeypatch):
    seen = _calls(monkeypatch, kit_decor_pieces, "_texture")
    for form in ("sculpture", "lantern"):
        for material in ("wood", "ceramic"):
            _drawn("decor_object", form=form, material=material, pieces="1")
    boxes = [(x, w, h) for _, x, _, w, h, *_ in seen]
    assert [w > h for _, w, h in boxes] == [True, False, True, False]
    assert [round(x + w, 1) <= 200 for x, w, _ in boxes] == [False, True, False, True]


def test_a_lanterns_ring_is_open():
    """The ring's inner oval runs the other way, so the fill leaves it open."""
    svg = _drawn("decor_object", form="lantern", material="metal", pieces="1")
    assert len(re.findall(r'd="M185\.0,[^"]*Z M208\.0,', svg)) == 1


def test_a_single_box_is_wider_than_tall_and_a_single_sculpture_taller_than_wide(monkeypatch):
    pieces = _calls(monkeypatch, kit_decor_pieces, "_piece")
    for form in ("box", "sculpture"):
        _drawn("decor_object", form=form, material="ceramic", pieces="1")
    (box, sculpture) = [(p[4], p[5]) for p in pieces]
    assert box[1] == pytest.approx(box[0] * 0.82)
    assert sculpture[1] == pytest.approx(min(kit_decor_pieces.PIECE_H, sculpture[0] * 1.22))
