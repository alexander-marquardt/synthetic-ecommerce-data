# Camping, swimming, yoga and ball-sport pictures, drawn textured (gen#1202, slice 3)

**In short:** yoga mats, kickboards, picnic blankets, camping lanterns, tennis rackets, camping chairs, swim armbands, baseballs, resistance bands and swim caps fill their picture.

gen#1202 redraws the Sports & Outdoors types that filled under half of their product area. Slice
3 is ten shapes of `kit_sports`. Each gets the textured style: one light from the upper left
(`kit_textured._light`, the gradient `sports-light`), a highlight, a shadow on the ground, and
its own materials.

- **Yoga Mat**: laid `flat` in perspective, its far end still curled, with its grip texture and
  alignment line; or `rolled` up, seen from its spiral end, a carry strap round it.
- **Kickboard**: a foam float with a rounded nose, its thickness showing along one side and two
  stripes at the tail; `cutouts` adds a hand slot each side of the nose.
- **Picnic Blanket**: folded as it is sold, a block of rounded checked layers with two straps and
  a carry handle; a `waterproof` one's glossy backing shows under each layer.
- **Camping Lantern**: on its base under a cap and a wire bail: an `led` frosted globe round a
  light column, or a `collapsible` one's pleated diffuser, pulled up and lit.
- **Tennis Racket**: across the diagonal, head up: its frame, an open throat (the
  background shows between the head and the grip) and a wrapped grip;
  `open` or `dense` strings.
- **Camping Chair**: from the front, a ripstop back and seat with piped edges on crossed legs;
  `yes` adds armrests and a mesh cup holder.
- **Swim Armbands**: a pair from the front, the arm hole showing the inner wall, each split by
  welded seams into `two` or `three` chambers, one valve to a chamber.
- **Baseball**: two curved seams, a `leather` cover's in red stitches, a `synthetic` cover's
  molded and raised over a pebbled skin.
- **Resistance Band**: a `loop`, a wide woven band standing as a ring, seen from above; or a
  `tube` coiled, its two foam handles on their webbing in the middle of the coil.
- **Swim Cap**: a dome over a rolled rim, `silicone` glossy with soft wrinkles, `lycra` matte with
  its stitched panel seams.

| Type | Fill before | Fill now | Flat before |
| --- | --- | --- | --- |
| Yoga Mat | 13% to 43% | 64% to 73% | 21 of 21 |
| Kickboard | 17% to 45% | 74% to 81% | 16 of 16 |
| Picnic Blanket | 18% to 49% | 72% to 78% | 20 of 20 |
| Camping Lantern | 20% to 27% | 57% to 61% | 20 of 20 |
| Tennis Racket | 28% | 52% | 20 of 20 |
| Camping Chair | 31% to 32% | 55% to 58% | 8 of 8 |
| Swim Armbands | 34% | 66% | 16 of 16 |
| Baseball | 34% | 61% | 8 of 8 |
| Resistance Band | 5% to 35% | 61% to 71% | 24 of 24 |
| Swim Cap | 41% | 69% | 8 of 8 |

None of the 181 pictures is flat now. The fill is measured on the plain sheet, over every SKU of
the built templates (`picture_fill_1129.measure`).

![The ten types, before (top) and after (bottom)](../images/camp-swim-fill-1202.png)

## Sizes and the racket

The smallest kickboard and picnic blanket are drawn at 86% of the largest, a yoga mat at 90% (a
mat's thickness barely changes how it looks; `size_ladder.BOTTOMS`), so no size falls under the
floor. A tennis racket is long and thin: its head is drawn about 1.1 times as long as it is wide
(a real one is nearer 1.3) and its grip thicker than true, so that on the diagonal it fills half
of the product area. None of the ten is a listed exception in
`tests/data/picture_fill_exceptions_1373.json` any more.

`tests/test_sports_fill_1202_camp_swim.py` draws every SKU and every form each type is sold in,
and holds it to a highlight, a shadow, no flat fill and 50% of the product area. It also pins each
form's own parts: a kickboard's hand holes, an armband's chamber seams, a racket's strings and a
tube band's handles.
