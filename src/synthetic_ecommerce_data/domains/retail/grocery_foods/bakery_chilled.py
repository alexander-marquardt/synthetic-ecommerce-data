"""Cream, pastries, bagels, flatbreads, prepared salads and burgers. The recipes sit beside their
families. Whole eggs (``EGG``) carry no list.
"""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_bakery_chilled_families import (
    BAKERY_CHILLED_INGREDIENTS,
)

HEAD = BAKERY_CHILLED_INGREDIENTS

NO_LIST = frozenset({"EGG"})

BASE_ROWS = """
almonds: flaked almond
pecans: pecan nut
milk: skimmed milk
cheese: feta cheese; goat's cheese; halloumi cheese; hard cheese
yoghurt: natural yoghurt
wheat: breadcrumbs (wheat flour, water, yeast, salt); cooked couscous (durum wheat semolina, water); croutons (wheat flour, water, yeast, salt)
blueberries: dried blueberry
olives: olive
onions: red onion
pasta: cooked pasta (durum wheat semolina, water)
sesame: sesame seed
lamb: lamb
carrageenan: stabiliser (carrageenan)
cabbages: white cabbage
sage: sage
"""
