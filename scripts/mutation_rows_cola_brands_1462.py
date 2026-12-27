"""Mutation rows for the two cola brands, Goga Cola and Schlepsi Cola (#1462).

Each row plants one defect in the brands' range, ingredients or label and names the test that must
go red. ``mutation_check.py`` finds this file by glob (``--only "colas:"`` re-runs the rows). A row
is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

PREFIX = "colas"
_T = "tests/test_cola_brands_1462.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

_ROWS = [
    Row(
        "colas: a brand range is drawn at random like any other family",
        "grocery_model.py",
        "return bool(self.models) and self.models == self.brands",
        "return False",
        f"{_T} -k at_every_build_size",
        "each flavor is one product titled brand and flavor, at every build size",
        _ROOT,
    ),
    Row(
        "colas: a 12-pack stands in two rows",
        "kit_soft_drinks.py",
        "THREE_ROWS = 9",
        "THREE_ROWS = 99",
        f"{_T} -k twelve_pack",
        "a 12-pack of cans fills half its picture",
        _ROOT,
    ),
    Row(
        "colas: a can of a brand is printed in its drink's color",
        "kit_soft_drinks.py",
        "skin = brand.label if brand else liquid",
        "skin = liquid",
        f"{_T} -k its_brands_label",
        "every SKU is printed in its brand's label",
        _ROOT,
    ),
    Row(
        "colas: a zero sugar cola lists sugar",
        "grocery_ingredients.py",
        '("GGC", "Zero Sugar"): "carbonated water, color',
        '("GGC", "Zero Sugar"): "carbonated water, sugar, color',
        f"{_T} -k sugar_free",
        "a sugar-free cola lists sweeteners and no sugar",
        _ROOT,
    ),
    Row(
        "colas: a cola names a real brand in its ingredients",
        "grocery_ingredients.py",
        '"GGC": "natural flavoring, caffeine"',
        '"GGC": "natural coca flavoring, caffeine"',
        f"{_T} -k real_cola_name",
        "no product field holds coke, coca or pepsi",
        _ROOT,
    ),
]


def rows() -> list[Row]:
    return list(_ROWS)
