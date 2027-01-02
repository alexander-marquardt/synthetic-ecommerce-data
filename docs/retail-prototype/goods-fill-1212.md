# Household goods that fill their picture (gen#1212)

Before gen#1212 the household goods and sewing types of row 29 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 17 types painted under half
of the product area, at a median of 35%. The worst seven were `kit_goods`' stroke-drawn shapes:
outlines of a hanger, a coat stand, a pair of laces, jump leads, a hook rail and a pump, which
painted from 0% to 10%. Slice 1 redraws those seven; slice 2 redraws `kit_goods`' four body
shapes, the wash bag, sofa cover, garment bag and throw, and gives the cable pulling grip its own
drawing; slice 3 redraws `kit_plain_goods` and `kit_sewing`.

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

Slice 2's body shapes were already filled, but small and in one flat color (41% to 43%):

- **Wash bag**: a soft square bag of open diamond mesh inside a bound edge, standing filled, its
  zip across the top. A pack of three is three of them fanned out (65.4%).
- **Cable pulling grip**: its own `cable_grip` shape, no longer the wash bag's. The "Cable Pulling
  Socks" are a woven steel mesh tube with a pulling eye at the closed end and the open mouth
  over a cable end. Laid straight, its true outline covers about a fifth of the area, so it lies
  bent in a U on the floor.
- **Sofa cover**: drawn on the sofa it fits, back cushions, arms and seat under the one fabric,
  with a gathered skirt along the hem.
- **Garment bag**: a suit carrier hanging from its hook. Its shoulders slope over the hanger
  inside it, a gusset runs down its side so it holds more than one suit, and a jacket and shirt
  collar show through its window.
- **Throw**: folded as sold, a stack of four layers. The top fold is lit, each layer's rounded
  edge is shaded, woven stripes run across it and its tassels hang over the front.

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
| Wash Bags | mesh_bag | 9 | 41.0% (a pack of 3 53.9%) | 67.8% (a pack of 3 65.4%) |
| Cable | mesh_bag, now cable_grip | 1 | 41.0% | 52.2% |
| Sofa Covers | sofa_cover | 4 | 42.3% | 73.5% |
| Garment Bags | garment_bag | 12 | 42.6% | 56.6% |
| Throws | throw | 5 | 42.9% | 62.7% |

**The coat stand is the test's named exception, at its measured floor of 31%.** A coat stand is a
pole on a foot, about 180 cm tall and 50 cm across, so its true outline is a tall, narrow one:
drawn to the product area's full height with its arms spread as wide as they reach, it covers
31%. Widening it further would draw a different product.

`tests/test_goods_fill_1212.py` renders every SKU of the twelve types and holds each to 50% (or its
named floor), with a highlight and a shadow and more than one tone.

![One SKU of each of the seven types, and a pack of 6 hangers, before and after](../images/goods-fill-1212.png)

![Slice 2: one SKU of each of the five types, and a pack of three wash bags, before and after](../images/goods-fill-1212-slice-2.png)

## In the redraw order

Rows are those of [the redraw order](picture-fill-1129.md#the-redraw-order). Row 29's slices 1 and 2
are redrawn: `kit_goods`' seven stroke-drawn types, and its wash bag, cable grip, sofa cover,
garment bag and throw.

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
