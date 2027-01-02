# Garden machines, barbecues, hoses and herbs that fill their picture (gen#1201)

Before gen#1201 the garden and patio products of row 18 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 18 types painted under half of
the product area, at a median of 12%. The issue cuts them into slices by kit. Slice 1 is
`kit_garden`: the garden hose, the grass trimmer, the potted herb (type Plant), the lawn mower, the
robot mower and the barbecue. The other kits (`kit_garden_care`, `kit_garden_yard`, `kit_outdoor`
and `kit_patio`) still hold their entries in `tests/data/picture_fill_exceptions_1373.json`.

## In the redraw order

Rows are those of [the redraw order](picture-fill-1129.md#the-redraw-order). Row 18's first slice,
`kit_garden`, is redrawn: its six types fill half the product area, but for the grass trimmer, held
at its own measured floor.

## Slice 1: `kit_garden`

**Each shape is drawn filled, lit and shaded on a ground shadow**, in the record's own fill, so the
color still drives the drawing:

- **Garden hose**: coiled in six turns seen from above, every other turn a tone darker, around a
  shaded middle, with a brass connector on its free end. An expandable hose has crinkled turns and
  a second connector at its inner end.
- **Lawn mower**: a deep deck under a motor hood on four wheels, a fabric grass box and a push
  handle; its power source and drive are drawn as before (battery, fuel cap and cord, or cable).
- **Robot mower**: a wide low dome on two big wheels, docked on its charging station.
- **Potted herb**: a full clump of narrow leaves, lit at the upper left, over a wide pot, with
  flower spikes when it blooms.
- **Barbecue**: a kettle, barrel, kamado, portable or gas grill, each enlarged to fill the frame;
  the bowl, firebox or base is a tone darker than the lid, so no one color paints most of it.
- **Grass trimmer**: laid on the frame's diagonal, its cutting head under a guard and its grip and
  power pack drawn large. It is a long thin shaft, so even on the diagonal it fills 19% at full
  size. It is held at its own measured floor of 13% (`FLOORS` in the test), and listed under
  `named_floor` in the exceptions file.

**Every size keeps most of the full drawing.** A hose's length, a herb's pot, a mower's or a
trimmer's cut and a barbecue's grill were stepped down the shared size ladder, so the smallest
size fell to 23% to 25%. These five shapes are now in `size_ladder.BOTTOMS` at 0.86, so the
smallest size is drawn at 0.86 / 0.90 = 0.96 of the largest.

**Fill by shape**, over every SKU of the built templates on the plain sheet, with
`picture_fill_1129.measure` (min / median / max; before at e22f6418, after on this branch):

| type | before | after |
|---|---|---|
| Garden Hose | 0.3 / 0.8 / 1.2%, all flat | 56 / 61 / 61% |
| Grass Trimmer | 1.5 / 4.2 / 7.8%, all flat | 14 / 16 / 19% (own floor 13%) |
| Plant (potted_herb) | 7.2 / 13.8 / 22.1%, all flat | 60 / 63 / 66% |
| Lawn Mower | 8.2 / 15.4 / 23.3%, all flat | 58 / 63 / 66% |
| Robot Mower | 31.9 / 31.9 / 33.2%, all flat | 55 / 55 / 57% |
| BBQ | 8.0 / 21.4 / 53.1%, all flat | 52 / 57 / 62% |

The test is `tests/test_garden_fill_1201.py`: every SKU of each shape's built templates, and
every combination of its form params (a barbecue's one to six burners included), fills half of
the product area (or its own floor), with a highlight and a shadow, and no one solid color paints
most of it. A herb's colors take any hex, so they are sampled: two leaf colors, each with no
flower and with one flower color. A decoy's recolored part is measured only as the built
templates draw it.

Before (top two rows) and after (bottom two rows), one picture per form:

![Before and after: garden hoses, grass trimmers, potted herbs, lawn mowers, robot mowers and barbecues](../images/garden-fill-1201.png)
