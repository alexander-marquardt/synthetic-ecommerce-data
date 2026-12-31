# Gloves in each retail section and in the garden (gen#1521, slice 1)

Gloves were one Womens leaf (`Womens > Accessories > Gloves`, 11 products), the golf gloves and
the baseball gloves: no men's or kids' gloves, no winter gloves, no gardening gloves. A real
retailer lists a glove in a retail section and, when it fits, in a trade section as well. The one
`Gloves` type (`type_specs/gloves.py`) now has rows in four sections:

| Section | New styles | SKUs | Kinds |
| --- | --- | --- | --- |
| Mens > Accessories > Gloves | 4 | 80 | insulated, knitted and leather winter gloves, touchscreen |
| Kids > Accessories > Gloves | 4 | 72 | winter mittens, insulated winter gloves, knitted, touchscreen |
| Garden > Garden tools > Gardening gloves | 5 | 104 | coated (latex, bamboo, thermal), leather, leather gauntlet |

A kids' pair is sized S to L, an adult pair S to XL (`glove_size_letter`). The Mens pairs state
`audience` Mens; the Kids and Garden pairs are Unisex, as the Womens pairs are.

**Garden tools, not Garden.** The issue asked for `Garden > Gardening gloves`. A retail path has
at least three levels (`real_classes.MIN_PATH_DEPTH`), so the section sits beside the hand tools,
at `Garden > Garden tools > Gardening gloves`.

**Cross-listed.** A leather gardening glove (the `Leather` and `Gauntlet` styles of the garden
section) is a work glove too. It stays one document and also carries
`Workshop & safety > Safety > Hand protection > Work gloves` in `category_paths`, the Garden path
first (`multi_path.py`, the mechanism of the mugs, gen#602). The prism projection's
`category_path_joined` holds both paths, so a filter on either finds it. Every other glove keeps
its one path, the golf and baseball gloves among them.

**Pictures.** Three new kinds of the gloves drawing, in the same textured line style as the
knitted pairs: `Insulated` (quilted rows and a cinched cuff with a toggle), `Coated` (a knit back
dipped at the fingers and thumb, the dip stippled) and `Gauntlet` (a leather glove with a long
flared cuff, stitched and grained).

**The industrial gloves.** Slice 2 added the `Work gloves` and `Insulated work gloves` types beside
the cut-resistant ones. The insulated ones are also filed under the Mens gloves, and the
latex-coated cut-resistant ones under the gardening gloves:
[work-gloves-1521](../industrial-types/work-gloves-1521.md).

**Later slice.** The load with its recorded searches.

`tests/test_retail_gloves_sections_1521.py` pins it.
