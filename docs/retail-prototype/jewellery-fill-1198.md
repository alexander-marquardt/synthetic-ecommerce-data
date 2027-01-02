# Jewellery and watches fill half the product area, lit and shaded (gen#1198, slice 2)

Slice 2 of gen#1198 redraws eight shapes of `kit_jewellery.py` so each picture fills at least half
of the product area (`house_styles.TURN_AREA`) and is lit from the upper left. Each part is lit as
a bag is (`bag_light.shading`): the record's own fill or metal, lighter at the left, shaded at the
right and along the bottom. None of them stands on a ground shadow.

- **Bangle**: seen from above and in front, as a closed band. The far wall's inside shows through
  the opening in shade, and the paper shows where the opening is clear. A stacked bangle is three
  narrower bands (`class="band"` each).
- **Fitness band**: the same closed band, ribbed, with the pill-shaped screen on its front.
- **Analog watch**: close up. The case is 252 units across, with its crown, its lugs and, for a
  chronograph, two pushers. The dial of before is drawn 1.62 times larger, under a glass glint.
- **Digital watch**: close up. A rounded square case, its LCD reading the time, and buttons on its
  sides.
- **Stud earrings and cufflinks**: each face is drawn large, with its edge in shade below it, over
  its post and its butterfly back or swivel bar.
- **Drop earrings**: the pair overlaps, each a metal stud top, a bail and the drop.
- **Hoop earrings**: the pair overlaps, each an open hoop whose hinged post crosses the gap.

A bangle's, a fitness band's and an analog or digital watch's smallest size is drawn at
0.86 / 0.90 = 0.96 of the line's largest (`size_ladder_families/jewellery.py`). Before, it was
drawn at 0.61.

Two forms keep a named floor under half in `tests/test_jewellery_fill_1198.py`. A hoop is an open
ring of wire, so the paper shows through its middle: drawn as large as the pair fits, it paints
15% (small) to 24% (large) of the area. A bar drop is a slim bar under a stud: 23%. Hoop Earrings
is listed under `named_floor` in `tests/data/picture_fill_exceptions_1373.json`.

| Type | Shape | Fill before | Fill now |
| --- | --- | --- | --- |
| Hoop Earrings | `hoop_earrings` | 0% to 2% | 15% to 22% (named floor) |
| Drop Earrings | `drop_earrings` | 5% to 9% | 23% (bar, named floor) to 54% |
| Stud Earrings | `stud_earrings` | 10% to 12% | 53% |
| Bangle | `bangle` | 3% to 11% | 58% to 77% |
| Fitness Band | `fitness_band` | 6% to 15% | 62% to 67% |
| Analog Watch | `analog_watch` | 9% to 26% | 52% to 58% |
| Digital Watch | `digital_watch` | 9% to 27% | 53% to 59% |
| Cufflinks | `cufflinks` | 15% to 19% | 56% to 63% |

Before, 281 of the 331 SKUs of these types were flat. None is now. Both columns are measured on the
plain sheet over every SKU of the built templates, with `picture_fill_1129.measure`.

![Each form, before (top of each pair) and after (bottom)](../images/jewellery-fill-1198.png)

`tests/test_jewellery_fill_1198.py` holds every SKU and every form of these shapes to 50% (or its
named floor), with a highlight and a shadow, and every form inside the product area.
