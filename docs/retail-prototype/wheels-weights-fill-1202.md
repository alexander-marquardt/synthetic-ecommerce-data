# Wheeled, weight and strap sports pictures, drawn textured (gen#1202, slice 5)

gen#1202 redraws the Sports & Outdoors types that filled under half of their product area. Slice
5 is ten shapes of `kit_sports`. Each gets the textured style: one light from the upper left
(`kit_textured._light`, the gradient `sports-light`), a highlight, a shadow on the ground, and
its own materials.

- **Dumbbell**: seen from its near end, two heads on a knurled chrome handle, each head showing
  its face and its depth: `hex` (six-sided and rubber coated, a bevel round its face) or `round`.
- **Kettlebell**: a round cast body on a flat base, under a thick handle that flares into its
  shoulders.
- **Yoga Strap**: rolled up as it is sold, a coil of woven webbing seen from its face, its tail
  ending in two D-rings (`ring`) or a `clip` buckle.
- **Roll Mat**: a camping foam mat `rolled` up, seen from its spiral end with two straps, or
  `folded` into a concertina stack whose top shows its egg-crate dimples.
- **Bicycle**: `road`, `mountain`, `kids` (a stabilizer beside the rear wheel) or `electric`,
  each with lit tires, saddle and chainring.
- **Skateboard**: seen from below on the slant, graphic side up, on two trucks and four wheels:
  a `street` deck with a kicktail at each end, a short wide `cruiser`, or a long pintail
  `longboard`.
- **Baseball Bat**: on the slant, a knob and a handle tapering into the barrel; `wood` shows its
  grain, `alloy` a wrapped grip and an end cap.
- **Kick Scooter**: a gripped deck, a stem and a bar: `folding` (a hinge and a rear brake),
  `stunt` (small hard wheels, a wide bar) or `commuter` (large air-filled wheels).
- **Kayak**: on the slant, seen from above its side, a paddle across it: a `sit_on_top` hull with
  a molded seat and a footwell for each seat, or an `inflatable` one, two side tubes round a
  floor.
- **Bike Pump**: a `floor` pump (a barrel on a two-footed base, a gauge, a T handle and a hose)
  or a `hand` pump on the diagonal.

| Type | Fill before | Fill now | Flat before |
| --- | --- | --- | --- |
| Dumbbell | 7% to 22% | 52% to 62% | 20 of 20 |
| Kettlebell | 10% to 27% | 55% to 60% | 20 of 20 |
| Yoga Strap | 9% to 25% | 53% to 60% | 16 of 16 |
| Roll Mat | 13% to 41% | 63% to 75% | 20 of 20 |
| Bicycle | under 1% to 5% | 6% to 19% (named floor) | 492 of 492 |
| Skateboard | 2% to 8% | 28% to 33% (named floor) | 28 of 28 |
| Baseball Bat | 3% to 7% | 13% to 15% (named floor) | 24 of 24 |
| Kick Scooter | 3% to 4% | 12% to 19% (named floor) | 12 of 12 |
| Kayak | 8% to 28% | 41% to 45% (named floor) | 32 of 32 |
| Bike Pump | 9% to 13% | 22% to 37% (named floor) | 4 of 8 |

None of the 672 pictures is flat now; 668 were.

The fill is measured on the plain sheet, over every SKU of the built templates
(`picture_fill_1129.measure`).

![The ten types, before (top of each pair) and after (bottom)](../images/wheels-weights-fill-1202.png)

## Sizes and the six named floors

The smallest dumbbell, kettlebell, yoga strap, roll mat, baseball bat, kayak and skateboard are
drawn at 86% of the largest (`size_ladder.BOTTOMS`), so no size of the first four falls under
half of the product area. Those four leave `tests/data/picture_fill_exceptions_1373.json`.

Six types stay under half and are listed there under `named_floor`, each at its own measured
floor. Drawn any fuller, each would no longer look like what it is:

- A **bicycle**'s wheels and frame are open: only its tires, rims, saddle and chainring are
  filled.
- A **skateboard** deck is about 8 by 32 inches: on the slant, with its trucks and wheels, it
  already spans the picture.
- A **baseball bat** is drawn at twice its true thickness on the diagonal.
- A **kick scooter** is a deck, a stem and two wheels.
- A **kayak** is long and low: turned and enlarged so its hull spans the picture's width, it
  covers 41%; any fuller and the hull is wider than a kayak.
- A **floor pump** is a thin barrel on a wide base; a **hand pump** is a short barrel on the
  diagonal.

`tests/test_sports_fill_1202_wheels_weights.py` draws every SKU and every form each type is sold
in, and holds it to a highlight, a shadow, no flat fill and 50% of the product area, or its named
floor. It also pins each form's own parts: a hex head's bevel, a round head's outline, a two-seat
kayak's seats, a strap's clip or D-rings, a folded mat's dimples or a rolled one's straps, a
kid's bicycle's stabilizer and a longboard's longer deck.
