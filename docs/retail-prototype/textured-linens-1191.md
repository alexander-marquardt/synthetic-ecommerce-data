# Curtains, blinds, duvets, pillowcases and beach towels are drawn textured (gen#1191, slice 2)

**In short:** curtains, blinds, duvets, pillowcases and beach towels fill their picture.

`linen_looks.LOOKS` names the look of each (product type, shape), `export.drawing_spec` puts it in the
drawing's params and `kit.render` draws it. A Duvet Set and a Pillow Protector share the shapes and
keep the plain drawing. The smallest size of each is drawn at 0.86 of the largest
(`linen_looks.BOTTOM`). Slice 1, the bedding, is in
[textured-looks-1559](textured-looks-1559.md).

`kit_textured_linens` draws seven looks, and a Pillow of the `pillow` shape, sold in pairs, takes
the bed pillow's drawing at 0.86 so the pair stands inside the product area. A Pillowcase is drawn at
the same scale for the same reason. `tests/test_textured_linens_1191.py` holds every SKU to a 50%
fill, a highlight and a shadow, with nothing painted past the product area, and checks that each
look keeps its counted parts (rings, pleats, tabs, clips, weights, slats, louvres, buttons).

| Type | Before | After |
|---|---|---|
| Curtains | 21% to 61% | 72% to 83% |
| Shower Curtain | 24% to 67% | 70% to 76% |
| Blind | 33% to 91% | 81% to 88% |
| Duvet | 22% to 60% | 74% to 81% |
| Duvet Cover | 22% to 60% | 80% to 88% |
| Pillow (`pillow`) | 22% to 59% | 54% to 60% |
| Pillowcase | 22% to 59% | 57% to 62% |
| Beach Towel | 46% | 65% |

![Curtains, Shower Curtain, Blind and Duvet, then Duvet Cover, Pillow, Pillowcase and Beach Towel, each before (above) and after (below)](../images/textured-linens-1191.png)
