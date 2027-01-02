# Learning toys and craft kits in the textured style (gen#1548, slice 3)

**In short:** learning toys and craft kits fill their picture.

Before gen#1548 a learning toy and a craft kit were flat line drawings, and four of their kinds
filled under half of the product area: the counting abacus, the activity cube, the knitting kit and
the painting kit at its smallest. Their params and what each picture says about its product stay;
the way they are drawn changes.

- **A learning toy** (`kit_learning_toys.py`) is in the product's color and prints its theme on a
  plate on the toy, not over it. An activity cube has a clock, gears and a bead slide on its front,
  beads on its side and a bead maze on top. A shape sorter has holes in its front, side and lid, and
  its blocks stand before it. A learning tablet has a handle, a lit screen and raised letter keys. A
  counting abacus has ten beads on each rod, some counted off to the left.
- **A craft tub** (`kit_craft_kits.craft_tub`) is an open box. Its lid shows the theme and a finished
  make (a necklace, a mosaic, a gem picture or a caterpillar), and the beads, tiles, gems or pom-poms
  lie heaped in its four trays. A kit's piece counts still share one picture, which prints no count.
- **A craft kit** (`kit_craft_kits.py`) still draws each piece its record counts: a paint tin with
  its mixing lid, a tray of bead tubs, slime tubs and glitter pots, a knitting booklet with yarn and
  needles, or a tin of pencils with a coloring book.

`kit_toys_learning.py` and `kit_toys_craft.py` still register the shapes, and the second reads a
kit's counts. The light is `kit_toy_light.py`'s ([games-1548](games-1548.md)).

| Kind | Fill before | Fill now |
| --- | --- | --- |
| Learning Toy, activity cube | 40% | 73% |
| Learning Toy, counting abacus | 33% | 66% |
| Learning Toy, learning tablet | 66% | 84% |
| Learning Toy, shape sorter | 50% | 82% |
| Craft tub, bead | 74% | 94% |
| Craft tub, gem art | 74% | 94% |
| Craft tub, mosaic | 74% | 94% |
| Craft tub, pom-pom | 74% | 94% |
| Craft kit, bead | 56% | 68% |
| Craft kit, coloring | 75% | 88% |
| Craft kit, knitting | 48% | 74% |
| Craft kit, painting | 48% to 60% | 79% |
| Craft kit, slime | 58% | 80% |

The fill is measured on the plain sheet, over every SKU of the built templates.
`tests/test_learning_craft_texture_1548.py` holds each of those SKUs to a highlight, a shadow and
half of the product area.

![Learning toys, craft tubs and craft kits, before (top of each pair) and after (bottom)](../images/learning-crafts-1548.png)
