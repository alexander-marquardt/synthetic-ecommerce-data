"""One module per family of textured looks (#1653).

``textured_looks.py`` kept one table of looks, one import list and one tuple of kits, and each PR
that redrew a family added its lines to all of them, so any two open at once conflicted on it. A
family is now a module here, ``textured_look_families/<family>.py``, and no shared line names it.
It exposes ``tables()`` and at least one of ``LOOKS``, ``look``, ``params`` and ``sku_params``:

``tables()``
    Each kit's look -> drawing table, or ``()`` for a family that only adds params. It imports its
    kits when called: they draw with ``kit``, which imports this package.
``LOOKS``
    (Product type, shape) -> the look it is drawn with.
``look(rec)``
    The look of a product whose type and shape are not enough to tell (a pouch's title names it),
    or None for a product of any other family.
``params(rec)``, ``sku_params(rec, sku)``
    What the drawing shows of the record, or of one SKU, besides its look. ``{}`` for a product of
    any other family: every record is asked, with a look or without.
``KINDS``, ``BOTTOMS``, ``PACK_BOTTOMS``
    The family's rows of the table of that name in :mod:`textured_looks`, by look.

Modules are read in the order of their names. A file here without ``tables()``, or that picks
nothing, is refused, because a family the drawing would skip is a defect nobody sees; so is a row
two modules claim. ``tests/test_textured_look_families_1653.py`` holds the contract.
"""

from __future__ import annotations

import importlib
import pkgutil
from types import ModuleType
from typing import Any

__all__ = ["families", "merged"]

#: What a family picks its products with: it exposes one of these at least.
PICKS = ("LOOKS", "look", "params", "sku_params")


def families() -> tuple[ModuleType, ...]:
    """Every family's module, in the order of the module names."""
    found = []
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda i: i.name):
        module = importlib.import_module(f"{__name__}.{info.name}")
        if not hasattr(module, "tables"):
            raise ValueError(f"{module.__name__} defines no tables(): its looks have no drawing")
        if not any(hasattr(module, name) for name in PICKS):
            raise ValueError(f"{module.__name__} defines none of {', '.join(PICKS)}: it is unused")
        found.append(module)
    return tuple(found)


def merged(modules: tuple[ModuleType, ...], name: str) -> dict[Any, Any]:
    """The table ``name`` of every module that has one, as one table."""
    table: dict[Any, Any] = {}
    owner: dict[Any, str] = {}
    for module in modules:
        for key, value in getattr(module, name, {}).items():
            if key in owner:
                raise ValueError(f"{name} {key!r} of {module.__name__} is also in {owner[key]}")
            owner[key] = module.__name__
            table[key] = value
    return table
