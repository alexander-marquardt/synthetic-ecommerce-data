# Trays of food, a cup holder and festive bakes, each drawn as itself (gen#1195)

Cheese, meat, fish, ready meals, potatoes and a car cup holder shared one flat black tray in the
record's color, the steaks had another, and a panettone was drawn as a tiered cake. Each food now has
a drawing of its own, picked by what its record names.

| Type | Shape | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- | --- |
| Cheese | `tray` | blocks of cheddar, Red Leicester, paprika-coated applewood and a vegan block; wedges of Stilton and of Wensleydale with cranberries; in clear film | 27% to 43% | 57% to 75% |
| Meat | `tray` | mince, sausages, smoked bacon, chicken breast fillets, chicken thighs in lemon and herbs | 30% to 43% | 69% to 81% |
| Meat | `steak_tray` | eight cuts of steak, each in its own outline | 26% to 44% | 66% to 81% |
| Fish | `tray` | salmon fillets, cod loins, smoked mackerel, lemon and pepper haddock, baked cod | 30% to 43% | 69% to 81% |
| Ready Meal | `tray` | eight dishes, one of them with and without vegetables, in a black tray; in a card sleeve where the record has a label | 27% to 43% | 68% to 84% |
| Potatoes | `tray` | four jacket potatoes, large baking potatoes, small new potatoes, Maris Pipers | 43% | 81% |
| Cup Holder | `tray` | a car insert: two round buckets for cups and a pocket for a phone | 43% | 64% |
| Festive Bake | `cake` | three panettones in a paper case, a Christmas pudding on a plate | 29% to 39% | 56% to 67% |

All 1,058 SKUs were flat before and none is now. The fill is measured on the plain sheet with
`picture_fill_1129.measure`, over every SKU of the built templates.

![Each food, before (top) and after (bottom)](../images/tray-foods-fill-1195.png)

## Which product gets which drawing

`tray_looks.LOOKS` names the look by product type and by words of the title, and
`textured_looks.look` asks it for every `tray`, `steak_tray` and `cake`. The last row of a type is the
drawing of any other product of that type. A type that is not listed keeps its picture: a Cake
([textured-looks-1559](textured-looks-1559.md)) and a Meat Alternative.

- **A dish holds only what its record names.** No curry lies on rice. The Thai Green Curry whose record
  lists no green beans is drawn without them (`tray_looks.WITHOUT`).
- **Two steaks lie on one tray.** A `2 x 225g` pack was two trays; its record says "a sealed tray".
  `pack_copies.pile_count` gives the drawing its count.
- **The label** keeps the food's name, the range and the flavor color, under a band in the brand's
  own color. A product with no label has no panel and no sleeve.
- **A smaller pack** is drawn at 0.8 to 1.0 of the largest (`tray_looks.PACK_BOTTOMS`).
- **Food is outlined in a darker tone of itself**, not in the brand's ink, so a brand with a dashed
  outline dashes the tray and never the steak.

The drawings are in `kit_cheese_packs`, `kit_meat_trays`, `kit_steak_trays`, `kit_fish_trays`,
`kit_meal_trays`, `kit_tray_goods` (potatoes and the cup holder) and `kit_festive_bakes`.
`kit_tray_parts` holds the light, the tray, the film and the label they share.

`tests/test_tray_foods_fill_1195.py` holds every SKU to 50%, a highlight and a shadow, and checks the
looks, the steak count, the labels, the brand bands, the colors, the sheet's edge and the logo.
`tests/test_tray_food_looks_1195.py` holds each drawing by its digest, so a change to one is seen.
