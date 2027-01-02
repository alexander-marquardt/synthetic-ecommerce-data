"""Ice cream, frozen vegetables and battered fish."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

TAIL = {
    "FRV": "sunflower oil, sea salt, black pepper",
}

HEAD = {
    ("ICE", "Vanilla"): "whole milk, cream, sugar, skimmed milk powder, egg yolk, vanilla extract, stabiliser (locust bean gum)",
    ("ICE", "Mint Choc Chip"): "milk, sugar, cream, chocolate chips ({6-9}%), skimmed milk powder, peppermint oil, emulsifier (soya lecithin), stabiliser (guar gum)",
    ("ICE", "Honeycomb"): "milk, cream, sugar, honeycomb pieces ({8-12}%), skimmed milk powder, honey, stabiliser (guar gum)",
    ("ICE", "Lemon Sorbet"): "water, sugar, lemon juice from concentrate ({18-24}%), glucose syrup, lemon zest, stabiliser (pectin)",
    ("ICE", "Coconut Dairy Free"): "water, coconut milk ({12-18}%), sugar, coconut oil, glucose syrup, stabiliser (locust bean gum)",
    ("ICE", "Salted Caramel"): "milk, cream, sugar, caramel sauce ({8-12}%), skimmed milk powder, sea salt, stabiliser (guar gum)",
    ("FRV", "Garden Peas"): "garden peas ({88-94}%), water",
    ("FRV", "Sweetcorn"): "sweetcorn kernels ({88-94}%), water",
    ("FRV", "Mixed Vegetables"): "carrots, sweetcorn, garden peas, green beans",
    ("FRV", "Broccoli Florets"): "broccoli florets ({88-94}%), water",
    ("FRV", "Edamame Beans"): "edamame soya beans ({88-94}%), water",
    ("BBF", "Beer Battered Scottish Haddock"): "haddock ({45-55}%), wheat flour, water, beer (water, barley malt), rapeseed oil, maize starch, salt, raising agents (diphosphates, sodium carbonates)",
    ("BBF", "Beer Battered Cod Fillets"): "cod ({45-55}%), wheat flour, water, beer (water, barley malt), rapeseed oil, maize starch, salt, raising agents (diphosphates, sodium carbonates)",
    ("BBF", "Crispy Battered Haddock"): "haddock ({45-55}%), wheat flour, water, rapeseed oil, maize starch, salt, raising agents (diphosphates, sodium carbonates)",
}  # fmt: skip

BASE_ROWS = """
sweetcorn: sweetcorn kernel
soya: edamame soya bean
caramel: caramel sauce
broccoli: broccoli floret
peas: garden pea
pectin: stabiliser (pectin)
guar gum: stabiliser (guar gum)
locust bean gum: stabiliser (locust bean gum)
"""
