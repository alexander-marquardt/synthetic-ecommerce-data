"""Mutation rows for the pitchers, trays, racks, drainers and table linen (gen#1450, slice 3).

Each row plants one defect in the specs or their drawings and names the test that must go red.
``mutation_check.py`` finds this file by glob (``--only "kitchen serving:"`` re-runs the rows).
A row is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_kitchen_serving_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "cutlery drainers share the dish racks' leaf",
        "type_specs/cutlery_drainer.py",
        'brand, "Cutlery Drainers", "Cutlery Drainer"',
        'brand, "Dish Racks", "Cutlery Drainer"',
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "two dish rack styles share a picture",
        "kit_kitchen_serving.py",
        '"two-tier": _two_tier_rack,',
        '"two-tier": _single_rack,',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "a rectangular placemat is drawn as a narrow strip",
        "kit_kitchen_serving.py",
        "*_face(_rr(28, 62, 344, 276, 4), paint, LW),",
        "*_face(_rr(28, 170, 344, 60, 4), paint, LW),",
        f"{_T} -k fills_half_its_picture",
        "every style fills half its picture",
        _ROOT,
    ),
    (
        "a small tablecloth draws on the shared, wider size ladder",
        "size_ladder_families/cookware_tableware.py",
        '"tablecloth": 0.86,',
        '"tablecloth": 0.55,',
        f"{_T} -k fills_half_its_picture",
        "every size of every style fills half its picture",
        _ROOT,
    ),
    (
        "a pack of four placemats is sold as a pack of six",
        "type_specs/placemat.py",
        "sizes=_packs((1, one), (4, four))",
        "sizes=_packs((1, one), (6, four))",
        f"{_T} -k count_its_sku_sells",
        "a picture shows the count its SKU sells",
        _ROOT,
    ),
    (
        "no cutlery drainer is yellow",
        "type_specs/cutlery_drainer.py",
        "(ks.WHITE, ks.BLUE, ks.YELLOW)),",
        "(ks.WHITE, ks.BLUE)),",
        f"{_T} -k six_main_colors",
        "each type offers the six main colors",
        _ROOT,
    ),
    (
        "a decoy is sold in the color its title only names",
        "type_specs/pitcher.py",
        'in cream.", ks.CREAM)),',
        'in cream.", ks.BLUE)),',
        f"{_T} -k names_a_word_its_fields",
        "a decoy's query word is in its title alone",
        _ROOT,
    ),
]

PREFIX = "kitchen serving"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
