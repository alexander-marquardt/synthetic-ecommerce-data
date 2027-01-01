"""Night lights, toy figures and toy vehicles are drawn as three different products (#1197).

They shared the motif drawings of ``kit_motifs``: a dinosaur night light, a dinosaur figure and a
dinosaur printed on a T-shirt were one flat outline. Every SKU of their built templates is rendered
on the plain sheet and measured with #1129's sweep (``picture_fill_1129.measure``): it fills half
the product area, with a highlight and a shadow, at every pack it is sold in. None needs a floor
under half. The other types of the six shapes keep the bytes they had until their own slice of
#1197 redraws them and takes its line out of :data:`KEPT`."""

from __future__ import annotations

import collections
import functools
import hashlib
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data.domains.retail import (  # noqa: E402
    export,
    house_styles,
    image_release,
    kit,
    kit_night_lights,
    kit_play_figures,
    kit_play_parts,
    kit_play_vehicles,
    light_figure_looks,
    orientation,
    pack_copies,
    scale,
    sheet_extent,
    textured_looks,
)

FLOOR = 0.50
#: A lamp's light on what is round it, which is not the product, so the fill leaves it out.
HALO = re.compile(r'<path class="halo"[^>]*/>')
COLOR = re.compile(r"#[0-9a-f]{6}")
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Night Light", "bird"): (1, 2),
    ("Night Light", "cat"): (1, 2),
    ("Night Light", "dinosaur"): (2, 3),
    ("Night Light", "star"): (17, 21),
    ("Night Light", "whale"): (1, 1),
    ("Toy Figure", "bird"): (1, 2),
    ("Toy Figure", "cat"): (2, 4),
    ("Toy Figure", "dinosaur"): (3, 6),
    ("Toy Figure", "whale"): (2, 3),
    ("Toy Vehicle", "car"): (10, 73),
}
#: Another type of one of the shapes -> the first 40 digits of the digest of its pictures.
KEPT: dict[tuple[str, str], str] = {
    ("Bath Toy", "bird"): "481b853a458d246bf5a7b8cd791de34284edd940",
    ("Bath Toy", "cat"): "06628c981bdf4dcea99133b6aae95e645689b9e3",
    ("Bath Toy", "dinosaur"): "8f54ada4326849b628ade02bb8ae40766fb87d5f",
    ("Bath Toy", "whale"): "5d1d12cdc0a8c6caa1bd20f8d33f4725693ed26f",
    ("Christmas Decoration", "star"): "0782c538a617a2f27c7b753251dcd5936d4294e1",
    ("Soft Toy", "bird"): "7760daa2c2fb386a278d3a2e48b68eac4f68977e",
    ("Soft Toy", "cat"): "71a9909d007ca01a4b082122167378904632936b",
    ("Soft Toy", "dinosaur"): "63f2d5a2026a4894512e3d85d242faf59d1f5fc8",
    ("Soft Toy", "star"): "6f7888711634ee3c4f8a99f7ccc9c317d8d84dd0",
    ("Soft Toy", "whale"): "cb9ce2acef897d368bed2896012f9686538dc9b9",
}


@functools.cache
def _toys() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _records(ptype: str, shape: str) -> list[dict]:
    found = _toys()[ptype, shape]
    assert found, f"no built template is a {ptype} drawn as a {shape}"
    assert all(rec["skus"] for rec in found), f"a {ptype} holds no SKU"
    return found


