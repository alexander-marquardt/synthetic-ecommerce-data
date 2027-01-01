"""Car air fresheners, microfiber towels, wash mitts, washer fluid, phone mounts, seat covers,
steering wheel covers and sun shades are drawn textured and fill half the product area (#1206).

Every SKU of their built templates is rendered on the plain sheet and measured with #1129's sweep
(``picture_fill_1129.measure``), at every size and pack it is sold in. None needs a floor under
half. Motor Oil and Coolant share the washer fluid's ``fluid_jug`` and keep the bytes they had."""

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
    car_goods_looks,
    house_styles,
    image_release,
    kit,
    kit_car_cabin,
    kit_car_goods,
    pack_copies,
    scale,
    sheet_extent,
    textured_looks,
)

FLOOR = 0.50
#: (product type, shape) -> the (products, SKUs) its built templates hold at least, so an emptied
#: type cannot pass unseen.
FEWEST = {
    ("Car Air Freshener", "air_freshener"): (65, 108),
    ("Microfiber Towel", "microfiber_towel"): (11, 122),
    ("Wash Mitt", "wash_mitt"): (8, 28),
    ("Windshield Washer Fluid", "fluid_jug"): (18, 54),
    ("Phone Mount", "phone_mount"): (32, 64),
    ("Seat Cover", "seat_cover"): (23, 225),
    ("Steering Wheel Cover", "steering_wheel_cover"): (14, 148),
    ("Sun Shade", "sun_shade"): (17, 45),
}


@functools.cache
def _products() -> dict[tuple[str, str], list[dict]]:
    found = collections.defaultdict(list)
    for rec in scale.templates():
        found[rec["product_type"], rec["drawing"]["shape"]].append(rec)
    return found


def _records(ptype: str, shape: str) -> list[dict]:
    found = _products()[ptype, shape]
    assert found, f"no built template is a {ptype} drawn as a {shape}"
    assert all(rec["skus"] for rec in found), f"a {ptype} holds no SKU"
    return found


@functools.cache
def _measured(svg: bytes) -> pf.Measure:
    """One measure per picture: several SKUs of a product draw the same one."""
    return pf.measure(svg, pf.TURN_AREA)


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_sku_is_textured_and_fills_half_the_product_area(ptype, shape):
    recs = _records(ptype, shape)
    short, checked = [], 0
    for rec in recs:
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            got = _measured(image_release.render(rec, sku, styled=False))
            checked += 1
            if got.cover < FLOOR or not got.highlight or not got.shadow or got.flat:
                short.append((rec["title"], sku["sku"], got))
    fewest = FEWEST[ptype, shape]
    assert len(recs) >= fewest[0] and checked >= fewest[1], (len(recs), checked)
    assert short == [], f"{len(short)} of {checked} {ptype} SKUs: {short[:3]}"


#: The other types of the shape -> the first 40 digits of the digest of their pictures.
KEPT = {
    "Motor Oil": "cc2f6db5811c882b72bf69e558f82c4f1f3725e0",
    "Coolant": "3900e9bebe4b5a308e76e5e912ee1d590e0519e3",
}


@pytest.mark.parametrize("ptype", KEPT)
def test_another_fluid_sold_in_the_jug_keeps_its_pictures(ptype):
    digest = hashlib.sha256()
    for rec in _records(ptype, "fluid_jug"):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            digest.update(image_release.render(rec, sku, styled=False))
    assert digest.hexdigest()[:40] == KEPT[ptype]


def _draw(look: str, base: str = "#3a6ea5", **own: str) -> str:
    return kit.render("car", kit.Fill("solid", base), params={"look": look, **own})


