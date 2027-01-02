"""Invented ingredient lists for the grocery build (gen#154): data and a small expander.

A food SKU's list is its flavor's ``HEAD`` (the main ingredients, heaviest first) and
its family's ``TAIL`` (the small print), 5 to 20 strings in descending-weight order as
on a label. Everything is invented: Open Food Facts inspired only the label shape
(a bracketed percentage on a named ingredient, an additive written ``class (name)``).

Two marks in a string are drawn once per product, so every variant of a product reads
the same: ``a|b`` picks one alternative, and ``{lo-hi}`` an integer in the range.

A flavor's head must name a source of exactly the allergens its codes list
(``grocery_rows.F.codes``): ``tests/test_grocery_ingredients_154.py`` holds every list
to its SKU's ``contains``. Fresh whole fruit and vegetables carry no list, as on a
shop shelf. Plain staples (tea, coffee, milk, pasta, honey) are written as a blend of
origins or as their fortification so that a list reaches five.
"""

from __future__ import annotations

import re
import zlib

from synthetic_ecommerce_data.domains.retail import grocery_foods

# This file names no food: a family's rows are its own module, ``grocery_foods/<family>.py``, which
# the package finds by itself, so two features that add a food edit no common line (#1574).

#: Families whose products are sold loose or whole, or are wine and cider (no label list), and
#: carry no ingredients list.
NO_LIST: frozenset[str] = grocery_foods.codes("NO_LIST")

_MARK = re.compile(r"\{(\d+)-(\d+)\}")

#: Family code -> the small print every flavor of the family ends with.
TAIL: dict[str, str] = grocery_foods.merged("TAIL")

#: (family code, flavor name) -> the flavor's main ingredients, heaviest first.
HEAD: dict[tuple[str, str], str] = grocery_foods.merged("HEAD")


def _split(text: str) -> list[str]:
    """Split on the commas outside brackets."""
    out, depth, cur = [], 0, ""
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return [*out, cur.strip()] if cur.strip() else out


def _draw(text: str, pid: str) -> str:
    """One ingredient with its marks resolved, from ``pid`` and the text alone."""
    key = zlib.crc32(f"{pid}:{text}".encode())
    if "|" in text:
        options = text.split("|")
        text = options[key % len(options)]
    return _MARK.sub(lambda m: str(int(m[1]) + key % (int(m[2]) - int(m[1]) + 1)), text)


def label_list(text: str, pid: str) -> list[str]:
    """The comma-separated list ``text`` with its marks drawn for product ``pid``."""
    return list(dict.fromkeys(_draw(i, pid) for i in _split(text)))


def ingredients(family: str, flavor: str, pid: str) -> list[str] | None:
    """A flavor's list for product ``pid``: its head then its family's tail, or ``None``
    when the family carries no list."""
    if family in NO_LIST:
        return None
    items = [*_split(HEAD[family, flavor]), *_split(TAIL.get(family, ""))]
    return list(dict.fromkeys(_draw(i, pid) for i in items))


def shared(lists: list[list[str]]) -> list[str]:
    """A product's list: the items every variant lists (the base recipe), in the first
    variant's order. Never longer than a variant's list, so never over 20."""
    return [i for i in lists[0] if all(i in lst for lst in lists[1:])]


_PERCENT = re.compile(r"\s*\(\d+(?:\.\d+)?%\)")


def facet_value(item: str) -> str:
    """The filterable form of one label ingredient: lower-case, the percentage dropped
    ("Roasted Peanuts (94%)" -> "roasted peanuts"), the last word singularised when it
    is a regular plural ("red peppers" -> "red pepper", "cherries" -> "cherry"). A word
    ending in ss, us, is or ses is left alone ("molasses", "hummus")."""
    text = _PERCENT.sub("", item).strip().lower()
    head, sep, last = text.rpartition(" ")
    if last.endswith("ies") and len(last) > 4:
        last = last[:-3] + "y"
    elif last.endswith("s") and not last.endswith(("ss", "us", "is", "ses")) and len(last) > 3:
        last = last[:-1]
    return head + sep + last


#: Label value (a ``facet_value`` form, a ``facets.ingredients`` string) -> the base ingredient that
#: is its head (gen#295). The committed table behind ``facets.ingredient_base``: no heuristic. One
#: number form: the plural for a countable (peanuts, oranges), the mass noun otherwise (salt,
#: sugar). A label value with no row keeps its own value and is reported by :func:`unmapped`.
#: Several forms of one ingredient read as one: "orange peel" and "orange juice" are both oranges,
#: "emulsifier (soya lecithin)" is soya.
BASE: dict[str, str] = grocery_foods.base_rows()


def base_value(item: str) -> str:
    """The base ingredient of one label row (its raw text or its ``facet_value`` form): its row in
    :data:`BASE`, else its own filterable value."""
    value = facet_value(item)
    return BASE.get(value, value)


def unmapped(values) -> list[str]:  # noqa: ANN001
    """The label values with no row in :data:`BASE`, sorted: the build reports them."""
    return sorted(set(values) - set(BASE))


#: The allergen a ``contains`` / ``may_contain`` value names -> its canonical facet value
#: (gen#294). The same value ``facets.ingredient_base`` holds for that ingredient (``peanuts``,
#: ``milk``, ``eggs``, ``soya``). Singular and plural spellings are the vocabulary's job, not
#: the data's (elastic/prism#12043).
ALLERGEN_BASE: dict[str, str] = {
    "Peanuts": "peanuts", "Tree Nuts": "tree nuts", "Milk": "milk", "Gluten": "gluten",
    "Soy": "soya", "Egg": "eggs", "Fish": "fish",
}

#: Allergens that name a group of ingredients (almonds, hazelnuts ...; wheat, barley, rye, oats;
#: salmon, tuna ...), so no single base ingredient is theirs: their own value, in the same
#: lower-case form, and the only values of ``facets.contains`` the base table has no row for.
#: ``nuts`` groups both nut allergens (#909).
ALLERGEN_GROUPS: frozenset[str] = frozenset({"tree nuts", "gluten", "fish", "nuts"})

#: The allergen and ingredient value a row with any nut also holds (#909): "any product that has
#: peanuts, also has an allergen that is nuts" (the maintainer, 2026-11-08,
#: elastic/prism-retail-and-industrial-old#832), so a "without nuts" filter has a value to read.
NUTS = "nuts"
#: The ``contains`` / ``may_contain`` values that are a nut.
NUT_ALLERGENS: frozenset[str] = frozenset({"peanuts", "tree nuts"})
#: The ``ingredient_base`` values that are a nut: peanuts and the tree-nut rows of :data:`BASE`.
NUT_BASES: frozenset[str] = frozenset(
    {"peanuts", "almonds", "brazil nuts", "cashews", "hazelnuts", "walnuts", "pecans",
     "pine nuts"}
)


def with_nuts(values: list[str], nuts: frozenset[str]) -> list[str]:
    """``values`` with :data:`NUTS` last when one of them is in ``nuts`` (#909)."""
    return [*values, NUTS] if nuts & set(values) and NUTS not in values else values


def allergen_value(allergen: str) -> str:
    """The canonical facet value of one allergen name (``Soy`` -> ``soya``)."""
    return ALLERGEN_BASE[allergen]
