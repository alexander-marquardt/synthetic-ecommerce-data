"""One module per family of foods, found by walking this package (#1574).

``grocery_ingredients`` held every food's ingredients in four shared tables, so any two features
that added a food edited the same lines. A feature now adds ``grocery_foods/<family>.py``, which
defines one or more of these names (``lunch`` assigns a recipe table kept beside its families):

``HEAD``
    (family code, flavor name) -> the flavor's main ingredients, heaviest first.
``TAIL``
    Family code -> the small print every flavor of the family ends with.
``NO_LIST``
    The family codes that carry no ingredients list.
``BASE_ROWS``
    One ``base: label; label`` line per base ingredient, for the label values no other food writes
    yet. Modules may name the same base, each with its own label values, so a food that writes a new
    form of wheat edits no line of another food.

The walk refuses a module that defines none of them or only empty ones, a food or a family code
two modules hold, and a label value with two bases. Two modules may give a label value the same
base, because two features that are open at once may both need the row.
``tests/test_grocery_foods_1574.py`` holds the contract.

Another table of the same families (the ``Family`` rows of ``grocery_families``, #1635) can be read
from these modules too: add its name to :data:`TABLES` and read it with :func:`tables`.
"""

from __future__ import annotations

import importlib
import pkgutil
from typing import Any

__all__ = ["TABLES", "base_rows", "codes", "merged", "tables"]

#: The names a module of this package may define.
TABLES = ("HEAD", "TAIL", "NO_LIST", "BASE_ROWS")


def tables(name: str) -> dict[str, Any]:
    """Module name -> its table ``name``, for the modules that have one, sorted by module name."""
    found: dict[str, Any] = {}
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda i: i.name):
        module = importlib.import_module(f"{__name__}.{info.name}")
        if not any(getattr(module, table, None) for table in TABLES):
            raise ValueError(f"{module.__name__} has no rows: define one of {', '.join(TABLES)}")
        if hasattr(module, name):
            found[module.__name__] = getattr(module, name)
    return found


def merged(name: str) -> dict[Any, str]:
    """The ``name`` tables of every module as one; a key two modules hold is refused."""
    out: dict[Any, str] = {}
    owner: dict[Any, str] = {}
    for module, table in tables(name).items():
        for key, text in table.items():
            if key in owner:
                raise ValueError(f"{name} {key!r} of {module} is also in {owner[key]}")
            owner[key] = module
            out[key] = text
    return out


def codes(name: str) -> frozenset[str]:
    """The ``name`` sets of every module as one; a code two modules hold is refused."""
    owner: dict[str, str] = {}
    for module, table in tables(name).items():
        for code in sorted(table):
            if code in owner:
                raise ValueError(f"{name} {code!r} of {module} is also in {owner[code]}")
            owner[code] = module
    return frozenset(owner)


def base_rows() -> dict[str, str]:
    """Label value -> base ingredient, from every module's ``BASE_ROWS``."""
    out: dict[str, str] = {}
    for module, text in tables("BASE_ROWS").items():
        own: set[str] = set()
        for line in text.strip("\n").splitlines():
            base, _, labels = line.partition(": ")
            for label in labels.split("; "):
                if not label:
                    raise ValueError(f"{module}: {line!r} is not a 'base: label; label' row")
                if label in own:
                    raise ValueError(f"{module} states label {label!r} twice")
                if out.get(label, base) != base:
                    raise ValueError(
                        f"label {label!r} has two base rows ({out[label]!r}, {base!r} in {module})"
                    )
                own.add(label)
                out[label] = base
    return out