#: look -> the params its drawings are told apart by: every make the built templates sell, and one
#: value no drawing knows, which still draws.
MAKES = {
    "car scent": [
        {"style": style, "scent": scent}
        for style in ("card", "vent_clip", "gel_can")
        for scent in (*kit_car_goods.SCENTS, "Fresh Linen")
    ],
    "microfiber": [
        {"style": "folded", "towel_type": "Drying Towel"},
        {"style": "stack", "towel_type": "All-Purpose Cloth"},
        {"style": "stack", "towel_type": "Glass Cloth"},
    ],
    "wash pile": [{"style": "chenille"}, {"style": "lambswool"}],
    "washer jug": [
        {"blend": blend, "fluid_form": form}
        for blend in ("All-Season", "De-Icer", "Bug Remover")
        for form in ("Ready to Use", "Concentrate")
    ],
    "phone cradle": [
        {"style": "vent", "mount_position": "Air Vent", "hold_type": "Spring Clamp"},
        {"style": "vent", "mount_position": "CD Slot", "hold_type": "Spring Clamp"},
        {"style": "vent", "mount_position": "Air Vent", "hold_type": "Motorized Clamp",
         "make": "Wireless Charging"},
        {"style": "suction", "mount_position": "Dashboard", "hold_type": "Spring Clamp"},
        {"style": "suction", "mount_position": "Windshield", "hold_type": "Spring Clamp"},
        {"style": "suction", "mount_position": "Windshield", "hold_type": "Spring Clamp",
         "make": "Long Arm"},
        {"style": "cup_holder", "mount_position": "Cup Holder", "hold_type": "Spring Clamp"},
        {"style": "magnetic", "mount_position": "Air Vent", "hold_type": "Magnetic"},
        {"style": "magnetic", "mount_position": "Air Vent", "hold_type": "Magnetic",
         "make": "Wireless Charging"},
        {"style": "magnetic", "mount_position": "Dashboard", "hold_type": "Magnetic"},
    ],
    "fitted seat": [
        {"style": style, "material": material}
        for style in ("bucket", "bench")
        for material in ("Neoprene", "Faux Leather", "Polyester Mesh", "Canvas",
                         "Faux Sheepskin", "Polyester", "Quilted Polyester")
    ],
    "wheel wrap": [
        {"style": "stitched", "material": "Faux Leather"},
        {"style": "stitched", "material": "Microfiber Suede"},
        {"style": "grip", "material": "Silicone"},
        {"style": "grip", "material": "Rubber"},
    ],
    "sun reflector": [
        {"style": "accordion"},
        {"style": "accordion", "make": "Reflective Bubble"},
        {"style": "twist"},
        {"style": "umbrella"},
        {"style": "side"},
    ],
}  # fmt: skip


@pytest.mark.parametrize("look", MAKES)
def test_each_make_is_a_drawing_of_its_own_that_fills_half(look):
    drawn = [_draw(look, **own) for own in MAKES[look]]
    assert len(set(drawn)) == len(MAKES[look])
    for own, svg in zip(MAKES[look], drawn, strict=True):
        got = pf.measure(svg, pf.TURN_AREA)
        assert got.cover >= FLOOR and not got.flat, (own, got)
        assert sheet_extent.overrun(svg) == 0, own


def test_every_template_sells_a_make_listed_here():
    """A make a template adds, whose drawing nothing here looks at, is named."""
    sold: dict[str, list[dict]] = collections.defaultdict(list)
    for category in FEWEST:
        for rec in _records(*category):
            own = textured_looks.params(rec) | (rec["drawing"].get("params") or {})
            look = own.pop("look")
            if own not in sold[look]:
                sold[look].append(own)
    assert set(sold) == set(car_goods_looks.LOOKS.values()) == set(MAKES)
    assert [
        (look, own) for look, all_ in sold.items() for own in all_ if own not in MAKES[look]
    ] == []


@pytest.mark.parametrize(
    ("title", "key", "value"),
    [
        ("Vanilla Sky Pine Hanging Car Air Freshener", "scent", "Pine"),
        ("De-Icer Pro Bug Remover Windshield Washer Fluid", "blend", "Bug Remover"),
        ("Magnetic North Air Vent Phone Mount", "hold_type", "Spring Clamp"),
        ("Leather Lane Breathable Mesh Seat Covers", "material", "Polyester Mesh"),
        ("Neoprene Seat Covers, Warmer than Sheepskin", "material", "Neoprene"),
        ("Leather Grain Silicone Steering Wheel Cover", "material", "Silicone"),
    ],
)
def test_a_drawing_follows_the_record_where_its_title_misleads(title, key, value):
    found = [rec for category in FEWEST for rec in _records(*category) if rec["title"] == title]
    assert len(found) == 1, title
    assert textured_looks.params(found[0])[key] == value


