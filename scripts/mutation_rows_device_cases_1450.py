"""Mutation rows for the device cases, stands and ring holders (gen#1450, slice 3).

Each row plants one defect in the specs or their drawings and names the test that must go red.
``mutation_check.py`` finds this file by glob (``--only "device cases:"`` re-runs the rows).
A row is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_device_cases_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "every device case and stand shares the phone cases' leaf",
        "device_cases_rows.py",
        'return (DEPARTMENT, "Accessories", *parent, f"{product_type}s")',
        'return (DEPARTMENT, "Accessories", "Phone Cases")',
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "two smartwatch case styles share a picture",
        "kit_device_cases.py",
        '"rugged": _rugged_watch}',
        '"rugged": _bumper_watch}',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "a folding phone stand holds a phone too small to fill the picture",
        "kit_device_cases.py",
        "*_phone(((96, 14), (304, 14), (316, 318), (84, 318))),",
        "*_phone(((180, 250), (220, 250), (220, 318), (180, 318))),",
        f"{_T} -k fills_half_its_picture",
        "every style fills half its picture",
        _ROOT,
    ),
    (
        "no earbud case is yellow",
        "type_specs/earbud_case.py",
        "(dc.YELLOW, dc.GREY, dc.BLACK)",
        "(dc.GREY, dc.BLACK)",
        f"{_T} -k six_main_colors",
        "each type offers the six main colors",
        _ROOT,
    ),
    (
        "a case's title does not name the device it fits",
        "device_cases_rows.py",
        'title = f"{title} for {fits}" if fits else title',
        "title = title",
        f"{_T} -k names_the_device_it_fits",
        "each case names the device it fits",
        _ROOT,
    ),
    (
        "a case states no device it fits",
        "device_cases_rows.py",
        'made_for = (a("compatible_with", "Compatible with", fits),) if fits else ()',
        "made_for = ()",
        f"{_T} -k names_the_device_it_fits",
        "each case names the device it fits",
        _ROOT,
    ),
    (
        "a decoy is sold in the color its title only names",
        "type_specs/smartwatch_case.py",
        'case in green.", dc.GREEN)),',
        'case in green.", dc.PINK)),',
        f"{_T} -k names_a_word_its_fields",
        "a decoy's query word is in its title alone",
        _ROOT,
    ),
]

PREFIX = "device cases"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
