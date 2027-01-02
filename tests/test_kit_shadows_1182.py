"""Every kit's shadow is drawn by the one shared step, level or turned (gen#1182, slice 2).

Slice 1 lifted the shadows labelled ``class="ground"`` out of a turned drawing and drew one flat
ellipse in their place (:mod:`ground_shadow`). The other kits drew their shadow unlabelled, a
translucent black ellipse from a ``_shadow`` helper or written inline, so it still turned with the
product; and a level picture kept whatever shadow its kit drew. These tests read every registered
shape: its kit labels each shadow it draws, and its picture, level or turned, in a house style or
on the plain sheet, shows only the step's shadow. A turned product of each newly labelled shape
then meets slice 1's checks (``test_flat_shadow_1182._check``).
"""

from __future__ import annotations

import functools
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import ground_shadow, kit, orientation, scale
from synthetic_ecommerce_data.domains.retail import house_styles as hs
from test_flat_shadow_1182 import _check

#: The shapes whose kit drew its shadow unlabelled and that the catalogue draws turned, and those
#: of each ``data/kit_shadows_1182/<family>.json``, so a new family edits no shared line (#1202).
NEWLY_LABELLED: tuple[str, ...] = (
    "action_figure", "all_in_one", "baby_blanket", "bath_towel", "bed_pillow", "bikini_bottoms",
    "bikini_top", "board_game", "bowl", "boxers", "brick_box", "building_set", "casserole",
    "changing_robe", "chopping_board", "colander", "cover_up", "craft_kit", "craft_tub", "cushion",
    "doll", "doll_box", "dressing_gown", "drinking_glass", "frying_pan", "grill_press",
    "handheld_fan", "jigsaw", "kettle", "kids_swimsuit", "kitchen_knife", "kitchen_utensil",
    "knickers", "laundry_basket", "learning_toy", "mens_pants", "mop", "nappy_caddy", "plate",
    "puddlesuit", "role_play", "saucepan", "shapewear", "shoe", "sleepsuit", "slip", "snowsuit",
    "storage_box", "swim_bottoms", "swim_shorts", "swimsuit", "tankini", "vest", "wooden_toy",
    *(
        shape
        for path in sorted((Path(__file__).parent / "data/kit_shadows_1182").glob("*.json"))
        for shape in json.loads(path.read_text(encoding="utf-8"))["shapes"]
    ),
)  # fmt: skip
#: kit_cleaning's shapes that #1213 stands on a labelled shadow; the catalogue draws them turned.
CLEANING_1213 = ("angled_bottle", "jug", "squeeze_bottle")
#: kit_goods', kit_plain_goods' and kit_sewing's shapes that #1212 redraws on a labelled shadow;
#: the catalogue draws them turned.
GOODS_1212 = ("plant_pot", "pump", "sewing_thread", "mesh_bag")
#: kit_toys_play's and kit_toy_word_decoys' shapes that #1209 redraws on a labelled shadow; the
#: catalogue draws them turned.
TOYS_1209 = ("marble_run", "water_gun", "glue_gun", "caulking_gun", "kitchen_scales")
#: kit_toys_play's and kit_toy_word_decoys' shapes that #1548 redraws on a labelled shadow; the
#: catalogue draws them turned.
GAMES_1548 = ("card_game", "gift_card")
#: kit_outdoor_winter's shapes that #1202 (slice 2) redraws standing on a labelled shadow; the
#: catalogue draws them turned.
OUTDOOR_1202 = ("bottle_insul", "hiking_backpack")
#: kit_audio's, kit_gaming's, kit_gadgets', kit_smart_home's, kit_office's, kit_printers' and
#: kit_electronics' shapes that #1210 redraws on a labelled shadow; the catalogue draws them turned.
ELECTRONICS_1210 = (
    "doorbell_camera", "game_controller", "gaming_headset", "headphones", "ink_cartridge",
    "power_bank", "school_backpack", "smart_plug", "smartwatch", "webcam",
    # slice 3: kit_electronics
    "basic_phone", "cable", "charger", "dishwasher_tablets", "e_reader", "earbuds", "keyboard",
    "laptop", "laptop_sleeve", "memory_card", "mouse", "phone_case", "screen_protector",
    "smartphone",
    # gen#1549 slice 3: the tablet
    "tablet",
)  # fmt: skip
#: kit_hair's, kit_grooming's, kit_bath_shave's, kit_beauty's and kit_skin's shapes that #1207
#: redraws on a labelled shadow; the catalogue draws them turned.
PERSONAL_CARE_1207 = (
    "hair_dryer", "hair_straightener", "hairbrush", "razor", "toothpaste", "wash_bottle",
    # slice 2: kit_beauty and kit_skin
    "aftershave", "body_mist", "facial_cleanser", "mascara", "nail_polish", "primer", "serum",
    "setting_spray", "sun_cream", "talc",
    # slice 3: kit_health and kit_health_care
    "bp_monitor", "eye_drop_bottle", "first_aid_kit", "plaster_box", "supplement_bottle",
    "thermometer", "walking_stick",
    # gen#1547 slice 2: the film pack of incontinence pads
    "pad_pack",
)  # fmt: skip
#: kit_decor_pieces' shape that #1372 redraws standing on a labelled shadow; the catalogue draws
#: it turned.
DECOR_1372 = ("faux_floral",)
#: kit_flowers' shapes that #1372 redraws standing on a labelled shadow; the catalogue draws them
#: turned.
PLANTS_1372 = ("cut_flowers", "house_plant", "plant_food")
#: The shapes of kit_bags, kit_bags_carry and the card holder that #1372 redraws standing on a
#: labelled shadow; the catalogue draws them turned.
BAGS_1372 = (
    "belt_bag", "card_holder", "clutch_bag", "crossbody_bag", "laptop_bag", "messenger_bag",
    "shoulder_bag",
)  # fmt: skip
#: The needles and the hook of kit_sewing_tools that #1372 redraws lying on a labelled shadow; the
#: catalogue draws them turned.
SEWING_1372 = ("crochet_hook", "knitting_needles")
#: kit_lowerbody's shapes that #1189 redraws standing on a labelled shadow; the catalogue draws
#: them turned.
LOWERBODY_1189 = ("cycling_shorts", "joggers", "leggings", "shorts", "skirt", "tracksuit")
#: gen#1189, slice 2: the dresses and the trousers.
DRESSES_TROUSERS_1189 = ("dress", "shirt_dress", "trousers")
#: kit_cups' shapes that #1208 (slice 3) redraws standing on a labelled shadow; the catalogue draws
#: them turned (the espresso cup set is a pack, drawn level).
CUPS_1208 = ("measuring_cup", "party_cup", "sippy_cup", "tea_cup", "travel_cup", "tumbler")
#: kit_lunch's shapes (#1517), drawn standing on a labelled shadow.
LUNCH_1517 = ("dip_tub", "sandwich_pack", "soup_pot")
#: kit_cold_drinks' shapes (#1517), drawn standing on a labelled shadow.
COLD_DRINKS_1517 = ("flavored_milk", "iced_tea", "kombucha", "slim_can", "still_water")
#: kit_bakery_chilled's turned shapes (#1517), drawn standing on a labelled shadow.
BAKERY_CHILLED_1517 = ("cream_pot", "salad_bowl")
#: kit_snack_gaps' turned shapes (#1517), drawn standing on a labelled shadow.
SNACK_GAPS_1517 = ("cracker_box", "fruit_pouch", "jerky_pouch", "protein_tub", "tortilla_bag")

