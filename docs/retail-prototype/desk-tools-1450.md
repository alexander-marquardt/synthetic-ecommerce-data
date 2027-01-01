# Office & school: scissors, punches, erasers, sharpeners, markers, highlighters, cutting mats and magnetic boards (gen#1450, slice 3)

In a sample of 2,400 US shopper queries, highlighters, erasers, markers and other desk tools were
the eighth most asked-for group of products the catalog did not hold (19 queries). This cut adds
eight types to the `Office & School` department, each with a spec of its own and a leaf of its
own. The department's earlier types are on [office-school-969.md](office-school-969.md).

| Type | Spec | Leaf | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Scissors | `type_specs/scissors.py` | `Desk Accessories > Scissors` | `kit_desk_tools.scissors` | `style` (4) |
| Hole Punch | `type_specs/hole_punch.py` | `Desk Accessories > Hole Punches` | `hole_punch` | `style` (4) |
| Eraser | `type_specs/eraser.py` | `Pens & Pencils > Erasers` | `eraser` | `style` (4) |
| Pencil Sharpener | `type_specs/pencil_sharpener.py` | `Pens & Pencils > Pencil Sharpeners` | `pencil_sharpener` | `style` (4) |
| Marker | `type_specs/marker.py` | `Pens & Pencils > Markers` | `marker` | `nib` (4) |
| Highlighter Pen | `type_specs/highlighter_pen.py` | `Pens & Pencils > Highlighters` | `highlighter_pen` | `nib` (4) |
| Cutting Mat | `type_specs/cutting_mat.py` | `Art Supplies > Cutting Mats` | `cutting_mat` | `style` (4) |
| Magnetic Board | `type_specs/magnetic_board.py` | `Boards & Easels > Magnetic Boards` | `magnetic_board` | `surface` (4) |

The type is `Highlighter Pen`, because the beauty department's `Highlighter` is a make-up. The
brands are the department's own invented ones. A style is the whole drawing, so there is one row
for each and no two styles share a picture. The colors and the row helpers are in
`desk_tools_rows.py`, and the orientations in `orientations/desk_tools.py`.

## Packs and colors

Markers are sold in packs of 4, 8 and 20, and highlighters in packs of 4 and 6. Both stand upright
on their hang card (`pack_copies.CARDED`), and the picture shows as many as the pack holds. The
other six types are sold one at a time.

Seven types offer the six main colors (gen#275). A highlighter's color is its fluorescent ink
(yellow, green, blue, pink, orange and purple), so `Highlighter Pen` is in
`main_colors.EXCEPTIONS`.

## Attributes no picture shows

Scissors carry `material` and `blade_length` (in cm, the unit a kitchen knife's blade length
has, so the key holds one unit class), a hole punch `material` and `sheet_capacity`, an
eraser `material`, a sharpener `power`, a marker `ink`, and a cutting mat `material` and
`dimensions`. A magnetic board carries `dimensions`.

`power` is a facet shared with lamps, night lights, fans and toothbrushes, so a sharpener uses
their words: `Plug-In` for the electric one and `Manual` for the rest.

## Decoys

Each type has two text-match decoys. The class 4 one has a title that uses a query word for
something else ("Paper Pattern Fabric Scissors"). The class 6 one has a range name that holds a
query word ("Green Valley Office Scissors", sold in grey). A decoy takes another brand than the
row it copies, so the two do not share a picture (`tests/test_picture_sharing_1023.py`).

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. Every style fills at least half of its picture in every pack, so `kit_desk_tools` is in
`NO_REDRAW` of `scripts/redraw_order_1129.py`.

`tests/test_retail_desk_tools_1450.py` holds the leaves, the drawings, the count on each picture,
the fill, the colors and the decoys; `scripts/mutation_rows_desk_tools_1450.py` holds its
mutation rows.

## Remaining

Slice 3 of gen#1450 still holds the groups of ranks 7 and 9 to 14 of the issue's list, one pull
request each, and the repeated count over the 2,400 queries. Computer parts and storage (rank 6)
is in its own pull request.
