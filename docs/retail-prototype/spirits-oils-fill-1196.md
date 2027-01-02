# Spirits, mead, olive oil, vinegar and bottled sauce, each in its own pack (gen#1196)

**In short:** spirits, mead, olive oil, vinegar and bottled sauce fill their picture.

Nine types drew the one `bottle` of `kit_packs`, tinted: Gin, Rum, Vodka, Whisky, Tequila, Mead,
Olive Oil, Vinegar and Sauce. Each now has a look of its own (`textured_looks.LOOKS`, drawn by
`kit_spirits_oils`; see [textured-looks-1559](textured-looks-1559.md#a-look-one-category-of-a-shared-shape)).
The record's color is the liquid's, seen through clear glass. An olive oil's is its glass, a mead's
its glaze, and a sauce's the sauce in its bottle.

A tall bottle alone covers well under half of the area. So the spirits and the olive oil stand beside
the carton or tube they are gift boxed in, as a Foundation stands beside its carton. The other three
are drawn in a stout pack they are really sold in, and stand alone.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Gin | a round apothecary bottle under a cork; a carton with a juniper sprig | 16% to 27% | 62% to 68% |
| Rum | a full-shouldered decanter, cord round its neck; a carton with a ship | 16% to 27% | 64% to 70% |
| Vodka | a straight cylinder under a steel cap; a faceted carton | 16% to 27% | 65% to 72% |
| Whisky | a round-shouldered bottle under a capsule; a tube with a metal lid | 16% to 27% | 60% to 66% |
| Tequila | a squat square bottle under a ball cork; a box with an agave | 16% to 27% | 62% to 68% |
| Olive Oil | a square dark bottle under a pourer cap; a carton with an olive branch | 17% to 27% | 65% to 69% |
| Mead | a glazed stoneware flagon, its cork under wax | 17% to 27% | 54% to 55% |
| Vinegar | a glass flagon with a finger ring | 10% to 27% | 51% to 54% |
| Sauce | a squeezy bottle: on its cap for ketchup, mayonnaise, brown and steak sauce, else upright | 10% to 27% | 52% to 60% |

All 609 pictures were flat and none is now. The fill is the least and the most over every SKU of the
built templates, on the plain sheet.

A line's smallest size is drawn at no less than 0.92 of its largest beside a carton, and 0.96 alone
(`textured_looks.PACK_BOTTOMS`). Each size keeps a scale of its own. Four products have no
label word: the two red wine vinegars print grapes, and the cranberry sauce and the marinade a drop.

`kit_bottle_parts` holds the parts another bottle can use: the two-sided outline, the glass with its
liquid, a carton, a cork and a screw cap.

`tests/test_drinks_fill_1372.py` holds every SKU to a highlight, a shadow and 50%, and the pictures of
the other `bottle` types to the bytes they had before. A slice that redraws one takes its line out of
`KEPT` there.

![The nine types, before (top) and after (bottom)](../images/spirits-oils-fill-1196.png)
