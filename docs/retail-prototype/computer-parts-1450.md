# Electronics: drives, graphics cards, boards and mouse pads (gen#1450, slice 3, third group)

In a sample of 2,400 US shopper queries, computer parts and storage were the sixth most
asked-for group of products the catalog did not hold (21 queries). This cut adds seven types to
the Electronics department. The group before it is
[kitchen storage and serving](kitchen-serving-1450.md).

| Type | Spec | Leaf | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Hard Drive | `type_specs/hard_drive.py` | `External Hard Drives`, `Internal Hard Drives` | `kit_computer_parts.hard_drive` | `drive_style` (5) |
| Solid State Drive | `type_specs/solid_state_drive.py` | `Solid State Drives` | `solid_state_drive` | `ssd_style` (3) |
| USB Flash Drive | `type_specs/usb_flash_drive.py` | `USB Flash Drives` | `flash_drive` | `flash_style` (4) |
| Disc Drive | `type_specs/disc_drive.py` | `Disc Drives` | `disc_drive` | `disc_drive_style` (3) |
| Graphics Card | `type_specs/graphics_card.py` | `Graphics Cards`, `Graphics Cards > External Graphics Cards` | `graphics_card` | `card_style` (5) |
| Single-Board Computer | `type_specs/single_board_computer.py` | `Single-Board Computers` | `single_board` | `board_style` (4) |
| Mouse Pad | `type_specs/mouse_pad.py` | `Mouse Pads` | `mouse_pad` | `pad_style` (4) |

The four drives sit under `Electronics > Storage Drives`, the cards and boards under
`Electronics > Computers` beside the laptops, and the mouse pad under `Electronics > Accessories`
beside the mice. The brands are the Electronics department's own invented ones
(`electronics_rows.py`). The types are not derivable: a style is the whole drawing, so there is one
row for each and no two styles share a picture. The paths, the colors and the row helpers are in
`computer_parts_rows.py`.

## Sizes and colors

A hard drive, a solid state drive and a USB flash drive have a SKU per color and per capacity,
`storage_gb`, each capacity a few dollars dearer. A capacity is not drawn: the picture of a 1 TB
drive and a 5 TB drive of one style is the same.

The five types a shopper picks by color offer the six main colors (gen#275) across their styles.
A drive that goes inside a computer (a 3.5-inch or 2.5-inch hard drive, an M.2 or SATA solid
state drive, an internal disc drive), every graphics card and every single-board computer is
`colorless`: it comes in the one finish it is made in, and its SKU states no color.

## Attributes no picture shows

The drives, the cards and the boards carry `connection` ("USB 3.2", "SATA III", "PCIe 4.0",
"Thunderbolt 4"). A USB flash drive carries `connector`, a disc drive `disc_format`, a graphics
card `video_memory` and a mouse pad `surface`.

## Decoys

Each type has two text-match decoys. The class 4 one has a title that uses a query word for
something else ("Red Cable Portable External Hard Drive", sold in black). The class 6 one has a
range name that holds a query word ("Bluebell Desktop External Hard Drive", sold in white). A decoy
takes another brand than the row it copies, so the two do not share a picture
(`tests/test_picture_sharing_1023.py`).

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. Every style and every decoy fills at least half of its picture in every capacity.

`tests/test_retail_computer_parts_1450.py` holds the leaves, the drawings, the colors, the fill
and the decoys; `scripts/mutation_rows_computer_parts_1450.py` plants one defect per property.

## Remaining

Slice 3 of gen#1450 still holds 8 groups (ranks 7 to 14 of the issue's list), one pull request
each, and the repeated count over the 2,400 queries.
