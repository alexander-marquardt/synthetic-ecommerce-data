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

from synthetic_ecommerce_data.domains.retail.grocery_ingredients import label_list, shared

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


#: Text several lists below share.
_RAISING = "raising agents (diphosphates, sodium carbonates)"
_BEER = "beer (water, barley malt)"
_MILK_CHOCOLATE = f"sugar, cocoa butter, whole milk powder, cocoa mass, {_LECITHIN}"
_DARK_CHOCOLATE = f"cocoa mass ({{55-70}}%), sugar, cocoa butter, {_LECITHIN}"
_TABLET = "sugar, condensed skimmed milk ({20-28}%), butter ({6-10}%)"

PASTA: Label = ("durum wheat semolina", ("Gluten",))
SQUID_INK_PASTA: Label = ("durum wheat semolina, squid ink ({2-3}%)", ("Gluten",))

TEAS: dict[str, Label] = {
    "English Breakfast": ("black tea (assam), black tea (kenya), black tea (ceylon)", ()),
    "Assam": ("black tea (assam)", ()),
    "Earl Grey": ("black tea (ceylon), bergamot flavoring ({2-4}%)", ()),
    "Jasmine Green": ("green tea (gunpowder), jasmine petals ({3-6}%)", ()),
    "Peppermint": ("peppermint leaves", ()),
    "Rooibos": ("rooibos", ()),
}
#: A tea that names no blend, by its title.
OTHER_TEAS: dict[str, Label] = {
    "green tea": ("green tea (sencha)", ()),
    "lemon drizzle cake flavour": (
        "black tea, lemon peel ({6-10}%), natural lemon flavoring, natural flavoring",
        (),
    ),
}

#: A jam's fruit. A conserve with extra fruit and a jam with less sugar hold more of it.
JAM_FRUITS: dict[str, str] = {
    "Strawberry": "strawberries",
    "Raspberry": "raspberries",
    "Apricot": "apricots",
    "Blackcurrant": "blackcurrants",
    "Damson": "damsons",
}
JAM_END = "sugar, gelling agent (pectin), acidity regulator (citric acid)"
MARMALADE: Label = (
    "sugar, blood oranges ({30-38}%), gelling agent (pectin), acidity regulator (citric acid)",
    (),
)

CRISPS: dict[str, Label] = {
    "Sea Salt": ("potatoes, sunflower oil, sea salt", ()),
    "Cheese & Onion": (
        "potatoes, sunflower oil, cheese powder ({3-6}%), onion powder, whey powder, sea salt",
        ("Milk",),
    ),
    "Salt & Vinegar": (
        "potatoes, sunflower oil, salt, white wine vinegar powder, acidity regulator (sodium diacetate)",
        (),
    ),
    "Smoked Paprika": (
        "potatoes, sunflower oil, smoked paprika ({1-3}%), sugar, onion powder, sea salt",
        (),
    ),
}
#: Crisps that state no flavor attribute, by title.
OTHER_CRISPS: dict[str, Label] = {
    "jacket potato": (
        "potatoes, sunflower oil, onion powder, salt, yeast extract, natural flavoring",
        (),
    ),
    "fridge forager cheese": ("cheddar cheese ({94-97}%), maize starch, salt", ("Milk",)),
    "ready salted": ("potatoes, sunflower oil, salt", ()),
    "cheese and onion": CRISPS["Cheese & Onion"],
    "sea salt": CRISPS["Sea Salt"],
}

CHUTNEYS: dict[str, Label] = {
    "Caramelised Onion": (
        "onions ({45-55}%), sugar, spirit vinegar, sultanas, salt, mustard powder",
        (),
    ),
    "Spiced Tomato": (
        "tomatoes ({45-55}%), sugar, spirit vinegar, onions, ground ginger, chilli powder, salt",
        (),
    ),
    "Mango": ("mango ({45-55}%), sugar, spirit vinegar, salt, ground ginger, chilli powder", ()),
    "Apple and Ale": (
        f"apples ({{35-42}}%), sugar, onions, {_BEER}, malt vinegar, raisins, salt, spice",
        ("Gluten",),
    ),
}

