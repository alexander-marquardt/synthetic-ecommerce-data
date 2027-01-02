# The pictures the demo shows most, drawn textured (gen#1559)

**In short:** T-shirts, celebration cakes, potted trees, socks, sweatshirts, foundations, brogues, running shoes, lipsticks and gift bags fill their picture.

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
- **Socks**: knitted crew socks with rows of stitches down the leg and round the foot, a ribbed cuff,
  folds at the ankle, and a heel and toe patch. A pack still fans one sock for each pair. Seven pairs
  sweep 64 degrees, not 96, so each sock is drawn larger.
- **Sweatshirt**: laid flat, with long set-in sleeves, folds, and a ribbed collar, cuffs and hem.
- **Foundation**: the shade behind a thick glass wall and base, beside the carton it is sold in. The
  carton carries the line's emblem and the shade as a dot. The bottle's form, top and emblem are
  still its line's (`pack_looks.py`).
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
| Socks | 16% to 57% | 51% to 66% |
| Sweatshirt | 21% to 56% | 71% to 78% |
| Foundation | 12% to 36% | 58% to 76% |
| Brogues | 6% to 16% | 52% to 57% |
| Running Shoes | 9% to 24% | 56% to 61% |
| Lipstick | 24% to 26% | 65% to 67% |
| Gift Bag | 15% to 42% | 53% to 59% |

Every T-Shirt, Cake, Socks, Sweatshirt, Foundation, Brogues, Lipstick and Gift Bag picture was flat
before, 45 of the 47 Plant pictures, and 1,221 of the 1,605 Running Shoes pictures. None is now. The
fill is measured on the plain sheet, over every SKU of the built templates.

![T-Shirt, Cake and Plant, before (top) and after (bottom)](../images/textured-looks-1559.png)

![Socks, Sweatshirt and Foundation, before (top) and after (bottom)](../images/textured-looks-1559-slice-2.png)

![Brogues, Running Shoes, Lipstick and Gift Bag, before (top) and after (bottom)](../images/textured-looks-1559-slice-3.png)

## Gifts, party goods and stickers (gen#1194)

Eight shapes that each draw one category are redrawn themselves, so they need no look:
`kit_textured_presents` draws the first five and `kit_textured_party` the last three.
`tests/test_textured_gifts_party_1194.py` holds every SKU of them, measured the same way, and
`tests/test_textured_gifts_party_marks_1194.py` holds what each param draws.

| Category | Fill before | Fill now |
| --- | --- | --- |
| Mug (`gift_mug`) | 34% | 59% to 62% |
| Greeting Card | 47% | 81% |
| Notebook | 67% to 78% | 82% to 83% |
| Money Box | 29% to 38% | 56% to 68% |
| Gift Hamper | 29% | 56% to 63% |
| Balloon, packs of 5 to 50 | 32% to 66% | 51% to 66% |
| Bunting, 3 to 10 m | 5% to 23% | 54% to 85% |
| Stickers | 45% | 79% |

All were flat before except 90 of the 132 mug pictures. None is now.

![Two mugs, a card, a notebook, a money box, a hamper, balloons, bunting and stickers, before (top) and after (bottom)](../images/textured-gifts-party-1194.png)

## A look: one category of a shared shape

A Tee is drawn by the same `tshirt` shape as a T-Shirt, and a Festive Bake by the same `cake` as a
Cake. Those two keep their flat drawing until their own issues redraw them (gen#1189, gen#1195). So do a
Jumper (`sweatshirt`), a Foot Cream (`socks`) and the other types drawn by `bottle`.
`textured_looks.LOOKS` names the look of a (product type, shape), `export.drawing_spec` puts it in
the drawing's params, and `kit.render` then draws the look's entry in the `DRAWINGS` of
`kit_textured`, `kit_textured_bedding`, `kit_textured_gifts`, `kit_textured_outfits`,
`kit_textured_shoes` or `kit_spirits_oils`. The shape keeps its
name, so its named parts, print place and film emblem still apply. A look that draws a named part
itself marks it `class="part-<part>"`, and `details.overlay` colors that outline: a contrast collar
follows the rib.

Only Plant is drawn by `potted_tree`, so that shape is redrawn itself and needs no look.

The smallest T-Shirt and the smallest potted tree are drawn at 86/90 of the largest
(`textured_looks.BOTTOMS`, `size_ladder.BOTTOMS`), so no size falls under the floor. The smallest
Sweatshirt is drawn at 86/90 too, and the smallest Socks at 88/90. A Foundation line's sizes
are drawn between 0.92 and 1.0 (`textured_looks.PACK_BOTTOMS`), each at a scale of its own.

`tests/test_textured_looks_1559.py` holds every SKU of the three slices to a highlight, a shadow
and 50%, and the pictures of Tee, Festive Bake, Jumper, Foot Cream, Skin Tint, Body Lotion,
Trainers, Loafers and Lip Balm to the bytes they had before. Gift Set was held too, until gen#1194
gave it a drawing of its own ([outfits-fill-1194](outfits-fill-1194.md)); the Gift Bag is held now.

Trainers and the other `shoe` types and Lip Balm (`lipstick`) keep their drawings. The smallest shoe is drawn at 86/90 of the largest and the smallest bag at 84/90.

## Bedding, towels and eyeliner (gen#1191, slice 1)

`kit_textured_bedding` draws eight types, each by its own look in `textured_looks.LOOKS`, and
`tests/test_textured_bedding_1191.py` holds every SKU to a 50% fill, a highlight and a shadow, with
nothing painted past the product area.

A mattress topper is drawn at its stated `depth` on its mattress, to one scale, and a mattress
protector as a fitted cover. Both are textured looks of `kit_textured_bedding`.

A Mattress Topper's thickness is its stated `depth` at 5 px per cm, the scale of the solid white
mattress under it, and corner straps hold it on. No label states the depth. The drawing of the
bare `mattress_topper` shape in `kit_home` (a faint mattress, 2.5 px per cm) is what `kit.render`
gives with no look: the hand-written sample records, which name no product type, still use it.

Fill on the plain sheet, every SKU of the built templates:

| Type | Before | After |
|---|---|---|
| Eyeliner | 7% | 63% |
| Mattress Protector | 12% to 31% | 61% to 68% |
| Mattress Topper | 13% to 36% | 62% to 74% |
| Bath Mat | 14% to 38% | 57% to 61% |
| Towel | 13% to 35% | 56% to 64% |
| Pillow (`bed_pillow`) | 13% to 42% | 57% to 70% |
| Sheet Set | 17% to 46% | 55% to 61% |
| Throws | 19% to 50% | 61% to 66% |

![Eyeliner, Mattress Protector, Mattress Topper and Bath Mat, then Towel, Pillow, Sheet Set and Throws, each before (above) and after (below)](../images/textured-bedding-1191.png)
