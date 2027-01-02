# Toys that fill their picture (gen#1209)

Before gen#1209 the toy types of row 26 of the sweep ([picture-fill-1129](picture-fill-1129.md))
were small on the sheet: 11 (type, shape) pairs over five kits painted under half of the product
area (`house_styles.TURN_AREA`, by `picture_fill_1129.measure`), at a median of 26%. The issue is
cut into three slices, the worst kit first, each adding its pairs to
`tests/test_toys_fill_1209.py`:

1. `kit_toys_play`: Marble Run, Water Gun, Kite and Card Game (`trading_cards`), every form.
2. `kit_toys_craft`'s Ride-On Toy, at every size rung, and `kit_toy_word_decoys`' Glue Gun,
   Caulking Gun and Kitchen Scales.
3. `kit_toys`' Doll and Wooden Toy, and `kit_toys_learning`'s Remote-Control Vehicle.

## In the redraw order

Rows are those of [the redraw order](picture-fill-1129.md#the-redraw-order). Row 26 is redrawn in
full: `kit_toys_play`'s kite, marble run, water gun and trading card products, `kit_toys_craft`'s
ride-ons, `kit_toy_word_decoys`' glue gun, caulking gun and kitchen scales, `kit_toys`' dolls and
wooden toys and `kit_toys_learning`'s remote-control vehicles, but for the scooter and the caulking
gun, each held at its own measured floor.

## Slice 1: `kit_toys_play`

**Each product is drawn as it is sold, across the product area**, in the record's own fill, lit on
its upper left (`_lit`) and shaded on its right (`_dim`), standing on a ground shadow where it
stands:

- **Kite**: each kind is drawn to the product area's width, on its line to a wooden hand winder
  with the line wound on it. A `diamond` is four panels in two tones on a cross spar with a ribbon
  tail; a `delta` a swept triangle on its spine and spreader, with a keel and a broad tube tail; a
  `parafoil` a soft wing of open cells over a row of keels, bridled to one line; a `stunt` kite a
  wide swept wing with standoffs, on two lines to a pair of handles. A triangle covers at most half
  of the box it fills, so the delta and the stunt kite reach the floor with the parts they are
  sold with: the tail, the winder, the handles.
- **Marble run**: two towers of stacked blocks on a base board, a funnel on the left tower, three
  or four clear channels zig-zagging down between the towers with marbles on them, and a cup at
  the foot (it was a pole with thin ramps on it).
- **Water gun**: seen from its side across the product area. A `pistol` has a clear tank under
  the barrel, a `blaster` a clear tank on top and a ribbed pump grip under its barrel, a
  `backpack` a tall tank on its straps with a hose to a hand nozzle; each tank shows its water.
- **Trading card products**: a foil `booster_pack` (an `expansion` pack with its theme) at the
  product area's height; a `booster_box` of pack tops in two tones in its open display box; a
  `starter_deck` stack at card proportions with its top card face up; a `battle_set` of two decks
  on a mat; a `deck_box` with its flip lid. `sleeves` were already filled (71.7%) and are unchanged.

| type | shape | form | SKUs | before | now |
|---|---|---|---|---|---|
| Marble Run | marble_run | 3 tiers | 8 | 15.5% | 63.1% |
| Marble Run | marble_run | 4 tiers | 15 | 17.1% | 67.8% |
| Water Gun | water_gun | pistol | 18 | 23.8% | 58.5% |
| Water Gun | water_gun | blaster | 9 | 17.3% | 55.3% |
| Water Gun | water_gun | backpack | 9 | 25.8% | 57.8% |
| Kite | kite | diamond | 10 | 26.4% | 52.8% |
| Kite | kite | delta | 9 | 20.9% | 50.4% |
| Kite | kite | parafoil | 8 | 20.1% | 54.0% |
| Kite | kite | stunt | 17 | 21.0% | 51.8% |
| Card Game | trading_cards | booster_pack, expansion | 3 | 41.0% | 58.7% |
| Card Game | trading_cards | booster_box | 1 | 58.7%, flat | 77.6% |
| Card Game | trading_cards | starter_deck | 1 | 41.9% | 68.6% |
| Card Game | trading_cards | battle_set | 1 | 50.0%, no shadow | 73.6% |
| Card Game | trading_cards | deck_box | 1 | 43.8%, no shading | 67.3% |
| Card Game | trading_cards | sleeves (a box of 100) | 1 | 71.7% | 71.7% |

Each figure is the form's lowest SKU. `tests/test_toys_fill_1209.py` holds every SKU of the four
types at 50%, with a highlight, a shadow and more than one tone, and every form each is sold in.

![Each form of the four types, before and after](../images/toys-fill-1209-slice1.png)

## Slice 2: ride-ons and the three tools

**Each ride-on is drawn across the product area**, in the record's own paint, lit on its upper left
(`_lit`, a gloss arc on each tyre) and shaded below (`_dim`), on a ground shadow:

- **Balance bike**: two big wheels, a chunky frame with a footrest, a seat post and a broad
  saddle, a fork, and bars with grips (it was a thin line frame between small wheels).
- **Trike**: a big front wheel with its fork and stem in front of it, two back wheels, a seat with
  its back, a basket and a parent's push bar.
- **Ride-on car**: a body to the product area's width, a cabin with its windows and a steering
  wheel, lamps, doors and four wheels.
- **Scooter**: seen a little from above, a deck on two or three wheels, a stem to a T-bar with
  grips, and the brand badge on the deck (it was in the corner of the picture).

A balance bike's and a trike's wheel sizes have a narrow size ladder of their own
(`size_ladder.BOTTOMS`, 0.86): the smallest wheel draws at 0.96 of the largest, where it drew at
0.61, so every rung holds half of the product area.

**The tools** (`kit_toy_word_decoys`) are drawn in the record's paint, lit and shaded, on a ground
shadow:

- **Kitchen scales**: a steel bowl on the platform, over a body widening to its foot, whose face
  carries a dial with its marks and a red needle.
- **Glue gun**: from its side, a rounded barrel with a metal nose and nozzle, a glue stick at the
  back, a pistol grip with its trigger, and the wire stand it rests on.
- **Caulking gun**: laid across the diagonal, a cartridge with its nozzle in the frame's cradle,
  the plunger rod with its hook, the handle and the trigger.

| type | shape | form | SKUs | before | now |
|---|---|---|---|---|---|
| Ride-On Toy | ride_on | balance bike, smallest / middle / largest wheel | 33 | 8.6% / 14.8% / 22.9%, flat | 53.4% / 55.8% / 58.6% |
| Ride-On Toy | ride_on | trike, smallest / largest wheel | 20 | 8.2% / 22.0%, flat | 51.3% / 56.3% |
| Ride-On Toy | ride_on | car | 10 | 33.8%, flat | 57.2% |
| Ride-On Toy | ride_on | scooter, 2 wheels | 2 | 12.3% | 29.3% (named exception) |
| Ride-On Toy | ride_on | scooter, 3 wheels | 11 | 13.0%, no highlight | 31.0% (named exception) |
| Glue Gun | glue_gun | | 2 | 21.0%, flat | 56.8% |
| Caulking Gun | caulking_gun | | 2 | 22.5%, flat | 25.2% (named exception) |
| Kitchen Scales | kitchen_scales | | 2 | 46.1%, flat, no shadow | 65.3% |

Each figure is the form's (and rung's) lowest SKU. `tests/test_toys_fill_1209.py` holds every SKU
at 50%, with a highlight, a shadow and more than one tone, every form each is sold in, and a
ride-on's three wheel-size rungs, but for two named exceptions (`FLOORS`), each held at its
measured floor:

