"""Chilled ready meals and pizza."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("RDY", "Chicken Tikka Masala"): "cooked chicken breast ({22-28}%), water, tomato, cream ({6-9}%), onion, yoghurt, rapeseed oil, ginger, garlic, ground coriander, cumin, sugar, salt, turmeric, chilli powder",
    ("RDY", "Beef Lasagne"): "beef ({18-24}%), water, tomato, cooked lasagne pasta (water, durum wheat semolina), milk, onion, carrot, cheddar cheese, butter, wheat flour, salt, garlic, oregano",
    ("RDY", "Vegetable Chilli"): "kidney beans, tomato, water, onion, red pepper, sweetcorn, rapeseed oil, garlic, cumin, chilli powder, salt",
    ("RDY", "Macaroni Cheese"): "cooked macaroni (water, durum wheat semolina), milk, cheddar cheese ({16-22}%), wheat flour, butter, mustard powder, salt, nutmeg",
    ("RDY", "Thai Green Curry"): "cooked chicken, coconut milk ({14-20}%), water, green beans, bamboo shoots, green curry paste, sugar, lime leaf, salt, rapeseed oil",
    ("RDY", "Lemon Chicken"): "cooked chicken breast ({30-38}%), water, lemon juice, sugar, maize starch, rapeseed oil, garlic, salt, lemon zest, ginger",
    ("PIZ", "Margherita"): "wheat flour, tomato, mozzarella cheese ({18-24}%), water, rapeseed oil, yeast, salt, basil, sugar",
    ("PIZ", "Pepperoni"): "wheat flour, mozzarella cheese, tomato, pepperoni ({10-15}%), water, rapeseed oil, yeast, salt, sugar, oregano",
    ("PIZ", "Vegan Garden"): "wheat flour, tomato, water, red pepper, courgette, aubergine, rapeseed oil, yeast, dairy free topping (coconut oil, potato starch), salt, basil",
    ("PIZ", "Four Cheese"): "wheat flour, tomato, mozzarella cheese ({12-16}%), cheddar cheese, edam cheese, emmental cheese, water, rapeseed oil, yeast, salt",
    ("PIZ", "Ham & Pineapple"): "wheat flour, mozzarella cheese, tomato, cooked ham ({8-12}%), pineapple ({8-12}%), water, rapeseed oil, yeast, salt",
}  # fmt: skip

BASE_ROWS = """
lime leaves: lime leaf
wheat: cooked lasagne pasta (water, durum wheat semolina); cooked macaroni (water, durum wheat semolina)
aubergines: aubergine
bamboo shoots: bamboo shoot
chicken: cooked chicken
ham: cooked ham
pepperoni: pepperoni
dairy free topping: dairy free topping (coconut oil, potato starch)
"""
