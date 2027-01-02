# Pyjamas, jumpers, mugs, beakers, aprons, valances, tea towels and wrapping paper are drawn textured (gen#1193)

`kit_textured_surfaces` draws eight types of `kit_surfaces`. `surface_looks.LOOKS` names the look of
each (product type, shape) and `surface_looks.BOTTOMS` the scale of the smallest jumper and pyjamas,
86/90 of the largest. `pair_looks` passes both on to `textured_looks`, which puts the look in the
drawing's params ([textured-looks-1559](textured-looks-1559.md)). To draw another type this way, add
its drawing to `kit_textured_surfaces.DRAWINGS` and its line to `surface_looks.LOOKS`.

The fill is measured on the plain sheet, over every SKU of the built templates, and
`tests/test_textured_surfaces_1193.py` holds each to a highlight, a shadow and 50%:

| Type | Before | After |
|---|---|---|
| Pyjamas | 15% to 42% | 69% to 76% |
| Jumper | 21% to 58% | 71% to 79% |
| Mug | 39% | 62% |
| Baby Beakers | 39% | 54% |
| Apron | 42% | 56% |
| Valances | 46% | 69% |
| Tea Towels | 45% to 54% | 59% to 62% |
| Wrapping Paper | 53% | 69% |

Every picture of the eight was flat before except 16 of the 356 Pyjamas, and none is now. A Kitchen
Roll shares `wrapping_paper` and keeps its flat drawing until its own redraw.

![Pyjamas, Jumper, Mug and Baby Beakers, then Apron, Valances, Tea Towels and Wrapping Paper, each before (above) and after (below)](../images/textured-surfaces-1193.png)
