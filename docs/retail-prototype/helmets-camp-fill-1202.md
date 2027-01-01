# Helmet, ball, camping and studio sports pictures, drawn textured (gen#1202, slice 6)

gen#1202 redraws the Sports & Outdoors types that filled under half of their product area. Slice
6 is the last ten shapes of `kit_sports`, drawn in its sibling `kit_sports_lit.py`. Each gets the textured style: one light from the upper
left (`kit_textured._light`, the gradient `sports-light`), a highlight, a shadow on the ground,
and its own materials.

- **Sleeping Bag**: half unrolled, its foot still rolled under two compression straps, its
  quilted body laid toward the viewer with a zip down one side: a `mummy` tapers to its foot and
  ends in a hood; a `rectangular` bag is square-cut, one top corner folded back to show its
  lining.
- **Badminton Set**: two or four rackets (`players`), each a strung oval head on a thin shaft,
  fanned over a feather shuttlecock beside a tube of spare shuttles.
- **Yoga Block**: seen from a front corner, its top, its long face and its end: `cork` is
  flecked and matte, `foam` has a gloss line and a pressed grip texture.
- **Foam Roller**: a cylinder lying on its side, its end showing the core: `smooth`, or `grid`
  with twelve raised bumps.
- **Batting Helmet**: from the side, a glossy vented dome with a bill and an ear flap over the
  near ear (`single`); `double` shows the far flap under the bill too.
- **Football**: a `classic` ball of pentagons and seams, or a `modern` one of swirled panels.
- **Tent**: from a front corner, a `dome` (a round flysheet over crossed poles, a D door and a
  vent) or a `tunnel` (a tall front arch and a body falling away over its hoops).
- **Bike Helmet**: from the side, a vented shell on its straps: `road` (long and sleek, swept
  vents), `mountain` (deeper, a visor at the front) or `kids` (rounder, a fit dial at the back).
- **Baseball Glove**: from the palm side, four laced fingers, a thumb and a padded pocket; the
  `infield` web is a short laced basket, the `outfield` one a taller trapeze.
- **Swim Goggles**: two lens cups in soft gaskets on a nose bridge, under a split strap;
  `clear` lenses are pale blue, `mirrored` ones dark with a sheen.

| Type | Fill before | Fill now | Flat before |
| --- | --- | --- | --- |
| Sleeping Bag | 13% to 52% | 66% to 81% | 24 of 24 |
| Badminton Set | 14% to 26% | 33% to 52% (named floor) | 8 of 8 |
| Yoga Block | 14% to 36% | 63% to 68% | 16 of 16 |
| Foam Roller | 14% to 38% | 53% to 57% | 20 of 20 |
| Batting Helmet | 14% to 41% | 63% to 72% | 24 of 24 |
| Football | 15% to 40% | 65% to 72% | 20 of 20 |
| Tent | 14% to 40% | 58% to 70% | 44 of 44 |
| Bike Helmet | 14% to 40% | 57% to 66% | 48 of 48 |
| Baseball Glove | 16% to 42% | 59% to 66% | 16 of 16 |
| Swim Goggles | 16% | 40% (named floor) | 8 of 8 |

None of the 228 pictures is flat now; all 228 were.

The fill is measured on the plain sheet, over every SKU of the built templates
(`picture_fill_1129.measure`).

![The ten types, before (top of each pair) and after (bottom)](../images/helmets-camp-fill-1202.png)

## Sizes and the two named floors

The smallest sleeping bag, yoga block, foam roller, batting helmet, football, tent, bike helmet
and baseball glove are drawn at 86% of the largest (`size_ladder_families/helmets_camp.py`), so
no size falls under half of the product area. Those eight leave
`tests/data/picture_fill_exceptions_1373.json`.

Two stay under half and are listed there under `named_floor`, each at its own measured floor.
Drawn any fuller, each would no longer look like what it is:

- A **badminton set for two** is two rackets whose strung heads are open between the strings,
  on long thin shafts: 33%. The set for four fills 52%.
- **Swimming goggles** are two small lens cups under a thin strap: 40%.

`tests/test_sports_fill_1202_helmets_camp.py` draws every SKU and every form each type is sold
in, and holds it to a highlight, a shadow, no flat fill and 50% of the product area, or its named
floor. It also pins each form's own parts: a racket per player, a batting helmet's flaps, a
mountain helmet's visor and a kid's helmet's dial, a grid roller's bumps, a football's panels or
swirls, a sleeping bag's hood or lining, a tent's pole or hoop, a cork block's flecks, the taller
outfield web and the dark mirrored lens.

Slice 6 is the last `kit_sports` slice: slices 3, 5 and 6 between them redraw all thirty
`kit_sports` shapes.
