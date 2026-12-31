# Food sold in jars, each in its own (gen#1196)

Eight food types share the `jar` shape, and all of them were one flat jar in a tint. Each is now drawn
in the pack it is sold in, textured, over at least half of the product area. The record's color is the
food's, seen through the glass, and its accent is the lid's (a honey's paper seal; the two chilled tubs
have none).

| Type | Its pack | Products | SKUs | Fill before | Fill now |
| --- | --- | --- | --- | --- | --- |
| Jam | a fluted preserve jar under a gingham lid; the gift jar under a tied cloth | 99 | 189 | 30% to 36% | 64% to 66% |
| Honey | a six-sided jar under a gold lid and a paper seal | 46 | 91 | 30% to 36% | 61% to 63% |
| Chutney | a round-bellied jar with a tag; the gift jar with its box and recipe card | 4 | 4 | 36% | 66% to 75% |
| Spread | a wide jar under a ribbed screw lid; a chocolate spread's is waisted | 90 | 180 | 18% to 36% | 59% to 67% |
| Butter & Spreads | a round pot of houmous, an oblong spread tub | 2 | 2 | 36% | 71% to 73% |
| Pickle | a tall jar of whole pieces in vinegar, oil, brine or syrup | 7 | 8 | 36% | 64% |
| Sauce (`jar`) | a shouldered jar of pasta sauce, a squat jar of pesto, a drum of gravy granules | 3 | 3 | 36% | 63% to 65% |
| World Food | a jar narrowing to its foot, its lid and label in a patterned band | 90 | 180 | 24% to 36% | 60% to 65% |

All 657 pictures were flat and none is now. The fill is the least and the most over every SKU of the
built templates, on the plain sheet.

One type holds unlike things, so `food_jar_looks.LOOKS` picks the drawing by the product type and the
words of the title: a jar of marmalade shows shreds of peel, a crunchy peanut butter its nuts, a
lemon curd nothing but the curd. A derived style can name another
fruit than its template (a Raspberry Jam Gift Jar), and it is drawn with the fruit it names, in the
color its record gives. The two sizes of a line are drawn between 0.92 and 1.0 (`textured_looks.PACK_BOTTOMS`). A product with no label
word shows its food on the label.

- `kit_food_jars` draws the jars.
- `kit_jar_foods` draws the fruit, nuts and spices, in the glass and on the label.
- `kit_jar_parts` holds what another glass jar can use: the outline (`Jar`), the glass and its
  contents, the light on it, a label round it, a lid, and `spots`, which places pieces inside the wall.

`tests/test_round_labels_737.py` holds the parts of a jar, and the drawings to a digest, so a change to a
shared part shows. `tests/test_retail_pack_looks_748.py` holds every SKU to a highlight, a shadow and 50%, and the pictures
of Coffee, Seasoning, Baby Food, Bath Salts, Scented Candle, Air Freshener and Storage Jar to the
bytes they had before. A slice that redraws one takes its line out of `KEPT` there.

![Two products of each type, before (rows 1 and 3) and after (rows 2 and 4)](../images/food-jars-fill-1196.png)