#: The mug #1522 redraws standing on a labelled shadow; the catalogue draws it turned.
MUGS_1522 = ("gift_mug",)
#: The weights and the floor pump #1202's fifth slice redraws on a labelled shadow; the
#: catalogue draws them turned.
WEIGHTS_1202 = ("bike_pump", "dumbbell", "kettlebell")
#: kit_garden's shapes that #1201 stands on a labelled shadow; the catalogue draws them turned.
GARDEN_1201 = ("garden_hose", "grass_trimmer", "potted_herb")
#: kit_sports' swimming, camping and ball-sport shapes that #1202 (slice 3) redraws on a labelled
#: shadow; the catalogue draws them turned.
CAMP_SWIM_1202 = (
    "baseball", "kickboard", "lantern", "resistance_band", "swim_armbands", "swim_cap",
    "tennis_racket",
)  # fmt: skip
#: kit_basic_clothing's garments (#1450), drawn lying on a labelled shadow; the catalogue draws
#: them turned.
BASIC_CLOTHING_1450 = (
    "baby_trousers", "girls_skirt", "kids_underwear", "leotard", "overalls", "romper",
    "snow_trousers",
)  # fmt: skip
#: Slice 1's shapes, which labelled their shadow already.
SLICE_1 = (
    "produce_pile", "punnet", "loaf", "chocolate_box", "hot_chocolate", "milk_carton", "milk_jug",
    "wine_bottle", "beer", "soft_drink",
)  # fmt: skip
#: A shadow as a kit draws one: an ellipse in a dark ink, laid on translucent.
_ELLIPSE = re.compile(r"<ellipse\b[^>]*>")
_DARK = ("#000000", "#000", "black", kit.INK)
_FILL = kit.Fill("solid", "#88aacc", "#335577")
#: The step's own shadow, painted with its gradient.
_STEP = re.compile(r'<ellipse class="ground" [^>]*fill="url\(#ground-[^"]+\)"/>')


