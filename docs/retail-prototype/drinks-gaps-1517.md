# Water, iced tea, energy drinks, kombucha and flavored milk (gen#1517, slice 2)

**In short:** Bottled water, iced tea, energy drinks, kombucha and flavored milk, the next group (#1517).

The second group of the gaps against Open Food Facts (OFF).
[lunch-gaps-1517.md](lunch-gaps-1517.md) says how a gap is found, how many products it gets, how
decoys are planted and what the check against OFF reads.

| Kind | Products | Leaf | Sizes | Drawn by |
|---|---|---|---|---|
| Bottled Water | 41 | `Drinks > Water` | 500ml, 1L, 1.5L | `kit_cold_drinks.still_water` |
| Iced Tea | 24 | `Drinks > Tea > Iced Tea` | 500ml, 1L, 1.5L | `kit_cold_drinks.iced_tea` |
| Energy Drink | 24 | `Drinks > Energy Drinks` | 250ml, 355ml, 500ml | `kit_cold_drinks.slim_can` |
| Kombucha | 24 | `Drinks > Kombucha` | 330ml, 500ml, 750ml | `kit_cold_drinks.kombucha` |
| Flavored Milk | 24 | `Drinks > Flavored Milk` | 330ml, 500ml, 1L | `kit_cold_drinks.flavored_milk` |

`grocery_cold_drink_families.py` holds the families, their recipes, and their intro and storage
sentences. Water has 10 flavors, the others 8 each. Every SKU states its flavor, pack size and
ingredients, and flavored milk its milk allergen. Each list has at least five entries, as every
food SKU's does: plain water names its minerals. The counts are outside every budget's total, so no
other family's products move.

## The text-match decoys

| Query | Range | What the product is |
|---|---|---|
| `sparkling water` | Sparkling Brook | Still Spring Water |
| `lemon water` | Lemon Hollow | Raspberry Sparkling Water |
| `peach iced tea` | Peach Orchard | Lemon Iced Tea |
| `mint iced tea` | Mint Terrace | Raspberry Iced Tea |
| `cherry energy drink` | Cherry Circuit | Original Energy Drink |
| `mango energy drink` | Mango Sprint | Citrus Energy Drink |
| `ginger kombucha` | Ginger Yard | Raspberry Kombucha |
| `apple kombucha` | Apple Loft | Hibiscus Kombucha |
| `chocolate milk` | Chocolate Corner | Strawberry Milk |
| `banana milk` | Banana Bay | Vanilla Milk |

## The drawings

Each picture is shaded and glossed: the bottle or can beside a glass of the drink in its flavor's
own color, with what flavors it at the glass's foot. Each size has its own drawing.

## The check against Open Food Facts

`scripts/off_check.py` on the dump of 2026-12-30 first found two things. "Vine & Valley", the
former brand of the store's soft drinks, is a brand in OFF, so these kinds are sold by Freshfold and
Pantry Mill, and by Brindlemere Drinks in the 50K build. The soft drinks now sell under
"Verrow & Vale" (#1566). The stock sentence "Store in a cool, dry place." stands in OFF,
so the three kinds kept in a cupboard have storage sentences of their own. The check then found nothing
in the 274 products of the two build sizes.

`tests/test_drinks_gaps_1517.py` holds the leaves, the counts, the facts, the drawings, the budgets,
the decoys and the two findings.