def _svg(rec: dict, sku: dict, styled: bool = False) -> str:
    return image_release.render(rec, sku, styled=styled).decode()


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype, shape):
    recs = _records(ptype, shape)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = pf.measure(HALO.sub("", _svg(rec, sku)), pf.TURN_AREA)
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    fewest = FEWEST[ptype, shape]
    assert len(recs) >= fewest[0] and checked >= fewest[1], (len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


def test_a_night_light_and_a_figure_of_one_animal_are_two_drawings():
    for shape in ("bird", "cat", "dinosaur", "whale"):
        outlines = {
            ptype: {
                COLOR.sub("", _svg(rec, sku))
                for rec in _records(ptype, shape)
                for sku in rec["skus"]
            }
            for ptype in ("Night Light", "Toy Figure")
        }
        assert all(outlines.values()), shape
        assert outlines["Night Light"].isdisjoint(outlines["Toy Figure"]), shape


@pytest.mark.parametrize(("ptype", "shape"), KEPT)
def test_another_type_of_the_shape_keeps_its_pictures(ptype, shape):
    digest = hashlib.sha256()
    for rec in _records(ptype, shape):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest()[:40] == KEPT[ptype, shape]


def test_every_look_is_drawn_by_a_product_and_no_two_shapes_share_one():
    owners = collections.defaultdict(set)
    for ptype, shape in FEWEST:
        for rec in _records(ptype, shape):
            spec = export.drawing_spec(rec, rec["skus"][0])
            owners[spec.get("params", {}).get("look")].add((ptype, shape))
    assert set(owners) == set(light_figure_looks.drawings())
    assert {look: own for look, own in owners.items() if len(own) > 1} == {}


@pytest.mark.parametrize(
    ("ptype", "shape", "title", "look"),
    [
        ("Night Light", "star", "Rechargeable Star Lantern", "star lantern"),
        ("Night Light", "star", "Rechargeable Star Night Light", "star lamp"),
        ("Night Light", "star", "Potting Shed Star Night Light", "star plug light"),
        ("Toy Figure", "cat", "Wooden Cat Ornament Figure", "wooden cat"),
        ("Toy Figure", "cat", "Resin Cat Figure", "sitting cat"),
        ("Toy Figure", "dinosaur", "Dinosaur Figure", "painted T. rex"),
        ("Toy Vehicle", "car", "Die-Cast Cars, Pack of 3", "die-cast car"),
        ("Toy Vehicle", "car", "Wooden Racing Cars, Pack of 3", "racing car"),
        ("Soft Toy", "cat", "Plush Cat Soft Toy", None),
        ("Night Light", "lamp", "Night Light", None),
    ],
)
def test_a_look_is_read_from_the_type_the_shape_and_the_title(ptype, shape, title, look):
    rec = {"product_type": ptype, "title": title, "drawing": {"shape": shape}}
    assert textured_looks.look(rec) == look


def test_a_look_carries_the_power_or_the_material_its_record_states():
    found = {
        rec["title"]: textured_looks.params(rec)
        for ptype, shape in FEWEST
        for rec in _records(ptype, shape)
    }
    assert found["USB-Powered Dinosaur Night Light"]["power"] == "USB-Powered"
    assert found["Bamboo Fire Engine with Ladder"]["material"] == "Bamboo"
    assert set(found["Dinosaur Night Light"]) == {"look"}
    assert set(found["Dinosaur Figure"]) == {"look"}


#: The materials and the powers the scaled build gives one look, whatever its template's was.
MATERIALS = {
    "stegosaurus": ("Felt", "Resin", "Rubber", "Wooden"),
    "sitting cat": ("Felt", "Resin", "Rubber"),
    "robin figure": ("Felt", "Resin", "Rubber", "Wooden"),
    "round whale": ("Felt", "Resin", "Rubber"),
} | dict.fromkeys(
    ("fire engine", "police car", "racing car", "taxi", "tow truck", "vintage car"),
    ("Bamboo", "Die-Cast", "Recycled Plastic", "Wooden"),
)
POWERS = ("Battery-Powered", "Plug-In", "Rechargeable", "USB-Powered")


def _fill(look: str, **own: str) -> tuple[str, pf.Measure]:
    svg = kit.render("star", kit.Fill(base="#6f8f4a"), params={"look": look, **own})
    assert sheet_extent.overrun(svg) == 0, (look, own)
    return svg, pf.measure(HALO.sub("", svg), pf.TURN_AREA)


@pytest.mark.parametrize("look", MATERIALS)
def test_each_material_of_a_toy_is_a_drawing_of_its_own_that_fills_half(look):
    drawn = {material: _fill(look, material=material) for material in MATERIALS[look]}
    assert len({svg for svg, _ in drawn.values()}) == len(MATERIALS[look])
    assert all(got.cover >= FLOOR and not got.flat for _, got in drawn.values()), look


@pytest.mark.parametrize("look", kit_night_lights.DRAWINGS)
def test_each_power_of_a_lamp_is_a_drawing_of_its_own_that_fills_half(look):
    drawn = {power: _fill(look, power=power) for power in POWERS}
    assert len({svg for svg, _ in drawn.values()}) == len(POWERS)
    assert all(got.cover >= FLOOR and not got.flat for _, got in drawn.values()), look


def test_only_felt_is_sewn():
    felt, wood = (_fill("stegosaurus", material=m)[0] for m in ("Felt", "Wooden"))
    assert "stroke-dasharray" in felt and "stroke-dasharray" not in wood


def test_only_a_usb_or_a_plug_in_lamp_has_a_lead():
    lead = f'stroke="{kit_night_lights.CORD}"'
    for look in ("bird night light", "cat night light", "dinosaur night light", "star lamp"):
        led = {power for power in POWERS if lead in _fill(look, power=power)[0]}
        assert led == {"Plug-In", "USB-Powered"}, look


def test_a_lamp_shows_the_port_the_battery_door_the_usb_plug_or_the_pins_of_its_own_power():
    port, brass, usb = 'fill="#4a5058"', f'fill="{kit_night_lights.BRASS}"', 'fill="#c9ced4"'
    marks = {"port": port, "door": 'fill="#dcd9d0"', "usb": usb, "pins": brass}
    for look in ("bird night light", "cat night light", "star lantern"):
        shown = {
            power: {name for name, mark in marks.items() if mark in _fill(look, power=power)[0]}
            for power in POWERS
        }
        assert shown == {
            "Battery-Powered": {"door"},
            "Plug-In": {"pins"},
            "Rechargeable": {"port"},
            "USB-Powered": {"usb"},
        }, look
    # The star's housing has a light sensor in the port's color, so only the others tell there.
    star = {power: _fill("star plug light", power=power)[0] for power in POWERS}
    assert [power for power in POWERS if brass in star[power]] == ["Plug-In"]
    assert [power for power in POWERS if usb in star[power]] == ["USB-Powered"]


def test_the_facets_of_a_star_lantern_are_shaded_in_turn_from_the_right_of_its_top():
    svg = _fill("star lantern")[0]
    shades = re.findall(r'<path d="M200,206 L[^"]*Z" fill="#000000" fill-opacity="([^"]+)"', svg)
    assert shades == ["0.17", "0.03"] * 5


def test_a_skin_is_laid_in_the_marks_of_its_material():
    lines = {m: len(kit_play_parts.skin("x", m, "#6f8f4a")) for m in ("Wooden", "Bamboo", "Felt")}
    assert lines == {"Wooden": 25, "Bamboo": 38, "Felt": 529}
    dots = {
        m: len(kit_play_parts.skin("x", m, "#6f8f4a"))
        for m in ("Rubber", "Recycled Plastic", "Resin", "Die-Cast", "Paper")
    }
    assert dots == {"Rubber": 1, "Recycled Plastic": 196, "Resin": 1, "Die-Cast": 1, "Paper": 0}
    resin, cast = (kit_play_parts.skin("x", m, "#6f8f4a")[0] for m in ("Resin", "Die-Cast"))
    assert "L56,400" in resin and "L176,400" in cast
    assert 'fill-opacity="0.2"' in resin and 'fill-opacity="0.26"' in cast


def test_a_toy_vehicle_runs_on_the_wheels_of_its_material():
    hubs = {m: kit_play_vehicles._hub(m) for m in MATERIALS["taxi"]}
    assert hubs == {
        "Bamboo": "wood",
        "Die-Cast": "alloy",
        "Recycled Plastic": "disk",
        "Wooden": "wood",
    }


def test_an_alloy_wheel_has_five_holes_a_wood_one_a_grain_ring_and_a_disk_neither():
    marks = {"hole": 'fill="#4a4f57"', "grain": f'stroke="{kit_play_vehicles.GRAIN}"'}
    shown, hubs = {}, {}
    for kind in ("alloy", "wood", "disk"):
        svg = "".join(kit_play_vehicles._wheel(200, 200, 100, "#abcdef", kind))
        shown[kind] = {name: svg.count(mark) for name, mark in marks.items()}
        hub = re.search(r'<path d="([^"]+)" fill="#abcdef"', svg)
        assert hub, kind
        box = sheet_extent.reach(
            f'<svg xmlns="http://www.w3.org/2000/svg"><path d="{hub[1]}"/></svg>'
        )
        assert box is not None, kind
        hubs[kind] = (box[2] - box[0]) / 2
    assert shown == {
        "alloy": {"hole": 5, "grain": 0},
        "wood": {"hole": 0, "grain": 1},
        "disk": {"hole": 0, "grain": 0},
    }
    assert hubs == pytest.approx({"alloy": 62, "wood": 66, "disk": 66}, abs=0.06)


def test_a_racing_cars_number_ring_is_its_color_or_the_trim_on_a_cream_car():
    """A cream ring would be lost on the cream roundel."""
    rings = {}
    for base in ("#c8312e", "#f4f1ea"):
        svg = "".join(
            kit_play_vehicles.racing_car(base, kit.Fill(base=base, accent="#123456"), None)
        )
        ring = [p for p in re.findall(r"<path[^>]*>", svg) if 'stroke-width="6"' in p]
        assert ring, base
        rings[base] = {c for p in ring for c in re.findall(r'stroke="(#[0-9a-f]{6})"', p)}
    assert "#c8312e" in rings["#c8312e"] and "#123456" not in rings["#c8312e"]
    assert "#123456" in rings["#f4f1ea"] and "#f4f1ea" not in rings["#f4f1ea"]


def test_a_product_of_another_type_says_nothing_of_a_power_or_a_material():
    rec = {
        "product_type": "Soft Toy",
        "title": "Plush Cat Soft Toy",
        "drawing": {"shape": "cat"},
        "attributes": [{"key": "material", "value": "Felt"}],
    }
    assert light_figure_looks.params(rec) == {}
    assert light_figure_looks.params(rec | {"product_type": "Toy Figure"}) == {"material": "Felt"}


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_picture_stays_on_the_sheet_and_clear_of_its_logo(ptype, shape):
    checked = 0
    for rec in _records(ptype, shape):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = house_styles.reach(style, rec["brand"])
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            assert sheet_extent.overrun(_svg(rec, sku)) == 0, rec["title"]
            svg = _svg(rec, sku, styled=True)
            defs = svg[svg.index("<defs>") : svg.index("</defs>") + 7] if "<defs>" in svg else ""
            product = svg[svg.index('<g class="product"') : svg.index('<g class="brand">')]
            box = sheet_extent.reach(
                f'<svg xmlns="http://www.w3.org/2000/svg">{defs}{product}</svg>'
            )
            assert box is not None, rec["title"]
            assert min(box) >= 0 and max(box) <= kit.SIZE, (rec["title"], box)
            if style.mark != house_styles.NO_MARK:
                assert box[1] >= top - 0.06, (rec["title"], box, top)
                assert box[3] <= kit.SIZE - bottom + 0.06, (rec["title"], box, bottom)
            checked += 1
    assert checked >= FEWEST[ptype, shape][1]


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_product_shows_its_color_and_its_label(ptype, shape):
    checked = 0
    for rec in _records(ptype, shape):
        label = rec["drawing"].get("label")
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            svg = _svg(rec, sku)
            base = image_release.colorway_drawing(rec, sku)["base"]
            assert f'fill="{base}"' in svg, (rec["title"], base)
            assert not label or f">{label}</text>" in svg, (rec["title"], label)
            checked += 1
    assert checked >= FEWEST[ptype, shape][1]


@pytest.mark.parametrize("draw", [kit_play_vehicles.taxi, kit_play_vehicles.tow_truck])
def test_a_vehicle_with_no_label_prints_no_word(draw):
    assert "<text" not in "".join(draw("#c8312e", kit.Fill(), None))
    assert ">Cab</text>" in "".join(draw("#c8312e", kit.Fill(), "Cab"))


def test_only_a_night_light_is_lit_from_inside():
    lit = 'fill="url(#play-glow)"'
    lamps, others = kit_night_lights.DRAWINGS, kit_play_figures.DRAWINGS
    others = others | kit_play_vehicles.DRAWINGS
    assert lamps and all(lit in "".join(d("#8fb8de", kit.Fill(), None)) for d in lamps.values())
    assert others and not any(
        lit in "".join(d("#8fb8de", kit.Fill(), None)) for d in others.values()
    )


@pytest.mark.parametrize("count", [3, 5])
@pytest.mark.parametrize("height", [200.0, 300.0])
def test_a_pack_of_cars_is_spread_until_it_is_the_shape_of_the_sheet(count, height):
    laid = pack_copies._risen(count, 340.0, height)
    assert len(laid) == count and laid[0][1] == 0
    wide = max(x + s * 170 for x, _, s in laid) - min(x - s * 170 for x, _, s in laid)
    tall = -min(y - s * height for _, y, s in laid)
    x0, y0, x1, y1 = pack_copies.AREA
    step = -laid[1 if count == 3 else 2][1] / height
    assert step <= pack_copies.MOST_RISE + 1e-9
    if step < pack_copies.MOST_RISE - 1e-9:
        assert tall / wide == pytest.approx((y1 - y0) / (x1 - x0))


def test_a_flat_or_a_tall_item_keeps_to_the_least_and_the_most_step():
    flat, tall = pack_copies._risen(3, 340.0, 60.0), pack_copies._risen(3, 100.0, 300.0)
    assert flat[1][1] == pytest.approx(-pack_copies.MOST_RISE * 60)
    assert tall == pack_copies.places(3, 100.0, 300.0)


def test_an_outline_passes_through_its_points_and_a_doubled_one_is_a_corner():
    square = [(0, 0), (0, 0), (90, 0), (90, 0), (90, 90), (90, 90), (0, 90), (0, 90)]
    corners = "M0,0 C0.0,0.0 90.0,0.0 90,0 C90.0,0.0 90.0,90.0 90,90 "
    assert kit_play_parts.blob(*square) == (
        corners + "C90.0,90.0 0.0,90.0 0,90 C0.0,90.0 0.0,0.0 0,0 Z"
    )
    smooth = kit_play_parts.blob((0, 0), (60, 0), (60, 60), (0, 60))
    assert smooth.startswith("M0,0 C10.0,-10.0 50.0,-10.0 60,0 ")


@pytest.mark.parametrize(
    ("d", "box"),
    [
        (kit_play_parts.oval(50, 40, 20, 10), (30, 30, 70, 50)),
        (kit_play_parts.box(10, 20, 30, 40, 5), (10, 20, 40, 60)),
        (kit_play_parts.drum(50, 20, 30, 40, 6), (20, 20, 80, 66)),
        (kit_play_parts.star(100, 100, 50, 25, 0.0), (52.4, 50, 147.6, 140.5)),
    ],
)
def test_a_part_reaches_as_far_as_its_sizes_say(d, box):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg"><path d="{d}"/></svg>'
    assert sheet_extent.reach(svg) == pytest.approx(box, abs=0.06)


def test_every_product_stands_level():
    why = {
        rec["title"]: orientation.level_because(rec)
        for ptype, shape in FEWEST
        for rec in _records(ptype, shape)
    }
    assert why["Plug-In Whale Night Light"] == why["Dinosaur Figure"] == "stands"
    assert why["Die-Cast Cars, Pack of 3"] == "pack"
    assert None not in why.values()


def test_every_light_runs_from_its_start_to_its_end():
    """A gradient with no stops paints nothing, so a toy would lose its highlight and its shadow."""
    lights = re.findall(r'Gradient id="play-(\w+)"[^>]*>(.*?)</', kit_play_parts.LIGHT)
    assert len(lights) == 8
    for name, stops in lights:
        offsets = [float(at) for at in re.findall(r'<stop offset="([\d.]+)"', stops)]
        assert len(offsets) >= 3, name
        assert offsets == sorted(offsets), name
        assert (offsets[0], offsets[-1]) == (0, 1), name
