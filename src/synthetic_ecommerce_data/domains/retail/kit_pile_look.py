"""A potato or onion product's own pile (gen#1387, slice 2): the names its tests read.

The red commit's stub: every name exists, and the behaviour is main's, so a potato or onion
product names no kind of its own and draws the one fixed motif. The fix fills it in.
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_carrot

SKINS = ("smooth", "russet", "patched", "flaky")
NECKS = ("long", "short", "trimmed")
LAYS = ("tidy", "tumbled", "turned")
#: Fruit -> its kinds, the plain one ("") first.
KINDS = {
    "potato": ("", "baby", "baking", "red"),
    "onion": ("", "shallot", "large", "red"),
}


def kind_of(fruit: str, title: str) -> str:
    """The kind ``title`` names for ``fruit``: a carrot's only, as on main."""
    return kit_carrot.kind_of(fruit, title)


def most(fruit: str, kind: str, default: int) -> int:
    """The most a pack of ``kind`` draws: ``default``, as on main."""
    return default
