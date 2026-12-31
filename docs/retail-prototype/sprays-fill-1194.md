# Trigger sprays and dish soap, drawn textured (gen#1194)

Nine product types shared one trigger bottle drawing, `kit_round4`'s `trigger_spray`, which painted
a tenth to a quarter of the product area. Each now has a bottle and a label of its own, lit and
shaded, over at least half of the area at every size sold. Dish soap gets the same. The bottle is
the record's base color and the head or cap its accent. A label word, range name and scent color in
the record are still printed.

| Category | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Air Freshener | a waisted room-spray bottle, a blossom on its label | 26% | 57% |
| Bathroom Cleaner | a bottle cut away for the hand, a foaming nozzle, a shower over tiles | 26% | 58% |
| Car Interior Cleaner | a round detailing bottle with a stepped shoulder, a steering wheel on a dark label | 12% to 26% | 55% to 60% |
| Car Shampoo | a flask with a molded grip, a car under beads of water | 10% to 26% | 57% to 63% |
| Car Wax | a bottle broad at the shoulder, a polished car on a metallic label | 10% to 26% | 54% to 59% |
| Glass Cleaner | a clear flat flask that shows its liquid and dip tube, a window | 16% to 26% | 55% to 58% |
| Limescale Remover | a bottle pinched at its middle, a dripping tap | 12% to 26% | 54% to 58% |
| Oven Cleaner | a square bottle with ribbed sides, a foaming nozzle, an oven alight | 14% to 26% | 56% to 60% |
| Surface Cleaner | a clear, round-shouldered bottle, a wiped worktop | 26% | 57% |
| Dish Soap | a clear squeeze bottle pinched for the hand, a flip cap, a plate in suds | 34% | 55% |

![The ten categories, before (top) and after (bottom) in each block](../images/sprays-fill-1194.png)

The drawings are in `kit_textured_sprays.py`; `textured_looks.LOOKS` names each one's look, as in
[textured-looks-1559](textured-looks-1559.md). They share one trigger head, collar and light. The
bottles are drawn broader than most real ones: a trigger bottle as slim as the usual 750 ml one
covers, by estimate, about a third of the area at its full height.

A line's sizes are drawn between 0.95 and 1.0 of the largest (`textured_looks.PACK_BOTTOMS`), each
at a scale of its own, so none falls under half. Dish soap's sizes share one scale, as before
(`pack_scale_families/cleaning.py`).

Grab Adhesive shares dish soap's `squeeze_bottle` and keeps its drawing.
`tests/test_sprays_fill_1194.py` holds every SKU of the ten to 50%, a highlight, a shadow, the
record's colors and words, its sheet and its logo's clearance, and Grab Adhesive to the bytes it
had before.
