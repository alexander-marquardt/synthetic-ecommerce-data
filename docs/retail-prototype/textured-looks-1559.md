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
- **Brogues**: a pair in polished leather, one shoe above the other, with punched wing-tip seams, a
  toe medallion, waxed laces, a stitched welt and a stacked heel. One shoe seen from the side is too
  low and wide to fill half the area.
- **Running Shoes**: a pair with a knitted mesh upper under welded overlays, on a foam midsole with a
  cushion unit in the heel. A named sole is colored on both shoes of a pair.
- **Lipstick**: the open lipstick between its carton, which shows the shade, and its cap. The case,
  collar, bullet, emblem and finish are still its line's (`lipstick_looks.py`).
- **Gift Bag**: a paper carrier with twisted cord handles, a turned top, a creased gusset and a folded
  foot. The size is on its tag; a bag with no label has no tag.

| Category | Fill before | Fill now |
| --- | --- | --- |
| T-Shirt | 18% to 50% | 62% to 69% |
| Cake, single | 39% | 63% |
| Cake, pack of 6 | 59% | 68% |
| Plant | 14% to 38% | 61% to 67% |
| Brogues | 6% to 16% | 52% to 57% |
| Running Shoes | 9% to 24% | 56% to 61% |
| Lipstick | 24% to 26% | 65% to 67% |
| Gift Bag | 15% to 42% | 53% to 59% |

Every T-Shirt, Cake, Brogues, Lipstick and Gift Bag picture was flat before, 45 of the 47 Plant
pictures, and 1,221 of the 1,605 Running Shoes pictures. None is now. The
fill is measured on the plain sheet, over every SKU of the built templates.

![T-Shirt, Cake and Plant, before (top) and after (bottom)](../images/textured-looks-1559.png)

![Brogues, Running Shoes, Lipstick and Gift Bag, before (top) and after (bottom)](../images/textured-looks-1559-slice-3.png)

## A look: one category of a shared shape

A Tee is drawn by the same `tshirt` shape as a T-Shirt, and a Festive Bake by the same `cake` as a
Cake. Those two keep their flat drawing until their own issues redraw them (gen#1189, gen#1195).
`textured_looks.LOOKS` names the look of a (product type, shape), `export.drawing_spec` puts it in
the drawing's params, and `kit.render` then draws the look's entry in the `DRAWINGS` of
`kit_textured`, `kit_textured_shoes` or `kit_textured_gifts`. The shape keeps its
name, so its named parts, print place and film emblem still apply. A look that draws a named part
itself marks it `class="part-<part>"`, and `details.overlay` colors that outline: a contrast collar
follows the rib.

Only Plant is drawn by `potted_tree`, so that shape is redrawn itself and needs no look.

The smallest T-Shirt and the smallest potted tree are drawn at 86/90 of the largest
(`textured_looks.BOTTOMS`, `size_ladder.BOTTOMS`), so no size falls under the floor.

`tests/test_textured_looks_1559.py` holds every SKU to a highlight, a shadow and 50%, and Tee's and
Festive Bake's pictures to the bytes they had before.

Trainers and the other `shoe` types, Lip Balm (`lipstick`) and Gift Set (`gift_bag`) keep their
drawings. The smallest shoe is drawn at 86/90 of the largest and the smallest bag at 84/90.
`tests/test_textured_looks_1559_shoes_gifts.py` holds these four categories the same way.