#: A cake, by the sponge its description names.
_CAKE_CODES = ("Gluten", "Milk", "Egg")
_VANILLA = f"sugar, wheat flour, butter, egg, icing sugar, vanilla extract, {_RAISING}, salt"
CAKES: dict[str, Label] = {
    "red velvet sponge": (
        f"sugar, wheat flour, cheese ({{10-14}}%), butter, egg, cocoa powder ({{1-3}}%), beetroot juice, {_RAISING}, salt",
        _CAKE_CODES,
    ),
    "layered with raspberry jam and cream": (
        f"sugar, wheat flour, double cream ({{14-20}}%), butter, egg, raspberry jam ({{8-12}}%), strawberries, raspberries, vanilla extract, {_RAISING}, salt",
        _CAKE_CODES,
    ),
    "rich fruit cake": (
        "vine fruit ({30-38}%), sugar, wheat flour, butter, ground almonds ({6-10}%), egg, icing sugar, glace cherries, candied orange peel, spice, salt",
        (*_CAKE_CODES, "Tree Nuts"),
    ),
    "chocolate sponge": (
        f"sugar, wheat flour, butter, egg, icing sugar, cocoa powder ({{4-8}}%), {_RAISING}, salt",
        _CAKE_CODES,
    ),
    "strawberry sponge": (
        f"sugar, wheat flour, butter, egg, icing sugar, strawberry puree ({{4-8}}%), {_RAISING}, salt",
        _CAKE_CODES,
    ),
    "lemon sponge": (
        f"sugar, wheat flour, butter, egg, icing sugar, lemon juice ({{2-5}}%), lemon zest, {_RAISING}, salt",
        _CAKE_CODES,
    ),
    "vanilla sponge": (_VANILLA, _CAKE_CODES),
    "vanilla cupcakes with swirled blue icing and a cherry": (
        f"sugar, wheat flour, butter, egg, icing sugar, glace cherries, vanilla extract, {_RAISING}, salt",
        _CAKE_CODES,
    ),
    "vanilla cupcakes": (_VANILLA, _CAKE_CODES),
    # A mix in a box: dry, so its milk and egg are powders.
    "microwave mug cake": (
        f"sugar, wheat flour, sunflower oil, dried egg, skimmed milk powder, {_RAISING}, salt",
        _CAKE_CODES,
    ),
}

_JELLY = "glucose syrup, sugar, modified maize starch"
_JELLY_END = "natural flavoring, color (anthocyanins)"
SWEETS: dict[str, Label] = {
    "tablet": (f"{_TABLET}, vanilla extract", ("Milk",)),
    "sour banana and lime": (
        f"{_JELLY}, citric acid, banana puree ({{1-3}}%), lime juice, malic acid, natural flavoring",
        (),
    ),
    "banana flavor": (f"{_JELLY}, banana puree ({{1-3}}%), citric acid, natural flavoring", ()),
    "bubblegum": (f"sugar, glucose syrup, dextrose, citric acid, {_JELLY_END}", ()),
    "fizzy": (
        f"{_JELLY}, fruit juice from concentrate ({{1-3}}%), citric acid, sodium bicarbonate, {_JELLY_END}",
        (),
    ),
    "fruit": (
        f"{_JELLY}, fruit juice from concentrate ({{1-3}}%), citric acid, {_JELLY_END}",
        (),
    ),
}

CHOCOLATE_BOXES: dict[str, Label] = {
    "tablet": (f"{_TABLET}, whisky ({{1-3}}%), vanilla extract", ("Milk",)),
    "dark chocolate": (_DARK_CHOCOLATE, ("Soy",)),
    "milk chocolate": (_MILK_CHOCOLATE, ("Milk", "Soy")),
}

CHIPS: dict[str, Label] = {
    "beer battered": (
        f"potatoes ({{78-84}}%), wheat flour, sunflower oil, {_BEER}, salt, raising agent (sodium bicarbonate)",
        ("Gluten",),
    ),
    "croquettes": (
        "potatoes ({72-80}%), wheat flour, sunflower oil, yeast, salt, black pepper",
        ("Gluten",),
    ),
    "garlic and herb": (
        "potatoes ({84-90}%), sunflower oil, potato starch, garlic, herbs (parsley, thyme), salt",
        (),
    ),
    "hash browns": ("potatoes ({84-90}%), sunflower oil, potato starch, salt, black pepper", ()),
    "rosti": ("potatoes ({80-86}%), onions ({6-9}%), sunflower oil, salt, black pepper", ()),
    "waffles": ("potatoes ({82-88}%), sunflower oil, potato starch, salt, onion powder", ()),
    "salt and pepper": ("potatoes ({90-94}%), sunflower oil, sea salt, black pepper", ()),
    "wedges": ("potatoes ({88-92}%), sunflower oil, smoked paprika, garlic, salt", ()),
    "sweet potato fries": ("sweet potato ({86-90}%), sunflower oil, rice flour, salt", ()),
    "roast potatoes": ("potatoes ({93-96}%), sunflower oil", ()),
    "oven chips": ("potatoes ({94-97}%), sunflower oil", ()),
    "skinny fries": ("potatoes ({93-96}%), sunflower oil", ()),
    "chunky chips": ("potatoes ({94-97}%), sunflower oil", ()),
}

