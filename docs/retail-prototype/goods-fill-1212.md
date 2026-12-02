# Household goods that fill their picture (gen#1212)

Before gen#1212 the household goods and sewing types of row 29 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 17 types painted under half
of the product area, at a median of 35%. The worst seven were `kit_goods`' stroke-drawn shapes:
outlines of a hanger, a coat stand, a pair of laces, jump leads, a hook rail and a pump, which
painted from 0% to 10%. Slice 1 redraws those seven; slice 2 is to redraw the wash bag, sofa
cover, garment bag and throw, and slice 3 `kit_plain_goods` and `kit_sewing`.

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
