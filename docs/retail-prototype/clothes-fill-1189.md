# Clothes that fill their picture (gen#1189)

gen#1189 redraws the dresses, tops, jeans and trousers that fill under half of the product area:
24 types, at a median of 15%. Slice 1 redraws the lower-body garments of `kit_lowerbody`
(leggings, joggers, shorts, cycling shorts, tracksuits and skirts) and the men's pants of
`type_specs/mens_pants.py`. Before it, 4,176 SKUs of the eight types were small and flat on the
sheet, a skirt as little as 5% of the area, and 135 of them had a highlight. Dresses and trousers
are slice 2, tops are slice 3.

**Each garment is drawn laid out, as it is sold**: lit from the left and shaded to the right
between its own two edges (`garment_light`), so the light follows a flared or tapered leg to the
hem. The bands are translucent, so a printed fabric keeps its pattern. A garment lies on one
`class="ground"` shadow, which the measure skips and which stays level when the product is turned.

- **Leggings and joggers** are laid with the legs apart, so a slim leg keeps its width and the pair
  spans the frame. The length, the rise, the fit, the cuff and the pockets are still the record's.
- **A tracksuit** is its jacket laid over the front of full-length bottoms. A three-piece set has
  its tee as well.
- **Shorts and skirts** are drawn close up. A mini, a midi and a maxi skirt differ in length and
  flare, and each of the six cuts keeps its own parts: pleats, tiers, a wrap tie, a slit.
- **Men's pants** keep their three cuts, drawn larger, with a highlight on the pouch.
- **The smallest size is drawn a little under the largest**: `size_ladder.BOTTOMS` is 0.86 for the
  seven shapes, so the step stays visible and no size falls under the floor.

| Type | SKUs | Fill before: smallest, median | Fill now: smallest, median |
| --- | --- | --- | --- |
| Cycling Shorts | 185 | 7%, 15% | 59.7%, 64.1% |
| Joggers | 735 | 12%, 26% | 52.5%, 58.4% |
| Leggings | 247 | 8%, 18% | 52.1%, 55.8% |
| Mens Pants | 300 | 7%, 13% | 59.5%, 65.1% |
| Pyjama Shorts | 22 | 22%, 22% | 66.5%, 66.5% |
| Shorts | 282 | 8%, 17% | 59.7%, 67.6% |
| Skirt | 1,610 | 5%, 18% | 53.2%, 59.8% |
| Tracksuit | 795 | 13%, 24% | 58.2%, 65.2% |

The lowest now is a pair of leggings, at 52.1%. No garment needs a floor of its own.
`tests/test_lowerbody_fill_1189.py` holds every template SKU and every form to 50%, with a
highlight and a shadow, and not flat; the eight types are off the exceptions list of
`tests/test_fill_floor_1373.py`.

![One SKU of each type, and a second skirt, before (top) and after (bottom)](../images/lowerbody-fill-1189.png)