def test_only_these_types_get_a_car_look_and_a_make_is_read_from_the_title():
    rec = {"product_type": "Motor Oil", "title": "Motor Oil", "drawing": {"shape": "fluid_jug"}}
    assert car_goods_looks.params(rec) == {} and textured_looks.look(rec) is None
    shade = {"product_type": "Sun Shade", "title": "Sun Shade", "drawing": {"shape": "sun_shade"}}
    assert car_goods_looks.params(shade) == {}
    bubble = shade | {"title": "Reflective Bubble Windshield Sun Shade"}
    assert car_goods_looks.params(bubble) == {"make": "Reflective Bubble"}


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_picture_shows_its_color_and_each_item_of_its_pack(ptype, shape):
    checked = 0
    for rec in _records(ptype, shape):
        assert rec["skus"], f"{rec['title']} holds no SKU"
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False).decode()
            base = image_release.colorway_drawing(rec, sku)["base"]
            assert f'="{base}"' in svg, (rec["title"], base)
            n = pack_copies.count(rec, sku)
            assert svg.count('class="pack-copy"') == (n if n > 1 else 0), (rec["title"], n)
            checked += 1
    assert checked >= FEWEST[ptype, shape][1]


@pytest.mark.parametrize(("ptype", "shape"), FEWEST)
def test_every_picture_stays_on_the_sheet_and_clear_of_its_logo(ptype, shape):
    checked = 0
    for rec in _records(ptype, shape):
        style = house_styles.HOUSE_STYLES[rec["brand"]]
        top, bottom = house_styles.reach(style, rec["brand"])
        assert rec["skus"], f"{rec['title']} holds no SKU"
        seen = set()
        for sku in rec["skus"]:
            spec = (sku.get("pack_size"), sku.get("net_volume_ml"))
            checked += 1
            if spec in seen:  # a color moves no outline
                continue
            seen.add(spec)
            plain = image_release.render(rec, sku, styled=False).decode()
            assert sheet_extent.overrun(plain) == 0, rec["title"]
            svg = image_release.render(rec, sku, styled=True).decode()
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
    assert checked >= FEWEST[ptype, shape][1]


def _painted(svg: str, x: float, y: float) -> bool:
    return pf.measure(svg, (x - 4, y - 4, x + 4, y + 4)).cover > 0


def test_the_jugs_handle_and_the_wheels_rim_are_open():
    jug = _draw("washer jug", blend="De-Icer")
    assert not _painted(jug, 258, 116) and _painted(jug, 258, 82) and _painted(jug, 258, 152)
    wheel = _draw("wheel wrap", material="Faux Leather")
    assert not _painted(wheel, 200, 96) and _painted(wheel, 200, 50) and _painted(wheel, 200, 196)


def test_a_bigger_jug_is_drawn_bigger():
    rec = _records("Windshield Washer Fluid", "fluid_jug")[0]
    covers = [
        _measured(image_release.render(rec, sku, styled=False)).cover
        for sku in sorted(rec["skus"], key=lambda s: int(s["net_volume_ml"]))
    ]
    assert len(covers) == 3 and covers == sorted(set(covers))


def test_a_jug_shows_what_its_fluid_is_for():
    flake, sun, struck = "rotate(300)", 'fill="#f4b93a"', 'stroke="#c8312e"'
    marks = {
        blend: [m in _draw("washer jug", blend=blend) for m in (flake, sun, struck)]
        for blend in ("All-Season", "De-Icer", "Bug Remover")
    }
    assert marks == {
        "All-Season": [True, True, False],
        "De-Icer": [True, False, False],
        "Bug Remover": [False, False, True],
    }
    water = 'fill="#a9d3ec"'
    assert water in _draw("washer jug", fluid_form="Concentrate")
    assert water not in _draw("washer jug", fluid_form="Ready to Use")


