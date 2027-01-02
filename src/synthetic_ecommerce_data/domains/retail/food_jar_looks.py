"""Which drawing each food sold in the ``jar`` shape gets (gen#1196).

Eight product types of food are sold in the one shape, and one type holds unlike things: its
Pickles are gherkins, onions in vinegar and cherries in syrup among others, and a Sauce is a jar of
gravy granules or of pesto. So the look is read from the product's type and, within the type, from
the words of its title. A derived style can swap its template's fruit for another (a Blackcurrant
Jam Gift Jar for a Raspberry one), and its title says which, so the picture does too. The last row
of each type names no word: it is the drawing of any other product of it.

:func:`textured_looks.look` asks here for a jar, and draws what :mod:`kit_food_jars` holds. A type
not in :data:`LOOKS` keeps the flat jar of :mod:`kit`.
"""

from __future__ import annotations

#: Product type -> its (words of the title, look) rows, read in order.
LOOKS: dict[str, tuple[tuple[str, str], ...]] = {
    "Jam": (
        ("Lemon Curd", "lemon curd"),
        ("Blood Orange", "thin cut marmalade"),
        ("Marmalade", "marmalade"),
        ("Raspberry Jam Gift Jar", "gift raspberry jam"),
        ("Strawberry Jam Gift Jar", "gift strawberry jam"),
        ("Apricot Jam Gift Jar", "gift apricot jam"),
        ("Damson Jam Gift Jar", "gift damson jam"),
        ("Gift Jar", "gift blackcurrant jam"),
        ("Seedless", "seedless jam"),
        ("Blackcurrant", "blackcurrant jam"),
        ("Raspberry", "raspberry jam"),
        ("Apricot", "apricot jam"),
        ("Damson", "damson jam"),
        ("Cherries", "cherry jam"),
        ("", "strawberry jam"),
    ),
    "Honey": (("Set Honey", "set honey"), ("", "clear honey")),
    "Chutney": (
        ("Onion Chutney Gift Jar", "gift onion chutney"),
        ("Tomato Chutney Gift Jar", "gift tomato chutney"),
        ("Mango Chutney Gift Jar", "gift mango chutney"),
        ("Gift Jar", "gift apple chutney"),
        ("Tomato", "tomato chutney"),
        ("Onion", "onion chutney"),
        ("Apple", "apple chutney"),
        ("Mango", "mango chutney"),
        ("Nigella", "mango chutney"),
        ("", "onion chutney"),
    ),
    "Spread": (
        ("Hazelnut", "hazelnut spread"),
        ("Chocolate", "chocolate spread"),
        ("Almond", "almond butter"),
        ("Cashew", "cashew butter"),
        ("Crunchy", "crunchy peanut butter"),
        ("", "peanut butter"),
    ),
    "Butter & Spreads": (("Houmous", "houmous pot"), ("", "spread tub")),
    "Pickle": (
        ("Tomatoes in Olive Oil", "tomatoes in olive oil"),
        ("Tomatoes", "dried tomatoes"),
        ("Pickled Onions", "pickled onions"),
        ("Onions Chutney", "onion pickle"),
        ("Lemons", "preserved lemons"),
        ("Cherries", "cherries in syrup"),
        ("", "gherkins"),
    ),
    "Sauce": (("Gravy", "gravy granules"), ("Pesto", "pesto"), ("", "pasta sauce")),
    "World Food": (
        ("Korma", "korma paste"),
        ("Curry", "thai curry paste"),
        ("Mango", "mango relish"),
        ("Coconut", "coconut paste"),
        ("Miso", "miso paste"),
        ("", "harissa"),
    ),
}
#: The scale the smallest pack of a look is drawn at (:data:`textured_looks.PACK_BOTTOMS`).
PACK_BOTTOMS = {look: 0.92 for rows in LOOKS.values() for _, look in rows}


def look(rec: dict) -> str | None:
    """The look ``rec`` is drawn with, if it is a product of one of the types above."""
    rows = LOOKS.get(rec.get("product_type", ""), ())
    return next((own for words, own in rows if words in rec.get("title", "")), None)