MEAT_FREE: dict[str, Label] = {
    "ham slices": (
        "water, wheat protein ({14-18}%), soya protein ({8-12}%), rapeseed oil, salt, natural flavoring",
        ("Gluten", "Soy"),
    ),
    "bacon rashers": (
        "water, soya protein ({22-28}%), rapeseed oil, salt, smoke flavoring, smoked paprika",
        ("Soy",),
    ),
    "sausages": (
        "water, pea protein ({16-22}%), rapeseed oil, potato starch, herbs (parsley, thyme), salt, black pepper",
        (),
    ),
}

BEERS: dict[str, Label] = {
    "pineapple": (
        "water, malted barley, wheat malt, pineapple puree ({4-8}%), passion fruit juice ({1-3}%), hops, yeast",
        ("Gluten",),
    ),
    "hazy wheat beer": ("water, wheat malt, malted barley, hops, yeast", ("Gluten",)),
    "white wheat beer": (
        "water, wheat malt, malted barley, orange peel, coriander seeds, hops, yeast",
        ("Gluten",),
    ),
    "table beer": ("water, malted barley, english hops, yeast", ("Gluten",)),
}

#: A hamper or a gift lists the ingredients of all it holds together.
GIFTS: dict[str, Label] = {
    "afternoon tea gift hamper": (
        f"wheat flour, sugar, butter, vine fruit, strawberries, black tea, egg, gelling agent (pectin), {_RAISING}, salt",
        _CAKE_CODES,
    ),
    "cheese & chutney gift hamper": (
        "cheddar cheese, edam cheese, emmental cheese, rolled oats, tomatoes, onions, sugar, spirit vinegar, palm oil, salt",
        ("Milk", "Gluten"),
    ),
    "letterbox brownie gift": (
        f"sugar, butter, egg, wheat flour, dark chocolate chips ({{12-18}}%), cocoa powder, {_LECITHIN}, salt",
        (*_CAKE_CODES, "Soy"),
    ),
    "letterbox tea gift": (
        "black tea (assam), black tea (ceylon), green tea (sencha), peppermint leaves",
        (),
    ),
}

JUICES: dict[str, Label] = {
    "blood orange juice": ("blood orange juice (100%)", ()),
    "pressed apple juice": ("pressed apples (100%)", ()),
}


#: Product type -> the lists of its few styles, by a word of the title.
SINGLES: dict[str, dict[str, Label]] = {
    "Battered Fish": {
        "haddock": (
            f"haddock ({{50-60}}%), wheat flour, sunflower oil, {_BEER}, maize starch, salt, raising agent (sodium bicarbonate)",
            ("Fish", "Gluten"),
        ),
    },
    "Biscuit": {"chocolate money": (_MILK_CHOCOLATE, ("Milk", "Soy"))},
    "Bread": {
        "malted beer bread": (
            f"wheat flour, water, {_BEER}, malted barley flour, rapeseed oil, yeast, salt",
            ("Gluten",),
        ),
    },
    "Christmas Pudding": {
        "cherry & orange": (
            "vine fruit ({30-38}%), sugar, wheat flour, glace cherries ({8-12}%), vegetable suet, egg, orange zest, spice, salt",
            ("Gluten", "Egg"),
        ),
    },
    "Cookies": {
        "chocolate & orange": (
            f"wheat flour, sugar, butter, dark chocolate chips ({{15-20}}%), {_LECITHIN}, orange oil, raising agent (sodium bicarbonate), salt",
            ("Gluten", "Milk", "Soy"),
        ),
    },
    "Doughnut": {
        "sugar ring": (
            "wheat flour, water, sugar, palm oil, yeast, egg, skimmed milk powder, salt",
            ("Gluten", "Egg", "Milk"),
        ),
    },
    "Ginger Beer": {
        "ginger beer": (
            "carbonated water, sugar, ginger root ({2-4}%), citric acid, chilli extract, natural flavoring",
            (),
        ),
    },
    "Honey": {"honey": ("honey", ())},
    "Hot Chocolate": {
        "orange hot chocolate": (
            "sugar, cocoa powder ({18-25}%), skimmed milk powder, orange oil, natural flavoring, salt",
            ("Milk",),
        ),
    },
    "Nuts & Popcorn": {"roasted almonds": ("roasted almonds", ("Tree Nuts",))},
    "Panettone": {
        "cranberry & orange": (
            "wheat flour, butter, sugar, egg yolk, dried cranberries ({8-12}%), candied orange peel ({5-8}%), yeast, salt",
            ("Gluten", "Milk", "Egg"),
        ),
    },
    "Pickle": {
        "gherkin": ("gherkins ({50-55}%), water, spirit vinegar, sugar, salt, spice extract", ()),
    },
    "Porridge": {"porridge oats": ("rolled oats", ("Gluten",))},
    "Root Beer": {
        "root beer": (
            "carbonated water, sugar, sarsaparilla extract, vanilla extract, color (caramel), citric acid",
            (),
        ),
    },
    "Seasoning": {"black pepper": ("black peppercorns", ())},
    "Soft Drink": {
        "cherry sparkling water": ("carbonated spring water, natural cherry flavoring", ()),
    },
    "Sugar": {"caster": ("sugar", ()), "demerara": ("demerara sugar", ())},
    "Tinned Food": {"sweetcorn": ("sweetcorn ({78-84}%), water, salt", ())},
    "Vinegar": {"red wine vinegar": ("red wine vinegar", ())},
}


