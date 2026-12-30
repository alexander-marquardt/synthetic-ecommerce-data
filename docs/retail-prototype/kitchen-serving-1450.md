# Home: pitchers, trays, dish racks, drainers and table linen (gen#1450, slice 3, second group)

In a sample of 2,400 US shopper queries, kitchen storage and serving goods were the fourth most
asked-for group of products the catalog did not hold. This cut adds six types under
`Home > Kitchen & Dining`. The group before it is
[car, trailer and motorcycle parts](vehicle-parts-1450.md).

| Type | Spec | Leaf | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Pitcher | `type_specs/pitcher.py` | `Pitchers` | `kit_kitchen_serving.pitcher` | `style` (4) |
| Food Tray | `type_specs/food_tray.py` | `Food Trays` | `food_tray` | `style` (4) |
| Dish Rack | `type_specs/dish_rack.py` | `Dish Racks` | `dish_rack` | `style` (4) |
| Cutlery Drainer | `type_specs/cutlery_drainer.py` | `Cutlery Drainers` | `cutlery_drainer` | `style` (3) |
| Tablecloth | `type_specs/tablecloth.py` | `Tablecloths` | `tablecloth` | `shape` (4) |
| Placemat | `type_specs/placemat.py` | `Placemats` | `placemat` | `shape` (4) |

The brands are the tableware department's own invented ones. The types are not derivable: a style
is the whole drawing, so there is one row for each and no two styles share a picture. The colors
and the row helpers are in `kitchen_serving_rows.py`.

## Sizes and colors

A tablecloth has a SKU per color and `dimensions`, which is a size (`size_axes.AXES`): its smaller
sizes are drawn smaller. A round cloth states its width both ways ("230 x 230 cm"), because a lone
number with a unit is not a text value (gen#497). A placemat has a SKU per color and `pack_size`, one mat or four, and the
picture shows that many. The other four types have one size each.

Each type offers the six main colors (gen#275) across its styles. The glass pitcher is `colorless`:
it is drawn clear, with water and lemon in it.

## Attributes no picture shows

Every type carries `material`. A pitcher carries its capacity, and a food tray, a dish rack and a
cutlery drainer carry `item_width`. Goods that a dishwasher or a washing machine can clean say so.

## Decoys

Each type has two text-match decoys. The class 4 one has a title that uses a query word for
something else ("Red Wine Proof Oval Tablecloth", sold in cream). The class 6 one has a range name
that holds a query word ("Blue Heron Farmhouse Pitcher", also in cream). A decoy takes another brand
than the row it copies, so the two do not share a picture (`tests/test_picture_sharing_1023.py`).

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. A dish rack is drawn with plates in it and a drainer with cutlery, because an empty one is
hard to recognize; the plates and the cutlery keep their own color. Every style fills at least half
of its picture in every size: the tablecloth's smallest size draws at 0.86 / 0.90 = 0.96 of its
largest (`size_ladder.BOTTOMS`).

`tests/test_retail_kitchen_serving_1450.py` holds the leaves, the drawings, the count on each
sheet, the fill, the colors and the decoys.

## Remaining

Slice 3 of gen#1450 still holds 9 groups (ranks 6 to 14 of the issue's list), one pull request
each, and the repeated count over the 2,400 queries.
