"""Mutation rows for the plate material price weights (gen#229, retired to real gaps by gen#1023),
kept out of ``mutation_check.py``.

Each row plants one defect in the tableware weights of ``scale_measures.PREMIUM`` (a separating
weight back, or a real gap gone) and names the test that must go red. ``mutation_check.py`` turns
them into ``Mutation`` rows named ``plate prices: ...`` (``--only "plate prices:"`` re-runs
them). A row is ``(name, file, old, new, test, property, root)``.
"""

from __future__ import annotations

from mutation_row import Row

_OLD = '"china": 1.6, "porcelain": 1.2, "melamine": 0.6,'
_TEST = "tests/test_retail_scale.py -k test_a_plate_material_weighs_only_its_real_price_gap"
_PROP = "a plate's material weighs only its real price gap"
_ROOT = "src/synthetic_ecommerce_data/domains/retail"

ROWS: list[tuple[str, str, str, str, str, str, str]] = [
    (
        "the plate material weights are dropped",
        "scale_measures.py",
        "    " + _OLD + "\n",
        "",
        _TEST,
        _PROP,
        _ROOT,
    ),
    (
        "every plate material weighs the same",
        "scale_measures.py",
        _OLD,
        '"china": 1.0, "porcelain": 1.0, "melamine": 1.0,',
        _TEST,
        _PROP,
        _ROOT,
    ),
    (
        "bone china's premium weighs every bone",
        "scale_measures.py",
        '"china": 1.6,',
        '"bone": 1.6,',
        _TEST,
        _PROP,
        _ROOT,
    ),
    (
        "enamel weighs apart from stoneware again",
        "scale_measures.py",
        '"melamine": 0.6,',
        '"melamine": 0.6, "enamel": 0.75,',
        _TEST,
        _PROP,
        _ROOT,
    ),
    (
        "melamine costs more than stoneware",
        "scale_measures.py",
        '"melamine": 0.6,',
        '"melamine": 1.4,',
        _TEST,
        _PROP,
        _ROOT,
    ),
    (
        "bone china costs less than porcelain",
        "scale_measures.py",
        '"china": 1.6,',
        '"china": 1.1,',
        _TEST,
        _PROP,
        _ROOT,
    ),
]

# Found by ``mutation_row.discover``: the prefix of the rows' names and the rows in one shape.
PREFIX = "plate prices"


def rows() -> list[Row]:
    return [Row(*r) for r in ROWS]