def test_a_mount_shows_what_holds_the_phone_and_whether_it_charges():
    bolt, jaw = 'fill="#7df0ae"', kit_car_cabin._arms("#112233", kit.Fill("solid", "#112233"), True)
    clamp = kit_car_cabin._arms("#112233", kit.Fill("solid", "#112233"), False)
    assert "".join(jaw).count('fill="#112233"') == 3 and "".join(clamp).count('fill="#112233"') == 2
    assert bolt in _draw("phone cradle", hold_type="Motorized Clamp", make="Wireless Charging")
    assert bolt not in _draw("phone cradle", hold_type="Spring Clamp")
    route = 'stroke="#2f7be0"'
    assert route in _draw("phone cradle") and route not in _draw(
        "phone cradle", make="Wireless Charging"
    )
    magnet = 'stroke="#d6402f"'
    assert magnet in _draw("phone cradle", style="magnetic")
    lead = 'stroke="#e9ecef"'
    plain = _draw("phone cradle", style="magnetic")
    charging = _draw("phone cradle", style="magnetic", make="Wireless Charging")
    assert magnet not in charging and lead in charging and lead not in plain


def test_a_sheepskin_seat_is_wool_all_over_and_any_other_has_sewn_panels():
    def stitched(material: str) -> bool:
        return "stroke-dasharray" in _draw("fitted seat", style="bucket", material=material)

    assert stitched("Canvas") and stitched("Faux Leather") and not stitched("Faux Sheepskin")


def test_a_bench_has_its_zip_or_its_pet_sheets_straps():
    strap, zipped = 'stroke="#23272d"', 'stroke="#59606a"'
    plain = _draw("fitted seat", style="bench", material="Polyester")
    pet = _draw("fitted seat", style="bench", material="Quilted Polyester")
    assert zipped in plain and strap not in plain
    assert pet.count(strap) == 2 and zipped not in pet


def test_only_a_sewn_wheel_cover_is_laced_and_only_a_rubber_one_has_knobs():
    laced = f'stroke="{kit._tint("#3a6ea5", 0.7)}"'
    knob = f'fill="{kit._shade("#3a6ea5", 0.55)}"'
    shown = {
        own["material"]: (laced in _draw("wheel wrap", **own), knob in _draw("wheel wrap", **own))
        for own in MAKES["wheel wrap"]
    }
    assert shown == {
        "Faux Leather": (True, False),
        "Microfiber Suede": (True, False),
        "Silicone": (False, False),
        "Rubber": (False, True),
    }


def test_a_mitt_is_round_at_the_fingers_and_straight_down_the_palm():
    assert kit_car_goods._half(28) == 0 and kit_car_goods._half(150) == 124
    assert kit_car_goods._half(290) == 124 and 60 < kit_car_goods._half(50) < 110


def test_an_ellipse_drawn_the_other_way_is_cut_out():
    d = kit_car_cabin.hole(50, 40, 20, 10)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg"><path d="{d}"/></svg>'
    assert sheet_extent.reach(svg) == pytest.approx((30, 30, 70, 50), abs=0.06)


def test_a_stitch_is_dashed_and_every_second_pleat_is_lighter():
    assert 'stroke-dasharray="5 4"' in kit_car_cabin.dashed("M0,0 L9,9", 2, "#ffffff", "5 4")
    svg = _draw("sun reflector", style="accordion")
    light = len(re.findall(f'fill="{kit._tint(kit_car_cabin.FOIL, 0.35)}"', svg))
    dark = len(re.findall(f'fill="{kit._shade(kit_car_cabin.FOIL, 0.14)}"', svg))
    assert (light, dark) == (6, 6)


def test_a_mount_stands_on_the_base_its_position_names():
    marks = {
        "vent blade": 'fill="#565d67"',
        "gel": 'fill="#7fb6c9"',
        "leaning cup": "rotate(-24 96 316)",
        "slot blade": "M70,322 L330,322",
        "fins": 'fill="#4b525c"',
        "sticker": 'fill="#c8463a"',
        "reach": "scale(.91)",
        "steel rod": "M232,222 L262,246 L170,318 L142,290 Z",
        "motor lamp": 'fill="#4fd08a"',
    }
    shown = []
    for own in MAKES["phone cradle"]:
        svg = _draw("phone cradle", **own)
        shown.append({name for name, mark in marks.items() if mark in svg})
    assert shown == [
        {"vent blade"},
        {"slot blade"},
        {"vent blade", "motor lamp"},
        {"gel"},
        {"gel", "leaning cup"},
        {"gel", "leaning cup", "reach", "steel rod"},
        {"fins"},
        {"vent blade"},
        {"vent blade"},
        {"sticker"},
    ]


