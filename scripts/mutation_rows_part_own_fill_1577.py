"""Mutation rows for a ``part`` painted in a fill of its own (#1577).

Each row plants one defect in the painter and names the test that must go red.
``mutation_check.py`` finds this file by glob (``--only "part own fill:"`` re-runs the rows). A row
is ``(name, file, old, new, test, prop, root)``.
"""

from __future__ import annotations

from mutation_row import Row

PREFIX = "part own fill"
_T = "tests/test_drawing_primitives_74.py"
_ROOT = "src/synthetic_ecommerce_data/core/drawing"
_LINE = 'color, hatched = getattr(shape, "fill", None) or fill, True'

_ROWS = [
    Row(
        "part own fill: a part ignores its own fill",
        "sheet.py",
        _LINE,
        "color, hatched = fill, True",
        f"{_T} -k shows_the_color",
        "the picture shows the color the record states",
        _ROOT,
    ),
    Row(
        "part own fill: a part with no fill is painted pale",
        "sheet.py",
        _LINE,
        'color, hatched = getattr(shape, "fill", None) or pale, True',
        f"{_T} -k keeps_the_material_color",
        "a part with no fill of its own keeps the material's color",
        _ROOT,
    ),
    Row(
        "part own fill: a part with its own fill loses the hatch",
        "sheet.py",
        _LINE,
        'color, hatched = getattr(shape, "fill", None) or fill, not getattr(shape, "fill", None)',
        f"{_T} -k keeps_the_material_color",
        "a part with its own fill keeps the material's hatch",
        _ROOT,
    ),
    Row(
        "part own fill: the spec names the material's color, not the painted one",
        "__init__.py",
        "fill = own or part_fill(finish, material)",
        "fill = part_fill(finish, material)",
        f"{_T} -k spec_beside_the_image",
        "the spec beside the image names the fill the picture shows",
        _ROOT,
    ),
]


def rows() -> list[Row]:
    return list(_ROWS)
