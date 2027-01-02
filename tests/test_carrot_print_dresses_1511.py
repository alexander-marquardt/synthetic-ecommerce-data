"""Carrot-print dresses in Womens and Girls, never orange (gen#1511).

``carrot`` reads three ways in the catalog: the vegetable, the brand Carrot Computer and clothing
whose title says carrot. ``carrot dress`` found no dress with a carrot on it, so a test could not
tell a print from the other two. These dresses are print-range styles (:mod:`prints`) with an
all-over carrot motif, one in Womens > Dresses and one in Kids > Girls > Dresses, each in its size
run. Their ground, the SKU ``color``, is never an orange value, so they never join the orange
dresses of gen#1510. They are counted over :func:`scale.templates`: every row is a template of
the scaled catalog, and a derived style only adds to them.
"""

from __future__ import annotations

import re

import pytest

from synthetic_ecommerce_data.domains.retail import motifs, prints, scale

#: Where the issue asks for one each: written here, not read from the module.
WOMENS = ("Womens", "Dresses", "Tea Dresses")
GIRLS = ("Kids", "Girls", "Dresses")
ORANGE = re.compile(r"orange", re.IGNORECASE)


@pytest.fixture(scope="module")
def carrot_dresses() -> list[dict]:
    return [
        d
        for d in scale.templates(baseline=False)
        if d["drawing"].get("motif") == "carrot" and "Dresses" in d["category_path"]
    ]


def test_a_carrot_print_dress_is_stocked_for_women_and_for_girls(carrot_dresses) -> None:
    paths = {tuple(d["category_path"]): d for d in carrot_dresses}
    assert WOMENS in paths and GIRLS in paths, sorted(paths)
    assert paths[WOMENS]["title"] == "Carrots Print Tea Dress"
    assert paths[GIRLS]["title"] == "Girls Carrots Print Dress"
    assert paths[GIRLS]["audience"] == "kids"


def test_each_names_its_carrot_print_and_comes_in_sizes(carrot_dresses) -> None:
    assert carrot_dresses, "no dress is printed with carrots"
    for d in carrot_dresses:
        named = {a["key"]: a["value"] for a in d["attributes"]}
        assert named["motif"] == "Carrot" and d["pattern"] == "print", d["product_id"]
        assert d["drawing"]["placement"] == "all-over", d["product_id"]
        sizes = {s.get("size") for s in d["skus"]}
        assert None not in sizes and len(sizes) >= 4, (d["product_id"], sizes)


def test_no_carrot_dress_is_orange_or_sold_by_a_carrot_brand(carrot_dresses) -> None:
    assert carrot_dresses, "no dress is printed with carrots"
    for d in carrot_dresses:
        colors = {s["color"] for s in d["skus"]} | {o["color"] for o in d["color_options"]}
        assert colors and not [c for c in colors if ORANGE.search(c)], (d["product_id"], colors)
        assert "orange" not in {o["family"] for o in d["color_options"]}, d["product_id"]
        assert not ORANGE.search(d["title"] + " " + d["description"]), d["product_id"]
        assert "carrot" not in d["brand"].lower(), d["product_id"]


def test_a_dress_range_may_print_carrots_for_women_and_for_girls() -> None:
    assert motifs.allowed("dresses", "women", "core", "carrot")
    assert motifs.allowed("dresses", "kids", "core", "carrot")


#: Colors, in order, of the three dresses the group's missing main colors were shared among
#: before the carrot range came: the range holds some of those colors, and took them.
COLORS_BEFORE = {
    "PLT-DRS1": ["Navy", "Red", "Yellow"],
    "PLT-DRS2": ["Sage", "Blue", "Black"],
    "PLT-KIDDRS": ["Pink", "Red", "Blue", "Green", "Yellow", "Black", "White"],
}


def test_the_carrot_range_takes_no_color_sale_or_decoy_from_another_style() -> None:
    by_id = {d["product_id"]: d for d in scale.templates()}
    colors = {pid: [o["color"] for o in by_id[pid]["color_options"]] for pid in COLORS_BEFORE}
    assert colors == COLORS_BEFORE
    assert "was_price" in by_id["BRD-SCHLPL"], "the Kids sale moved off the school skirt"
    # a decoy copies its source's rating: 4.0 is the dress it was cloned from before the range
    assert by_id["PLT-DA20600"]["rating"] == 4.0, "the Dress decoys clone other dresses"


def test_the_carrot_range_holds_its_own_part_of_the_sale() -> None:
    """Left out of the other styles' sale pass, the range still has a style on sale for women and
    one for girls."""
    lines = ("PLT-DRSK", "PLT-DRS")  # the girls' code starts with the women's: read first
    on_sale = {
        next(line for line in lines if d["product_id"].startswith(line))
        for d in scale.templates()
        if d["product_id"] in prints.CARROT_RANGE and "was_price" in d
    }
    assert on_sale == set(lines)
