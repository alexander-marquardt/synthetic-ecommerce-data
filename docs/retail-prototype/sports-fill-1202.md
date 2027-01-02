# Sports and outdoor pictures, drawn textured (gen#1202)

gen#1202 redraws the Sports & Outdoors types that filled under half of their product area. Each
gets the textured style: one light from the upper left (`kit_textured._light`), a highlight, a
shadow on the ground, and its own materials. Slice 1 is the cycling kit (`kit_cycling`) and the
fishing and golf kit (`kit_fishing_golf`), ten types.

- **Chain Lube**: a `drip` squeeze bottle with a long nozzle, or a `spray` can and its straw.
- **Bike Bottle**: a `squeeze` bottle with a waist grip, or an `insulated` one with a straight
  wall.
- **Bike Saddle**: from above. A `road` saddle is long and narrow, on the slant, with its relief
  channel; a `comfort` saddle is wide and deeply padded, its nose up.
- **Bike Pedals**: a pair from above, one behind the other: `flat` platforms with traction pins,
  or `clipless` bodies with their cleat springs.
- **Fishing Rod**: across the diagonal. A spinning rod has cork grips either side of the reel seat
  and its guides under the blank, a casting rod its trigger and small guides on top, a fly rod its
  fighting butt and snake guides.
- **Fishing Reel**: from the side, filling the picture: a spinning reel on its foot, a baitcaster's
  low oval with its paddle handle and star drag, a spincast reel's closed cone.
- **Tackle Box**: a box with its carry handle, filling the picture: a cantilever box's hinged
  tray arms, a drawer box's stacked drawers, a hip roof box's two sloping lids over clear trays.
- **Golf Club**: across the diagonal, its head at address at the lower left: a driver's large round
  head, a fairway wood's shallower one, a 7 iron's grooved blade, a sand wedge's open lofted blade
  with its wide sole, a putter's mallet with its sight line.
- **Golf Ball**: a dimpled ball with a quarter cut away to show its core and mantles.
- **Golf Glove**: from the back, filling the picture, with its wrist tab; leather shows perforated
  fingers, synthetic stretch panels.

| Type | Fill before | Fill now | Flat before |
| --- | --- | --- | --- |
| Chain Lube | 22% to 23% | 54% to 57% | 6 of 6 |
| Bike Bottle | 29% to 30% | 54% to 55% | 9 of 9 |
| Bike Saddle | 12% to 19% | 43% to 60% | 8 of 8 |
| Bike Pedals | 18% to 35% | 54% to 61% | 8 of 8 |
| Fishing Rod | 1% to 4% | 6% to 8% | 36 of 36 |
| Fishing Reel | 7% to 24% | 53% to 61% | 23 of 36 |
| Tackle Box | 15% to 47% | 63% to 77% | 30 of 32 |
| Golf Club | 5% to 10% | 10% to 15% | 40 of 40 |
| Golf Ball | 56% to 63% | 58% to 66% | 48 of 48 |
| Golf Glove | 12% to 34% | 51% to 55% | 64 of 64 |

None of the 287 pictures is flat now. The fill is measured on the plain sheet, over every SKU of
the built templates (`picture_fill_1129.measure`).

![The ten types, before (top) and after (bottom)](../images/sports-fill-1202.png)

## The long, thin ones

A rod and a club are long and thin: laid across the diagonal, a rod's grips drawn at five times
their true thickness, they cover 6% to 8% and 10% to 15%. Both stay in `named_floor` of
`tests/data/picture_fill_exceptions_1373.json`, held at their measured floor by
`tests/test_sports_fill_1202.py` (`FLOORS`, per form). A road saddle is about twice as long as it
is wide, so drawn from above as tall as the product area it covers 43%; the type passes at its
common pack (a comfort saddle, 60%), so it is no longer a listed exception.

Each club head has its own highlight, and the two woods their own dark toe, drawn to that head's
outline: every part lies inside the head it is drawn on.

![The five clubs: driver, fairway wood, 7 iron, sand wedge and putter](../images/golf-clubs-1202.png)

The smallest fishing reel, fishing rod, golf glove and tackle box are drawn at 86% of the largest
(`size_ladder_families/fishing_golf.py`), so no size falls under the floor.

`tests/test_sports_fill_1202.py` draws every SKU and every form each type is sold in, and holds it
to a highlight, a shadow, no flat fill, and 50% or its named floor.
