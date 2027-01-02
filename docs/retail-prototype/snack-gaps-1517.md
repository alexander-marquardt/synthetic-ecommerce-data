# Crackers, tortilla chips, dried fruit, jerky, protein bars and protein powder (gen#1517, slice 4)

**In short:** Crackers, tortilla chips, dried fruit, jerky, protein bars and protein powder (#1517).

The snack half of the last group of the gaps against Open Food Facts (OFF).
[lunch-gaps-1517.md](lunch-gaps-1517.md) says how a gap is found, how many products it gets, how
decoys are planted and what the check against OFF reads.

| Kind | Products | Leaf | Sizes | Drawn by |
|---|---|---|---|---|
| Crackers | 24 | `Biscuits & Snacks > Crackers` | 150g, 200g, 300g | `kit_snack_gaps.cracker_box` |
| Tortilla Chips | 24 | `Biscuits & Snacks > Tortilla Chips` | 100g, 200g, 400g | `kit_snack_gaps.tortilla_bag` |
| Dried Fruit | 24 | `Biscuits & Snacks > Dried Fruit` | 100g, 250g, 500g | `kit_snack_gaps.fruit_pouch` |
| Jerky | 24 | `Biscuits & Snacks > Jerky` | 30g, 75g, 150g | `kit_snack_gaps.jerky_pouch` |
| Protein Bars | 24 | `Sports Nutrition > Protein Bars` | 60g, 4 x 60g, 12 x 60g | `kit_snack_gaps.protein_bar` |
| Protein Powder | 24 | `Sports Nutrition > Protein Powder` | 500g, 1kg, 2kg | `kit_snack_gaps.protein_tub` |

`grocery_snack_gap_families.py` holds the families with 8 flavors each, their recipes, and their
intro and storage sentences. Every SKU states its flavor, pack size, allergens and at least five
ingredients. The counts are outside every budget's total, so no other family's products move. The two protein kinds have an aisle of their own, since a
third kind of bar under Biscuits & Snacks would need a parent node for bars.

## Dietary marks and the pack label

The marks follow the ingredients: jerky is meat or fish and never Vegetarian; whey, egg and honey
are never Vegan; the one Gluten Free cracker is rice, and no line traces gluten. Two protein powders
and one protein bar are Vegan. The pack prints the flavor's whole name ("Gluten Free Rice
Crackers"), not its last two words, so the word that makes the product different stays on it (#1659).

## The text-match decoys

| Query | Range | What the product is |
|---|---|---|
| `cheddar crackers` | Cheddar Barn | Lightly Salted Crackers |
| `rosemary crackers` | Rosemary Walk | Wholemeal Crackers |
| `jalapeno tortilla chips` | Jalapeno Ridge | Lightly Salted Tortilla Chips |
| `nacho tortilla chips` | Nacho Wharf | Blue Corn Tortilla Chips |
| `pineapple chunks` | Pineapple Quay | Dried Apricots |
| `strawberry snack` | Strawberry Steps | Dried Banana Chips |
| `turkey jerky` | Turkey Ridge | Peppered Beef Jerky |
| `bacon jerky` | Bacon Weir | Original Beef Jerky |
| `peanut protein bars` | Peanut Yard | Salted Caramel Protein Bars |
| `coconut protein bars` | Coconut Cove | Chocolate Brownie Protein Bars |
| `whey protein powder` | Whey Yard | Vegan Vanilla Soy Protein Powder |
| `banana protein powder` | Banana Bend | Unflavored Whey Protein Powder |

## The drawings

Each pack is lit from the left and shaded, and shows the food: in a window, on the carton or in
front of it. A larger size is a larger pack, a pile holds four bars and a display box twelve
(the shape is in `pack_copies.SELF_DRAWN_SHAPES`, or the store would repeat the pile). Every
size fills 55% or more of the product area.

![Each kind: two products at each of its three sizes](../images/snack-gaps-1517.png)

## The check against Open Food Facts

`scripts/off_check.py` on the dump downloaded on 2027-01-01 (4,988,346 products) found nothing in the
288 products of the two build sizes. The kinds were built around its earlier findings: they do not sell
under Crofter's Bakehouse, and each has a storage sentence of its own. Two words that meet in a title
can name a brand too (`Honest` + `Sea Salt`, `On the Go` + `Vegan`), so the plain flavor is Lightly
Salted and no bar is On the Go. A family added to the grocery build can deal these titles other words:
run the check again after one.

`tests/test_snack_gaps_1517.py` holds the leaves, the counts, the facts, the marks, the labels, the
drawings, the budgets, the decoys and the two findings.
