"""The looks of the tubs, pots and butter wrappers, without a built catalog (#1195).

``tests/test_tubs_fill_1195.py`` holds the drawings of the built products."""

from __future__ import annotations

import re

import pytest

from synthetic_ecommerce_data.domains.retail import (
    kit,
    kit_tub_dairy,
    kit_tub_goods,
    kit_tub_parts,
    orientation,
    pack_scale,
    textured_looks,
    tub_looks,
)

FILL = kit.Fill("solid", "#d9a441", "#333333")
GREEN = "#3f8f4a"


def _rec(ptype: str, shape: str, title: str = "Tub", **own) -> dict:
    drawing = {"shape": shape, "base": "#d9a441", "label": None}
    rec = {"product_type": ptype, "drawing": drawing, "title": title, "brand": "Pantry Mill"}
    return rec | {"attributes": [], "skus": [{}], "category_path": ["Food & Drink"]} | own


def _svg(look: str, label: str | None = "Butter", marks: dict | None = None, **own: str) -> str:
    params = {"look": look, "flavor": "", "pack_size": "", "trim": GREEN} | own | (marks or {})
    return kit.render("tub", FILL, label, params=params)


@pytest.mark.parametrize("shape", sorted(tub_looks.SHAPES))
def test_a_type_with_no_look_keeps_the_shapes_flat_drawing(shape):
    rec = _rec("Paint", shape)
    assert textured_looks.look(rec) is None
    assert textured_looks.params(rec) == tub_looks.params(rec, {}) == {}
    assert kit.render(shape, FILL, "Paint") == kit.render(shape, FILL, "Paint", params={})


def test_every_look_has_a_drawing_and_every_drawing_a_product():
    picked = {look for rows in tub_looks.LOOKS.values() for _, look in rows}
    assert picked == set(tub_looks.drawings())
    assert set(tub_looks.PACK_BOTTOMS) | tub_looks.LEVEL <= picked


def test_the_capsules_and_the_cream_yogurt_are_told_by_their_titles():
    assert tub_looks.look(_rec("Laundry Detergent", "tub", "Capsules")) == "capsule tub"
    assert tub_looks.look(_rec("Laundry Detergent", "tub", "Pods")) == "pod tub"
    cream = _rec("Yogurt", "tub", "Strawberries and Cream Yogurt, 4 Pack")
    assert textured_looks.look(cream) == "cream yogurt pot"
    assert textured_looks.look(_rec("Yogurt", "tub", "Fruit Yogurt")) == "fruit yogurt pot"


def test_the_print_is_what_the_record_states():
    ice = _rec("Ice Cream", "lidded_tub", "Strawberries & Cream Ice Cream")
    ice["description"] = "Rippled with sauce, in a 500ml tub."
    got = tub_looks.params(ice, {})
    assert (got["flavor"], got["pack_size"]) == ("Strawberries & Cream", "500ml")
    sold = tub_looks.params(ice, {"flavor": "Vanilla", "pack_size": "900ml", "net_weight_g": 1})
    assert (sold["flavor"], sold["pack_size"]) == ("Vanilla", "900ml")
    assert sold["trim"] == got["trim"] == "#3b5b7a", "the brand's own color"

    scent = [{"key": "scent", "value": "Lavender"}]
    pods = _rec("Laundry Detergent", "tub", "Pods, 30 Washes", attributes=scent)
    got = tub_looks.params(pods, {})
    assert (got["flavor"], got["pack_size"]) == ("Lavender", "30 Washes")

    kind = [{"key": "wax_form", "value": "Paste"}, {"key": "wax_type", "value": "Carnauba"}]
    got = tub_looks.params(_rec("Car Wax", "tub", attributes=kind), {"net_weight_g": "200"})
    assert (got["flavor"], got["pack_size"]) == ("Carnauba Paste", "200g")

    got = tub_looks.params(_rec("Yogurt", "tub", "Fruit Yogurt, 4 Pack"), {})
    assert (got["flavor"], got["pack_size"]) == ("", ""), "nothing is made up"


