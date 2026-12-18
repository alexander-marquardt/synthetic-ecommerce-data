# Beauty, hair, grooming and health products that fill their picture (gen#1207)

Before gen#1207 the beauty, hair, grooming and health products of row 25 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 32 (type, shape) pairs painted
under half of the product area, at a median of 24%. The issue cuts them into three slices: slice 1
is `kit_grooming`, `kit_hair` and `kit_bath_shave` (below); slice 2 is `kit_beauty`,
`kit_beauty_cotton` and `kit_skin`; slice 3 is `kit_health`, `kit_health_care` and
`kit_health_feminine`.

## Slice 1: grooming, hair and bath and shave

**Each shape is drawn filled, lit and shaded on a ground shadow**, in the record's own fill, so the
color still drives the drawing. The light is gen#1208's (`kit_household`): a gradient over each
face, light at its left and shade at its right, and a round body lit on top and shaded under.

- **Toothbrush, razor, hairbrush and hair straightener** are drawn upright at full height, then laid
  on the product area's diagonal (45°), so the longest outline the area holds is the product's
  own. Each keeps the details its title reads: a toothbrush's power draws its body and its bristle
  its tufts; a razor's handle draws its grip and its blades one line each in a wide head; a
  brush's head draws its outline and its bristle its tips; a straightener opens its two arms, its
  plates in the plate material's tone.
- **Toothpaste** is a tube with its crimp, its cap and the flavour's stripe, laid on the diagonal
  with the product word and the benefit along it.
- **Hair dryer** is seen from the side, its barrel lit along its length and its nozzle and grip in
  shade. Every form is drawn at the same size: a folding grip has a hinge, a salon grip is longer
  with a cord, a travel dryer has a hanging loop.
- **Shampoo, conditioner and shower gel** are a bottle in three-quarter view, its front lit and its
  side in shade, under a flip cap in the hair type's tone, or a pump for a foaming wash, with the
  label on the front.
- **Shave gel** is a tall can under its actuator, a steel shoulder, the scent's band and the skin
  type's mark.
- **Razor cartridges** are a blister card of four large heads over most of the product area.

**A pack size no longer shrinks a bottle, a tube, a can or a toothbrush under the floor.**
`pack_scale_families/personal_care.py` holds `wash_bottle`, `body_wash_bottle`, `toothbrush`,
`toothpaste` and `shave_gel_can` as self-sized, so a 250 ml and a 750 ml bottle draw at the same
size; the size is in the title. `size_ladder.BOTTOMS` holds a hairbrush's smallest head at 0.86 of
the largest.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, on every SKU of the built templates (minimum, median, maximum):

| type (shape) | SKUs | before, % | now, % |
|---|---|---|---|
| Toothbrush | 78 | 2.6 / 11.0 / 16.7 | 13.3 / 18.9 / 25.3 |
| Razor | 78 | 10.7 / 13.3 / 14.9 | 14.6 / 18.8 / 20.9 |
| Toothpaste | 24 | 20.9 / 25.4 / 29.4 | 32.4 / 32.4 / 32.4 |
| Hairbrush | 78 | 4.3 / 11.4 / 26.0 | 23.5 / 26.0 / 28.7 |
| Hair Straightener | 52 | 10.9 / 16.1 / 16.1 | 19.6 / 25.2 / 25.3 |
| Hair Dryer | 78 | 18.5 / 23.1 / 28.6 | 53.8 / 54.7 / 56.9 |
| Shampoo (wash_bottle) | 18 | 12.6 / 17.7 / 26.8 | 51.0 / 51.0 / 51.0 |
| Conditioner (wash_bottle) | 18 | 12.6 / 17.7 / 26.8 | 51.0 / 51.0 / 51.0 |
| Shower Gel (body_wash_bottle) | 21 | 12.0 / 20.2 / 27.1 | 50.3 / 50.9 / 50.9 |
| Shave Gel (shave_gel_can) | 21 | 15.9 / 20.3 / 26.9 | 33.3 / 33.3 / 33.3 |
| Razor Cartridges (razor_cartridge_pack) | 18 | 48.7 / 48.7 / 48.7 | 66.2 / 66.2 / 66.2 |

Every SKU now draws a highlight and a shadow; before, 163 of the 484 drew a shadow.

**Eighteen (type, shape, param) entries are the test's named exceptions, each at its measured
floor** (`FLOORS` in `tests/test_personal_care_fill_1207.py`):

| type | param | now (minimum) | floor | why |
|---|---|---|---|---|
| Toothbrush | power: manual, battery, sonic, electric | 13.3, 14.1, 15.9, 16.6 percent | 13%, 14%, 15%, 16% | a long thin stick: laid on the diagonal at full length it covers its own width and no more |
| Razor | handle: slim, ergonomic, rubber grip, weighted | 14.6%, 18.6%, 18.8%, 20.9% | 14%, 18%, 18%, 20% | a thin handle under a head, on the diagonal |
| Hair Straightener | kind: mini; cordless, salon, travel | 19.6%; 25.2% to 25.3% | 19%; 25% | two thin arms, open; a mini is short |
| Hairbrush | head: round, vent; paddle, detangling | 23.5%, 23.8%; 26.0%, 26.3% | 23%; 26% | a handle and a head no wider than a hand, on the diagonal |
| Toothpaste | (every SKU) | 32.4% | 32% | a tube at its true aspect, on the diagonal |
| Shave Gel | (every SKU) | 33.3% | 33% | a tall can at its true aspect, upright as sold |

A floor stops a redraw from shrinking any of them again; a later redraw that fills more raises it.

**The test**: `tests/test_personal_care_fill_1207.py` renders every SKU of the eleven pairs and holds
each to 50% of the product area, or its named floor, with a highlight, a shadow and a drawing that
is not flat; a second test refuses a floor for a pair or a param value the catalogue does not sell.

![Each pair's lowest-filling SKU, before (left) and after (right)](../images/personal-care-fill-1207-slice1.png)