def _unlabelled(svg: str) -> list[str]:
    """The ellipses in ``svg`` that are drawn as a shadow but carry no ``class="ground"``."""
    out = []
    for el in _ELLIPSE.findall(svg):
        fill = re.search(r'\bfill="([^"]+)"', el)
        alpha = re.search(r'\b(?:fill-)?opacity="([\d.]+)"', el)
        dark = fill is not None and fill.group(1).lower() in _DARK
        if dark and alpha and float(alpha.group(1)) < 0.5 and 'class="ground"' not in el:
            out.append(el)
    return out


def test_every_kit_labels_the_shadow_it_draws() -> None:
    found = {}
    for shape, draw in kit.shapes().items():
        drawn = "".join(kit._drawn(draw, _FILL.base, _FILL, None, None))
        if bad := _unlabelled(drawn):
            found[shape] = bad
    assert found == {}


def _brand() -> tuple[str, hs.HouseStyle]:
    """A brand whose house style has a logo, so its picture is placed clear of it."""
    return next((b, s) for b, s in hs.HOUSE_STYLES.items() if s.mark != hs.NO_MARK)


@pytest.mark.parametrize("angle", [0, 12, -90])
def test_no_kit_drawn_shadow_is_left_in_a_house_style_picture(angle: float) -> None:
    brand, style = _brand()
    found = {}
    for shape in kit.shapes():
        svg = kit.render(shape, _FILL, brand=brand, uid="u", style=style, angle=angle)
        grounds = svg.count('class="ground"')
        if _unlabelled(svg) or grounds > 1 or grounds != len(_STEP.findall(svg)):
            found[shape] = re.findall(r'<ellipse class="ground"[^>]*>', svg) + _unlabelled(svg)
    assert found == {}


def test_no_kit_drawn_shadow_is_left_on_the_plain_sheet() -> None:
    found = {}
    for shape in kit.shapes():
        svg = kit.render(shape, _FILL, brand="Plain", uid="u")
        grounds = svg.count('class="ground"')
        if _unlabelled(svg) or grounds > 1 or grounds != len(_STEP.findall(svg)):
            found[shape] = re.findall(r'<ellipse class="ground"[^>]*>', svg) + _unlabelled(svg)
    assert found == {}


def test_a_level_picture_stands_on_the_steps_shadow() -> None:
    """A level towel stack, whose kit drew its own shadow, stands on the one the step draws."""
    brand, style = _brand()
    svg = kit.render("bath_towel", _FILL, brand=brand, uid="u", style=style)
    assert len(_STEP.findall(svg)) == 1 and 'class="turn"' not in svg


