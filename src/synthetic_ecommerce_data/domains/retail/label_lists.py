"""The ingredient lists of the food types the grocery build does not make (gen#1518).

:mod:`grocery` writes each of its SKUs a label list. A style of a type spec, and each style derived
from one, had none, so a coffee pod or a granola stated no ingredient. :func:`complete` is the last
pass of :func:`scale.build`: it reads a style's own attributes (a granola's grain and flavor, a
flour's type), so a derived style lists what its own title says. It runs after every style is drawn
and changes no id, title, price or picture.

A list has the grocery build's form (:mod:`grocery_ingredients`): heaviest first, ``{lo-hi}`` drawn
once per product. A pack of one ingredient lists that one. The allergens a list names are stated as
``contains`` on the product and on each SKU. A may-contain trace and a dietary claim are not
invented here.
"""

# ruff: noqa: E501 -- one list per line reads better than wrapped.

from __future__ import annotations

from collections.abc import Callable

from synthetic_ecommerce_data.domains.retail.grocery_ingredients import label_list

#: A list and the allergens it names, in :data:`grocery_rows.ALLERGENS`' names.
Label = tuple[str, tuple[str, ...]]

COFFEE: Label = ("100% arabica coffee", ())

#: Granola: its grain, then its flavor and what it is baked with. The oil is rapeseed because a
#: template's description names it.
GRAINS: dict[str, Label] = {
    "Oat": ("rolled oats ({50-60}%)", ("Gluten",)),
    "Spelt": ("spelt flakes ({50-60}%)", ("Gluten",)),
    "Buckwheat": ("buckwheat flakes ({50-60}%)", ()),
}
GRANOLA_FLAVORS: dict[str, Label] = {
    "Honey & Almond": (
        "honey ({6-10}%), almonds ({5-8}%), rapeseed oil, sugar, salt",
        ("Tree Nuts",),
    ),
    "Fruit & Nut": (
        "raisins ({8-12}%), hazelnuts ({4-8}%), rapeseed oil, sugar, salt",
        ("Tree Nuts",),
    ),
    "Maple & Pecan": (
        "maple syrup ({6-10}%), pecans ({4-6}%), rapeseed oil, sugar, salt",
        ("Tree Nuts",),
    ),
    "Apple & Cinnamon": ("dried apple ({6-10}%), rapeseed oil, sugar, cinnamon, salt", ()),
    "Coconut & Cashew": (
        "desiccated coconut ({6-10}%), cashew nuts ({4-6}%), rapeseed oil, sugar, salt",
        ("Tree Nuts",),
    ),
    "Tropical Fruit": (
        "dried pineapple ({5-8}%), dried mango ({3-4}%), dried papaya ({1-2}%), rapeseed oil, sugar, salt",
        (),
    ),
    "Mixed Seed": (
        "sunflower seeds ({6-9}%), pumpkin seeds ({3-5}%), linseed ({1-2}%), rapeseed oil, sugar, salt",
        (),
    ),
}

#: White wheat flour is fortified by law in the UK; a wholemeal or another grain's flour is not.
_WHITE = "wheat flour, calcium carbonate, iron, niacin, thiamin"
FLOURS: dict[str, Label] = {
    "Plain": (_WHITE, ("Gluten",)),
    "Pizza": (_WHITE, ("Gluten",)),
    "Strong Bread": (_WHITE, ("Gluten",)),
    "Self-Raising": (
        "wheat flour, raising agents (diphosphates, sodium carbonates), calcium carbonate, iron, niacin, thiamin",
        ("Gluten",),
    ),
    "Wholemeal Wheat": ("wholemeal wheat flour", ("Gluten",)),
    "Wholemeal Spelt": ("wholemeal spelt flour", ("Gluten",)),
    "Rye": ("rye flour", ("Gluten",)),
    "Buckwheat": ("buckwheat flour", ()),
    "Chickpea": ("chickpea flour", ()),
}

#: A brownie mix: sugar, flour and cocoa, then its flavor. Chocolate pieces carry soya lecithin.
BROWNIE_BASE = "sugar, wheat flour ({25-32}%), cocoa powder ({10-14}%)"
BROWNIE_END = "salt, raising agent (sodium bicarbonate)"
_LECITHIN = "emulsifier (soya lecithin)"
BROWNIE_FLAVORS: dict[str, Label] = {
    "Chocolate Fudge": (f"dark chocolate chips ({{6-9}}%), {_LECITHIN}", ("Soy",)),
    "Double Chocolate": (f"dark chocolate chips ({{6-9}}%), {_LECITHIN}", ("Soy",)),
    "Triple Chocolate": (
        "milk chocolate chips ({5-7}%), dark chocolate chips ({3-4}%), "
        f"white chocolate chips ({{1-2}}%), {_LECITHIN}",
        ("Milk", "Soy"),
    ),
    "Salted Caramel": ("salted caramel sauce ({6-9}%), skimmed milk powder", ("Milk",)),
    "Toffee": ("toffee pieces ({6-9}%), skimmed milk powder", ("Milk",)),
    "Walnut": ("walnuts ({6-9}%)", ("Tree Nuts",)),
    "Pecan": ("pecans ({6-9}%)", ("Tree Nuts",)),
    "Hazelnut": ("roasted hazelnuts ({6-9}%)", ("Tree Nuts",)),
    "Peanut Butter": ("peanut paste ({6-9}%)", ("Peanuts",)),
    "Raspberry": ("freeze-dried raspberries ({2-4}%)", ()),
    "Vanilla": ("vanilla sugar ({3-5}%)", ()),
}


def _granola(values: dict[str, str]) -> Label:
    grain, grain_codes = GRAINS[values["grain"]]
    flavor, flavor_codes = GRANOLA_FLAVORS[values["flavor"]]
    return f"{grain}, {flavor}", grain_codes + flavor_codes


def _brownie(values: dict[str, str]) -> Label:
    flavor, codes = BROWNIE_FLAVORS[values["flavor"]]
    return f"{BROWNIE_BASE}, {flavor}, {BROWNIE_END}", ("Gluten", *codes)


#: Product type -> the label of a style, from its attribute values. A value with no row is an
#: error, so a new flavor cannot ship without its list.
LABELS: dict[str, Callable[[dict[str, str]], Label]] = {
    "Coffee Pods": lambda values: COFFEE,
    "Granola": _granola,
    "Flour": lambda values: FLOURS[values["flour_type"]],
    "Brownie Mix": _brownie,
}


def labeled(rec: dict) -> dict:
    """``rec`` with its label list and allergens, or ``rec`` itself when its type is not covered
    or it already has a list (a grocery style). The record passed in is not edited: templates are
    shared between builds."""
    label = LABELS.get(rec["product_type"])
    if label is None or "ingredients" in rec:
        return rec
    text, allergens = label({e["key"]: str(e["value"]) for e in rec["attributes"]})
    listed = label_list(text, rec["product_id"])
    own = {"contains": list(allergens)} if allergens else {}
    return rec | {
        "ingredients": listed,
        "attributes": rec["attributes"]
        + [{"key": "contains", "name": "Contains", "value": v} for v in allergens],
        "skus": [sku | own | {"ingredients": listed} for sku in rec["skus"]],
    }


def complete(records: list[dict]) -> list[dict]:
    """Label every covered style of ``records``, in place in the list, and return the list."""
    records[:] = [labeled(r) for r in records]
    return records
