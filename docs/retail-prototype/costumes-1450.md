# Gifts: costumes and dress-up (gen#1450, slice 1)

In a sample of 2,400 US shopper queries, costumes were the most asked-for group of products the
catalog did not hold (34 queries). Slice 1 adds three types under `Gifts > Costumes & Dress-Up`.

| Type | Spec | Leaves | Drawn by | Drawn attribute | SKU axis |
|---|---|---|---|---|---|
| Costume | `type_specs/costume.py` | `Costumes > Halloween Costumes`, `Character Costumes`, `Costume Capes` | `kit_costumes.costume` | theme (15) | color x size: S to XL for adults, 4-5 to 8-9 Yrs for kids |
| Costume Mask | `type_specs/costume_mask.py` | `Costume Masks > Character Masks`, `Art Masks` | `kit_costumes.costume_mask` | style (6) | color |
| Costume Accessory | `type_specs/costume_accessory.py` | `Costume Accessories > Novelty Headbands`, `Fake Mustaches` | `kit_costumes.novelty_headband`, `fake_mustache` | style (6 and 4) | color |

Each type offers the six main colors (gen#275) across its styles and is sold by the department's
own invented brands. A theme is a kind of character (a pirate, a wizard), never one from a film or
a book. No style comes with a weapon, in its text or its picture. Wigs are left out, as the
issue's list sets them aside.

The types are not derivable: a theme or style is the whole drawing, so there is one row for each
and no two products of a leaf share a picture. The paths, the colors and the row helpers are in
`costumes_rows.py`.

A word that any row's text uses is withheld from the model names of every department
(`line_grammar.text_words`). The rows here therefore avoid the model words other departments use
("pretend", "plush", "masquerade"), so no existing derived style changes its name.

## Decoys

Each type has two text-match decoys. The class 4 one has a title that names a color its fields do
not hold ("Red Sash Pirate Costume for Adults" in black). The class 6 one has a range name that
holds a color word ("Blue Moon Cat Costume Mask" in white).

## The drawings

A param's value is the lower-cased attribute value of its row, so a picture shows what the record
states. A costume's smallest size is drawn at 0.86 on the size ladder, as the clothing shapes are
(`size_ladder.BOTTOMS`), so every style fills at least half of its picture at every size.

Each is lit and shaded and shows the material its row states
([costume-texture-1550](costume-texture-1550.md), gen#1550).

`tests/test_retail_costumes_1450.py` holds the leaves, the drawings, the fill, the colors, the
sizes and the decoys.

## Remaining

Slice 2 of gen#1450 is [cameras and camera accessories](cameras-1450.md). Slice 3 is the other 11
groups and the repeated query count.
