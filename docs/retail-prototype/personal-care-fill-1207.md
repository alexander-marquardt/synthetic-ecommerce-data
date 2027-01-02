# Beauty, hair, grooming and health products that fill their picture (gen#1207)

Before gen#1207 the beauty, hair, grooming and health products of row 25 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 32 (type, shape) pairs painted
under half of the product area, at a median of 24%. The issue cuts them into three slices: slice 1
is `kit_grooming`, `kit_hair` and `kit_bath_shave`; slice 2 is `kit_beauty`,
`kit_beauty_cotton` and `kit_skin`; slice 3 is `kit_health`, `kit_health_care` and
`kit_health_feminine`. All three are drawn, each below.

## In the redraw order

Rows are those of [the redraw order](picture-fill-1129.md#the-redraw-order). Row 25's first slice,
`kit_grooming`, `kit_hair` and `kit_bath_shave`, is redrawn: its eleven pairs fill half the product
area, but for the toothbrush, razor, hairbrush, hair straightener, toothpaste and shave gel, each
held at its own measured floor. Its second slice, `kit_beauty`, `kit_beauty_cotton` and `kit_skin`,
is redrawn: its thirteen types fill half the product area, but for the spray deodorant, held at its
own measured floor. Its third slice, `kit_health`, `kit_health_care` and `kit_health_feminine`, is
redrawn: its eleven pairs fill half the product area, but for the walking stick, held at its own
measured floor.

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

**The test**: `tests/test_personal_care_fill_1207.py` renders every SKU of both slices' pairs and holds
each to 50% of the product area, or its named floor, with a highlight, a shadow and a drawing that
is not flat; a second test refuses a floor for a pair or a param value the catalogue does not sell.

![Each pair's lowest-filling SKU, before (left) and after (right)](../images/personal-care-fill-1207-slice1.png)

## Slice 2: beauty, cotton buds and skin

**Each shape is drawn large, lit on its left and shaded on its right over a ground shadow**, in the
record's own fill. The param a title reads still chooses the figure.

- **Face primer, body mist, aftershave, sun cream and facial cleanser** in a bottle stand in
  three-quarter view, the front lit and the side in shade, under a long pump head or their own cap.
  A primer or a cleanser sold in a tube stands on its cap, a foaming cleanser is a round bottle under
  a foam pump, and a balm or a clay cleanser is a jar.
- **Setting spray** is a round bottle under a fine-mist atomizer or a pump.
- **Serum** stands in front of the carton it is sold in, under a dropper or a pump.
- **Mascara** is the open tube beside its cap, which holds the wand up; the effect draws the brush.
- **Face mask** is a foil sachet with a face, a clay tub with a spatula or a wide overnight pot.
- **Talc** is a round tin under a shaker lid or a powder puff.
- **Cotton buds** are a round tub with two rows of buds standing out of its open top.
- **Deodorant** is a wide roll-on, a stick, a gel stick or a spray can. Its name prints in white on
  a dark pack.
- **Nail polish** is a wide glass bottle under its cap. A matte polish is lit with no streak.

`SPF 50 Face Sun Cream` (`PLT-SPFFCE`) drew a plain bottle; it now draws the `sun_cream` shape with
a pump, as the rest of the sun creams do.

**A pack size no longer shrinks these packs.** `pack_scale_families/beauty.py` holds eleven of the
shapes as self-sized, so a 30 ml and a 100 ml aftershave draw at the same size, and so do one sheet
mask and a pack of ten; the size is in the title. Mascara and cotton buds are not in it, and every
SKU of them is over the floor.

Measured as slice 1 is (minimum, median, maximum):

| type (shape) | SKUs | before, % | now, % |
|---|---|---|---|
| Mascara | 17 | 17.9 / 19.3 / 23.9 | 53.5 / 55.2 / 58.6 |
| Face Primer (primer) | 14 | 12.1 / 20.7 / 32.8 | 51.8 / 58.0 / 58.0 |
| Setting Spray | 13 | 12.1 / 19.5 / 24.6 | 52.7 / 52.7 / 53.6 |
| Serum | 15 | 9.1 / 14.1 / 20.3 | 72.1 / 73.0 / 73.0 |
| Face Mask | 17 | 14.6 / 55.0 / 69.5 | 58.8 / 66.9 / 79.0 |
| Body Mist | 54 | 7.5 / 13.3 / 24.4 | 53.0 / 54.2 / 54.2 |
| Aftershave | 27 | 13.2 / 20.7 / 32.7 | 61.7 / 62.1 / 62.1 |
| Talc | 12 | 22.1 / 31.9 / 37.2 | 65.7 / 66.6 / 66.6 |
| Sun Cream (sun_cream; before, 3 of the 57 drew `bottle`) | 57 | 10.3 / 21.0 / 33.0; `bottle` 10.3 / 17.2 / 26.8 | 54.5 / 63.2 / 63.2 |
| Cotton Buds (cotton_bud_tub) | 19 | 28.0 / 28.5 / 30.0 | 66.5 / 67.3 / 69.7 |
| Facial Cleanser | 24 | 11.1 / 22.3 / 31.3 | 53.7 / 59.1 / 69.7 |
| Deodorant | 33 | 10.8 / 27.0 / 38.3 | 37.2 / 52.6 / 66.1 |
| Nail Polish | 114 | 10.0 / 16.6 / 22.9 | 52.0 / 53.6 / 54.0 |

Every one of the 416 SKUs draws a highlight and a shadow.

**One entry is a named exception**: a spray deodorant (`applicator` spray) fills 37.2% at its
lowest and is held at 37%. It is a tall can at its true aspect, upright as sold, as a shave gel is.

![Each slice 2 pair's lowest-filling SKU, before (left) and after (right)](../images/personal-care-fill-1207-slice2.png)

## Slice 3: health, eye care, mobility and feminine care

Each shape is drawn as slice 1's are: lit, shaded and on a ground shadow.

- **Supplement bottle** (vitamins, minerals, omega oils and herbal supplements) is a wide packer
  bottle under a ribbed cap. Its wrapped label is larger, with the nutrient's band and name and the
  form's glyph on it.
- **Plasters** are a wide carton with one large plaster in front, drawn by its type.
- **First aid kits** are a zipped pouch or a hard case with its handle and catches, at full width.
- **Thermometers**: a digital stick lies across its carton and an ear thermometer stands before
  its own; a forehead thermometer is its wide head on its grip. The carton is a pale blue, which a
  white thermometer stands out against.
- **Blood pressure monitors** are the desk unit before its arm cuff, or the wrist unit on its cuff.
  A display's reading is sized to fit the display.
- **Eye drops and tampons** stand in front of a larger carton: the dropper bottle, the strip of
  vials or the eye wash with its cup; the tampon in its applicator or bare with its cord.
- **Walking sticks** are laid on the slant from the rubber tip to the handle: 45° for a T handle,
  which reaches to both sides, and 36° for a crook, a derby and an offset one.

None of these shapes is shrunk by its pack size, so `pack_scale_families` needs no entry for them.

Measured as slice 1 is (minimum, median, maximum):

| type (shape) | SKUs | before, % | now, % |
|---|---|---|---|
| Blood Pressure Monitors (bp_monitor) | 7 | 29.3 / 40.0 / 40.0 | 61.7 / 67.8 / 67.8 |
| Eye Drops (eye_drop_bottle) | 11 | 42.1 / 44.0 / 44.0 | 64.8 / 68.8 / 70.5 |
| First Aid Kits (first_aid_kit) | 14 | 48.7 / 48.7 / 50.1 | 65.6 / 70.8 / 70.8 |
| Herbal Supplements (supplement_bottle) | 44 | 33.4 / 33.4 / 33.4 | 59.5 / 59.5 / 59.5 |
| Minerals (supplement_bottle) | 60 | 33.4 / 33.4 / 33.4 | 59.5 / 59.5 / 59.5 |
| Omega Oils (supplement_bottle) | 28 | 33.4 / 33.4 / 33.4 | 59.5 / 59.5 / 59.5 |
| Plasters (plaster_box) | 18 | 45.4 / 46.7 / 46.7 | 69.7 / 69.7 / 71.2 |
| Tampons (tampon_box) | 23 | 38.9 / 40.3 / 40.5 | 66.3 / 69.2 / 69.8 |
| Thermometers (thermometer) | 7 | 9.2 / 9.2 / 27.6 | 58.5 / 60.0 / 71.4 |
| Vitamins (supplement_bottle) | 87 | 33.4 / 33.4 / 33.4 | 59.5 / 59.5 / 59.5 |
| Walking Sticks (walking_stick) | 7 | 7.5 / 8.5 / 9.4 | 14.3 / 15.7 / 16.1 |

Every one of these SKUs draws a highlight and a shadow.

**Walking sticks are the named exception**, held by `handle`: offset at 14%, derby and T handle at
15%, crook at 16%. A stick is a rod: laid on the slant at the full length the area holds, it covers
its own width of it and no more, as a toothbrush does. It is sold with no carton to stand before.

![Before and after, for each type the SKU that filled least before](../images/personal-care-fill-1207-slice3.png)
