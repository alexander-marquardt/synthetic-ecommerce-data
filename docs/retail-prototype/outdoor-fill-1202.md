# Outdoor and winter-sports pictures, drawn textured (gen#1202)

**In short:** hiking backpacks, coolers, insulated bottles, bike lights and locks, sleds, snowboards and ski goggles fill their picture.

gen#1202 redraws the Sports & Outdoors types that filled under half of their product area. Each
gets the textured style: one light from the upper left (`kit_textured._light`), a highlight, a
shadow on the ground, and its own materials. Slice 2 is the outdoor and winter-sports kit
(`kit_outdoor_winter`), eight types.

- **Hiking Backpack**: from the front, with its side pockets. An `internal frame` pack shows a
  hip belt with padded wings and a top lid, an `external frame` pack its bare frame rails beside
  the bag, and a `frameless` pack a roll top and a cord grid on its front.
- **Cooler**: from the front. A `hard` cooler is a box with a lid, latches and rope handles, a
  `soft` one a rounded bag with a zip lid, a front pocket and a shoulder strap, and a `wheeled`
  one a box with a tow handle and two wheels.
- **Insulated Water Bottle**: a wide bottle with a steel rim, under a `straw lid` (a flip straw
  and a loop), a `chug lid` (a wide spout under a flip cap) or a `screw cap` (a ridged cap with a
  carry loop).
- **Bike Light**: on its strap mount. A `front` light is a long finned housing with a round white
  lens, a `rear` one a tall housing with a ribbed red lens, and a `twin-pack` both.
- **Bike Lock**: a `shackle` lock's coated steel U in its crossbar, a `chain` lock's steel links
  running out of both ends of a sleeve to their padlock, a `folding` lock's jointed plates folded
  flat by its lock body, or a `cable` lock's coil with its lock head.
- **Sled**: from above. A `toboggan` is a long slatted deck laid across the diagonal, its nose curled
  back over it and a rope run from the nose to the deck, a `saucer` a round dish with two handles,
  and a `steerable` sled a slatted deck on two steel runners with curled tips and a steering bar.
- **Snowboard**: across the diagonal with two bindings, its edge drawn beside it from the side:
  `camber` arches up between the contact points, `rocker` bows down, and `flat` lies straight.
- **Ski Goggles**: face on, their strap looped behind. A `spherical` lens bulges top and bottom, a
  `cylindrical` lens is flat top to bottom, and a `toric` lens sits between, its corners rounder.

| Type | Fill before | Fill now | Flat before |
| --- | --- | --- | --- |
| Hiking Backpack | 11% to 37% | 53% to 63% | 44 of 44 |
| Cooler | 14% to 48% | 55% to 65% | 44 of 44 |
| Insulated Water Bottle | 10% to 30% | 52% to 58% | 44 of 44 |
| Bike Light | 8% to 17% | 58% to 65% | 40 of 40 |
| Bike Lock | 2% to 18% | 53% to 60% | 40 of 40 |
| Sled | 16% to 54% | 52% to 76% | 32 of 32 |
| Snowboard | 9% to 26% | 31% to 34% | 52 of 52 |
| Ski Goggles | 12% to 31% | 60% to 66% | 48 of 48 |

None of the 344 pictures is flat now. The fill is measured on the plain sheet, over every SKU of
the built templates (`picture_fill_1129.measure`).

![The eight types, the bike lock as a shackle and as a chain, before (top) and after (bottom)](../images/outdoor-fill-1202.png)

## The snowboard

A snowboard is about six times as long as it is wide. Laid across the diagonal, drawn twice its
true width so its bindings show, it covers 31% to 34% at every profile. It is in `named_floor` of
`tests/data/picture_fill_exceptions_1373.json` (30.79%, its common pack), and
`tests/test_fill_floor_1373.py` holds every SKU at 30% (`FLOORS`).

The smallest size of each of the eight shapes is drawn at 86% of the largest
(`size_ladder.BOTTOMS`), so no size falls under the floor.

`tests/test_fill_floor_1373.py` draws every SKU and every form each type is sold in, and holds it
to a highlight, a shadow, no flat fill, and 50% or its named floor. `MARKS` in the same file pins
the part that tells each form apart, so a form that draws another form's parts fails.
