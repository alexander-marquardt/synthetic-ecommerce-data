# Office & School: paints, clays, beads and craft supplies (gen#1450, slice 3, rank 9)

In a sample of 2,400 US shopper queries, paints, clays, beads and other craft supplies were the
ninth most asked-for group of products the catalog did not hold (18 of the queries). This cut adds
six types under `Office & School`: four under `Art Supplies`, beside the colored pencils
([office-school-969.md](office-school-969.md)), and two under `Sewing & Knitting`, beside the
embroidery kits ([sewing-knitting-1118.md](sewing-knitting-1118.md)).

| Type | Spec | Leaf | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Acrylic Paint | `type_specs/acrylic_paint.py` | `Art Supplies > Acrylic Paints` | `kit_craft_supplies.acrylic_paint` | `container` (3) |
| Modeling Clay | `type_specs/modeling_clay.py` | `Art Supplies > Modeling Clay` | `modeling_clay` | `clay_type` (3) |
| Craft Beads | `type_specs/craft_beads.py` | `Art Supplies > Craft Beads` | `craft_beads` | `bead_type` (4) |
| Craft Foam | `type_specs/craft_foam.py` | `Art Supplies > Craft Foam` | `craft_foam` | `form` (4) |
| Sewing Kit | `type_specs/sewing_kit.py` | `Sewing & Knitting > Sewing Kits` | `sewing_kit` | `style` (3) |
| Iron-On Patch | `type_specs/iron_on_patch.py` | `Sewing & Knitting > Iron-On Patches` | `iron_on_patch` | `design` (4) |

Cross stitch patterns, also in the group, get no type: the cross stitch embroidery kits
(`type_specs/embroidery_kit.py`) already come with a printed chart. The bead kits for children
stay in Toys (`Arts and Crafts Kit`).

The types are not derivable: a drawn value is the whole drawing, so there is one row for each and
no two rows share a picture. The colors, the brands and the row helper are in
`craft_supplies_rows.py`. A row has a SKU per color, sold singly.

## Colors and attributes

Each type offers the six main colors (gen#275) across its rows. Some rows also come in colors of
their own: natural wooden beads and a natural woven basket, pink beads and patches, orange and
grey air dry clay, grey denim patches.

The attributes no picture shows: a paint's `volume` (in milliliters) and `finish`, a clay's
`weight`, and the `material` of the beads, the foam, the sewing kits and the patches. A bag of
beads states how many beads it holds (`bead_count`), a pack of foam and a sewing kit how many pieces
(`piece_count`), and a patch its `item_width`.

## Decoys

Each type has two text-match decoys. The class 4 one has a title that uses a query word for
something else ("Black Tray Non-Drying Oil-Based Modeling Clay", sold in yellow). The class 6 one
has a range name that holds a query word ("Gold Coast Round Wooden Craft Beads", sold in blue). A
decoy takes another brand than the row it copies.

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. The product takes the record's color. The labels, the caps, the thread on the spools and
the scissors in a sewing kit keep their own colors, so the color on sale is the one that changes.
Beads are drawn in a clear tray, rows offset by half a step. Every row and every decoy fills at
least half of its picture in every color, so the kit is in `NO_REDRAW` of
`scripts/redraw_order_1129.py`.

`tests/test_retail_craft_supplies_1450.py` holds the leaves, the drawings, the colors, the decoys
and the fill. `scripts/mutation_rows_craft_supplies_1450.py` plants a defect in each.

## Remaining

The other groups of slice 3 of gen#1450, one pull request each, and the repeated count over the
2,400 queries.
