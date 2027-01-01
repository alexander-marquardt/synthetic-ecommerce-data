"""Mutation rows for the paints, clays, beads, foam, sewing kits and patches (gen#1450, slice 3).

Each row plants one defect in the specs or their drawings and names the test that must go red.
``mutation_check.py`` finds this file by glob (``--only "craft supplies:"`` re-runs the rows).
A row is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_T = "tests/test_retail_craft_supplies_1450.py"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "iron-on patches share the sewing kits' leaf",
        "type_specs/iron_on_patch.py",
        '_PATH = (*cs.SEWING, "Iron-On Patches")',
        '_PATH = (*cs.SEWING, "Sewing Kits")',
        f"{_T} -k has_a_leaf_of_its_own",
        "each example type has a category leaf of its own",
        _ROOT,
    ),
    (
        "seed beads are drawn as pony beads",
        "kit_craft_supplies.py",
        '"seed": _seed,',
        '"seed": _pony,',
        f"{_T} -k changes_the_drawing",
        "each drawn attribute changes the picture",
        _ROOT,
    ),
    (
        "foam sheets are drawn as narrow strips",
        "kit_craft_supplies.py",
        "out += _face(_rr(45, 50, 310, 300, 6), _shade(base, 0.06 * (3 - i)), LW)",
        "out += _face(_rr(45, 180, 310, 40, 6), _shade(base, 0.06 * (3 - i)), LW)",
        f"{_T} -k fills_half_its_picture",
        "every style fills half its picture",
        _ROOT,
    ),
    (
        "no iron-on patch is green",
        "type_specs/iron_on_patch.py",
        "(cs.RED, cs.BLUE, cs.GREEN, cs.YELLOW, cs.BLACK)),",
        "(cs.RED, cs.BLUE, cs.YELLOW, cs.BLACK)),",
        f"{_T} -k six_main_colors",
        "each type offers the six main colors",
        _ROOT,
    ),
    (
        "a decoy is sold in the color its title only names",
        "type_specs/modeling_clay.py",
        'in a black plastic tray.", cs.YELLOW)),',
        'in a black plastic tray.", cs.BLACK)),',
        f"{_T} -k names_a_word_its_fields",
        "a decoy's query word is in its title alone",
        _ROOT,
    ),
    (
        "the beads stop after their first row",
        "kit_craft_supplies.py",
        "    while y <= y1:",
        "    while y < y0 + step:",
        f"{_T} -k edge_to_edge",
        "the beads fill their tray from edge to edge",
        _ROOT,
    ),
    (
        "each row of beads holds one bead",
        "kit_craft_supplies.py",
        "        while x <= x1:",
        "        while x < x0 + step:",
        f"{_T} -k edge_to_edge",
        "the beads fill their tray from edge to edge",
        _ROOT,
    ),
    (
        "the rows of beads line up in columns",
        "kit_craft_supplies.py",
        "x = x0 + (step / 2 if row % 2 else 0)",
        "x = x0",
        f"{_T} -k edge_to_edge",
        "every other row of beads is offset by half a step",
        _ROOT,
    ),
    (
        "a letter loses the lines after its moves",
        "kit_craft_supplies.py",
        'out.append(f"M{x + dx:g},{y + dy:g} {rest}".strip())',
        'out.append(f"M{x + dx:g},{y + dy:g}")',
        f"{_T} -k letter_mark",
        "a letter mark is drawn about its bead",
        _ROOT,
    ),
]

PREFIX = "craft supplies"


def rows() -> list[Row]:
    """The rows, for ``scripts/mutation_check.py`` to turn into mutations."""
    return [Row(*r) for r in ROWS]
