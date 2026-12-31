# Cupcakes, tool sets, strawberry plants and mushroom kits are drawn as they are sold (gen#1197)

Eight product types were drawn by five print motifs. Fifty foil cupcake cases were one iced cake, a
set of 32 screwdriver bits was a box with three screwdrivers, a hanging basket was a large
strawberry and a spawn log was a mushroom. Each product now has a drawing of its own, lit from the
left on a ground shadow, with the count and the colors its record states.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Bit Set | a snap-shut case open on its hinge: four rows of 8 bits and a holder, or of 24 bits with two holders and an extender | 11% to 65% | 96% |
| Cake (`cupcake`) | six cupcakes on a card tray printed with the label; a cherry on each where the record has one | 26% | 78% to 80% |
| Cupcake Cases | fifty foil cases in five nested stacks of ten | 26% | 81% |
| Doughnut | four ring doughnuts rolled in sugar | 64% | 65% |
| Fresh Fruit (`strawberry`) | berries heaped in a card punnet that states its weight; 800 g is a larger heap | 53% | 65% to 81% |
| Growing Kit | a box opened at the front, a boxed block with a cross cut in its bag, a log, a grow bag, a block of substrate, fifty dowels | 54% | 63% to 92% |
| Plant (`strawberry`) | 6 or 8 potted plants, 9 plug plants in a tray, 12 bare-root runners, a basket of five, a tower of nine | 52% to 75% | 55% to 81% |
| Screwdriver Set | a canvas roll opened flat, half slotted and half Phillips | 11% to 30% | 91% |

Every one of the 35 SKUs was flat before and none is now. The fill is measured on the plain sheet
with `picture_fill_1129.measure`, over every SKU of the built templates.

![Each product, before (top) and after (bottom)](../images/treats-tools-plants-fill-1197.png)

## Which product gets which drawing

`treat_tool_looks.LOOKS` names the look by product type, shape and words of the title or the
description, and `textured_looks.look` asks it. A derived style keeps its template's description, so
it keeps the look. The motifs of `kit_motifs` are unchanged: a print still repeats them, and a type
that is not listed still draws them. Cake in shape `cake` and Plant in shape `potted_tree` keep the
drawings of [gen#1559](textured-looks-1559.md).

- **Counts.** The drawing lays out its own pack, so `pack_copies` makes no copies of it. The 32 and
  100 piece bit sets also print their count. The Blue Heddon plants and the Black Larch
  screwdriver set state no count, and show four.
- **Varieties.** A growing kit shows the mushroom its SKU names: pearl oyster, shiitake, chestnut,
  king oyster or lion's mane. Any other variety is a pale oyster. Strawberry plants carry a label
  with the name of theirs, so two varieties of one pack are two pictures (gen#1023).
- **Picture cards.** Plug plants, bare-root runners and dowels bear no fruit when they are sold. A
  grower's card in the picture shows the berry in the record's red, or the mushroom.
- **Level.** The products stand on their base, so `orientation.level_because` never turns them.

The drawings are in `kit_treats`, `kit_tool_cases`, `kit_berry_plants` and `kit_mushroom_kits`;
`kit_treat_parts` holds what they share. A part drawn many times is one `<use>` of a definition
(`kit_treat_parts.Stamp`), so fifty cases are a 17 KB file.

`tests/test_treats_tools_plants_fill_1197.py` holds every SKU to 50%, a highlight and a shadow, and
checks the looks, the counts, the varieties, the labels, the colors, the sheet's edge, the brand's
logo and the bytes of the five motifs. `tests/test_treats_tools_plants_kits_1197.py` holds the bytes of
each drawing at fixed colors.
