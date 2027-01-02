"""Which drawing a boxed good gets, and what its record tells the drawing (#1195).

``test_other_boxes_fill_1195.py`` checks the pictures of the built templates; this checks
:mod:`boxed_looks` and what reads it on small records, so it needs no build."""

from __future__ import annotations

import pytest

from synthetic_ecommerce_data.domains.retail import (
    boxed_looks,
    export,
    orientation,
    pack_copies,
    pack_scale,
    textured_looks,
)

SOCKETS = "44 metric sockets, 4 imperial sockets, 2 ratchets, 3 extension bars, 5 bit adaptors."


def _rec(ptype: str, text: str, shape: str = "box", **more: object) -> dict:
    return {"product_type": ptype, "title": "", "description": text,
            "drawing": {"shape": shape}} | more  # fmt: skip


@pytest.mark.parametrize(
    ("rec", "look"),
    [
        (_rec("Lunch Box", "With a clip lid and three compartments."), "clip lunch box"),
        (_rec("Lunch Box", "Three compartments."), "compartment lunch box"),
        (_rec("Lunch Box", "A plain tin."), None),
        (_rec("Coffee", "Whole beans."), "coffee bean bag"),
        (_rec("Coffee", "Compostable pods.", "box_wide"), "coffee pod box"),
        (_rec("Coffee", "Whole beans.", "tin"), None),
        (_rec("Biscuit", "Oat biscuits."), None),
        (_rec("Cake", "A sponge.", "cake"), "iced"),
        (_rec("Tea", "Whole beans."), None),
        (_rec("Sugar", "Light muscovado."), None),
    ],
)
def test_a_look_is_read_from_the_type_and_the_words(rec, look):
    assert textured_looks.look(rec) == look


def test_a_product_with_no_look_keeps_the_plain_carton():
    rec = _rec("Biscuit", "Oat biscuits.")
    assert boxed_looks.params(rec, {}) == {}
    assert orientation.level_because(rec) is None


def test_a_name_keeps_every_word_but_its_brand():
    rec = _rec("Cookies", "With orange.", title="Acre Vegan Orange Cookies", brand="Acre")
    assert boxed_looks.params(rec, {}) == {"name": "Vegan Orange Cookies"}


def test_every_look_has_a_drawing_and_every_drawing_a_look():
    named = {own for rows in boxed_looks.LOOKS.values() for _, own in rows}
    assert named == set(boxed_looks.drawings())
    assert named > boxed_looks.NAMED and len(boxed_looks.NAMED) == 13
    assert set(boxed_looks.PACK_BOTTOMS) == {"coffee bean bag"}


def test_a_record_with_no_text_or_drawing_has_no_look():
    assert boxed_looks.look({}) is None
    assert boxed_looks.look({"product_type": "Coffee", "drawing": {"shape": "box"}}) is None


@pytest.mark.parametrize(
    ("rec", "sku", "params"),
    [
        (_rec("Coffee", "Whole beans."), {}, {}),
        (
            _rec("Coffee", "Beans with a one-way valve, 500g."),
            {},
            {"valve": "yes", "weight": "500 g"},
        ),
        (
            _rec("Coffee", "", title="Dark Roast Espresso Beans, 1kg"),
            {"origin": "Kenyan"},
            {"origin": "Kenyan", "roast": "Dark Roast Espresso Beans", "weight": "1 kg"},
        ),
        (
            _rec("Coffee", "Pods, a medium roast.", "box_wide", title="Pods, Pack of 30"),
            {},
            {"count": "30", "roast": "Medium Roast"},
        ),
        (_rec("Coffee", "Pods, a dark roast.", "box_wide"), {}, {}),
        (_rec("Laundry Detergent", "A powder."), {}, {}),
        (
            _rec("Laundry Detergent", "A powder.", title="Powder, 50 Washes"),
            {"scent": "Aloe"},
            {"scent": "Aloe", "washes": "50"},
        ),
        (_rec("Laundry Detergent", "Sheets, 50 washes."), {"scent": "Aloe"}, {"scent": "Aloe"}),
        (
            _rec("Sugar", "Caster sugar. One kilogram, resealable."),
            {"sugar_type": "Caster"},
            {"kind": "Caster", "spout": "yes", "weight": "1 kg"},
        ),
        (_rec("Sugar", "Demerara sugar."), {}, {}),
        (
            _rec(
                "Cookies", "With orange.", title="Orange Cookies", unit_size=200.0, unit_measure="g"
            ),
            {},
            {"name": "Orange Cookies", "weight": "200 g"},
        ),
        (
            _rec("Chocolate Box", "Squares of tablet.", title="Tablet Gift Box", unit_size=2.0),
            {},
            {"name": "Tablet"},
        ),
        (
            _rec("Socket Set", SOCKETS),
            {},
            {"metric": "44", "imperial": "4", "ratchets": "2", "extensions": "3", "adaptors": "5"},
        ),
        (_rec("Socket Set", "Includes 9 metric sockets."), {}, {"metric": "9"}),
        (_rec("Lunch Box", "A clip lid."), {}, {}),
    ],
)
def test_a_drawing_is_told_what_its_record_states(rec, sku, params):
    assert boxed_looks.params(rec, sku) == params
    sold = rec | {"skus": [sku], "category_path": ["Food & Drink"]}
    look = textured_looks.look(rec)
    assert export.drawing_spec(sold, sku)["params"] == {"look": look} | params


