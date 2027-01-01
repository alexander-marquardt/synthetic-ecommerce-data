# School uniform is drawn in its own cloth, over half the product area (gen#1204, slice 3)

The eight types of `kit_school` were small and flat. Each is now drawn as the garment alone, laid flat
or folded, lit from the upper left over the weave of its cloth, on a ground shadow. The drawings are in
`kit_textured_school.py`, the skirts and pinafores in `kit_school_skirts.py`, and the cloth they share in
`kit_school_cloth.py`; `kit_school.py` still names the shapes and their params.

| Type | Pack | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- | --- |
| School Trousers | 1 | pressed twill, folded over at the knee, both hems out to the side | 9% to 33% | 52% to 59% |
| School Trousers | 2 | two pairs side by side at full length | 13% to 34% | 56% to 59% |
| PE Shorts | 1, 2 | a gathered waist with a drawcord, piping, stitched hems | 11% to 54% | 60% to 75% |
| School Skirt | 1 | knife pleats, a plain A-line with darts and a side zip, or a wrapped kilt with a pin, a fringe and a buckled strap | 10% to 52% | 56% to 76% |
| School Socks | 3, 5, 7 | knitted ankle socks in a fan, knee socks and tights side by side | 12% to 54% | 51% to 73% |
| School Pinafore | 1 | a bib on two buttoned straps, or a scoop neck, over a pleated skirt | 12% to 37% | 57% to 62% |
| School Polo Shirt | 1, 2, 3 | pique with a ribbed collar and cuffs, a two-button placket and split sides | 13% to 58% | 55% to 73% |
| School Blazer | 1 | notched lapels over a satin lining, two buttons, flap pockets and a chest pocket with the badge's outline | 20% to 55% | 64% to 72% |
| School Shirt | 1, 2, 3 | poplin with a pointed collar, a stitched placket, a chest pocket and a shirt tail | 13% to 70% | 56% to 73% |

Every one of the 1,505 SKUs was flat before and none is now. The fill is measured on the plain sheet
with `picture_fill_1129.measure`, over every SKU of the built templates. The smallest size is drawn
at 88/90 of the largest (`size_ladder.BOTTOMS`). No type needs a floor below 50%.

![School uniform, before (top) and after (bottom)](../images/school-1204.png)

## Proportions

No garment is widened to reach the floor. A pair of trousers is 2.4 times as long as its hips are
wide, so one pair laid straight fills about 38%. It is folded over at the knee instead, as it is
sold, with its lower legs behind it and both hems showing. The one product whose title names its
cuffs has them come out straight below the fold (`textured_looks.params`), where a hem belongs.

A pack's trousers, knee socks and tights are long, so `pack_copies.abreast` lays them side by side at
full length. The drawing of one item asks for that. Ankle socks still fan, one sock for each pair.

A pinafore was drawn over a blouse. The dress is sold without one, so it is drawn alone.

Outlines are in the kit's ink, which a house style redraws in its brand's color; a dark cloth gets a
fine light line inside them too. A named collar, hem, waistband, cuff, strap, heel or toe is colored
on the garment's own part (`class="part-<part>"`).

`tests/test_school_fill_1204.py` holds every SKU, at every pack, to 50%, a highlight and a shadow, and
checks the pack counts, the colors, the sheet's edge and the brand's logo.
`tests/test_school_drawings_1204.py` checks the parts and the proportions without a build.
