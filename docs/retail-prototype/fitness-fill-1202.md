# Fitness, team-sport and racket-sport pictures, drawn textured (gen#1202, slice 4)

**In short:** exercise bikes, weight plates, weight benches, basketballs, volleyballs, shin guards, hockey sticks, pickleball paddles and table tennis bats fill their picture.

gen#1202 redraws the Sports & Outdoors types that filled under half of their product area. Slice
4 is the nine shapes of `kit_fitness_team`. Each gets the textured style: one light from the upper
left (`kit_fitness_team.LIGHT`), a highlight, a shadow on the ground, and its own materials.

- **Exercise Bike**: from the side on two floor feet. An `upright` bike has its flywheel under a
  round shroud and a high saddle, a `recumbent` one a low bucket seat and a backrest ahead of the
  shroud, and a `folding` one an X frame round its flywheel.
- **Weight Plate**: face on, its edge showing to the right. A `cast iron` plate shows a raised rim
  over a sand-cast face, a `rubber coated` one three grip holes in a matte face, and a `urethane`
  one a glossy face round a wide steel hub.
- **Weight Bench**: from the side, the top of its pad just showing. A `flat` pad stands on two
  uprights, an `adjustable` one's back pad rises on a ladder, and a `decline` one slopes down from
  its leg rollers.
- **Basketball**: eight channels over a pebbled cover. A `rubber` ball has wide channels and a
  coarse pebble, a `composite` one medium channels and a fine pebble, and a `full-grain leather`
  one thin channels, no pebble and a soft sheen.
- **Volleyball**: three curved panel bands. An `indoor` ball's glued panels meet in fine seams, and
  a `beach` ball's stitched panels show a seam of stitches.
- **Shin Guard**: the pair it is sold as, from the front. `slip-in` shells alone, `ankle` shells
  over padded ankle cups held by a strap, or `sleeve` shells in a knit compression sleeve.
- **Hockey Stick**: on the diagonal, its taped butt at the top. An `ice` stick ends in a low curved
  blade wrapped in tape, and a `street` stick in a wide ribbed plastic blade.
- **Pickleball Paddle**: on the diagonal, an edge guard round the face and a wrapped grip. A
  `graphite` face shows a weave, a `carbon fiber` one a closer twill, a `fiberglass` one a glossy
  sheen, and a `wood` one its grain.
- **Table Tennis Bat**: a round bat on the diagonal, the rubber over the blade's edge. Its flared
  handle shows a `wood` blade's grain or a `carbon` blade's dark weave layers.

| Type | SKUs | Fill before | Fill now | Flat before |
| --- | --- | --- | --- | --- |
| Exercise Bike | 48 | 15% to 21% | 44% to 55% | 21 of 48 |
| Weight Plate | 64 | 20% to 54% | 65% to 71% | 64 of 64 |
| Weight Bench | 44 | 7% to 9% | 28% to 45% | 44 of 44 |
| Basketball | 43 | 17% to 46% | 62% to 68% | 43 of 43 |
| Volleyball | 32 | 17% to 46% | 61% to 67% | 32 of 32 |
| Shin Guard | 64 | 7% to 32% | 67% to 86% | 64 of 64 |
| Hockey Stick | 32 | 5% to 6% | 12% to 14% | 32 of 32 |
| Pickleball Paddle | 40 | 30% | 42% | 40 of 40 |
| Table Tennis Bat | 40 | 33% | 51% | 40 of 40 |

None of the 407 pictures is flat now; before, 380 were. The fill is measured on the plain sheet,
over every SKU of the built templates (`picture_fill_1129.measure`).

![The nine types, before (top) and after (bottom)](../images/fitness-fill-1202.png)

## Sizes and the held floors

The smallest basketball, volleyball, weight plate and shin guard are drawn at 86% of the largest
(`size_ladder_families/fitness.py`), so no size falls under the floor.

Four types keep a floor under 50%, each held at its measured value in
`tests/test_fitness_fill_1202.py` (`FLOORS`). Three of them, Weight Bench, Hockey Stick and
Pickleball Paddle, are also listed under `named_floor` in
`tests/data/picture_fill_exceptions_1373.json`. That file holds a type at its most common pack's
fill, and the most common Exercise Bike is an upright one (55%), so the folding bike's floor is
held only in `FLOORS`:

| Type | Form | Fill | Floor | Why |
| --- | --- | --- | --- | --- |
| Exercise Bike | folding | 44% | 43% | An open X frame round its flywheel: the gaps between the legs are most of its outline. The upright (55%) and recumbent (53%) bikes pass. |
| Weight Bench | flat, adjustable, decline | 45%, 34%, 28% | 44%, 34%, 27% | Long and low: seen from the side, which shows each type's pad, it is a thin band across the picture. |
| Hockey Stick | ice, street | 12%, 14% | 11.5%, 13% | Long and thin: laid on the diagonal at three times its true thickness, it still covers little. |
| Pickleball Paddle | every face | 42% | 41% | Its face is about 8 by 11 inches on a 5-inch grip: laid on the diagonal, as large as the product area holds, it covers 42%. |

`tests/test_fitness_fill_1202.py` draws every SKU and every form each type is sold in, and holds it
to a highlight, a shadow, no flat fill and 50% of the product area or its named floor. It also pins
each form's own parts: a plate's grip holes, a ball's pebble and channel width, a volleyball's
stitches, each shin guard's sleeve and cups, a blade's tape or ribs, a paddle face's weave, twill
and grain, a carbon bat's layers, and each bike's frame and bench's pad. Every form's highlight
must lie on the product (on a bike or a bench, on one part), and the lines of a paddle's or a bat's
face must end inside its outline.

Slice 6 draws the sleeping bags, badminton sets, yoga blocks, foam rollers, helmets, footballs,
tents, baseball gloves and swimming goggles: [helmets-camp-fill-1202](helmets-camp-fill-1202.md).

Slice 1 draws the chain lube, bike bottles, saddles and pedals, and the fishing rods, reels, tackle
boxes, golf clubs, balls and gloves: [sports-fill-1202](sports-fill-1202.md).