def test_a_charging_phone_shows_a_dark_screen():
    dark = f'fill="{kit_car_cabin.GLASS}"'
    assert dark in "".join(kit_car_cabin._phone(True))
    assert dark not in "".join(kit_car_cabin._phone(False))


def test_each_cover_material_is_laid_in_its_own_marks():
    marks = {
        "Faux Leather": 'stroke-width="3.4"',
        "Polyester Mesh": 'fill-opacity="0.75"',
        "Canvas": 'stroke-width="1.5"',
        "Quilted Polyester": 'stroke-dasharray="5 4"',
        "Faux Sheepskin": kit_car_goods.LOCKS[0],
        "Neoprene": 'fill-opacity="0.55"',
        "Polyester": 'stroke-width="2"',
    }
    area = (76, 96, 326, 278)
    for material in marks:
        drawn = "".join(kit_car_cabin._fabric("x", material, "#3a6ea5", area))
        found = {name for name, mark in marks.items() if mark in drawn}
        assert material in found and found <= {material, "Polyester"}, material


def test_leather_and_neoprene_seats_shine_and_the_others_are_matte():
    glossy = {
        material: "url(#play-slab)" in _draw("fitted seat", style="bucket", material=material)
        for material in ("Faux Leather", "Neoprene", "Canvas", "Polyester Mesh", "Faux Sheepskin")
    }
    assert [m for m, shines in glossy.items() if shines] == ["Faux Leather", "Neoprene"]


def test_a_bench_has_covered_headrests_unless_it_is_a_pet_sheet():
    grey = 'fill="#5a616b"'
    assert grey not in _draw("fitted seat", style="bench", material="Polyester")
    pet = _draw("fitted seat", style="bench", material="Quilted Polyester")
    assert pet.count(grey) == 3
    lights = re.findall(r'class="light"[^>]*url\(#play-(\w+)\)', pet)
    assert lights[3:5] == ["matte", "slab"]  # the back, then the seat, after three headrests


def test_suede_is_dull_and_rubber_is_the_darker_of_the_two_grips():
    bright = {
        own["material"]: 'stroke-width="11" stroke-linejoin="round" stroke-linecap="round" '
        'stroke-opacity="0.42"' in _draw("wheel wrap", **own)
        for own in MAKES["wheel wrap"]
    }
    assert [m for m, shines in bright.items() if not shines] == ["Microfiber Suede"]
    dull = _draw("wheel wrap", material="Microfiber Suede")
    assert 'stroke-opacity="0.22"' in dull and 'stroke-width="7"' in dull
    dots = {
        m: f'fill="{kit._shade("#3a6ea5", 0.6)}"' in _draw("wheel wrap", style="grip", material=m)
        for m in ("Silicone", "Rubber")
    }
    assert dots == {"Silicone": False, "Rubber": True}


def test_a_shades_pleats_stand_in_turn_and_only_the_bubble_one_has_bubbles():
    pleated = _draw("sun reflector", style="accordion")
    bubble = _draw("sun reflector", style="accordion", make="Reflective Bubble")
    lit, dim = kit._tint(kit_car_cabin.FOIL, 0.35), kit._shade(kit_car_cabin.FOIL, 0.14)
    faces = re.findall(f'fill="({lit}|{dim})"', pleated)
    assert faces == [dim, lit] * 6
    assert 'fill-opacity="0.85"' in bubble and 'fill-opacity="0.85"' not in pleated
    assert "M28.0,85 L56.7,97 L56.7,315" in pleated  # the edge zigzags: up, then down
    creases = re.search(r'd="(M32\.0,112 l[^"]*)"', pleated)
    assert creases and creases[1].startswith("M32.0,112 l18.7,7 ")
    assert "M60.7,112 l18.7,-7 " in creases[1]


