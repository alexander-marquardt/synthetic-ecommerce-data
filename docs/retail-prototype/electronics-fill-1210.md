# Electronics that fill their picture (gen#1210)

Before gen#1210, the electronics and office products of row 27 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were drawn small on the sheet: 37 types painted under
half of the product area, at a median of 29%. The before table, over every SKU, is on gen#1210.
The work is cut into three slices, one per group of kits:

1. `kit_audio`, `kit_gaming` and `kit_gadgets`: nine types (redrawn).
2. `kit_smart_home`, `kit_office` and `kit_printers`: ten types (redrawn).
3. `kit_electronics`: eighteen types.

**Each type is drawn large, lit and shaded**, in the record's own fill, so the color still drives
the drawing. A light from the left is laid over each face (a gradient, `kit_appliances._toned`),
and the product stands on a ground shadow. A box is seen from a little above and to its left
(`kit_audio._box`): its top lit, its right side in shade.

- **Headphones**: a padded headband over two ear cups, each shell turned a little to show its
  cushion. Over-ear cups are tall ovals that cover the ear. On-ear cups are small and round,
  each ringed by its flat cushion, under the same slim band. A wired pair has its cable
  and its jack or USB-C plug; a wireless pair has a power light and a button.
- **Portable speaker**: the speaker's size gives its form. A mini is a round puck with its
  grille face on and a lanyard. A compact is a fabric cylinder lying down, its end a passive
  radiator. A large is an upright party speaker with two woofers and a handle.
- **Soundbar**: the bar seen from a little above, with a driver per front channel. A `.1` set has
  its subwoofer box behind the bar, and a `5.1` set adds two rear satellites.
- **Gaming headset**: a headband, square cups with lit rings, and a boom mic.
- **Game console**: a home console is an upright tower and a slim one a thin box lying down,
  each with a disc slot, a power light and vents. A handheld has its screen between two sets of
  controls.
- **Game controller**: a gamepad with a d-pad, two sticks and four face buttons. A pro pad adds
  triggers and back paddles. A mobile controller is two grips, one each side of a phone.
- **Webcam**: a round streaming camera or a wide conference bar with speaker grilles, on its
  monitor clip, with a ring light or a privacy shutter.
- **Smartwatch**: a round or square case, its screen showing a watch face, over its strap. GPS
  shows a map pin and cellular a signal bar and a red crown.
- **Power bank**: a slim, rugged or magnetic brick seen a little from its right, with four charge
  lights, and either its USB-C cable or charge waves on its face.

Slice 2 adds the smart home, office and printer types:

- **Smart plug**: a thick body seen a little from its right. A mini has one sunken socket, a dual
  outlet two side by side, and an outdoor plug a hinged cover raised over its socket and a cable.
- **Smart bulb**: the bulb, in its own glass outline and on its own base, stands before the carton
  it is sold in. A bulb alone cannot fill half the area: a candle's outline covers 11%.
- **Doorbell camera**: a thick tall body with a dark camera face and a lit button, over a battery
  gauge or on two wires.
- **Pen** and **pencil**: they are sold only in packs of 4 to 24, so a pack stands upright, side
  by side, on the hang card it is sold on (`pack_copies.CARDED`). The card's header is in the
  product's color, and a pack of more than 12 stands in two rows. Copies of one slanted pen left
  most of the area bare.
- **School backpack**: a domed bag with a grab handle, a zipped front pocket and side pockets. A
  laptop bag adds a padded panel, a rolling one its pull handle and wheels, and a mini one a
  reflective band in place of the side pockets.
- **Calculator**: a thick case seen a little from its right, its keys and screen as before.
- **Desk organizer**: round cups behind a wide front tray, a few pencils standing in the tallest.
- **Ink cartridge**: a box seen from its right, with its ink window, its label and its gold
  contacts. An XL one is taller.
- **Printer**: a box seen from a little above, paper in its feeder and a sheet coming out.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, on every SKU of the built templates (minimum, median, maximum):

| type | SKUs | before | now |
|---|---|---|---|
| Portable Speaker | 100 | 9.2% / 19.8% / 41.4% | 52.5% / 57.4% / 74.5% |
| Headphones | 50 | 11.8% / 15.1% / 18.6% | 50.4% / 54.5% / 59.0% |
| Soundbar | 50 | 15.7% / 23.6% / 23.6% | 34.8% / 56.2% / 72.8% |
| Gaming Headset | 50 | 21.3% / 21.3% / 21.3% | 62.6% / 62.6% / 62.7% |
| Game Console | 32 | 18.9% / 33.6% / 41.5% | 57.5% / 68.3% / 68.3% |
| Game Controller | 50 | 30.9% / 32.3% / 35.9% | 53.1% / 55.2% / 62.4% |
| Webcam | 50 | 22.2% / 22.2% / 28.4% | 56.9% / 61.4% / 61.4% |
| Smartwatch | 50 | 27.6% / 28.6% / 29.5% | 56.1% / 57.5% / 58.8% |
| Power Bank | 50 | 29.3% / 30.1% / 43.4% | 51.8% / 56.6% / 61.9% |
| Smart Plug | 50 | 22.1% / 22.1% / 41.0% | 67.0% / 76.1% / 76.1% |
| Smart Bulb | 84 | 11.3% / 28.9% / 70.2% | 62.7% / 78.3% / 86.1% |
| Doorbell Camera | 50 | 31.5% / 31.5% / 31.5% | 57.3% / 58.9% / 60.6% |
| Pencil | 78 | 22.2% / 30.3% / 33.8% | 65.1% / 80.7% / 89.2% |
| Pen | 60 | 23.3% / 26.9% / 29.5% | 65.0% / 68.6% / 91.6% |
| School Backpack | 26 | 24.7% / 39.3% / 42.0% | 56.7% / 68.3% / 68.3% |
| Calculator | 78 | 42.0% / 57.7% / 83.6% | 56.7% / 66.7% / 83.5% |
| Desk Organizer | 78 | 48.4% / 62.0% / 63.4% | 62.1% / 66.6% / 75.0% |
| Ink Cartridge | 50 | 27.8% / 27.8% / 37.3% | 62.4% / 62.4% / 74.1% |
| Printer | 50 | 47.2% / 50.2% / 51.5% | 72.7% / 72.9% / 73.2% |

**One type is the test's named exception, at its measured floor.** A soundbar sold alone (`2.0`)
is a bar about five times as wide as it is deep, even seen from above. Drawn across the product
area's full width it covers 34.8%, while a set with a subwoofer covers 56% to 73%. Making the bar
taller would draw a different product.

`tests/test_fill_electronics_1210.py` renders every SKU of these nineteen types. It holds each SKU to
50% (or its named floor), with a highlight and a shadow, and checks that no one color paints most
of it.

Slice 1, before and after:

![Slice 1: one SKU of each drawn form, before (left) and after (right)](../images/electronics-fill-1210.png)

Slice 2, before and after:

![Slice 2: one SKU of each drawn form, and of each pack size, before (left) and after (right)](../images/electronics-fill-1210-slice2.png)
