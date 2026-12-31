# Each jacket is drawn as the garment it is (gen#1204, jackets)

Puffer jackets, gilets, bombers, utility jackets, shackets, windbreakers, hoodies and boleros were
flat outlines that filled 7% to 67% of the product area. Each is now drawn as the garment sold: laid
flat, lit from the upper left, in its own cloth, on a ground shadow.

| Type (shape) | SKUs | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- | --- |
| Puffer Jacket (`puffer`) | 163 | broad blown-up baffles and a chest badge | 15% to 67% | 52% to 71% |
| Coat (`puffer`) | 130 | fine baffles and a drawn-in waist | 19% to 52% | 58% to 72% |
| Jacket (`puffer`) | 120 | baffles under a smooth yoke in a second tone, and a zipped chest pocket | 19% to 52% | 58% to 71% |
| Gilet | 175 | no sleeves, bound armholes; padded, diamond quilted or fleece | 10% to 28% | 56% to 60% |
| Bolero | 135 | a bolero, a ribbed shrug or a cape with a clasp | 7% to 39% | 55% to 61% |
| Utility Jacket | 180 | a field jacket with four flapped pockets, or a chore jacket with two open ones | 19% to 50% | 66% to 69% |
| Windbreaker | 180 | a thin shell with a chevron panel; a half-zip one is an anorak with a pouch | 19% to 52% | 59% to 69% |
| Hoodie | 318 | a deep hood, drawcords, a pouch pocket, ribbed cuffs and hem | 20% to 52% | 61% to 64% |
| Shacket | 140 | a wide shirt with a yoke, two chest pockets and a curved tail | 20% to 54% | 73% to 77% |
| Jacket (`bomber_jacket`) | 95 | a nylon flight jacket with a zipped pocket on its sleeve | 19% to 52% | 66% to 69% |
| Bomber Jacket (`bomber_jacket`) | 152 | knitted collar, cuffs and hem, in check, cord, wool or baseball style | 19% to 52% | 59% to 69% |

Every SKU was flat before and none is now. The fill is measured on the plain sheet with
`picture_fill_1129.measure`, over every SKU of the built templates. None sells a pack of more than
one. The smallest size is drawn at 88/90 of the largest (`size_ladder.BOTTOMS`).

![Jackets, before (top) and after (bottom)](../images/jackets-1204.png)

## How a record is read

`jacket_looks.CUTS` reads words of the title into the drawing's params: the length, the hood, the
quilting, the collar, the ribs and the cloth (denim, corduroy, ripstop, fleece, velvet, lace and so
on). `jacket_looks.BUILDS` tells apart the product types that share a shape. A param the record's own
drawing states is never overruled, and a word a decoy only borrows ("Brown Denim Hoodie") is not read.

A longline puffer is at least 1.24 times as long for its width as a regular one, and its cuffs end
well above its hem; a cropped one ends above its cuffs. A hood is about as tall as it is wide,
stands up behind the neck and has a dark face opening.

## Where it is

`kit_jacket_parts` holds what the garments share. A `Fit` is a jacket's measures on the sheet, and
the parts take it: `piece` (a piece, its cloth, its light), `arms`, `drape`, `pads` and `puckers`
(baffles), `diamonds`, `hood`, `stand`, `points`, `rib_hem`, `zipper` and `patch`.
`kit_textured_puffers` draws the puffers and gilets, `kit_textured_jackets` the rest. Outlines are in
the kit's ink, which a house style redraws in its brand's color. A named hem ("Hoodie with Blue Hem")
is the garment's own, and keeps its ribs. The emblem of a licensed hoodie sits lower on the chest,
between the drawcords and the pouch.

`tests/test_jackets_fill_1204.py` holds every SKU to 50%, a highlight and a shadow, and checks the
colors, the sheet's edge and the brand's logo. `tests/test_jacket_drawings_1204.py` checks the cuts
without a build, and pins each in `tests/data/jacket_forms_1204.json`: a changed drawing fails there
until it is looked at and pinned again.