def test_an_open_tub_is_drawn_level_and_a_closed_one_is_not():
    assert orientation.level_because(_rec("Car Wax", "tub")) == "open"
    assert orientation.level_because(_rec("Ice Cream", "lidded_tub")) is None


def test_the_smallest_pack_of_a_line_is_drawn_at_its_looks_own_scale():
    skus = [{"net_volume_ml": 150}, {"net_volume_ml": 900}]
    rec = _rec("Ice Cream", "lidded_tub", skus=skus)
    assert pack_scale.factor(rec, skus[0]) == tub_looks.PACK_BOTTOMS["ice cream tub"]
    assert pack_scale.factor(rec, skus[1]) is None


def test_a_range_name_is_on_one_row_or_on_two_even_ones():
    assert kit_tub_parts.rows("Finest Indulgent", 26) == ["Finest Indulgent"]
    long = "Mossgill Dairy Supreme Country Style"
    assert kit_tub_parts.rows(long, 26) == ["Mossgill Dairy", "Supreme Country Style"]
    assert kit_tub_parts.rows("Unbreakable", 4) == ["Unbreakable"]


def test_print_is_white_on_a_dark_pack_and_dark_on_a_light_one():
    assert kit_tub_parts.on("#1d3f6e") == "#ffffff"
    assert kit_tub_parts.on("#f2e6c8") == kit.INK


def test_a_range_of_one_flavor_has_no_row_of_dots():
    own = {"flavor": "Vanilla", "pack_size": "500ml"}
    one = _svg("ice cream tub", None, {"line": "Finest", "chips": "#f2e6c8"}, **own)
    marks = {"line": "Finest", "chips": "#f2e6c8,#9bd3b0,#d9a441"}
    three = _svg("ice cream tub", None, marks, **own)
    assert one.count('class="chip"') == 0 and three.count('class="chip"') == 3
    assert ">Finest</text>" in one


@pytest.mark.parametrize("flavor", sorted(kit_tub_dairy.ICES))
def test_an_ice_cream_shows_its_scoops_and_only_its_own_pieces(flavor):
    svg = _svg("ice cream tub", None, flavor=flavor, pack_size="500ml")
    assert svg.count('class="scoop"') == 2
    assert svg.count('class="piece"') == (16 if flavor in kit_tub_dairy.PIECES else 0)
    rippled = flavor in ("Salted Caramel", "Strawberries & Cream")
    assert svg.count('class="ripple"') == (2 if rippled else 0)
    assert f">{flavor.replace('&', '&amp;')}</text>" in svg
    assert ">500ml</text>" in svg and ">500ml</text>" not in _svg("ice cream tub", flavor=flavor)


def test_a_butter_and_a_plant_spread_show_their_own_picture_on_the_lid():
    butter = _svg("spread tub", flavor="Spreadable Butter", pack_size="250g")
    plant = _svg("spread tub", "Plant Spread", flavor="Plant Spread", pack_size="250g")
    assert butter.count('class="butter"') == 3 and 'class="sunflower"' not in butter
    assert plant.count('class="sunflower"') == 1 and 'class="butter"' not in plant
    assert ">Butter</text>" in butter and ">Spreadable Butter</text>" in butter


def test_a_butter_wrapper_is_marked_every_50_grams_and_names_its_butter_once():
    def marks(svg: str) -> int:
        d = re.search(r'd="([^"]+)"[^>]*class="grams"', svg)
        assert d
        return d[1].count("M")

    small = _svg("butter wrap", flavor="Unsalted Butter", pack_size="250g")
    large = _svg("butter wrap", flavor="Unsalted Butter", pack_size="500g")
    assert (marks(small), marks(large)) == (2, 5), "on the wrapped part of the block"
    assert [tub_looks.fifties(size) for size in ("250g", "500g", "")] == [5, 10, 0]
    assert 'class="grams"' not in _svg("butter wrap", flavor="Unsalted Butter")
    assert ">Unsalted Butter</text>" in small and ">Butter</text>" in small
    salted = _svg("butter wrap", "Salted Butter", flavor="Salted Butter", pack_size="250g")
    assert ">Salted</text>" in salted and ">Salted Butter</text>" not in salted


