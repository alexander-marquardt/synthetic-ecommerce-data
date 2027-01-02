"""One module per family of shapes with a narrower size ladder of its own (#1202).

``size_ladder.BOTTOMS`` was one table, and each feature that redrew a family of shapes added its
rows in the same place, so any two open at once conflicted on it. Each family is a module here
instead, ``size_ladder_families/<family>.py``, and the table is read from them (#1672). It exposes:

``BOTTOMS``
    Drawing shape -> the scale its smallest size is drawn at (:data:`size_ladder.BOTTOMS`).

Its docstring says why the family's ladder is narrower. Modules are read in the order of their
names. A file here that defines no ``BOTTOMS`` is refused, because a file the ladder would skip is
a defect nobody sees; so is a shape two modules claim.
``tests/test_size_ladder_families_1202.py`` holds the contract.
"""

from __future__ import annotations

import importlib
import pkgutil

__all__ = ["bottoms"]


def bottoms() -> dict[str, float]:
    """Every family's shapes and their smallest scale, read in the order of the module names."""
    table: dict[str, float] = {}
    owner: dict[str, str] = {}
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda i: i.name):
        module = importlib.import_module(f"{__name__}.{info.name}")
        if not hasattr(module, "BOTTOMS"):
            raise ValueError(f"{module.__name__} defines no BOTTOMS: the size ladder would skip it")
        for shape, scale in module.BOTTOMS.items():
            if shape in owner:
                raise ValueError(f"shape {shape!r} of {module.__name__} is also in {owner[shape]}")
            owner[shape] = module.__name__
            table[shape] = scale
    return table
