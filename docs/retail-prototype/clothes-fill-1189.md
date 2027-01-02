# Clothes that fill their picture (gen#1189)

gen#1189 redraws the dresses, tops, jeans and trousers that fill under half of the product area:
24 types, at a median of 15%. Slice 1 redraws the lower-body garments of `kit_lowerbody`
(leggings, joggers, shorts, cycling shorts, tracksuits and skirts) and the men's pants of
`type_specs/mens_pants.py`. Before it, 4,176 SKUs of the eight types were small and flat on the
sheet, a skirt as little as 5% of the area, and 135 of them had a highlight. Slice 2, dresses and
trousers, is [below](#dresses-and-trousers), and so is slice 3, [tops, shirts and
knitwear](#tops-shirts-and-knitwear), the last one.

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

## Tops, shirts and knitwear

Slice 3 draws Top, Tee, T-Shirt (`top`), Shirt, Blouse, Polo Shirt, Jumper, Cardigan and Knitted
Top, 13,640 SKUs. They share the shapes `top`, `blouse` and `tshirt`, and each is now drawn as its
own garment, in the light of the T-shirt and the sweatshirt of
[gen#1559](textured-looks-1559.md). `top_looks` names the look of each type and reads what the
record states: its attributes first, and its title only where no attribute says it. The cloth is
`tops_cloth`: translucent lines over the record's own fill, so a stripe or a check still shows.

- **A tee** is the T-shirt's own drawing, with what its title names on it: a henley's placket,
  raglan seams, a ringer's contrast edges, tipped cuffs, a chest pocket, Breton stripes, a waffle
  or a rib.
- **A top** (`kit_textured_tops`) has one of nine necklines (crew, V, scoop, square, boat, slash,
  funnel, cowl, halter) or a collar, and one of four sleeves. A cropped top is shorter and a tunic
  is longer with a curved hem; a camisole hangs on two thin straps. Satin has its gloss, and linen,
  crepe, rib, cord and sequins their own surface.
- **A jumper, a cardigan and a knitted top** (`kit_textured_knits`) show their stitches, smaller in
  cashmere, merino and cotton, with ribbed welts. A cable, a half or a quarter zip, a folded roll
  neck, a button front, a full zip, a shawl collar, and a cropped or longline body are drawn.
- **A shirt** (`kit_textured_shirts`) has its placket, yoke seam, cuffs and curved hem, and its own
  collar: classic, button down, spread, cutaway, camp, grandad or western. Oxford and linen have a
  chest pocket; denim and flannel have two.
- **A blouse** has a round collar or a tied bow, gathers or pleats from the yoke, and full sleeves.
- **A polo** has a knitted collar over a two-button placket. A striped one has a plain collar; a
  tipped one has a contrast line on its collar and cuffs.
- **A part a title names** (a collar, a hem, buttons, a pocket) is colored on its own outline.
- The smallest size is drawn at 86/90 of the largest (`top_looks.BOTTOMS`).

| Type | SKUs | Fill before: smallest, median | Fill now: smallest, median |
| --- | --- | --- | --- |
| Blouse | 477 | 20.0%, 34.7% | 62.7%, 69.0% |
| Cardigan | 1,450 | 19.0%, 35.9% | 62.1%, 72.5% |
| Jumper | 2,962 | 19.0%, 35.9% | 64.5%, 74.4% |
| Knitted Top | 966 | 14.4%, 24.7% | 51.5%, 54.7% |
| Polo Shirt | 455 | 16.8%, 29.1% | 63.1%, 65.5% |
| Shirt | 1,985 | 20.0%, 34.7% | 62.2%, 74.6% |
| T-Shirt (`top`) | 39 | 16.7%, 24.5% | 62.0%, 63.6% |
| Tee | 645 | 17.6%, 31.4% | 62.5%, 64.8% |
| Top | 4,661 | 14.1%, 30.3% | 50.5%, 63.6% |

The lowest now is a sleeveless boat neck top in its smallest size, at 50.5%. None needs a floor of its own, and none is sold in a pack.
`tests/test_tops_fill_1189.py` holds every SKU to 50%, a highlight and a shadow, and the T-Shirt's
pictures to the bytes they had. `tests/test_tops_drawings_1189.py` draws every form without a build
and pins each in `tests/data/top_forms_1189.json`: a changed drawing fails there until it is looked
at and the pins are written again.

![24 products, each before (top) and after (bottom), in four blocks](../images/tops-fill-1189.png)
