# Christmas decorations and trees, ornaments, bulbs, seeds and a daisy (gen#1197)

Nine categories drew a flat motif, and most are not sold as the motif. Each product now has a look
of its own, picked by its category and the words of its title in `christmas_garden_looks.LOOKS`.
`kit_christmas_decorations`, `kit_christmas_trees`, `kit_garden_packs` and `kit_ornament_figures`
draw them, with the shared glass, finishes, twine and pots in `kit_festive_parts`.

| Category | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Christmas Decoration (snowflake) | a cut-glass flake on a thread; a stitched felt one; three molded ones on their card | 0% | 59% to 88% |
| Christmas Decoration (star) | a blown star on a ribbon; six wooden stars on jute loops; a bauble star in its box of tissue | 21% | 53% to 95% |
| Christmas Tree (christmas_tree) | a cut tree; one in its nursery pot, a jute-wrapped pot, a stand or a clay pot | 9% to 25% | 53% to 58% |
| Bulbs (tulip) | a net under a printed card; a jute sack of 50; a gift tin of 12; shooting in a glazed pot | 10% to 55% | 67% to 89% |
| Bedding Plant (daisy) | a marguerite in flower in its pot | 35% | 75% |
| Seeds (carrot) | a printed paper packet, a pinch of seed before it | 29% | 76% |
| Seeds (pumpkin) | a printed paper packet, its ten seeds before it | 36% | 76% |
| Ornament (pumpkin) | a glazed ceramic pumpkin | 36% | 75% |
| Ornament (ornament) | a glazed vase, a carved bird, a hand-painted bird, a glass orb on its stand | 28% to 44% | 58% to 74% |

The fill is the least and the most over every SKU of the built templates, on the plain sheet. All
48 pictures were flat and none is now.

A picture shows its SKU's own facts (`christmas_garden_looks.params`): a decoration's finish
(glitter, gilded, painted or frosted), a tree's variety, a tulip's flower form and the number of
bulbs. A net draws each of its bulbs; a sack prints its 50. So `pack_copies` lays none of them out
again. The bulbs of a pack whose title gives no number are counted from its description.

A derived style is folded into another only when both draw one picture (gen#1023). A finish, a
variety and a flower form now show, so 18 styles that were folded are products of their own again:
8 of bulbs, 6 decorations and 4 trees. The titles and SKUs of the 19 products they had been
folded into change with them. No other type's record changes.

The shortest tree is drawn at 0.86, where the tallest is at 0.90. A plant in its pot, the bulb tin
and the snowflakes on their card stand level (`christmas_garden_looks.LEVEL`), and a snowflake now
hangs from its loop, so its shape is `upright`, not `any`.

A shape printed as a motif on a T-shirt, and the star of a Night Light or a Soft Toy, are not
touched here. `tests/test_christmas_garden_fill_1197.py` holds every SKU, and every finish, variety
and form a derived style can have, to a highlight, a shadow and 50%.

![Every kind, before (top) and after (bottom), in three blocks](../images/christmas-garden-fill-1197.png)
