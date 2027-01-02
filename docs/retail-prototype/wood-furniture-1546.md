# Chests of drawers and drinks cabinets drawn as timber (gen#1546)

**In short:** chests of drawers and drinks cabinets are drawn as lit, grained timber.

Before gen#1546 a chest of drawers and a drinks cabinet were flat outlines in one color. Both are
now drawn as wood in the record's finish by `wood_finish`: grain, rounded edges, light from the
left and a shadow on the floor.

- **The finish keeps its color.** The body, the top and every front are painted in the record's
  color. Light and shade are washes over it, and the grain is a line in a darker shade of it, or a
  lighter one on a finish too dark to show a shade (Black, Dark Brown).
- **Every front is its own board** (`wood_finish.panel`): a drawer's grain runs across it and a
  door's runs up it, each laid out by the front's place, so no two fronts of a piece match and
  the same piece always draws the same way.
- **Chest of Drawers** (`kit_furniture.chest_of_drawers`): exactly the stated count of drawers, a
  metal bar handle on each, its top and right side showing (`CHESTS`, `CHEST_DEPTH`), on feet.
- **Drinks Cabinet** (`kit_storage_furniture.bar_cabinet`): eight labelled bottles under hung wine
  glasses in a shaded bay, over the stated count of recessed doors, on a plinth (`BAR`).

Share of the product area, `house_styles.TURN_AREA`, by `picture_fill_1129.measure`, over every
SKU of the built templates:

| type | SKUs | before | now |
|---|---|---|---|
| Chest of Drawers, tall | 651 | 40% | 63% |
| Chest of Drawers, wide | 7 | 56% | 69% |
| Drinks Cabinet | 193 | 52% | 68% |

`tests/test_wood_furniture_1546.py` holds every SKU of both types to half of the product area, a
highlight, a shadow and the textured reading, and pins the grain, the counts and the colors.

Two drinks cabinets and four chests before (top) and after (bottom):

![Two drinks cabinets and four chests of drawers, before and after](../images/wood-furniture-1546.png)