def test_a_level_shadow_keeps_to_its_kits_sheet() -> None:
    """A level drawing as wide as the 400-unit sheet and standing on its foot stands on a shadow
    that ends at the sheet's edges, so the plain sheet draws nothing past them."""
    figure = '<path d="M0,200 L400,200 L400,396 L0,396 Z"/>'
    drawing = ground_shadow.ellipse(200, 396, 200, 9) + figure
    shadow, rest = ground_shadow.turned(drawing, "", "", "u")
    assert rest == figure
    el = ET.fromstring(f"<g>{shadow}</g>").find("ellipse")
    assert el is not None
    cx, cy, rx, ry = (float(el.get(k, 0)) for k in ("cx", "cy", "rx", "ry"))
    assert cx - rx >= 0 and cx + rx <= ground_shadow.SHEET, (cx, rx)
    assert cy + ry <= ground_shadow.SHEET and ry > 0, (cy, ry)


@functools.cache
def _turned() -> dict[str, dict]:
    """The first product of each shape the catalogue draws turned."""
    out: dict[str, dict] = {}
    for rec in scale.templates():
        if orientation.drawn_angle(rec):
            out.setdefault(rec["drawing"]["shape"], rec)
    return out


def test_the_newly_labelled_shapes_are_every_turned_shape_with_a_shadow() -> None:
    """Every shape drawn turned whose kit draws a shadow is one of slice 1's or listed here
    (``NEWLY_LABELLED``, ``CLEANING_1213``, ``GOODS_1212``, ``TOYS_1209``,
    ``GAMES_1548``, ``OUTDOOR_1202`` or
    ``ELECTRONICS_1210``, ``PERSONAL_CARE_1207``, ``DECOR_1372``,
    ``PLANTS_1372``, ``BAGS_1372``, ``SEWING_1372``, ``CUPS_1208``,
    ``LOWERBODY_1189``, ``DRESSES_TROUSERS_1189``, ``LUNCH_1517``,
    ``COLD_DRINKS_1517``, ``BAKERY_CHILLED_1517``, ``MUGS_1522``, ``WEIGHTS_1202``,
    ``GARDEN_1201``, ``CAMP_SWIM_1202``, ``SNACK_GAPS_1517`` or ``BASIC_CLOTHING_1450``)."""
    shadowed = {
        shape
        for shape in _turned()
        if 'class="ground"'
        in "".join(kit._drawn(kit.shapes()[shape], _FILL.base, _FILL, None, None))
    }
    labelled = set(NEWLY_LABELLED) | set(CLEANING_1213) | set(GOODS_1212) | set(TOYS_1209)
    labelled |= set(GAMES_1548)
    labelled |= set(OUTDOOR_1202)
    expected = labelled | set(ELECTRONICS_1210) | set(PERSONAL_CARE_1207) | set(DECOR_1372)
    expected |= set(PLANTS_1372) | set(BAGS_1372) | set(SEWING_1372) | set(CUPS_1208)
    expected |= set(LOWERBODY_1189) | set(DRESSES_TROUSERS_1189) | set(LUNCH_1517) | set(MUGS_1522)
    expected |= set(COLD_DRINKS_1517) | set(BAKERY_CHILLED_1517) | set(GARDEN_1201)
    expected |= set(CAMP_SWIM_1202) | set(BASIC_CLOTHING_1450) | set(WEIGHTS_1202)
    expected |= set(SNACK_GAPS_1517)
    assert shadowed - set(SLICE_1) == expected


@pytest.mark.parametrize(
    "shape",
    NEWLY_LABELLED
    + CLEANING_1213
    + GOODS_1212
    + TOYS_1209
    + GAMES_1548
    + OUTDOOR_1202
    + ELECTRONICS_1210
    + PERSONAL_CARE_1207
    + DECOR_1372
    + PLANTS_1372
    + BAGS_1372
    + SEWING_1372
    + LOWERBODY_1189
    + DRESSES_TROUSERS_1189
    + CUPS_1208
    + LUNCH_1517
    + COLD_DRINKS_1517
    + BAKERY_CHILLED_1517
    + SNACK_GAPS_1517
    + MUGS_1522
    + GARDEN_1201
    + CAMP_SWIM_1202
    + WEIGHTS_1202
    + BASIC_CLOTHING_1450,
)
def test_a_turned_product_of_each_newly_labelled_shape_stands_on_a_flat_shadow(shape: str) -> None:
    rec = _turned()[shape]
    _check(rec, rec["skus"][0])
