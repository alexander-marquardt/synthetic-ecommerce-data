# Fans that fill their picture (gen#1211)

Before gen#1211 the appliances of row 28 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 16 types painted under half
of the product area, at a median of 30%. The worst five were `kit_appliances`' fans, which painted
from 0.2% (the neck fan, drawn in strokes) to 38.5%. Slice 1 redraws those five; slice 2 is to
redraw the kettle, heater, toaster, air fryer, coffee maker and blender, and slice 3
`kit_large_appliances`.

**Each fan is drawn filled, lit and shaded**, in the record's own fill, so the color still drives
the drawing: a gradient over each face, light at its left and shade at its right, and on a caged
head a light lune at its upper left and a shade at its lower right.

- **Desk fan**: a large caged head on a short neck, on a low round stand or a clamp with its
  screw. Its smallest blade size draws at 0.96 of its largest (`size_ladder.BOTTOMS`), so every
  size holds half of the product area.
- **Pedestal fan**: the caged head on a telescopic pole with its control box, on a weighted round
  base or a cross of feet.
- **Handheld fan**: a caged head on a thick battery handle; a neck fan is a thick horseshoe band
  seen from above, its vents along both arms.
- **Ceiling fan**: seen from below and a little to the side, across the full width: broad paddles
  round the motor housing, and the light bowl under it.
- **Tower fan**: a column, or a bladeless fan's open loop, seen a little from its side, drawn to
  the product area's full height and to its own proportions, so a 60 cm tower is broader than a
  107 cm one.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, on every SKU of the built templates (minimum, median, maximum):

| type | SKUs | before | now |
|---|---|---|---|
| Ceiling Fan | 14 | 3.5% / 9.1% / 12.9% | 31.1% / 43.1% / 51.5% |
| Handheld Fan | 14 | 0.2% / 28.7% / 28.7% | 52.7% / 52.7% / 53.8% |
| Desk Fan | 32 | 13.2% / 25.1% / 38.5% | 52.0% / 56.2% / 60.3% |
| Tower Fan | 12 | 13.0% / 19.1% / 22.0% | 25.3% / 42.4% / 57.7% |
| Pedestal Fan | 12 | 26.6% / 27.5% / 28.4% | 51.3% / 52.7% / 54.1% |

**Two types are the test's named exceptions, each at its measured floor.** A three-bladed ceiling
fan is three paddles across its span with open air between them: drawn across the product area's
full width it covers 31% (a five-bladed one 47% to 52%). A bladeless tower fan is an open loop on
a base, about a fifth as wide as it is tall: drawn to the full height it covers 25% (a 60 cm
column tower 58%). Widening either would draw a different product.

`tests/test_fill_appliances_1211.py` renders every SKU of the five types and holds each to 50% (or
its named floor), with a highlight and a shadow and more than one tone.

![Four SKUs of each fan, before (left) and after (right)](../images/appliance-fill-1211.png)
