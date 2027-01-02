# Eggs, cream, pastries, bagels, flatbreads, prepared salads and burgers (gen#1517, slice 3)

The third group of the gaps against Open Food Facts (OFF).
[lunch-gaps-1517.md](lunch-gaps-1517.md) says how a gap is found, how many products it gets, how
decoys are planted and what the check against OFF reads.

| Kind | Products | Leaf | Sizes | Drawn by |
|---|---|---|---|---|
| Eggs | 24 | `Dairy & Alternatives > Eggs` | 6, 10 and 12 pack | `kit_bakery_chilled.egg_carton` |
| Cream | 24 | `Dairy & Alternatives > Cream` | 150ml, 300ml, 600ml | `kit_bakery_chilled.cream_pot` |
| Pastries | 24 | `Bakery > Pastries` | 2, 4 and 6 pack | `kit_bakery_chilled.pastry_tray` |
| Bagels | 24 | `Bakery > Bagels` | 2, 4 and 6 pack | `kit_bakery_chilled.bagel_bag` |
| Flatbreads | 24 | `Bakery > Flatbreads` | 2, 4 and 6 pack | `kit_bakery_chilled.flatbread_pack` |
| Prepared Salad | 24 | `Chilled > Prepared Salads` | 200g, 400g, 600g | `kit_bakery_chilled.salad_bowl` |
| Burgers | 24 | `Chilled > Burgers` | 2, 4 and 6 x 114g | `kit_bakery_chilled.burger_pack` |

`grocery_bakery_chilled_families.py` holds the families, their recipes, and their intro and storage
sentences. Pastries have 10 flavors, the others 8 each. Every SKU states its flavor, pack size,
allergens and ingredients, except that whole eggs carry no ingredients list, as fresh produce does
not. The counts are outside every budget's total, so no other family's products move.

## The text-match decoys

| Query | Range | What the product is |
|---|---|---|
| `duck eggs` | Duck Pond | Large Free Range Eggs |
| `quail eggs` | Quail Hollow | Large White Eggs |
| `sour cream` | Sour Cherry | Single Cream |
| `vanilla cream` | Vanilla Orchid | Double Cream |
| `almond pastries` | Almond Grove | Apple Turnovers |
| `raspberry pastries` | Raspberry Row | Cinnamon Swirls |
| `onion bagels` | Onion Yard | Plain Bagels |
| `blueberry bagels` | Blueberry Hill | Sesame Bagels |
| `garlic flatbreads` | Garlic Acre | White Pitta Breads |
| `seeded flatbreads` | Seeded Field | Plain Naan Breads |
| `chicken salad` | Chicken Lane | Three Bean Salad |
| `potato salad` | Potato Field | Tomato & Basil Pasta Salad |
| `chicken burgers` | Chicken Coop | Beef Burgers |
| `lamb burgers` | Lamb Hill | Spicy Bean Burgers |

## The drawings

Each picture is shaded and glossed and shows the food. A count pack shows as many pieces as it
holds, and a larger pot or bowl is taller. `kit_bakery_chilled.LOOKS` holds what each flavor shows.

Each size fills at least half of its picture.

The five kinds sold by count draw their own pieces, so `pack_copies` lays out no copies of them (they
are in its `SELF_DRAWN_SHAPES`): one box of 12 eggs, not twelve boxes of 12.
`tests/test_pack_own_count_1517.py` holds this for every shape the store sells in a pack: a drawing
that changes with the count it is told is never laid out again.

![Before and after: a pack shows its count once](../images/pack-own-count-1517.png)

## The check against Open Food Facts

`scripts/off_check.py` on the dump of 2026-12-30 first found four things. "Crofter's" is a brand in
OFF, so the bakery kinds are sold by Hearth & Table, Pantry Mill and Wheatsheaf Lane, and by Dunnock
Bakehouse too in the 50K build. The range words "Dairy Fresh" and "Bakery Style" (after a house brand
that ends in "Finest") read as brands there, so these kinds use others. The traces sentence that names
both tree nuts and soy stands in OFF, so a bakery line names one of them. The three kinds kept in a
cupboard have storage sentences of their own, as the drinks do.

`tests/test_bakery_chilled_gaps_1517.py` holds the leaves, the counts, the facts, the drawings, the
budgets, the decoys and the findings.