- **A kick scooter** (29%, 31% with three wheels) is a deck and a T-bar on one thin stem: drawn to
  the product area's height and width, the rest of the box is the air between its bars.
- **A caulking gun** (25%) is a long thin cartridge in a frame: laid across the diagonal it is as
  long as the product area allows, and a fatter one would be a different tool.

![Each form and the smallest and largest rung, before and after](../images/toys-fill-1209-slice2.png)

## Slice 3: dolls, wooden toys and remote-control vehicles

**Each doll is drawn to the product area's height**, in the outfit's color, lit on its left and
shaded on its right, on a ground shadow (`kit_toys.doll`):

- **Fashion doll**: long hair over the shoulders and a full gown flaring to the floor.
- **Baby doll**: a round head in its bonnet and a plump romper with arms and feet.
- **Rag doll**: yarn hair in bunches, button eyes, arms held out and a stitched, patched dress.
- **Doll's house family**: the set's figures in a row, grown-ups first, each a chunky bendy
  figure with its hair, lit and shaded.

A doll's accessories (a bag, a hat, shoes, a brush) each sit on their own card, stacked down the
product area's right side; they were small tiles in its corner.

**Each wooden toy is drawn across the product area** in the record's paint, or in bare wood with its
grain for a Natural colorway, its blocks lit along the top and shaded along the foot
(`kit_toys.wooden_toy`): stacking rings on a peg and its base (also the drawing of a toy with no
kind), a shape sorter cube with its holes and the loose shapes beside it, a train of an engine and
its wagons on a track, a peg puzzle board with each piece in its well, and a pull-along dog or whale
on its wheels with its string.

