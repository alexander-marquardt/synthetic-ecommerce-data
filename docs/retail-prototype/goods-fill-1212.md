# Household goods that fill their picture (gen#1212)

Before gen#1212 the household goods and sewing types of row 29 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 17 types painted under half
of the product area, at a median of 35%. The worst seven were `kit_goods`' stroke-drawn shapes:
outlines of a hanger, a coat stand, a pair of laces, jump leads, a hook rail and a pump, which
painted from 0% to 10%. Slice 1 redraws those seven; slice 2 is to redraw the wash bag, sofa
cover, garment bag and throw; slice 3 redraws `kit_plain_goods` and `kit_sewing`.

**Each product is drawn filled, lit and shaded**, in the record's own fill, so the color still
drives the drawing: a light tone over its top or left (`_lit`) and a shade under it (`_dim`).
A thin product is drawn as it is sold, so it fills its picture:

- **Clothes hangers**: five broad hangers nested, each a pair of shoulders over a bar on a metal
  hook (`class="hanger"`, one per hanger). A pack of hangers is that stack at full size with its
  count printed on it (`pack_copies.SELF_DRAWN_SHAPES`): laid out as six shrunken lone hangers, a
  pack of 6 painted a fifth of the area.
- **Shoe laces**: two laces wound in flat coils, their tipped ends loose.
- **Jump leads**: the red and black leads coiled together, a clamp at each end laid over the coil.
- **Wall hooks**: a deep rail on the wall, its hooks hanging well below it.
- **Bike pump**: a floor pump, its barrel on a base, a gauge at its side and the hose up to its
  head.
- **Foot pump**: its own `foot_pump` shape, a bellows under a footplate with a gauge and a coiled
  hose, no longer the bike pump's drawing (`decoy_word_kinds`' Foot Pumps kind).
- **Coat stand**: a pole on a foot with knobbed arms near its top, drawn to the product area's
  full height.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, on every SKU of the built templates:

| type | shape | SKUs | before | now |
|---|---|---|---|---|
| Clothes Hangers | hangers | 12 | 0.0% | 57.7% (a pack 65.8%) |
| Hallway Stands | coat_stand | 6 | 0.4% | 31.1% |
| Shoe Laces | shoe_laces | 8 | 1.0% | 57.1% |
| Jump Leads | jumper_cables | 4 | 7.3% | 57.2% |
| Wall Hooks | hook_rail | 7 | 8.2% | 52.7% |
| Bike Pump | pump | 1 | 9.5% | 59.0% |
| Foot Pumps | pump, now foot_pump | 4 | 9.5% | 58.2% |

**The coat stand is the test's named exception, at its measured floor of 31%.** A coat stand is a
pole on a foot, about 180 cm tall and 50 cm across, so its true outline is a tall, narrow one:
drawn to the product area's full height with its arms spread as wide as they reach, it covers
31%. Widening it further would draw a different product.

`tests/test_goods_fill_1212.py` renders every SKU of the seven types and holds each to 50% (or its
named floor), with a highlight and a shadow and more than one tone.

![One SKU of each of the seven types, and a pack of 6 hangers, before and after](../images/goods-fill-1212.png)

## Slice 3: plain goods and sewing

The plant pot, battery, picture hook, sewing thread and yarn painted 17% to 45% of the product
area (a yarn's chunky ball 62%). Each is now drawn larger, lit from the upper left, shaded on its
right and standing on a ground shadow:

- **Plant pot**: as wide as the product area, its rim in a lighter tone, the body shaded under
  the rim. Its size ladder is the narrow one (`size_ladder.BOTTOMS`, 0.84), so the 15 cm pot is
  0.93 of the 30 cm one, as #1214 did for furniture, and still fills the area.
- **Battery** and **picture hook**: a pack is drawn as the card it hangs on in the shop, its row's
  `count` of cells or hooks under a clear blister (4 AA, 8 AAA; 10 single-pin hooks, 6 double-pin
  hooks). Laid out by `pack_copies`, the pack's copies shrank to a third of the area. With the
  count a param of the drawing, `pack_copies` reads it as the shape's own count
  (`pack_copies.shown`) and lays out no copies.
- **Sewing thread**: a spool between wide flanges, 224 to 294 units tall by its length, or a
  broad cone from 1000 m.
- **Yarn**: the ball's radius grows from 128 to 154 units; a pack of balls stays the
  `pack_copies` layout of it, at 53%.

| type | shape | SKUs | before | now |
|---|---|---|---|---|
| Plant Pot | plant_pot | 5 | 16.7-44.9% | 59.7-67.9% |
| Battery | battery | 2 | 30.5-35.0% | 71.3% |
| Picture Hook | picture_hook | 2 | 31.4-36.2% | 71.3% |
| Sewing Thread | sewing_thread | 26 | 26.3-37.2% | 57.7-66.1% |
| Yarn | yarn | 78 | 44.8-61.7% | 53.1-68.4% |

`tests/test_goods_fill_1212.py` holds all five at 50%, with a highlight, a shadow and more than
one tone, and a carded pack to its title's count of items, drawn once each.

![One or more SKUs of each of the five types, before and after](../images/goods-fill-1212-slice3.png)