def _said(rows: dict[str, Label]) -> Callable[[dict[str, str]], Label]:
    """The label of the first row whose words a style's title or description says."""

    def label(values: dict[str, str]) -> Label:
        text = f"{values['title']}. {values['description']}".lower()
        for words, found in rows.items():
            if words in text:
                return found
        raise KeyError(values["title"])

    return label


def _valued(key: str, rows: dict[str, Label], other: dict[str, Label]) -> Callable[..., Label]:
    """The label of the attribute ``key``, or for a style that states none, of its words."""
    said = _said(other)
    return lambda values: rows[values[key]] if key in values else said(values)


def _coffee(values: dict[str, str]) -> Label:
    if "caffeine" in values:
        return "decaffeinated arabica coffee", ()
    if "Instant" in values["title"]:
        return "freeze-dried arabica coffee", ()
    return COFFEE


def _jam(values: dict[str, str]) -> Label:
    if "fruit" not in values:
        return _said({"blood orange marmalade": MARMALADE})(values)
    more = any(form in values["title"] for form in ("Extra Fruit", "Reduced Sugar"))
    share = "{55-65}" if more else "{45-50}"
    return f"{JAM_FRUITS[values['fruit']]} ({share}%), {JAM_END}", ()


def _chutney(values: dict[str, str]) -> Label:
    text, codes = CHUTNEYS[values["flavor"]]
    return (f"{text}, nigella seeds" if "Nigella" in values["title"] else text), codes


def _pasta(values: dict[str, str]) -> Label:
    return SQUID_INK_PASTA if "squid ink" in values["description"].lower() else PASTA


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
    "Pasta": _pasta,
    "Tea": _valued("blend", TEAS, OTHER_TEAS),
    "Coffee": _coffee,
    "Jam": _jam,
    "Crisps": _valued("flavor", CRISPS, OTHER_CRISPS),
    "Chutney": _chutney,
    "Cake": _said(CAKES),
    "Sweets": _said(SWEETS),
    "Chocolate Box": _said(CHOCOLATE_BOXES),
    "Chips": _said(CHIPS),
    "Meat Alternative": _said(MEAT_FREE),
    "Beer": _said(BEERS),
    "Hamper": _said(GIFTS),
    "Letterbox Gift": _said(GIFTS),
    "Juice": _said(JUICES),
    **{product_type: _said(rows) for product_type, rows in SINGLES.items()},
}


def _values(rec: dict, sku: dict) -> dict[str, str]:
    """What the SKU says of itself: the style's attributes, its own value where it has one (a
    style of two flavors states both, and each SKU its own), and the style's words."""
    stated = {e["key"]: str(e["value"]) for e in rec["attributes"]}
    own = {k: str(sku[k]) for k in stated if k in sku}
    words = {k: rec.get(k) or "" for k in ("title", "description")}
    return stated | own | words


def labeled(rec: dict) -> dict:
    """``rec`` with each SKU's label list and allergens, or ``rec`` itself when its type is not
    covered or it already has a list (a grocery style). The style lists what all its SKUs list,
    and contains what any of them does, as a grocery style does. The record passed in is not
    edited: templates are shared between builds."""
    label = LABELS.get(rec["product_type"])
    if label is None or "ingredients" in rec:
        return rec
    skus: list[dict] = []
    contained: dict[str, None] = {}
    for sku in rec["skus"]:
        text, allergens = label(_values(rec, sku))
        own = {"contains": list(allergens)} if allergens else {}
        skus.append(sku | own | {"ingredients": label_list(text, rec["product_id"])})
        contained |= dict.fromkeys(allergens)
    base = shared([sku["ingredients"] for sku in skus])
    return (
        rec
        | ({"ingredients": base} if base else {})
        | {
            "attributes": rec["attributes"]
            + [{"key": "contains", "name": "Contains", "value": v} for v in contained],
            "skus": skus,
        }
    )


def complete(records: list[dict]) -> list[dict]:
    """Label every covered style of ``records``, in place in the list, and return the list."""
    records[:] = [labeled(r) for r in records]
    return records