**Each remote-control vehicle is seen from its side across the product area**, in the body's
color, lit on its upper left and shaded below (`kit_toys_learning.rc_vehicle`): a car and a truck
on big glossy tyres, a boat on its water line with a cabin and flag, a helicopter with its rotor,
skids and tail. The theme's name is on a panel and the handset with its aerial is at the top right;
the vehicle was small under a wide panel and unshaded.

| type | shape | form | SKUs | before | now |
|---|---|---|---|---|---|
| Doll | doll | baby | 5 | 33.6%, flat, no highlight, no shadow | 66.1% |
| Doll | doll | fashion | 13 | 28.8%, no highlight | 58.2% |
| Doll | doll | house | 2 | 34.2% | 52.1% |
| Doll | doll | rag | 4 | 22.0%, flat, no shadow | 53.7% |
| Wooden Toy | wooden_toy | stacking | 3 | 27.0%, no shadow | 57.3% |
| Wooden Toy | wooden_toy | no kind | 1 | 27.0%, no shadow | 57.3% |
| Wooden Toy | wooden_toy | sorter | 2 | 38.3%, flat | 59.6% |
| Wooden Toy | wooden_toy | train | 3 | 30.2% | 53.7% |
| Wooden Toy | wooden_toy | puzzle | 2 | 67.2%, flat, no shadow | 82.4% |
| Wooden Toy | wooden_toy | pull_along | 6 | 19.5%, flat | 52.7% |
| Remote-Control Vehicle | rc_vehicle | car | 31 | 30.5%, no highlight | 55.3% |
| Remote-Control Vehicle | rc_vehicle | truck | 30 | 39.0%, no highlight | 57.4% |
| Remote-Control Vehicle | rc_vehicle | boat | 30 | 32.2%, no highlight | 56.9% |
| Remote-Control Vehicle | rc_vehicle | helicopter | 31 | 29.9%, no highlight | 51.9% |

Each figure is the form's lowest SKU (a pull-along's is a dog; a whale draws at 54.7%).
`tests/test_toys_fill_1209.py` holds every SKU of the three types at 50%, with a highlight, a
shadow and more than one tone, and every form each is sold in. None is a named exception, so the
11 pairs of the issue's list now all fill half of the product area, but for the kick scooter and
the caulking gun of slice 2.

![Each form's lowest SKU, before and after](../images/toys-fill-1209-slice3.png)
