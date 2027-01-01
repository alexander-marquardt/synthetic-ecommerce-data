# Seven jewelry and watch types fill half the product area, lit and shaded (gen#1418, slice A)

gen#1418 redraws the types that no other issue of gen#1129 owns. Slice A is the seven of the
jewelry and watch range. They are drawn in `kit_fine_jewellery.py` and `kit_watch_straps.py`, and
`kit_jewellery.py` registers them. The metal, the cut stones, the pearls and the chains come from
`jewellery_light.py`, which the next types of the range can use too.

- **Pendant**: on a stitched velvet pad, on its closed chain. A chain is drawn link by link, each
  ring through the next, which shows its edge. A stone has a brilliant cut, its facets light toward
  the upper left and dark away from it, in a round setting with six claws.
- **Anklet**: laid in a round on the same pad, its lobster clasp open beside the extender.
- **Charm**: clipped to a hang card by its lobster clasp. The barrel bead is threaded on a cord.
- **Jewelry set**: each of its pieces in an open gift box.
- **Brooch**: the brooch alone, with its pin and its catch showing behind it.
- **Watch strap**: buckled into a round and seen from the front, a little from above. The gap at the
  back, between the two spring bars, is where the watch goes. Leather has stitches and pores,
  silicone ribs, fabric a weave and a stripe, and steel mesh a slide clasp in place of a buckle.
- **Kids' watch**: the whole watch from the front, its strap curving away. The time teacher dial
  prints the hours and the minutes, its hour hand red and its minute hand blue.

The pad, the card and the box are not part of the product. A chain or a charm is thin, so without one
it cannot reach half of the area at its true proportions. The brooch, the strap and the watch reach
it alone.

`jewellery_looks.py` reads what a product's text adds to its style and tells the drawing: a gold tone
edge, clasp or wings, a ring for a charm, pink numbers, a black stitched edge, a leather look grain.
Before, these products had the same picture as the plain style.

A pendant's, an anklet's and a strap's smallest size is drawn at 0.86 / 0.90 = 0.96 of the line's
largest (`size_ladder_families/fine_jewellery.py`).

| Type | Shape | SKUs | Fill before | Fill now |
| --- | --- | --- | --- | --- |
| Anklet | `anklet` | 40 | under 1% to 12% | 79% to 86% |
| Pendant | `pendant` | 168 | 4% to 26% | 79% to 86% |
| Jewellery Set | `jewellery_set` | 38 | 6% to 8% | 92% |
| Watch Strap | `watch_strap` | 108 | 16% to 47% | 53% to 59% |
| Charm | `charm` | 44 | 12% to 27% | 78% |
| Kids Watch | `kids_watch` | 26 | 27% | 57% |
| Brooch | `brooch` | 32 | 29% to 46% | 54% to 63% |

Before, 364 of the 456 pictures were flat. None is now. Both columns are measured on the plain sheet
over every SKU of the built templates, with `picture_fill_1129.measure`.

![Each pair: before, after](../images/jewellery-fill-1418.png)

`tests/test_fine_jewellery_fill_1418.py` holds every SKU and every form of these shapes to 50%, with a
highlight and a shadow, inside the product area. `tests/test_fine_jewellery_parts_1418.py` holds the
parts each form draws. Slice B of gen#1418 is the desk, meat alternative,
cushion and changing mat.
