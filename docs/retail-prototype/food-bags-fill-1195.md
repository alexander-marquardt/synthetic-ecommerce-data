# Each food sold in a bag is drawn as itself (gen#1195)

Six food types shared the `bag` shape, one flat bag with a zip line, whatever was in it. Crisps and
battered fish had flat bags of their own. Each type now has the pack it is sold in, with its food in
view, lit from the left on a ground shadow.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Rice & Grains | a clear brick bag of its own grain: basmati, jasmine, long grain, brown rice, quinoa or couscous | 18% to 47% | 66% to 80% |
| Pasta | a clear pillow bag of penne, fusilli or tagliatelle nests; a slimmer one for spaghetti and linguine, its strands the whole length | 29% to 47% | 59% to 84% |
| Flour | a paper block bag, its top folded down, printed with the grain it is milled from | 17% to 47% | 62% to 76% |
| Granola | a stand-up pouch with a window on its clusters and what is baked in them | 29% to 47% | 66% to 74% |
| Frozen Vegetables | a glossy pillow bag with a heap of its vegetable | 29% to 47% | 69% to 83% |
| Sweets | a clear bag of its own sweets under a stapled header card | 29% to 47% | 70% to 81% |
| Battered Fish | a wide frozen bag with its battered fillets | 40% to 58% | 73% to 81% |
| Crisps | a puffed bag crimped at both ends, in its flavor's color, with crisps in their own cut | 20% to 66% | 64% to 82% |

All 1,580 SKUs were flat before and none is now. The fill is measured on the plain sheet with
`picture_fill_1129.measure`, over every SKU of the built templates.

![Bags of rice, pasta, flour, granola, vegetables, sweets, fish and crisps, before (top) and after (bottom)](../images/food-bags-fill-1195.png)

## What decides the picture

`bag_looks.LOOKS` names the drawing of a (product type, shape). `bag_looks.KINDS` names the food
drawn in it, by words of the SKU's variety or flavor, or of its title where it has neither.
`bag_looks.params` reads the rest from the record:

- **The SKU's own flavor.** A style of sweets or crisps sells several flavors, and its SKUs all
  showed the first one. Each now shows its own, in its own color. The band of all the style's
  flavor colors stays on the label.
- **The weight**, from the pack size, the net weight, the title or the description. A record that
  states none has none printed. A 280 g bag of fish shows two fillets and a 140 g one shows one.
- **The brand's mark**, and on rice, pasta, frozen food and fish the brand's color. Flour, granola,
  crisps and sweets keep the record's color on the pack.
- **The food's full name**, where the label is cut short of it: "Penne" is printed "Gluten Free
  Penne". A product with no label prints its title.
- **A press seal** on a granola pouch only where the description says it reseals.

A pack of `6 x 25g` crisps draws six bags. Two records state it as a `size` and drew one bag before
(`pack_copies.count`). The sizes of a line are drawn between 0.9 and 1.0, long pasta between 0.94
and 1.0 (`bag_looks.PACK_BOTTOMS`), so none falls under half. The bag of long pasta is wider than
most, since a true narrow one covers about 40%.

The drawings are in `kit_foodbag_dry` (rice, pasta, flour, granola) and `kit_foodbag_film` (frozen
food, sweets, crisps). `kit_foodbag_pieces` holds one piece of each food, and `kit_foodbag_parts` the
light, the seals, the label and the piles. A type that is not in `bag_looks.LOOKS` keeps its
shape's flat drawing.

`tests/test_food_bags_fill_1195.py` holds the SKUs to 50%, a highlight and a shadow, and checks the
flavors, packs, weights, labels, the sheet's edge and the brand's logo. `tests/test_food_bag_drawings_1195.py`
holds what is read from a record, and the pictures of every kind of food by digest.
