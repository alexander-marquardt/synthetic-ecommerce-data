# Each coat is drawn as the garment it is (gen#1204, slice 1)

Coat, Jacket and Denim Jacket shared the `coat` shape: one flat belted coat, whether the record was
a pea coat, a waterproof shell or a denim jacket. Peacoat, Raincoat, Trench Coat and Parka had flat
drawings of their own. All seven are now drawn as garments laid flat, lit from the upper left over
the weave of their cloth, on a ground shadow.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Coat | a wool overcoat, a trench, a pea coat, a rain mac, a car coat, a parka, a padded coat or a quilted jacket | 22% to 61% | 51% to 74% |
| Jacket | a waterproof shell with a hood, a stand collar or a shirt collar | 22% to 61% | 58% to 69% |
| Denim Jacket | a jacket with a yoke, chest pockets, metal buttons and gold stitching | 22% to 61% | 68% to 71% |
| Peacoat | felted wool, a broad collar and anchor buttons | 17% to 61% | 54% to 74% |
| Raincoat | a coated mac with a studded placket, its hood fixed, one that folds into a zipped collar, or none | 18% to 63% | 51% to 64% |
| Trench Coat | twill with epaulettes, a storm flap, cuff straps and a buckled belt | 17% to 61% | 53% to 73% |
| Parka | a hood, plain or with a fur ruff, a drawcord waist and patch pockets | 19% to 66% | 51% to 65% |

Every one of the 2,938 SKUs was flat before and none is now. The fill is measured on the plain sheet
with `picture_fill_1129.measure`, over every SKU of the built templates. None sells a pack of more
than one. The smallest size is drawn at 88/90 of the largest (`size_ladder.BOTTOMS`).

![Coats and jackets, before (top) and after (bottom)](../images/coats-1204.png)

## Which product gets which drawing

`coat_looks` reads a `coat`'s look from its product type, from the words of its title and, where the
title names no kind of coat, from the leaf it is filed under. `coat_looks.CUTS` reads the length,
breasting, belt, hood and cloth from the title, so a "Belted" coat has a belt and one that is not
called hooded has no hood. A kind that a decoy only borrows ("Blue Duffle Coat", which its
description says is not a duffle) is not read. The other four shapes have one type each, so
`kit_textured_coats` draws them for every record, from the params they already had.

A longer coat is drawn at a smaller scale, so its hem hangs further below its cuffs: a long one is
about twice as long as its shoulders are wide. None is widened to reach the floor.

## Parts for the next garments

`kit_tailoring` holds what garments share. A `Cut` places a garment's own units on the sheet, and
the parts take it: `cloth` (a piece, its weave, its light), `sleeves`, `cuff`, `body`, `hem_band`,
`folds`, `lining`, `notch_lapels`, `point_collar`, `stand_collar`, `hood`, `button`, `stud`,
`zipper`, `flap_pocket` and `welt_pocket`. `span` gives the edges of a piece at a height, so a seam
ends where the piece does. Outlines are in the kit's ink, which a house style redraws in its brand's
color; a dark cloth gets a fine light line along them too.

`tests/test_coats_fill_1204.py` holds every SKU to 50%, a highlight and a shadow, and checks the
hoods, belts, buttons, hems, colors, the sheet's edge and the brand's logo.
`tests/test_coat_drawings_1204.py` checks the looks and the drawings without a build.
