# Desks, cushions and changing mats that fill their picture (gen#1418)

Before gen#1418 a desk, a cushion and a changing mat were each one outline in a flat color, under
half of the product area (`house_styles.TURN_AREA`, by `picture_fill_1129.measure`). Each now has
a textured look ([textured-looks-1559](textured-looks-1559.md)), named in `home_piece_looks.py`,
which also reads what the drawing shows from the record. The shapes' own drawings do not change.

- **Desk** (`kit_desks`): seen from the front and above, in the width, height and depth its record
  states. Natural, Tan and Dark Brown are timber with its grain, Silver and Gold brushed metal, any
  other color paint. It has exactly the stated drawers: one over an open bay, two or three in a
  pedestal, four (or any on a desk 150 cm wide or more) in two pedestals. An L-shaped desk's return
  comes forward at its right. The back panel is the drawing's own: no record states one.
- **Cushion** (`kit_cushions`, `kit_cushion_prints`): plump, piped and woven as its fabric states
  (velvet, linen, cotton, chenille, corduroy, boucle, or tent stitch), with its check, or the
  picture or words its title says are printed on it. A bolster, an oblong, pleated, fringed or
  tied cushion, a headboard, a cover, a cat, a mouse and a lizard each have their own form. The
  smallest size is drawn at 0.86 of the largest.
- **Changing mat** (`kit_changing_mats`): seen from its foot. A wipe-clean mat is glossy vinyl with
  raised sides, a fabric one a flat quilted pad. The stated pockets, carry handle, pouch, pram clips,
  red trim and raised edges show. The embossed stars, and the wipes and balm in the pockets, are
  the drawing's own.

| type | shape | SKUs | before | now |
|---|---|---|---|---|
| Desk | desk | 959 | 7.4% to 21.4% | 41.9% to 91.6% |
| Cushion | cushion | 189 | 17.6% to 57.4% | 52.5% to 89.6% |
| Changing Mat | changing_mat | 17 | 48.7% | 51.0% to 63.0% |

The 16 desks under 50% are rectangular, 165 cm wide or more, with one drawer or none. Such a desk is
over twice as wide as it is high and mostly open below its top: drawn in its stated proportions, as
wide as the area, it cannot cover half of it, so it is held at a floor of its own, 41.5%.
`tests/test_home_pieces_fill_1418.py` holds every SKU to its floor, a highlight and a shadow;
`tests/test_home_piece_looks_1418.py` holds each drawing without a build.

![Desks, cushions and changing mats, before and after](../images/home-pieces-fill-1418.png)