@pytest.mark.parametrize("look", ["fruit yogurt pot", "cream yogurt pot"])
def test_a_yogurt_of_a_four_pack_is_one_foil_lidded_pot(look):
    svg = _svg(look, None)
    assert (svg.count('class="pot"'), svg.count('class="foil"')) == (1, 1)
    assert svg.count('class="fruit"') == (4 if look == "fruit yogurt pot" else 2)
    assert svg.count('class="yogurt"') == (0 if look == "fruit yogurt pot" else 2)


@pytest.mark.parametrize(
    ("look", "name", "own"),
    [
        ("butter wrap", "Butter", {}),
        ("capsule tub", "Capsules", {}),
        ("cream yogurt pot", "Yogurt", {}),
        ("fruit yogurt pot", "Yogurt", {}),
        ("gel pot", "Gel", {}),
        ("ice cream tub", "Ice Cream", {"flavor": "Vanilla"}),
        ("pod tub", "Pods", {}),
        ("spread tub", "Plant Spread", {"flavor": "Plant Spread"}),
        ("wax pot", "Car Wax", {}),
        ("yogurt pack", "Yogurt", {"flavor": "Honey", "pack_size": "500g"}),
    ],
)
def test_a_pack_prints_its_records_label_or_else_names_itself(look, name, own):
    assert f">{name}</text>" in _svg(look, None, **own)
    labeled = _svg(look, "Zest", **own)
    assert ">Zest</text>" in labeled


@pytest.mark.parametrize("flavor", sorted(kit_tub_dairy.YOGHURTS))
def test_a_yogurt_shows_its_flavor_as_four_pots_or_one_tub(flavor):
    four = _svg("yogurt pack", None, flavor=flavor, pack_size="4 x 125g")
    tub = _svg("yogurt pack", None, flavor=flavor, pack_size="500g")
    assert (four.count('class="foil"'), four.count('class="sleeve"')) == (4, 1)
    assert (tub.count('class="foil"'), tub.count('class="lid"')) == (0, 1)
    color = kit_tub_dairy.YOGHURTS[flavor][0]
    for svg in (four, tub):
        assert re.search(rf'class="yogurt"[^>]*fill="{color}"', svg)
        assert f">{flavor}</text>" in svg and ">Yogurt</text>" in svg


def test_laundry_pods_print_their_name_scent_and_washes_and_a_capsule_has_three_chambers():
    pods = _svg("pod tub", "Pods", flavor="Lavender", pack_size="30 Washes")
    assert {"Pods", "Lavender", "30 Washes"} <= set(re.findall(r">([^<>]+)</text>", pods))
    assert pods.count('class="lavender"') == 3
    plain = _svg("pod tub", None)
    assert ">Laundry</text>" in plain and ">Pods</text>" in plain
    assert 'class="drum"' in plain and 'class="lavender"' not in plain
    capsules = _svg("capsule tub", "Capsules", flavor="Ocean Breeze")
    assert 'class="wave"' in capsules
    assert capsules.count('class="pod"') == len(kit_tub_goods.HEAP)
    chamber = "#3fb8a8"
    assert capsules.count(f'fill="{chamber}"') == len(kit_tub_goods.HEAP)
    assert chamber not in pods


def test_a_wax_and_a_gel_name_what_they_are_when_the_record_has_no_label():
    wax = _svg("wax pot", None, flavor="Carnauba Paste", pack_size="200g")
    assert {"Car Wax", "Carnauba Paste", "200g"} <= set(re.findall(r">([^<>]+)</text>", wax))
    assert ">200g</text>" not in _svg("wax pot", None)
    gel = _svg("gel pot", None, flavor="Vanilla")
    assert gel.count('class="slot"') == gel.count('class="gel"') == 7
    assert ">Gel</text>" in gel and ">Vanilla</text>" in gel
