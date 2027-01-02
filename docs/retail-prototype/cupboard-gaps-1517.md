# Syrup, noodles, baking decorations, creamer, barbecue sauce, ready-made pastry, olives and filled pasta (gen#1517, slice 4)

The cupboard half of the last group of the gaps against Open Food Facts (OFF).
[lunch-gaps-1517.md](lunch-gaps-1517.md) says how a gap is found, how many products it gets, how
decoys are planted and what the check against OFF reads.

| Kind | Products | Leaf | Sizes | Drawn by |
|---|---|---|---|---|
| Syrup | 24 | `Food Cupboard > Syrups` | 250ml, 500ml, 750ml | `kit_cupboard.syrup_bottle` |
| Noodles | 24 | `Food Cupboard > Noodles` | 200g, 300g, 400g | `kit_cupboard.noodle_pack` |
| Baking Decorations | 24 | `Food Cupboard > Baking Decorations` | 60g, 120g, 180g | `kit_cupboard.sprinkle_jar` |
| Creamer | 24 | `Dairy & Alternatives > Creamer` | 250ml, 500ml, 750ml | `kit_cupboard.creamer_bottle` |
| Barbecue Sauce | 24 | `Food Cupboard > Sauces & Condiments > Barbecue Sauce` | 250ml, 500ml, 750ml | `kit_cupboard.barbecue_bottle` |
| Ready-Made Pastry | 24 | `Chilled > Ready-Made Pastry` | 320g, 375g, 500g | `kit_cupboard_chilled.pastry_roll` |
| Olives | 24 | `Food Cupboard > Olives` | 160g, 340g, 550g | `kit_cupboard.olive_jar` |
| Filled Pasta | 24 | `Chilled > Filled Pasta` | 250g, 300g, 600g | `kit_cupboard_chilled.filled_pasta_tray` |

`grocery_cupboard_families.py` holds the families, their recipes, the words their packs print, and
their intro and storage sentences. Each kind has 8 flavors. Every SKU states its flavor, pack size,
allergens and ingredients. The counts are outside every budget's total, so no other family's
products move.

A dietary mark agrees with the ingredients. Mini marshmallows list gelatine, so they are marked
neither vegan nor vegetarian; egg noodles are not vegan; butternut squash and sage ravioli, made
without egg or milk, is. A pack prints its flavor and its product, in up to three rows ("Vanilla
Creamer", "Maple Barbecue Sauce", "Gluten Free Puff Pastry"), set at the size that fits the label
(`label_panel`).

## The text-match decoys

| Query | Range | What the product is |
|---|---|---|
| `maple syrup` | Maple Landing | Chocolate Syrup |
| `agave syrup` | Agave Steps | Salted Caramel Syrup |
| `rice noodles` | Rice Harbor | Udon Noodles |
| `soba noodles` | Soba Lantern | Medium Egg Noodles |
| `pastel sprinkles` | Pastel Landing | Rainbow Sprinkles |
| `rainbow sprinkles` | Rainbow Ridge | Chocolate Sprinkles |
| `mocha creamer` | Mocha Veranda | Oat Creamer |
| `hazelnut creamer` | Hazelnut Hollow | Coconut Creamer |
| `mustard barbecue sauce` | Mustard Thicket | Original Barbecue Sauce |
| `hickory barbecue sauce` | Hickory Yard | Hot Chipotle Barbecue Sauce |
| `filo pastry` | Filo Yard | Shortcrust Pastry |
| `wholemeal pastry` | Wholemeal Court | Puff Pastry |
| `kalamata olives` | Kalamata Gate | Pitted Green Olives |
| `pimento olives` | Pimento Terrace | Pitted Black Olives |
| `squash ravioli` | Squash Manor | Four Cheese Ravioli |
| `spinach tortellini` | Spinach Steps | Beef Ragu Tortellini |

A range word belongs to one brand in the catalogue, so a decoy uses no word another kind's range holds.

## The drawings

Each picture is shaded and glossed and shows the food in its flavor: pancakes under the syrup, a
bowl of the noodles, a cupcake topped from the jar, a coffee swirled with the creamer, ribs glazed
with the sauce, the pastry run out from its roll, a dish of the olives, the pasta in its tray.
`kit_cupboard.LOOKS` holds what each flavor shows. A larger pack is taller, or a thicker roll. The
pictures stand level, since a stack of pancakes or a full cup would not stay put on a slant.

| Kind | Fill, smallest to largest pack |
|---|---|
| Syrup | 52%, 57%, 63% |
| Noodles | 60%, 66%, 72% |
| Baking Decorations | 59%, 63%, 66% |
| Creamer | 51%, 57%, 62% |
| Barbecue Sauce | 53%, 59%, 65% |
| Ready-Made Pastry | 65%, 70%, 76% |
| Olives | 55%, 60%, 63% |
| Filled Pasta | 61%, 69%, 79% |

![Six products of each of the eight kinds](../images/cupboard-gaps-1517.png)

## The check against Open Food Facts

`scripts/off_check.py` on the OFF dump of 2026-12-28 first found one thing: "Homestyle Bake", a brand
there, in a title that ran the lead word "Homestyle" into the range words "Bake Day". A later run,
after a change of style words, found "Finest Bakery" the same way. These kinds use neither. The
check on the merge with the snack half found nothing in the 384 products of the two build sizes. The
five kinds kept in a cupboard have storage sentences of their own, as the drinks do.

`tests/test_cupboard_gaps_1517.py` holds the leaves, the counts, the facts, the dietary marks, the
pack labels, the drawings, the budgets, the decoys and the findings.
