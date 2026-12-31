# Creams, a tinted moisturiser and empty travel pots, each in its own pack (gen#1196)

Seven types drew the one `moisturiser_jar`, tinted. Each now has a look of its own
(`textured_looks.LOOKS`, drawn by `kit_cream_jars`; see
[textured-looks-1559](textured-looks-1559.md#a-look-one-category-of-a-shared-shape)).

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Body Cream | a wide tub, open, its ribbed screw lid standing behind it | 23% to 36% | 68% to 74% |
| Eye Cream | a pot with a thick clear wall, a spatula with a dab of cream, a polished cap | 16% to 36% | 63% to 73% |
| Face Cream | an open glass jar of its line's form, its lid leaning on it | 11% to 50% | 61% to 73% |
| Foot Cream | a wide plastic tube standing on its flip cap, a sole printed on it | 18% to 36% | 54% to 58% |
| Hand Cream | a crimped metal tube, open, cream at its nozzle, its cap beside it | 16% to 36% | 51% to 55% |
| Moisturiser | a tube standing on its cap, before a swipe of its shade | 31% | 80% |
| Travel Set | empty clear pots with screw lids: three, or a stack of ten | 36% | 60% to 71% |

Of the 295 pictures 293 were flat, and none is now. The fill is the least and the most
over every SKU of the built templates, on the plain sheet. No record mentions a carton, so none is
drawn: an open pack, its lid or cap and its cream fill the area.

- **Face Cream** keeps what its line chooses (`pack_looks`): one of seven jar forms, one of six lids,
  the emblem, the lid's color and the trim. Its records have no label word, so the jar prints
  FACE CREAM where it had a blank panel.
- **Moisturiser** is one product, a tinted moisturiser in eight shades. The shade is swiped beside
  the tube and printed round it. Its line chooses the tube's width, the cap, the emblem and the trim.
- **Travel Set** is empty plastic pots by its records: three 30 ml jars, or ten 5 ml pots. The count
  is read from the first word of the description (`textured_looks.POTS`). The Travel Set drawn as a
  `pouch` and the Foot Cream drawn as `socks` or a `pouch` are other products.

A line's smallest size is drawn at no less than 0.92 (Body Cream, Eye Cream), 0.94 (Face Cream) or
0.95 (Foot Cream, Hand Cream) of its largest (`textured_looks.PACK_BOTTOMS`). Each size keeps a scale
of its own. A type of the shape with no look keeps the flat jar and the cube-root rule.

`tests/test_cream_jars_fill_1196.py` holds every SKU to a highlight, a shadow, 50%, the sheet's edge
and its brand's logo.

![Seven types, before (top) and after (bottom)](../images/cream-jars-fill-1196.png)
