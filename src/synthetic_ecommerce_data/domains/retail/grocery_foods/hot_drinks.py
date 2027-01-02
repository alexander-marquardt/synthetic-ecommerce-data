"""Tea, coffee and hot chocolate."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("TEA", "English Breakfast"): "black tea (assam), black tea (kenya), black tea (ceylon), black tea (rwanda), black tea (malawi)",
    ("TEA", "Earl Grey"): "black tea (ceylon), black tea (assam), bergamot flavoring ({1-2}%), cornflower petals, orange peel",
    ("TEA", "Peppermint"): "peppermint leaves, spearmint leaves, natural mint flavoring, liquorice root, lemon balm",
    ("TEA", "Lemon & Ginger"): "ginger root, lemon peel, lemongrass, natural lemon flavoring, liquorice root",
    ("TEA", "Green"): "green tea (sencha), green tea (gunpowder), jasmine petals, lemon verbena, natural flavoring",
    ("TEA", "Honey & Vanilla Rooibos"): "rooibos, honey granules ({3-5}%), vanilla pieces, natural flavoring, cinnamon",
    ("COF", "Medium Roast Instant"): "freeze-dried arabica coffee, freeze-dried robusta coffee, roasted coffee granules, natural coffee aroma, coffee oil",
    ("COF", "Dark Roast Ground"): "dark roasted arabica coffee (brazil), dark roasted arabica coffee (colombia), dark roasted robusta coffee (vietnam), roasted coffee (honduras), roasted coffee (peru)",
    ("COF", "Decaf Instant"): "decaffeinated arabica coffee, decaffeinated robusta coffee, roasted coffee granules, natural coffee aroma, coffee oil",
    ("COF", "Hazelnut Flavored Ground"): "roasted arabica coffee (brazil), roasted arabica coffee (colombia), roasted robusta coffee (vietnam), natural flavorings, coffee oil",
    ("COF", "Colombian Ground"): "roasted arabica coffee (huila), roasted arabica coffee (narino), roasted arabica coffee (cauca), roasted arabica coffee (tolima), roasted arabica coffee (santander)",
    ("HOT", "Orange Drinking Chocolate"): "sugar, cocoa powder ({18-25}%), skimmed milk powder, orange oil, natural flavoring, salt",
    ("HOT", "Classic Drinking Chocolate"): "sugar, cocoa powder ({18-25}%), skimmed milk powder, natural flavoring, salt",
    ("HOT", "Salted Caramel Hot Chocolate"): "sugar, cocoa powder ({15-20}%), skimmed milk powder, caramel pieces, sea salt, natural flavoring",
}  # fmt: skip

BASE_ROWS = """
honey: honey granule
mint: natural mint flavoring
spearmint: spearmint leave
vanilla: vanilla piece
lemon balm: lemon balm
lemon verbena: lemon verbena
liquorice: liquorice root
coffee: coffee oil; natural coffee aroma; dark roasted arabica coffee (brazil); dark roasted arabica coffee (colombia); dark roasted robusta coffee (vietnam); decaffeinated robusta coffee; freeze-dried robusta coffee; roasted arabica coffee (brazil); roasted arabica coffee (cauca); roasted arabica coffee (colombia); roasted arabica coffee (huila); roasted arabica coffee (narino); roasted arabica coffee (santander); roasted arabica coffee (tolima); roasted coffee (honduras); roasted coffee (peru); roasted coffee granule; roasted robusta coffee (vietnam)
black tea: black tea (malawi); black tea (rwanda)
"""
