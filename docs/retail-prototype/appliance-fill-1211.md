# Appliances that fill their picture (gen#1211)

**In short:** desk, pedestal, tower, ceiling and handheld fans, kettles, heaters, toasters, air fryers, coffee makers, blenders, washing machines, tumble dryers, washer-dryers, fridge thermometers and anti-vibration mats fill their picture.

Before gen#1211 the appliances of row 28 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 16 types painted under half
of the product area, at a median of 30%. The worst five were `kit_appliances`' fans, which painted
from 0.2% (the neck fan, drawn in strokes) to 38.5%. Slice 1 redraws those five; slice 2 redraws
the kettle, heater, toaster, air fryer, coffee maker and blender
([below](#slice-2-the-countertop-appliances)), and slice 3 the five of `kit_large_appliances`
([below](#slice-3-the-large-appliances-and-their-small-parts)).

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

## Slice 2: the countertop appliances

**The kettle, heater and toaster (`kit_appliances`) and the air fryer, coffee maker and blender
(`kit_kitchen_appliances`) are drawn the fans' way**: each body face in the record's fill with
the light laid over it, lit at its left and shaded at its right, a white gloss stroke down its
lit side, on a ground shadow. Every kind keeps its own shape and parts, drawn larger to fill the
product area:

- **Kettle**: a jug with its water window (a glass jug shows its water), a dome under its arched
  handle, a gooseneck with its long thin spout on a wide base, a travel jug; each on its power
  base. A kettle's smallest capacity draws at 0.96 of its largest (`size_ladder.BOTTOMS`), so
  a 1.5 l jug no longer draws at 0.61 of a 1.7 l one.
- **Heater**: an oil-filled radiator's fins (each lit across), a convector's vented panel on its
  feet, a halogen heater's tubes, a ceramic heater's honeycomb tower, a fan heater's slatted box.
- **Toaster**: seen from above and in front, a deeper and taller box, its slots still counted.
- **Air fryer**: one drawer, two side by side, a drawer with a window, an oven-style box with its
  rotisserie spit, a compact square one; its smallest capacity draws at 0.96 of its largest, as a
  kettle's does.
- **Coffee maker**: an espresso machine with its portafilter, cup and steam wand, a pod machine
  with its water tank, a bean-to-cup machine with its hopper, a cold-brew tower over its carafe,
  a drip machine over its glass carafe.
- **Blender**: a jug on its motor base, a personal blender's upturned cup on its base, a hand
  blender standing in its beaker.

| type | SKUs | before | now |
|---|---|---|---|
| Kettle | 24 | 7.9% / 29.1% / 33.8% | 51.8% / 55.5% / 61.0% |
| Heater | 19 | 26.9% / 41.1% / 53.4% | 56.9% / 63.0% / 70.6% |
| Toaster | 28 | 45.4% / 45.4% / 55.5% | 61.8% / 61.8% / 67.7% |
| Air Fryer | 96 | 9.5% / 22.5% / 53.0% | 54.6% / 63.6% / 72.5% |
| Coffee Maker | 60 | 20.9% / 35.1% / 42.4% | 54.2% / 65.2% / 67.6% |
| Blender | 60 | 17.1% / 22.2% / 37.8% | 53.2% / 56.3% / 58.5% |

No type of this slice needs a named floor: every SKU of the six holds 50%, with a highlight and a
shadow and no one tone over half of it (`tests/test_fill_appliances_1211.py`).

![One SKU of each kind of the six types, before (left) and after (right)](../images/appliance-fill-1211-countertop.png)

## Slice 3: the large appliances and their small parts

**The laundry machines, the fridge thermometer and the anti-vibration mat (`kit_large_appliances`)
are drawn the same way**: the body in the record's fill, so white, black and silver still read,
lit at its left and shaded at its right.

- **Washing machine**: front on and a little from above, on its feet: the lid, the control panel
  with its drawer, dial and display, and a round porthole door on the holed steel drum.
- **Washer-dryer**: the same body with a larger porthole and two dials, one to wash and one to dry.
- **Tumble dryer**: no drawer, and its round door in a square frame. A condenser shows its water
  tank on the panel, a vented dryer the ribbed hose from its back, a heat pump the grille of its
  plinth.
- **Fridge thermometer**: a dial on its shelf hook, with a cold zone, a green safe zone and a warm
  zone, the needle in the green. It prints no temperatures.
- **Anti-vibration mat**: its four thick rubber pads from above, each with its edge, its treads and
  the recess a machine's foot stands in.

| type | shape | SKUs | before | now |
|---|---|---|---|---|
| Fridge Thermometer | `fridge_thermometer` | 2 | 13.3% | 58.3% |
| Anti-Vibration Mat | `anti_vibration_mat` | 2 | 28.4% | 71.9% |
| Laundry Appliance | `tumble_dryer` | 224 | 47.7% | 57.9% |
| Laundry Appliance | `washing_machine` | 183 | 47.7% | 57.9% |
| Laundry Appliance | `washer_dryer` | 112 | 47.7% | 57.9% |

Each shape draws at one size, so every SKU of it covers the same share. None needs a named floor
(`tests/test_fill_appliances_1211.py`), and with this slice all 16 types of row 28 are redrawn.

![The five shapes, with the laundry machines in each finish and kind, before (left) and after (right)](../images/appliance-fill-1211-large.png)
