"""Soups, dips and sandwiches. The recipes sit beside their families."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.grocery_lunch_families import (
    LUNCH_INGREDIENTS,
)

HEAD = LUNCH_INGREDIENTS

BASE_ROWS = """
cream: sour cream
cheese: soft cheese
eggs: boiled egg
wheat: malted wheat bread (wheat flour, water, malted wheat flakes, yeast, salt); white bread (wheat flour, water, yeast, salt)
barley: pearl barley
tomatoes: tomato paste
broccoli: broccoli
chickpeas: cooked chickpea
peas: pea
ham: ham
salmon: smoked salmon
tuna: tuna
lentils: red lentil
artichokes: artichoke
avocados: avocado
bacon: bacon
black beans: black bean
squash: butternut squash
celery: celery
pasta: cooked pasta (water, durum wheat semolina)
turkey: cooked turkey breast
cress: cress
dill: dill
eggplants: eggplant
chilli: green chilli
horseradish: horseradish
prawns: prawn
rocket: rocket
sesame: sesame seed paste
thyme: thyme
"""
