# Pet food, treats, litter, supplies and beds fill half the product area (gen#1199, slice 1)

gen#1199 redraws the pet kits so each picture fills at least half of the product area
(`house_styles.TURN_AREA`), lit from the upper left and standing on a ground shadow. Slice 1 is
the packs and the bed:

- **Bags** (Cat Food and Dog Food, dry; Dog Treats; Cat Litter; Small Pet Supply, but fish food):
  one stand-up bag, `kit_pets.bag`, with a folded gusset at its foot and `kit_toy_light`'s sheen
  over the pack's color. Dry food has a crimped seal, a treat or supply bag a zip strip, a litter
  bag its cut-out handle. The window, paw, pips, emblems and flavor band are unchanged.
- **Fish food**: a taller tub under a lid, each lit.
- **Wet food**: the pouch and the tin are lit; the peel-lid tray is drawn from above and in front,
  its film lid over a ridged foil wall, so a pack of 24 trays still fills half the area.
- **Pet Bed**: each style drawn larger, its padding shaded where it dips: a round bed, a bolster,
  an orthopedic mattress on egg-crate foam, a cushion, a cave and a radiator hammock on its frame.
  No bed reaches under its cover tag, which is drawn over it at the top right.

A bag's smaller sizes are drawn at 0.92 of the line's largest or more
(`pack_scale_families/pets.py`), and every size of a bed at the full size
(`size_ladder_families/pets.py`).

| Type | Shape | Fill before | Fill now |
| --- | --- | --- | --- |
| Cat Food, Dog Food | `dry_pet_food` | 18% to 50% | 57% to 68% |
| Cat Food, Dog Food | `wet_pet_food` | 25% to 88% | 51% to 73% |
| Dog Treats | `dog_treats` | 16% to 46% | 54% to 64% |
| Small Pet Supply | `small_pet_supply` | 13% to 46% | 54% to 65% |
| Cat Litter | `cat_litter` | 18% to 51% | 54% to 64% |
| Pet Bed | `pet_bed` | 9% to 47% | 56% to 68% |

Before, every dry food, treat and litter picture was flat (no highlight and shadow), and so were
22 of 36 supply pictures and 102 of 126 beds. None is now. Measured on the plain sheet over every
SKU of the built templates, with `picture_fill_1129.measure`.

![Each form, before (top of each pair) and after (bottom)](../images/pets-fill-1199.png)

`tests/test_pets_fill_1199.py` holds every SKU and every form of these shapes to 50%, a highlight
and a shadow. It also holds each bed clear of its cover tag. Leash & Collar, Grooming Brush and Pet Toy are the next slice; they stay in
`tests/data/picture_fill_exceptions_1373.json` until then.
