# Soups, dips and sandwiches: the largest gaps against Open Food Facts (gen#1517, slice 1)

**In short:** Soups, dips and sandwiches, the three largest gaps against Open Food Facts (#1517).

The maintainer, 2026-12-29: "do a scan of the open food facts inventory ... use those for
inspiration and ideas of groceries that we might be missing ... not using real names". Open Food
Facts (OFF) says which kinds a supermarket sells and how common each is. Nothing else of it is here:
the names, recipes, descriptions and pictures are our own.

## How a gap is found

The OFF dump of 2026-12-30 was counted by category over the products sold in the UK, the US,
Ireland, Canada, Australia and New Zealand. A kind is a gap when it has at least 1,000 OFF products
and fewer than 5 of ours. The list of 29 kinds and the design are on gen#1517.

A gap gets 5 products per 1,000 OFF products, and at least 24, which is one results page.

| Kind | OFF products | Ours before | Ours now | Leaf | Drawn by |
|---|---|---|---|---|---|
| Soup | 8,999 | 3 (tinned) | 45 | `Chilled > Soups` | `kit_lunch.soup_pot` |
| Dip | 8,878 | 1 | 44 | `Chilled > Dips` | `kit_lunch.dip_tub` |
| Sandwich | 8,466 | 0 | 42 | `Chilled > Sandwiches` | `kit_lunch.sandwich_pack` |

## The families

`grocery_lunch_families.py` holds the three families, their recipes and their intro sentences. Each
has 12 flavors and two pack sizes, and sells under the ready-meal brands. A product carries its
flavor, pack size, dietary labels, allergens and ingredients, as a ready meal does.

A family states its product count in `Family.styles`. Such a family is outside every budget's total
(`grocery.budgets`) and is built last on the depth stream, so adding one moves no other family's
products. A build under `grocery.TARGET` SKUs holds a share of the count.

## The text-match decoys

`Family.decoys` names each kind's decoys. A decoy's range name holds a word of the query, and its
flavor, ingredients and allergens do not, so text search ranks it and a filter on the true fields
drops it. The title leads with the brand, so the range does not read as
one. Decoys are part of a kind's product count.

| Query | Range | What the product is |
|---|---|---|
| `chicken soup` | Chicken Lane | Tomato & Basil Soup |
| `mushroom soup` | Mushroom Row | Carrot & Ginger Soup |
| `avocado dip` | Avocado Grove | Hummus |
| `cheese dip` | Cheese Meadow | Tomato Salsa |
| `tuna sandwich` | Tuna Quay | Cheese & Pickle Sandwich |
| `salmon sandwich` | Salmon Wharf | Mozzarella & Tomato Sandwich |

## The drawings

Each picture is shaded and glossed and shows the food: a bowl of the soup in front of its pot, the
dip swirled in an open tub, the cut faces of the sandwich in its pack. The larger pack has its own
drawing: a taller pot, a deeper tub, a third wedge.

## The check against Open Food Facts

`scripts/off_check.py DUMP.csv.gz --types Soup Dip Sandwich` reads the OFF dump, which is downloaded
by hand and never committed. It fails on a product whose brand is an OFF brand, a title that holds
one, or a description sentence that stands in OFF. Shoppers type the OFF brands, so product words are
among them ("Smoked Salmon", once). A phrase in a title counts as a brand only when at least as many
products carry it as their brand as hold it in another brand's name.

`scripts/off_check.py DUMP.csv.gz --brands` checks the brands alone, over every grocery product type,
and prints each brand OFF holds once. Upper case, spaces and "&" do not count in the comparison. On
2026-12-30 it checked the 49 brands of the two build sizes, and OFF held two: "Vine & Valley" (since
renamed "Verrow & Vale", #1569), and "Cotton" on two records of cotton swabs and cotton balls.
"Cotton" is our invented plant milk, named after a material on purpose (#1380), so it stays, and the
check exits 1 on it.

On 2026-12-30 it checked the 262 products of the two build sizes and found nothing.

On the older drinks it found that "Vine & Valley" is an OFF brand. Those products now sell under
"Verrow & Vale", which the dump does not hold, and `real_brands.KNOWN_REAL` refuses the old name in
a brand, a title or a description (`tests/test_invented_drinks_brand_1566.py`, #1566).

`tests/test_lunch_gaps_1517.py` holds the leaves, the counts, the facts, the drawings, the budgets
and the check.