def test_an_attribute_of_several_values_is_not_printed():
    one, two = ({"key": "origin", "value": v} for v in ("Kenyan", "Peruvian"))
    other = {"key": "caffeine", "value": "Decaffeinated"}
    assert boxed_looks.params(_rec("Coffee", "Beans.", attributes=[one, two]), {}) == {}
    beans = _rec("Coffee", "Beans.", attributes=[one, other])
    assert boxed_looks.params(beans, {}) == {"origin": "Kenyan"}


@pytest.mark.parametrize(
    ("rec", "sku", "weight"),
    [
        (_rec("Coffee", "500 g"), {"net_weight_g": 1000.0}, "1 kg"),
        (_rec("Coffee", ""), {"net_weight_g": 1500.0}, "1.5 kg"),
        (_rec("Coffee", ""), {"net_weight_g": 999.0}, "999 g"),
        (_rec("Coffee", "", unit_size=250.0, unit_measure="ml"), {}, ""),
        (_rec("Coffee", "Beans, 2kg"), {}, "2 kg"),
    ],
)
def test_a_weight_is_the_skus_or_else_its_records(rec, sku, weight):
    assert boxed_looks.weight(rec, sku) == weight


def test_only_a_box_of_pods_counts_itself():
    pods = _rec("Coffee", "Pods.", "box_wide", title="Pods, Pack of 30", skus=[{}])
    assert boxed_looks.count(pods) == pack_copies.shown(pods) == 30
    assert pack_copies.copies(pods, {}) == 1
    assert pack_copies.printed(pods, {}) is None
    assert boxed_looks.count(pods | {"title": "Pods"}) is None
    beans = _rec("Coffee", "Beans.", title="Beans, Pack of 4")
    assert boxed_looks.count(beans) is None
    assert pack_copies.shown(beans) is None
    assert pack_copies.copies(beans, {}) == 4


def test_a_product_with_a_look_is_level_and_its_small_size_is_near_the_large():
    skus = [{"net_weight_g": 500.0}, {"net_weight_g": 1000.0}]
    beans = _rec("Coffee", "Beans.", skus=skus, category_path=["Food & Drink"])
    assert orientation.level_because(beans) == "stands"
    assert [pack_scale.factor(beans, sku) for sku in skus] == [0.948, None]


def test_a_look_is_drawn_by_its_own_drawing():
    drawings = boxed_looks.drawings()
    assert {own: textured_looks.drawing({"look": own}) for own in drawings} == drawings


@pytest.mark.parametrize(
    ("title", "tag"),
    [("Socket Set", None), ("Socket Set, 1 Piece", None), ("Socket Set, 2 Piece", 2)],
)
def test_a_socket_set_is_tagged_with_a_count_above_one(title, tag):
    assert pack_copies.printed(_rec("Socket Set", SOCKETS, title=title), {}) == tag


def test_a_pack_laid_out_as_copies_has_no_tag():
    beans = _rec("Coffee", "Beans.", title="Beans, Pack of 2")
    assert (pack_copies.copies(beans, {}), pack_copies.printed(beans, {})) == (2, None)
