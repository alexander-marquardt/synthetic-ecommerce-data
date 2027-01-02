# Home and storage furniture that fills its picture (gen#1372)

gen#1372 redraws the 48 retail types that fill under half of the product area and that no
#1129 redraw issue named. Slice 1 redraws the bar stool, the office chair and the TV unit of
`kit_home_furniture`, and the shoe storage, the wall shelf and the storage cabinet of
`kit_storage_furniture`. Before it, all 2,779 SKUs of the six types painted under half of the
product area, a bar stool as little as 2%: they were flat front views, small on the sheet. The
second round redraws [ten bathroom, decor, bench and vanity light types](#bathroom-decor-bench-and-vanity-light).

**Each piece is drawn as it is sold**, as #1214 drew the rest of the furniture
([furniture-fill-1214](furniture-fill-1214.md)): from in front and a little above, each surface
lit from the left and shaded to the right over the record's own fill (`_lit`, `_dim`, `_front`).
A piece that stands on the floor stands on a `class="ground"` shadow (`ground_shadow.ellipse`),
which is not counted as fill. A wall shelf hangs on the wall, so it has none.

- **Bar stool** (`kit_home_furniture.bar_stool`): close up, as a dining chair is. Its seat's top
  shows (`_stool_top`, round or square), its legs splay to the floor, and a low or full back
  rises to the top of the product area (`STOOL_BACK_TOP`). A low back stops short of the seat on
  its posts; a full one runs down behind it.
- **Office chair** (`office_chair`): close up, as an upholstered dining chair is. A wide back with
  a mesh grid or a stitched seam (a high back carries a headrest), a deep seat, arms
  (`class="arm"`, only when it has them), on a five-star base of filled legs and castors or a
  cantilever sled.
- **TV unit** (`tv_stand`): seen as the sideboard is (`TV_UNIT`: 292 by 168 units, 40 deep). Its
  top and right side show, each door has a recessed panel, and the open bay holds its shelf
  boards. When every door is on the left, the bay sits at the right end. The count of doors and
  shelves is the same as before.
- **Storage cabinet** (`kit_storage_furniture.storage_cabinet`): a tall cabinet (`CABINET`), its
  top and side showing, files on its shelves, on a plinth.
- **Shoe storage** (`shoe_storage`): each tier's top shows, with a pair of shoes on it, between
  its two side frames. A bench has its cushioned seat on top.
- **Wall shelf** (`wall_shelf`): each board's top shows, with books, a plant, a frame and a vase on
  it, and a plant trails over the lowest board's edge.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, over every SKU of the built templates:

| type | SKUs | before, smallest and median | now, smallest and median |
|---|---|---|---|
| Bar Stool | 905 | 2.2%, 13.2% | 51.1%, 55.0% |
| Office Chair | 641 | 13.7%, 14.6% | 53.7%, 56.7% |
| TV Unit | 464 | 32.8%, 32.8% | 57.6%, 57.6% |
| Shoe Storage | 261 | 4.6%, 16.7% | 51.3%, 71.7% |
| Wall Shelf | 275 | 6.0%, 11.9% | 56.1%, 58.4% |
| Storage Cabinet | 233 | 47.5%, 47.5% | 65.0%, 65.0% |

The lowest now is a backless stool on a sled frame at counter height, at 51.1%.
`tests/test_home_furniture_fill_1372.py` holds every SKU of the six types to 50%, with a
highlight and a shadow, and not flat. It also checks that each form of a standing piece stands on
a ground shadow the measure skips, and that a wall shelf has none.

![The first SKU of each of the six types, before (top) and after (bottom)](../images/home-furniture-fill-1372.png)

## In the redraw order

gen#1372 has no row in [the redraw order](picture-fill-1129.md#the-redraw-order). gen#1372 redraws
the 48 types that no row's issue named; its slice 1, the bar stool, office chair and TV unit of
`kit_home_furniture` and the shoe storage, wall shelf and storage cabinet of
`kit_storage_furniture`, fills at least 51% of the product area. Its second round, the faucet,
storage canister, bathroom storage and vanity unit of `kit_bath_kitchen`, the artificial flowers,
water feature, decorative accessory and garden statue of `kit_decor_pieces` and the bench and vanity
light of `kit_home_variants`, fills at least 52% ([below](#bathroom-decor-bench-and-vanity-light)).
Its third round, the wine, Champagne and fortified wine of `kit_drinks`, the beer, cider and perry
of `kit_beer` and the soft drink, ginger beer and root beer of `kit_soft_drinks`, is lit and shaded,
and its can and multipacks fill half the area; each single bottle and the 440ml can is held at its
own measured floor ([below](#wine-beer-and-soft-drinks)). Its fourth round, the cooker hood of
`kit_cooking`, the steam iron, vacuum cleaner and microwave of `kit_household_appliances` and the
kitchen island of `kit_home_furniture`, fills at least 52%, but for the cordless stick vacuum, held
at its own measured floor ([below](#cooker-hoods-irons-vacuums-microwaves-and-kitchen-islands)).

## Bathroom, decor, bench and vanity light

The second round redraws ten more types: the faucet, storage canister, bathroom storage and vanity
unit of `kit_bath_kitchen`, the artificial flowers, water feature, decorative accessory and garden
statue of `kit_decor_pieces`, and the bench and vanity light of `kit_home_variants`. They are drawn
close up in the same way, lit from the left and shaded to the right.

- **What stands on a floor has a ground shadow**: a canister, a vanity on legs, a bathroom tower or
  over-the-toilet unit, a potted floral, a fountain, a statue and a bench. A wall vanity, a wall
  unit, a vanity light and a wreath hang, so they have none. A faucet is drawn on its worktop or
  its wall-hung basin, and a decorative object on its shelf, so they have none either.
- **The drawn count is still the stated count** of sinks, doors, drawers, handles, shelves,
  canisters, pieces, basins and shades. Fewer canisters, basins on a vanity or shades are each
  drawn wider.

| type | SKUs | before, smallest and median | now, smallest and median |
|---|---|---|---|
| Faucet | 240 | 18.8%, 18.8% | 52.8%, 52.8% |
| Storage Canister | 194 | 30.8%, 30.8% | 71.1%, 71.1% |
| Bathroom Storage | 233 | 33.6%, 33.6% | 63.9%, 63.9% |
| Vanity Unit | 670 | 44.6%, 44.6% | 67.8%, 67.8% |
| Artificial Flowers | 217 | 16%, 16% | 66.2%, 66.2% |
| Water Feature | 212 | 16%, 16% | 58.0%, 58.0% |
| Decorative Accessory | 344 | 29.5%, 29.5% | 54.5%, 54.5% |
| Garden Statue | 263 | 36.6%, 36.6% | 52.8%, 52.8% |
| Bench | 185 | 18.0%, 18.0% | 53.3%, 53.3% |
| Vanity Light | 227 | 22.2%, 22.2% | 71.7%, 71.7% |

The built templates draw each of the ten in one form, so the smallest and the median are equal.
`tests/test_bath_decor_fill_1372.py` holds every SKU to 50%, and every other combination of each
shape's params too (the lowest is a faucet, at 50.7%). It also checks which forms have a ground
shadow, and where the parts of each form are drawn.

![The first SKU of each of the ten types, before (top) and after (bottom)](../images/bath-decor-fill-1372.png)

## Wine, beer and soft drinks

The third round is the drinks: the wine, Champagne and fortified wine of `kit_drinks`, the beer,
cider and perry of `kit_beer`, and the soft drink, ginger beer and root beer of
`kit_soft_drinks`. Each bottle and can was drawn as one flat color, with nothing to light or
shade it. Now each body has two bands across it, a white one down the left at 22% opacity and a
dark one down the right at 16% (`kit_drinks.lit_bands`), so it reads as rounded. A can now
stands from the baseline to the product area's top (`kit_soft_drinks.CAN_HEIGHT`), not at 0.97 of
it, so a 330ml can covers just over half the area.

A single bottle cannot fill half the area. It is drawn at its real proportions (the 2026-11-15
ruling, as on the [wine bottle](wine-bottles-1127.md), [beer](beer-1127.md) and
[soft drinks](soft-drinks-1127.md) pages), and a wine bottle's height is about four times its
width. Drawing it wider would show a different product. So each container has its own measured
floor, as the dish soap and toilet cleaner do on gen#1213:

| container | sizes, floor |
|---|---|
| Bordeaux wine bottle | 375ml 14%, 500ml 15%, 750ml 17%, 1l 20%, 1.5l 22% |
| Burgundy wine bottle | 375ml 16%, 750ml 18%, 1.5l 23% |
| sparkling wine bottle | 200ml 19%, 375ml 15%, 750ml 17%, 1.5l 20% |
| beer bottle | 330ml 18%, 500ml 18%, 750ml 22% |
| beer PET bottle | 2l 24% |
| 440ml can | 39% (a tall can, 66 by 148 mm) |
| soft drink glass bottle | 200ml 15%, 330ml 16% |
| soft drink PET bottle | 500ml 18%, 1l 21%, 1.5l 22% |

A 330ml can and every multipack (a beer 4-pack or basket, a soft drink multipack) are held to
50%.

| type | SKUs | before, smallest and median | now, smallest and median |
|---|---|---|---|
| Wine | 318 | 18.7%, 22.4%, flat | 18.7%, 22.4% |
| Champagne | 36 | 15.7%, 17.2% | 15.7%, 17.2% |
| Fortified Wine | 100 | 15.5%, 17.6%, flat | 15.5%, 17.6% |
| Beer | 420 | 39.4%, 49.96%, flat | 39.6%, 50.2% |
| Cider | 90 | 18.9%, 18.9%, flat | 18.9%, 18.9% |
| Perry | 36 | 18.9%, 18.9%, flat | 18.9%, 18.9% |
| Soft Drink | 357 | 22.7%, 57.1%, flat | 22.7%, 57.1% |
| Ginger Beer | 3 | 16.7%, 16.7%, flat | 16.7%, 16.7% |
| Root Beer | 3 | 49.96%, 49.96%, flat | 50.2%, 50.2% |

These are the sweep's rows, which measure the built templates. Eight of the nine types were flat
by #1129's measure before, and none is now. `tests/test_drinks_fill_1372.py` measures all 1,363
SKUs of the nine types. Each one must reach 50%, or its container's floor for a single bottle or
a 440ml can, and must have a highlight and a shadow and not be flat. It also checks that every
named floor is under half, and that it belongs to a container the built templates draw.

![The first SKU of each of the nine types, before (top) and after (bottom)](../images/drinks-fill-1372.png)

## Cooker hoods, irons, vacuums, microwaves and kitchen islands

The fourth round is the appliances and the kitchen island: the cooker hood of `kit_cooking`, the
steam iron, vacuum cleaner and microwave of `kit_household_appliances`, and the kitchen island of
`kit_home_furniture`. Each is now drawn across the product area, with a white band where the light
falls (`_lit`) and a dark one where it does not (`_dim`):

- **Cooker hood.** It is 284 units wide at 50 cm and grows to the area's width at 100 cm. The
  chimney is wider and taller, and the filters and lamps are seen a little from below. It hangs on
  a wall, so no ground shadow is drawn.
- **Steam iron.** It is seen side on and a little from above, from heel to point across the area.
  It has a deep body, a closed handle, a clear tank at the front and a steel soleplate. The
  cordless iron stands on its charging base, and the steam generator's iron rests on its tank.
  The travel iron has its voltage switch.
- **Vacuum cleaner.** The upright has a wide floor head. The cylinder is a large canister with its
  wand standing beside it. The handheld is a motor body with its clear bin and nozzle. The robot is
  seen from the front and above.
- **Microwave.** Its case is lit along the top and shaded at the foot. Its smallest capacity
  draws at 0.86 / 0.90 = 0.96 of its largest (`size_ladder.BOTTOMS`), as a kettle's does, so a
  20 l microwave fills 60%, where before it filled 25%.
- **Kitchen island.** It is wider and taller, on a ground shadow. The light falls across its fronts
  from the left, its right end is in shade, and its worktop's overhang casts a shadow.

One form has a floor. A cordless stick vacuum stands about four times as tall as its floor head is
wide, so drawn as tall as the area it covers about a third of it (34%), as a single bottle does in
the round above. It is held at 33%.

| type | SKUs | before, smallest and median | now, smallest and median |
|---|---|---|---|
| Kitchen Island | 273 | 51.2%, 51.2%, flat | 66.8%, 66.8% |
| Cooker Hood | 89 | 36.8%, 36.8%, flat | 54.2%, 54.2% |
| Microwave | 84 | 24.8%, 24.8% | 59.7%, 59.7% |
| Steam Iron | 42 | 11.7%, 11.7%, flat | 52.1%, 52.1% |
| Vacuum Cleaner | 42 | 27.4%, 27.4% | 55.9%, 55.9% |

These are the sweep's rows, which measure the built templates. `tests/test_appliances_fill_1372.py`
measures every SKU of the five types, and every combination of each shape's params as well. Each one
must reach 50% (the stick vacuum 33%), have a highlight and a shadow, and not be flat.

![The first SKU of each of the five types, before (top) and after (bottom)](../images/appliances-fill-1372.png)

## House plants, bouquets and plant food

The fifth round is the plants of `kit_flowers`. Each was small on the sheet and flat; each is now
drawn close up, lit from the upper left and shaded to the right, on a ground shadow (a letterbox is
seen from above, so it has none):

- **House plant.** A broad pot, in the record's fill, takes the lower half of the area, and the
  plant fills the rest. Each of the ten kinds is drawn as it grows: a monstera's cut leaves, a
  snake plant's banded blades, a pothos's vines and a spider plant's plantlets over the pot's rim.
- **Bouquet.** Twelve heads over their leaves in a wide kraft cone, or ten on their stems in a
  letterbox box with its lid open. Every bloom is in the record's fill.
- **Plant food.** The liquid is a broad handled bottle, as a 1 l feed is sold, with its measuring cap
  beside it. The feed sticks stand out of an open carton seen from the front and a side, and the
  granules' tub has its scoop on the lid.

A smaller size is still drawn smaller. The smallest pot and the fewest stems draw at
0.86 / 0.90 = 0.96 of the largest (`size_ladder.BOTTOMS`), and a plant food pack at 0.93 or more
(`pack_scale_families/flowers.py`), so each holds half of the area.

| type | SKUs | before, smallest and median | now, smallest and median |
|---|---|---|---|
| House Plant | 120 | 7%, 7%, flat | 60%, 60% |
| Bouquet | 82 | 15%, 15%, flat | 59%, 59% |
| Plant Food | 17 | 10%, 27%, flat | 54%, 54% |

These are the sweep's rows, which measure the built templates. `tests/test_plants_fill_1372.py`
measures every SKU drawn by the three `kit_flowers` shapes (`house_plant`, `cut_flowers` and
`plant_food`), and every kind, pot, flower, pack, form and motif. Each one must reach 50%, have a
highlight and a shadow, and not be flat. None needs a floor of its own; the closest is the smallest
snake plant or spider plant, at 51%.

The table leaves out five more Bouquet SKUs. They are drawn by `kit_more`'s `bouquet` shape, which
is not redrawn here: they still fill 43%, and stay on the fill exceptions list under gen#1192.

![The first SKU of each of the three `kit_flowers` shapes, before (top) and after (bottom)](../images/plants-fill-1372.png)

## Bags and card holders

The sixth round is the crossbody, shoulder and clutch bags of `kit_bags`, the messenger, laptop and
belt bags of `kit_bags_carry`, and the card holder (`type_specs/card_holder.py`). Each was small or
flat; each is now drawn close up on a ground shadow, and keeps its form, its closure and the surface
its material gives it.

`bag_light.py` holds what they share. `body` paints a bag's outline in the record's own fill, lights
it from the left and shades it to the right and along the bottom. The bands are cut out of the
outline itself (`cut`), so they follow a slouched or rounded bag to its edge, and a pattern in the
fill still shows. A flap or a pocket (`panel`) throws a shadow on the bag. The zips, locks, buckles
and strap rings are metal parts of their own.

A strap is drawn short, so the bag itself can be large. "With Red Strap" still colors all of it:
the named part is on the path the shape draws. The smallest crossbody, shoulder, messenger and
laptop bag draws at 0.86 / 0.90 = 0.96 of the largest (`size_ladder.BOTTOMS`).

| type | SKUs | before, smallest and median | now, smallest and median |
|---|---|---|---|
| Crossbody Bag | 38 | 10%, 20%, flat | 54%, 59% |
| Shoulder Bag | 38 | 9%, 20%, flat | 53%, 57% |
| Clutch Bag | 19 | 41%, 43%, flat | 60%, 62% |
| Messenger Bag | 38 | 16%, 30%, flat | 60%, 64% |
| Laptop Bag | 57 | 18%, 36%, flat | 61%, 73% |
| Belt Bag | 19 | 38%, 39%, flat | 59%, 64% |
| Card Holder | 23 | 45%, 57%, flat | 65%, 66% |

These are every SKU of the built templates, measured with the sweep's own measure
(`picture_fill_1129.measure`). "Flat" says most of a type's SKUs were. `tests/test_bags_fill_1372.py`
measures them all, and every form in every material: each one must reach 50%, have a highlight and
a shadow, and not be flat. None needs a floor of its own.

![The first SKU of each of the seven types, before (top) and after (bottom)](../images/bags-fill-1372.png)

## Pliers, sewing machines, needles and hooks

The small goods are the last slice. Six of their ten shapes needed no new drawing. Shower gel
(50%), razor cartridges (66%) and brownie tins (61% to 78%) already fill half of the product area.
Shave gel (33%), grab adhesive (34%) and brownie mix (33% for the smallest carton, 67% for the
largest) were already drawn as tall or as wide as the area holds, lit and shaded, and each keeps a
named floor. The other four shapes were flat, had no shadow and were drawn small. They are redrawn:

| shape | before | after | what changed |
| --- | --- | --- | --- |
| `pliers` | 10% to 19% | 27% to 38% | thick handles spread to the two lower corners, a wider jaw, light across both, a ground shadow |
| `sewing_machine` | 44% (a mini 19%) | 58% (a mini 54%) | the bed, pillar and arm reach the sides of the area; a mini is a squat body, not a small copy |
| `knitting_needles` | 2% to 10% | 9% to 20% | needles twice as thick, from corner to corner, lit, on a ground shadow |
| `crochet_hook` | 2% to 9% | 11% to 16% | the hook lies from corner to corner, its throat and barb cut into the shaft's outline, its shaft and grip thicker, lit, on a ground shadow |

A needle's or a hook's smallest size is drawn at 0.86 of the largest (`size_ladder.BOTTOMS`), so the
smallest size is no longer a speck.

`tests/test_small_goods_fill_1372.py` measures every SKU of the ten shapes, and every form of the
four redrawn ones: each must reach 50% or its named floor, have a highlight and a shadow, and not
be flat. The named floors, each under what the drawing measures:

| shape | form | floor | why it cannot fill half |
| --- | --- | --- | --- |
| `pliers` | combination, long nose, side cutter, pump, slip joint, locking | 30%, 27%, 27%, 31%, 28%, 33% | two handles around open space, under a jaw much narrower than the handles' spread |
| `knitting_needles` | straight, double pointed, circular | 17%, 18%, 8% | a needle is many times as long as it is thick; a circular pair is two short tips and a thin cable |
| `crochet_hook` | inline, soft grip | 10%, 14% | one thin shaft |
| `shave_gel_can` | | 33% | a 1:3 can, already as tall as the area (the floor of [personal-care-fill-1207](personal-care-fill-1207.md)) |
| `squeeze_bottle` | | 33% | a 1:3 bottle, already as tall as the area (the floor Dish Soap has in `tests/test_fill_cleaning_1213.py`) |
| `brownie_mix` | | 33% | a line's smaller cartons are drawn smaller than its largest, which fills 67% |

![One SKU of each form, before (top) and after (bottom)](../images/small-goods-fill-1372.png)

With this slice, `scripts/picture_fill_1129.py` puts none of the 48 types of #1372 under 50% other
than a named floor, and `tests/data/picture_fill_exceptions_1373.json` lists none of them under
`redraw`.
