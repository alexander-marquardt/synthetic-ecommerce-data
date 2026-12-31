"""The drawings of the trays of food, the cup holder and the festive bakes, one by one (#1195).

``tests/test_tray_foods_fill_1195.py`` measures every SKU of the catalog; this module draws each
look directly, so it needs no build. The drawings are in ``kit_tray_parts``, ``kit_meat_trays``,
``kit_steak_trays``, ``kit_fish_trays``, ``kit_meal_trays``, ``kit_cheese_packs``,
``kit_tray_goods`` and ``kit_festive_bakes``; ``tray_looks`` says which product gets which."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import (
    house_styles,
    kit,
    kit_cheese_packs,
    kit_festive_bakes,
    kit_fish_trays,
    kit_meal_trays,
    kit_meat_trays,
    kit_steak_trays,
    kit_tray_goods,
    kit_tray_parts,
    pack_copies,
    sheet_extent,
    textured_looks,
    tray_looks,
)

MODULES = (
    kit_cheese_packs,
    kit_festive_bakes,
    kit_fish_trays,
    kit_meal_trays,
    kit_meat_trays,
    kit_steak_trays,
    kit_tray_goods,
)
LOOKS = sorted(look for module in MODULES for look in module.DRAWINGS)
#: The drawing's elements before its tray: the four gradients and the ground shadow.
STAGE = 5
IN_A_TRAY = (
    *kit_meat_trays.DRAWINGS,
    *kit_steak_trays.DRAWINGS,
    *kit_fish_trays.DRAWINGS,
    *kit_meal_trays.DRAWINGS,
    *kit_tray_goods.POTATOES,
)
#: Look -> the digests of its drawing with a label and without one. For a drawing changed on
#: purpose, ``uv run python tests/test_tray_food_looks_1195.py`` writes the file again.
PINS = Path(__file__).parent / "data" / "tray_food_looks_1195.json"


def _drawn(look: str, label: str | None = None, **params: str) -> list[str]:
    fill = kit.Fill("solid", "#b04a3a")
    drawn: list[str] = tray_looks.drawings()[look](fill.base, fill, label, **params)
    return drawn


def _digests(look: str) -> list[str]:
    drawn = [_drawn(look, "Named"), _drawn(look)]
    if look in kit_steak_trays.DRAWINGS:
        drawn.append(_drawn(look, count="2"))
    return [hashlib.sha256("".join(d).encode()).hexdigest()[:16] for d in drawn]


def _rec(ptype: str, shape: str, title: str, label: str | None = None, **more: object) -> dict:
    drawing = {"shape": shape, "label": label}
    return {"product_type": ptype, "title": title, "drawing": drawing} | more


def test_the_drawings_of_every_module_are_registered():
    assert len(LOOKS) == len(set(LOOKS)) == 42, "two modules draw one look"
    others = {other for _, other in tray_looks.WITHOUT.values()}
    assert set(LOOKS) == set(tray_looks.drawings()) == set(tray_looks.PACK_BOTTOMS) | others


@pytest.mark.parametrize("look", LOOKS)
def test_each_drawing_is_the_one_that_was_looked_at(look):
    assert _digests(look) == json.loads(PINS.read_text("utf-8"))[look]


@pytest.mark.parametrize(
    ("ptype", "shape", "title", "look"),
    [
        ("Cheese", "tray", "Own Range Vegan Cheddar Style", "vegan block"),
        ("Cheese", "tray", "A Cheese of No Listed Kind", "cheddar block"),
        ("Meat", "steak_tray", "British Beef T-Bone Steak", "t-bone"),
        ("Fish", "tray", "Baked Cod Fillets", "baked cod"),
        ("Festive Bake", "cake", "Cherry & Orange Christmas Pudding", "christmas pudding"),
        ("Cake", "cake", "Lemon Drizzle Cake", "iced"),
        ("Meat Alternative", "tray", "Plant Based Smoked Bacon", None),
        ("Fish", "box", "Cod Loins", None),
    ],
)
def test_a_look_is_read_from_the_type_and_the_words_of_the_title(ptype, shape, title, look):
    assert textured_looks.params(_rec(ptype, shape, title)) == ({"look": look} if look else {})


def test_a_labeled_pack_gets_the_band_of_its_brands_color():
    brand = "Barrowby Kitchen"
    rec = _rec("Meat", "tray", "Beef Mince", "Beef Mince", brand=brand)
    color = house_styles.HOUSE_STYLES[brand].color
    assert textured_looks.params(rec) == {"look": "mince", "trim": color}
    assert tray_looks.params(_rec("Meat Alternative", "tray", "Rashers", "Rashers")) == {}
    assert tray_looks.params(_rec("Meat", "tray", "Beef Mince")) == {}


def test_a_curry_whose_ingredients_list_no_vegetables_is_drawn_without_them():
    curry = ("Ready Meal", "tray", "Thai Green Curry")
    assert tray_looks.look(_rec(*curry, ingredients=["green beans"])) == "green curry"
    assert tray_looks.look(_rec(*curry, ingredients=["chicken"])) == "plain green curry"
    beans = 'stroke="#3f7d2c"'
    assert beans in "".join(_drawn("green curry"))
    assert beans not in "".join(_drawn("plain green curry"))


def test_a_steak_tray_is_told_its_count():
    pack = _rec("Meat", "steak_tray", "Rump Steak", skus=[])
    assert pack_copies.pile_count(pack, {"units_per_pack": 2}) == {"count": 2}
    assert pack_copies.pile_count(pack, {"units_per_pack": 1}) == {}
    assert pack_copies.copies(pack, {"units_per_pack": 2}) == 1
    for count in ("1", "2"):
        assert "".join(_drawn("rump", count=count)).count('class="steak"') == int(count)


def test_the_jacket_potatoes_are_the_four_of_their_record():
    assert len(kit_tray_goods.POTATOES["jacket potatoes"][0]) == 4


def test_a_label_is_drawn_only_where_there_is_one():
    assert kit_tray_parts.card(0, 0, 100, 60, None, 30, "#112233") == []
    assert "#112233" in "".join(kit_tray_parts.card(0, 0, 100, 60, "Mince", 30, "#112233"))


@pytest.mark.parametrize("look", sorted(IN_A_TRAY))
def test_the_food_lies_inside_its_tray(look):
    drawn = "".join(_drawn(look)[STAGE:])
    box = sheet_extent.reach(f'<svg xmlns="http://www.w3.org/2000/svg">{drawn}</svg>')
    assert box is not None
    assert box[0] >= 34 and box[1] >= 50 and box[2] <= 366 and box[3] <= 335, box


if __name__ == "__main__":
    PINS.write_text(json.dumps({look: _digests(look) for look in LOOKS}, indent=1) + "\n", "utf-8")
