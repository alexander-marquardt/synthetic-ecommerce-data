# Tableware and kitchenware that fill their picture (gen#1208)

Before gen#1208 the tableware and kitchenware of row 24 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 28 (type, shape) pairs painted
under half of the product area, at a median of 22%. The issue cuts them into three slices, worst
kit first: slice 1 is `kit_household`'s eleven pairs (below); slice 2 is `kit_tableware`'s nine and
`kit_baking`'s brownie tin; slice 3 is `kit_cups`' seven.

## In the redraw order

Rows are those of [the redraw order](picture-fill-1129.md#the-redraw-order). Row 24's first slice,
`kit_household`, is redrawn: its eleven pairs fill half the product area, but for the clothes airers
and the flat and sponge mops, each held at its own measured floor. Its second slice,
`kit_tableware`'s nine pairs and `kit_baking`'s brownie tin, is redrawn: each fills half the product
area, but for the single knives, utensils, lone steak knife and serving spoon and the stemmed
glasses, each held at its own measured floor.

## Slice 1: the household kit

**Each household shape is drawn filled, lit and shaded on a ground shadow**, in the record's own
fill, so the color still drives the drawing: a gradient over each face, light at its left and
shade at its right (`hh-lit`), and a round bar lit on top and shaded under (`hh-tube`).

- **Saucepan**: seen from above at an angle, its round wall lit at the left, its rim, its lid and
  a long handle reaching up to the right. A set's pans stand in two rows, largest at the back
  left, so a set reads as many pans at the size of the picture; each piece is still a
  `class="pan"` group, which `tests/test_retail_household_200.py` counts.
- **Frying pan**: from above at an angle, the outside in the fill and the cooking surface in its
  coating's color; a skillet has pour spouts and a helper handle, a wok a deep bowl and a wooden
  handle, a griddle ridges, a crepe pan a shallow wall.
- **Casserole**: a lidded pot from above at an angle, with two loop handles and a knob; an oval
  one is longer and lower, and a glass one is clear, the fill faint over it.
- **Kitchen bin**: a tall bin seen from the front and a little to its right, so its side shows in
  shade: a pedal, a touch-top button, a sensor window, or one lid per recycling compartment.
- **Storage box**: a box from the front and a little above, its front lit and its side in shade; a
  low underbed box on wheels, a slatted crate, a round basket; a lid as its own slab, else the
  inside shows.
- **Laundry basket**: an open oval tub with hand holes, a tall lidded hamper, a folding fabric
  one on its wire rim, a two-compartment hamper; each front lit at its left.
- **Mop**: a spin mop stands in its round bucket with its spinner basket; a flat mop lies across
  the picture with its swivel pad and the spare pads it is sold with; a sponge mop lies across it
  with its roller and wringer lever; a bucket is a wheeled janitorial bucket with a wringer.
- **Clothes airer**: a folding wing airer, a tower of racks on wheels, a heated one with its plug
  lead and a wall-mounted one on its plate, each bar a filled, lit tube, drawn across the whole
  picture; each rack is still a `class="tier"` group.

A saucepan's, a frying pan's, a casserole's, a kitchen bin's and a storage box's smallest size
draws at 0.96 of its largest (`size_ladder.BOTTOMS`, 0.86 / 0.90), so the smallest rung of a
size ladder no longer draws at 0.61 of the largest and still holds half of the product area.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, on every SKU of the built templates (minimum, median, maximum):

| type (shape) | SKUs | before, % | now, % |
|---|---|---|---|
| Drying Racks (clothes_airer) | 5 | 0.3 / 0.3 / 0.3 | 18.6 / 18.6 / 18.6 |
| Clothes Airer | 12 | 0.3 / 0.4 / 5.9 | 18.6 / 23.4 / 43.6 |
| Saucepan | 37 | 9.6 / 16.4 / 25.2 | 52.4 / 54.9 / 57.2 |
| Casserole Dish (casserole) | 27 | 11.3 / 19.4 / 32.8 | 52.5 / 56.4 / 59.2 |
| Frying Pan | 32 | 10.1 / 19.4 / 38.3 | 51.5 / 56.9 / 62.0 |
| Kitchen Bin | 30 | 14.0 / 37.4 / 79.0 | 61.6 / 64.3 / 67.6 |
| Storage Basket (storage_box) | 27 | 14.7 / 46.9 / 47.2 | 52.4 / 62.4 / 62.7 |
| Storage Box | 32 | 10.2 / 31.2 / 47.2 | 53.3 / 59.3 / 62.7 |
| Mop and Bucket (mop) | 12 | 6.2 / 32.0 / 37.9 | 27.6 / 51.4 / 54.0 |
| Storage Boxes (storage_box) | 9 | 39.1 / 39.1 / 47.2 | 57.3 / 57.3 / 62.7 |
| Laundry Basket | 14 | 40.0 / 40.1 / 55.8 | 54.2 / 55.2 / 63.1 |

Every SKU now draws a highlight and a shadow; before, no airer, mop or laundry basket drew a
highlight, and no airer a shadow.

**Seven (type, shape, kind) triples are the test's named exceptions, each at its measured floor**
(`FLOORS` in `tests/test_tableware_fill_1208.py`):

| type | kind | now | floor | why |
|---|---|---|---|---|
| Drying Racks | (none: a folding airer) | 18.6% | 18% | open bars with air between them |
| Clothes Airer | folding | 18.6% | 18% | open bars with air between them |
| Clothes Airer | heated | 20.9% | 20% | open bars with air between them |
| Clothes Airer | wall-mounted | 23.4% | 23% | open bars with air between them |
| Clothes Airer | tower | 35.0% to 43.6% | 34% | open racks, denser as the tiers rise |
| Mop and Bucket | flat | 27.6% | 27% | a pole and a flat pad, sold with no bucket |
| Mop and Bucket | sponge | 34.5% | 34% | a pole and a sponge head, sold with no bucket |

An airer is bars with air between them, already drawn across the whole picture; filling the gaps
would draw a different product, a shelf. A flat mop and a sponge mop are a long pole and a head:
they lie across the picture, and the flat mop shows the spare pads it is sold with, but
a pole cannot cover half of a square. The spin mop (51.4%) and the bucket (54.0%) stand at 50%.

`tests/test_tableware_fill_1208.py` renders every SKU of the eleven pairs and holds each to 50%
(or its named floor), with a highlight and a shadow and more than one tone; it also refuses a
named exception for a kind the catalogue no longer sells.

![The smallest size of each variant, before (left) and after (right)](../images/tableware-fill-1208-slice1.png)

## Slice 2: plates, bowls, cutlery, knives, glasses, utensils, boards and brownie tins

Each shape is lit and shaded as slice 1's are, in the record's own fill, on a ground shadow.

- **Plate**: seen from well above, so its face shows, not its edge; a small plate is a little
  narrower than a wide one (`PLATE_RX`), and its dimension line still names the diameter.
- **Bowl**: a deep bowl with its inside showing; a mixing bowl keeps its pouring lip.
- **Cutlery**: a lone piece lies corner to corner. A pack sold by its size stands on the hang card
  that thin goods are sold on (`pack_copies.CARDED`), and a set whose count is in its title lies
  side by side in its open case, up to twelve pieces.
- **Kitchen knife**: laid corner to corner, with the line that names its blade length beside it.
  A short blade is enlarged up to 1.9 times (`KNIFE_LARGEST`). A block set is its block and handles.
- **Glass**: a wider bowl or body, so each kind keeps its outline.
- **Kitchen utensil**: laid corner to corner; a grater and a set in its pot stand.
- **Chopping board, colander, steak weight and brownie tin**: seen from above the front edge, so the
  top face carries the picture. The tin is centred with its lid, its wall and its loose base.

A kitchen knife's, a chopping board's and a brownie tin's smallest size draws at 0.96 of its
largest (`size_ladder.BOTTOMS`, 0.86 / 0.90).

| type (shape) | SKUs | before, % | now, % |
|---|---|---|---|
| Bowl | 34 | 23.8 / 33.1 / 61.5 | 56.9 / 68.0 / 81.6 |
| Brownie Tin | 26 | 13.4 / 27.5 / 62.0 | 60.5 / 67.9 / 78.0 |
| Chopping Board | 23 | 10.4 / 18.0 / 30.7 | 66.1 / 72.3 / 74.8 |
| Colander | 10 | 37.5 / 37.5 / 37.5 | 61.4 / 61.4 / 61.4 |
| Cutlery (cutlery_piece) | 49 | 4.9 / 10.7 / 23.7 | 11.1 / 65.0 / 100.0 |
| Glassware (drinking_glass) | 51 | 13.9 / 33.7 / 60.4 | 23.2 / 53.8 / 77.4 |
| Kitchen Utensil (grill_press) | 1 | 20.2 / 20.2 / 20.2 | 64.5 / 64.5 / 64.5 |
| Kitchen Knife | 30 | 2.3 / 6.8 / 34.4 | 18.0 / 22.2 / 60.8 |
| Kitchen Utensil | 24 | 2.3 / 7.3 / 32.8 | 4.7 / 17.7 / 57.0 |
| Plate | 43 | 15.8 / 35.9 / 61.8 | 54.7 / 62.6 / 74.8 |
| Party Plate (plate) | 78 | 35.7 / 44.6 / 55.6 | 51.3 / 63.9 / 74.8 |

Every SKU now draws a highlight and a shadow, and none is painted in one flat tone; before, no
cutlery SKU drew a shadow.

**Twenty-one more triples are named exceptions, each at its measured floor**; the figure is the
least-filled SKU of the kind:

| type | kinds: now (floor) | why |
|---|---|---|
| Kitchen Knife | chef's 25.1% (25%), santoku 24.4% (24%), utility 21.0% (21%), bread 20.1% (20%), paring 19.7% (19%), carving 18.0% (17%) | one long thin blade and handle, already corner to corner |
| Kitchen Utensil | ladle 18.6% (18%), spatula 17.7% (17%), the tray bake spatula 17.7% (17%), turner 17.5% (17%), slotted spoon 16.7% (16%), peeler 12.6% (12%), tongs 11.9% (11%), masher 8.4% (8%) | a thin handle and a small head, already corner to corner |
| Kitchen Utensil | whisk 4.7% (4%) | its wires are strokes, which this measure counts as 0 |
| Cutlery | serving spoon 13.9% (13%), steak knife 11.1% (11%) | sold as one piece; a pack of either is held at 50% |
| Glassware | gin 40.2% (40%), wine 33.0% (32%), long stem wine 26.7% (26%), champagne flute 23.2% (23%) | a bowl on a thin stem, with air on both sides of it |

![The least-filled SKU of each variant, before (left) and after (right)](../images/tableware-fill-1208-slice2.png)

## Slice 3: tumblers, cups, travel cups, sippy cups, measuring jugs and party cups

Each cup in `kit_cups` is drawn large, its body lit at the left and shaded at the right
(`hh-lit`), its lid, saucer and handle lit the same way, and it stands on a ground shadow.

- **Tumbler and travel cup**: a tall tapered body under its lid (a sliding lid, a domed sip lid);
  the travel cup keeps its grip band. A tumbler's and a travel cup's smallest capacity draws at
  0.96 of its largest (`size_ladder.BOTTOMS`, 0.86 / 0.90), so 350 ml still holds half of the
  product area.
- **Tea cup**: a wide cup with its ring handle, on a saucer as wide as the picture.
- **Espresso cup set**: each copy of a set's pack is one cup on its saucer
  (`pack_copies.ONE_ITEM`, `cups="1"`), so a set of 4 draws four cups. Before, each copy was the
  two-cup drawing, and a set of 4 showed eight. A lone cup is about as wide as it is tall, so
  that two copies side by side still fill the picture.
- **Sippy cup, measuring jug and party cup**: the body is wider and taller. The sippy cup's
  handles and the jug's handle are filled loops, not strokes, which this measure counts as 0.

| type (shape) | SKUs | before, % | now, % |
|---|---|---|---|
| Tumbler | 22 | 14.1 / 25.0 / 38.3 | 52.6 / 54.5 / 57.2 |
| Cup Set (espresso_cup) | 21 | 20.9 / 29.9 / 30.4 | 56.0 / 57.6 / 64.8 |
| Cup (tea_cup) | 6 | 33.7 / 33.7 / 33.7 | 62.7 / 62.7 / 62.7 |
| Travel Cup | 54 | 12.7 / 33.9 / 33.9 | 55.9 / 61.4 / 61.4 |
| Sippy Cup | 11 | 35.3 / 35.3 / 35.3 | 58.1 / 65.3 / 65.3 |
| Measuring Cup | 11 | 38.2 / 38.2 / 38.2 | 54.6 / 54.6 / 54.6 |
| Party Cup | 33 | 45.7 / 45.7 / 62.7 | 52.0 / 67.9 / 67.9 |

Every SKU now draws a highlight and a shadow, and none is painted in one flat tone; before, every
SKU of six of the seven types was flat. No cup needs a named exception.

![The least-filled SKU of each variant, before (left) and after (right)](../images/tableware-fill-1208-slice3.png)
