# Ten kinds of shoe, drawn as a pair seen from above (gen#1190)

Ten of gen#1190's product types share the shape `shoe`, which `kit_footwear` drew as one small flat
side view. Each now has a textured look ([textured-looks-1559](textured-looks-1559.md)) in
`kit_textured_pairs`, with a highlight, a shadow and its own materials, over at least half of the
product area. A side view leaves air under the arch and between the straps, so the ten are drawn
as a pair seen from above and a little in front, toes to the right.

- **Kitten Heels**: a pointed toe on a thin heel, with a slingback or an ankle strap.
- **Block Heels**: an almond toe on a square heel.
- **Mules**: backless, flat or on a kitten or block heel, with an open or closed toe.
- **Jelly Shoes**: glossy PVC, a ballet shoe or a fisherman sandal, with glitter when the record has it.
- **Sandals**: buckled, with three hook-and-loop sport straps, or with slip-on bands.
- **Espadrilles**: canvas on braided jute, flat or on a wedge, with ankle ribbons when it laces up.
- **Clogs**: a nailed upper on carved wood, or EVA with air holes and a back strap.
- **Slippers**: a suede moccasin with a fleece collar.
- **Loafers**: a penny loafer with a moc apron and a saddle strap.
- **School Shoes**: a punched toe cap and two hook-and-loop straps.

`pair_looks.LOOKS` names the look of each type and `pair_looks.BOTTOMS` the scale of its smallest
size, 86/90 of the largest. `textured_looks` merges both into its own tables. To draw another kind
of shoe this way, add its drawing to `kit_textured_pairs.DRAWINGS` and its line to
`pair_looks.LOOKS`. A named sole is colored on both shoes.

The fill of every SKU (min / median / max):

| type | SKUs | before | after |
|---|---|---|---|
| Kitten Heels | 348 | 3 / 5 / 10% | 50 / 53 / 56% |
| Mules | 438 | 3 / 6 / 12% | 52 / 56 / 59% |
| Jelly Shoes | 524 | 4 / 8 / 15% | 55 / 57 / 60% |
| Sandals | 581 | 4 / 7 / 12% | 55 / 59 / 63% |
| Block Heels | 397 | 4 / 8 / 13% | 52 / 54 / 57% |
| Espadrilles | 433 | 5 / 10 / 17% | 59 / 62 / 67% |
| Clogs | 434 | 5 / 9 / 15% | 60 / 64 / 68% |
| Slippers | 460 | 6 / 10 / 16% | 55 / 57 / 60% |
| Loafers | 810 | 6 / 10 / 15% | 54 / 57 / 60% |
| School Shoes | 2,232 | 6 / 11 / 16% | 56 / 59 / 62% |

`tests/test_textured_shoes_1190.py` holds every SKU of the ten types to half the product area, a
highlight and a shadow.

![The ten kinds of shoe, before (top) and after (bottom)](../images/textured-shoes-1190.png)

## In the redraw order

Rows are those of [the redraw order](picture-fill-1129.md#the-redraw-order). Row 7: ten redrawn.
