# Clothes that fill their picture (gen#1189)

gen#1189 redraws the dresses, tops, jeans and trousers that fill under half of the product area:
24 types, at a median of 15%. Slice 1 redraws the lower-body garments of `kit_lowerbody`
(leggings, joggers, shorts, cycling shorts, tracksuits and skirts) and the men's pants of
`type_specs/mens_pants.py`. Before it, 4,176 SKUs of the eight types were small and flat on the
sheet, a skirt as little as 5% of the area, and 135 of them had a highlight. Slice 2, dresses and
trousers, is [below](#dresses-and-trousers). Tops are slice 3.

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

## In the redraw order

Rows are those of [the redraw order](picture-fill-1129.md#the-redraw-order). Row 6's first slice,
`kit_lowerbody` and `mens_pants`, is redrawn: its eight types fill half the product area. So is its
second, the dresses, jeans and trousers of `kit` and `kit_garments`: five more types.

## Dresses and trousers

Slice 2 redraws the `dress` of `kit`, and the `shirt_dress` and `trousers` of `kit_garments`: Dress,
Tea Dress, Jeans, Trousers and Mens Trousers, 19,207 SKUs. They are lit and lie on their shadow as
the lower-body garments do.

- **A dress** (`dress_body.py`) has a full skirt and a body as wide as the frame allows. A strap
  dress shows the inside of its back in the open neck, and a neckline that goes with sleeves has cap
  sleeves. The patterns and constructions a title names sit on the same outline
  (`dress_features.FRAMES`).
- **A shirt dress** keeps its collar, its six buttons and its belt.
- **Trousers** are laid with the legs apart, so a skinny leg stays narrow and the pair still spans
  the frame. Each of the 21 fits keeps its own leg, from super skinny to wide leg, and its rise.
- **A shorter fit ends higher**, on its own shadow: culotte, cigarette, cropped, kick flare, mom and
  jegging, from the shortest to the longest. Its legs are laid wider, so it still fills half of its
  picture, and no fit needs a floor of its own.
- **Their ground shadow is as wide as the hems.** A turned product is scaled to its room by the
  drawing with its shadow, so a narrower one lets the turned hem and its shadow run past the room.
- Pyjamas, the hanger and the outfit set draw the same trousers.
- `size_ladder.BOTTOMS` is 0.86 for the three shapes.

| Type | SKUs | Fill before: smallest, median | Fill now: smallest, median |
| --- | --- | --- | --- |
| Dress (strap dress) | 4,339 | 11%, 20% | 51.0%, 59.0% |
| Dress (shirt dress) | 175 | 15%, 27% | 62.5%, 66.0% |
| Tea Dress | 120 | 11%, 20% | 55.9%, 59.8% |
| Jeans | 11,020 | 9%, 23% | 50.2%, 61.4% |
| Mens Trousers | 1,263 | 10%, 23% | 52.4%, 61.8% |
| Trousers | 2,290 | 14%, 25% | 57.1%, 62.7% |

The lowest now is a pair of cigarette jeans, at 50.2%. `tests/test_lowerbody_fill_1189.py` holds
these three shapes too, and `tests/test_dress_trousers_parts_1189.py` holds where their parts sit.

![One SKU of each type, before (top) and after (bottom)](../images/dresses-trousers-fill-1189.png)
