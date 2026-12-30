# The pictures the demo shows most, drawn textured (gen#1559)

gen#1559 redraws the ten categories that hold the most top-12 slots in the demo's seed queries.
Each gets the textured style of the loose fruit and the chocolate: a highlight, a shadow and its
own materials, over at least half of the product area. Slice 1 is T-Shirt, Cake and Plant. Slice 2
is Socks, Sweatshirt and Foundation; slice 3 is Brogues, Running Shoes, Lipstick and Gift Bag.

- **T-Shirt**: laid flat, with a ribbed crew collar, the inside of the back in the open neck,
  set-in sleeves, soft folds from the arms and stitched hems.
- **Cake**: two tiers on a board, white icing dripping over each, piped shells round each foot and
  two lit candles. The label wraps the lower tier.
- **Plant**: a dense crown of single leaves, lit at the upper left, over a broad pot in the record's
  color. An apple or an olive tree bears its fruit. Three trees are wrapped in sacking and
  tied with twine (`wrap="hessian"`): the olive tree sold in a hessian gift bag and the two apple
  trees sent bare root, which have no pot. The others stand in an open pot of soil.

| Category | Fill before | Fill now |
| --- | --- | --- |
| T-Shirt | 18% to 50% | 62% to 69% |
| Cake, single | 39% | 63% |
| Cake, pack of 6 | 59% | 68% |
| Plant | 14% to 38% | 61% to 67% |

Every T-Shirt and Cake picture was flat before, and 45 of the 47 Plant pictures. None is now. The
fill is measured on the plain sheet, over every SKU of the built templates.

![Pictures of the three categories, before (top) and after (bottom)](../images/textured-looks-1559.png)

## A look: one category of a shared shape

A Tee is drawn by the same `tshirt` shape as a T-Shirt, and a Festive Bake by the same `cake` as a
Cake. Those two keep their flat drawing until their own issues redraw them (gen#1189, gen#1195).
`textured_looks.LOOKS` names the look of a (product type, shape), `export.drawing_spec` puts it in
the drawing's params, and `kit.render` then draws `kit_textured.DRAWINGS[look]`. The shape keeps its
name, so its named parts, print place and film emblem still apply. A look that draws a named part
itself marks it `class="part-<part>"`, and `details.overlay` colors that outline: a contrast collar
follows the rib.

Only Plant is drawn by `potted_tree`, so that shape is redrawn itself and needs no look.

The smallest T-Shirt and the smallest potted tree are drawn at 86/90 of the largest
(`textured_looks.BOTTOMS`, `size_ladder.BOTTOMS`), so no size falls under the floor.

`tests/test_textured_looks_1559.py` holds every SKU to a highlight, a shadow and 50%, and Tee's and
Festive Bake's pictures to the bytes they had before.