def test_the_front_round_is_the_lighter_and_an_umbrellas_panels_are_shaded_in_turn():
    rounds = re.findall(
        "|".join(f'fill="({kit._shade(kit_car_cabin.FOIL, t)})"' for t in (0.16, 0.06)),
        _draw("sun reflector", style="twist"),
    )
    assert [bool(back) for back, _ in rounds] == [True, False]
    svg = _draw("sun reflector", style="umbrella")
    panels = re.search(r'd="(M200,150 L44,106 L128,68 Z[^"]*)"', svg)
    assert panels and panels[1].count("Z") == 5
    assert svg.count(f'fill="{kit_car_cabin.STEEL}"') == 7  # the tips that hang free


def test_a_glass_cloth_is_a_waffle_and_any_other_is_looped():
    loop = "q5,-7 8,0"
    looped = {
        kind: loop in _draw("microfiber", style="stack", towel_type=kind)
        for kind in ("Glass Cloth", "All-Purpose Cloth")
    }
    assert looped == {"Glass Cloth": False, "All-Purpose Cloth": True}
    towel = _draw("microfiber", style="folded", towel_type="Drying Towel")
    assert "q7,-8 11,1" in towel and loop not in towel
    layers = re.findall(r'd="M(\d+),(\d+) Q200,\d+ \d+,\d+ Q', towel)
    assert layers[1:9:2] == [("36", "312"), ("34", "284"), ("36", "256"), ("34", "228")]


def test_a_lambswool_mitt_is_wool_and_a_chenille_one_is_noodles():
    wool = {style: kit_car_goods.LOCKS[0] in _draw("wash pile", style=style)
            for style in ("lambswool", "chenille")}  # fmt: skip
    assert wool == {"lambswool": True, "chenille": False}
    rows = kit_car_goods._noodles(kit.Fill("solid", "#3a6ea5"))
    firsts = [float(re.search(r'd="M([\d.]+),', row)[1]) for row in rows[::3]]  # type: ignore[index]
    assert len(firsts) == 11
    low, next_low = firsts[:2]  # rows 10 and 9 are as wide as each other, set 6 apart
    assert low - next_low == pytest.approx(-6, abs=0.1)


def test_rows_of_loops_and_dots_are_set_half_a_step_apart():
    assert kit_car_goods._scatter(0, 0, 10, 10, 10, 10) == [(0, 0), (10, 0), (5, 10), (15, 10)]
    dots = kit_car_cabin._dots(0, 0, 20, 20, 10, 2)
    assert re.findall(r"M(-?\d+),(\d+)", dots) == [
        ("-2", "0"),
        ("8", "0"),
        ("3", "10"),
        ("13", "10"),
    ]


def test_wool_has_a_shade_and_a_light_for_each_lock_and_a_glint_on_every_second():
    marks = kit_car_goods.wool([(0, 0), (20, 0), (40, 0), (60, 0), (80, 0)], "#3a6ea5")
    assert [sum(mark.count(lock) for lock in kit_car_goods.LOCKS) for mark in marks] == [5, 5, 3]
    assert [
        kit_car_goods.LOCKS.index(lock) for lock in re.findall(r" (q[^M\"]+?)(?= M|\")", marks[1])
    ] == [0, 1, 1, 0, 1]


def test_lavender_is_lit_from_the_left():
    sprig = "".join(kit_car_goods._lavender())
    left = re.search(r'd="M-14\.5,[^"]*" fill="([^"]+)"', sprig)
    assert left and left[1] == "#a78ccb"


def test_locks_of_wool_lie_on_the_mitt_and_in_staggered_rows_on_a_seat():
    light = kit_car_goods._curls(kit.Fill("solid", "#3a6ea5"))[4]
    spots = [(float(x), float(y)) for x, y in re.findall(r"M([-\d.]+),([-\d.]+) q", light)]
    assert len(spots) > 200
    assert all(abs(x - 200) <= kit_car_goods._half(y) + 10 for x, y in spots)
    seat = kit_car_cabin._fabric("x", "Faux Sheepskin", "#3a6ea5", (0, 0, 17, 26))[1]
    assert re.findall(r"M([-\d.]+),([-\d.]+) q", seat) == [("0", "0"), ("13", "16")]
