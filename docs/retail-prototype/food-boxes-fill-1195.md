# Each food sold in a carton, a roll or a wrapper is drawn as itself (gen#1195)

Nine food types shared four flat packs: `box`, `sleeve`, `bar` and `carton`. Each type now has the
pack it is sold in, printed with its own food in the record's color, lit from the upper left on a
ground shadow.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Biscuits | a flow-wrapped roll with some of its biscuits before it; three bare rolls for a 3 x 150g | 20% to 41% | 59% to 78% |
| Cereal Bar | wrapped bars in a column, one for each in the pack, the baked bar and its flavor on each | 39% to 41% | 68% to 78% |
| Juice | a gable-top carton with a screw cap, its fruit over its juice | 17% to 47% | 57% to 63% |
| Cereal | a tall box with a bowl of that cereal | 33% to 52% | 68% to 73% |
| Porridge | a squat box of oats with a steaming bowl of it; eight sachets for an 8 x 36g | 33% to 88% | 67% to 81% |
| Free From Snack | a wide bakery carton of its bake; four wrapped bakes for a 4 x 30g | 52% to 83% | 70% to 72% |
| Pasta | a carton with a window on its shape; long pasta in a slim box on its side, some strands before it | 52% | 71% to 82% |
| Chips | a broad carton with a heap of its own cut on a plate | 52% | 77% |
| Snack Bar | a box of 5 with its lid off and five bars in it; a closed box where no count is stated | 52% | 70% to 79% |

Of the 1,520 SKUs, 1,399 were flat and none is now. The fill is measured on the plain sheet with
`picture_fill_1129.measure`, over every SKU of the built templates.

![Biscuits, cereal bars, juice, cereal, porridge, free from bakes, pasta, chips and snack bars, before (top) and after (bottom)](../images/food-boxes-fill-1195.png)

## What decides the picture

`foodbox_looks.LOOKS` names the pack of a (product type, shape). `foodbox_looks.KINDS` names the food
on it, by words of the SKU's flavor, or of the title where it has none. `foodbox_looks.params` reads
the rest from the record:

- **The SKU's own flavor.** A line of biscuits or cereal bars sells several flavors, and its SKUs all
  showed one picture. Each now shows and names its own.
- **The size**, from the pack size, the size, the title or the description. A record that states none
  has none printed. A 1kg box of pasta is as tall as the 500g one and deeper.
- **The count.** A pack of `5 x 30g` draws five bars (`pack_copies.STACKED` lays bars and rolls in a
  column). Bars stand in an open box only where the description says how many it holds.
- **The brand's mark**, and a band in the brand's color.

The claims in a title ("with No Artificial Colors") are not printed. The sizes of a line are drawn
between a bottom of 0.92 to 0.96 and 1.0 (`foodbox_looks.PACK_BOTTOMS`). Loose biscuits, long pasta
and bars in an open box are level (`foodbox_looks.level`); a closed carton keeps its product's angle.

The packs are in `kit_foodbox_packs`. `kit_foodbox_foods` holds the biscuits, bars, cereals and
potatoes, `kit_foodbox_fruit` the fruit and nuts, `kit_foodbox_pasta` the pasta, and
`kit_foodbox_parts` the board, the words and the light. A piece that repeats, such as a flake in a
bowl, is written once and used many times, so no picture is over 30 KB. A type that is not in
`foodbox_looks.LOOKS`, such as Tea or a Lunch Box, keeps its shape's flat drawing.

`tests/test_food_boxes_fill_1195.py` holds the SKUs to 50%, a highlight and a shadow, and checks the
flavors, counts, sizes, colors, the sheet's edge and the brand's logo.
`tests/test_food_box_drawings_1195.py` holds what is read from a record, and the drawings by digest.
