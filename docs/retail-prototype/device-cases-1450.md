# Electronics: device cases, stands and ring holders (gen#1450, slice 3, fourth group)

In a sample of 2,400 US shopper queries, tablet, earbud and other device cases and stands were the
seventh most asked-for group of products the catalog did not hold (20 queries). This cut adds six
types to the Electronics department's accessories. The groups before it are
[kitchen storage and serving](kitchen-serving-1450.md) and computer parts and storage.

| Type | Spec | Leaf | Drawn by | Drawn attribute |
|---|---|---|---|---|
| Tablet Case | `type_specs/tablet_case.py` | `Tablet Cases` | `kit_device_cases.tablet_case` | `tablet_case_style` (4) |
| Earbud Case | `type_specs/earbud_case.py` | `Earbud Cases` | `earbud_case` | `earbud_case_style` (3) |
| Smartwatch Case | `type_specs/smartwatch_case.py` | `Smartwatch Cases` | `watch_case` | `watch_case_style` (3) |
| Phone Stand | `type_specs/phone_stand.py` | `Phone Stands` | `phone_stand` | `phone_stand_style` (3) |
| Smartwatch Stand | `type_specs/smartwatch_stand.py` | `Smartwatch Stands` | `watch_stand` | `watch_stand_style` (3) |
| Phone Ring Holder | `type_specs/phone_ring_holder.py` | `Phone Ring Holders` | `ring_holder` | `ring_style` (3) |

A case for a phone was already in the catalog (`Phone Cases`), so this cut adds none. With the
three new case leaves, four siblings share one head noun, so all four nest under
`Electronics > Accessories > Cases` (`tree_guard`, gen#283): the phone cases' path gains that
level, and their leaf keeps its name. The stand and ring holder leaves sit under
`Electronics > Accessories`, beside the screen protectors.
The brands are the Electronics department's own invented ones (`electronics_rows.py`). The types
are not derivable: a style is the whole drawing, so there is one row for each and no two styles
share a picture. The paths, the colors and the row helpers are in `device_cases_rows.py`.

## Colors and fit

Each type has a SKU per color, and across its styles it offers the six main colors (gen#275).

A case is made for one device. Its `compatible_with` attribute names that device, one the
catalog sells (a tablet, a pair of earbuds or a square smartwatch), and its title ends with
"for" and that name. A stand and a ring holder take any phone or watch, so they name none.

## Attributes no picture shows

Every type carries `material` ("Faux Leather", "Silicone", "Zinc Alloy", "Aluminum").

## Decoys

Each type has two text-match decoys. The class 4 one has a title that uses a query word for
something else ("Red Trim Folio Tablet Case for GrapePad", sold in black). The class 6 one has a
range name that holds a query word ("Bluebell Rugged Tablet Case for Halvern Tab 10", sold in
green). A decoy takes another brand than the row it copies, so the two do not share a picture
(`tests/test_picture_sharing_1023.py`).

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. The product takes the record's color. The phone, the watch, its screen and its strap keep
their own colors, so the picture shows which part is for sale. Every style and every decoy fills at
least half of its picture.

`tests/test_retail_device_cases_1450.py` holds the leaves, the drawings, the colors, the fit, the
fill and the decoys; `scripts/mutation_rows_device_cases_1450.py` plants one defect per property.

## Remaining

Slice 3 of gen#1450 still holds 7 groups (ranks 8 to 14 of the issue's list), one pull request
each, and the repeated count over the 2,400 queries.
