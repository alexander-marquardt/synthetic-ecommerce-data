# Each product sold in a tub, a pot or a butter wrapper is drawn as itself (gen#1195)

Six product types are sold in the shapes `lidded_tub`, `tub`, `butter_block` and `yogurt`. The first
two were one flat tub each for unlike things: a plant spread, an ice cream, laundry pods, a car wax
and an air freshener gel. Each now has a drawing of its own, lit from the upper left on a
ground shadow.

| Type | Shape | Products | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- | --- | --- |
| Air Freshener | `tub` | 1 | a pot of gel under a slotted cover, the gel showing through the slots | 39% | 68% |
| Butter & Spreads | `butter_block` | 36 | a block in its printed wrapper, turned back at one end | 23% to 37% | 61% to 65% |
| Butter & Spreads | `lidded_tub` | 31 | a low oval tub seen over its lid: butter curls, or a sunflower on a plant spread | 21% to 33% | 60% to 68% |
| Car Wax | `tub` | 4 | a low pot of paste wax, its printed lid stood behind it | 25% to 39% | 64% to 69% |
| Ice Cream | `lidded_tub` | 33 | a round carton under a press-on lid, in the flavor's color, its scoops on the front | 12% to 33% | 54% to 73% |
| Laundry Detergent | `lidded_tub`, `tub` | 3 | a tub with its lid up, full of pods; its scent on the label | 33% to 39% | 79% |
| Yogurt | `tub` | 2 | four foil-lidded pots, each with its strawberries or its cream | 58% | 65% |
| Yogurt | `yogurt` | 44 | 4 x 125g: four foil-lidded pots in a card sleeve; 500g: one large lidded tub | 59% to 60% | 66% |

The fill is measured on the plain sheet with `picture_fill_1129.measure`, over every SKU of the
built templates, at every pack sold. Of the SKUs, all but 26 yogurts were flat before; now none is.

![Each kind, before (top) and after (bottom)](../images/tubs-fill-1195.png)

## What a pack prints

`tub_looks.params` reads it from the record: the SKU's own flavor or scent, its size, and its
brand's color. An ice cream used to be drawn in its line's first flavor for every SKU; each SKU now
shows its own, in that flavor's color of the record. The range's name is printed too, and a row of
dots gives the colors of the flavors it is sold in, so two ranges of one brand differ. A size is
printed only where the record states one: the washes of a tub of pods are in its title, and the
500ml of the Strawberries & Cream ice cream in its description.

## Which product gets which drawing

`tub_looks.LOOKS` names the look by product type and shape, and for the laundry capsules and the
yogurt four-packs by words of the title. `textured_looks.look` asks it for these four shapes. A
product type that is not listed keeps the shape's own flat drawing.

The smallest size of a line is drawn at 0.86 to 0.94 of the largest (`tub_looks.PACK_BOTTOMS`), so
it still fills half of the area. A pack drawn open is not turned by a house style's angle
(`tub_looks.LEVEL`): it would spill.

The drawings are in `kit_tub_dairy` and `kit_tub_goods`; `kit_tub_parts` holds the light, the print
and the food pictures they share. `tests/test_tubs_fill_1195.py` holds every SKU to 50%, a highlight
and a shadow, and checks the print, the counts, the sheet's edge and the brand's logo.
`tests/test_tub_looks_1195.py` checks the looks and the parts without a built catalog.
