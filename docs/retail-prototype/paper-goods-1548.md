# Books and spiral notebooks in the textured style (gen#1548, slice 1)

**In short:** books and spiral notebooks show their page edges, a lit cover and a shaded spine or coil.

Before gen#1548 a book and a spiral notebook were flat line drawings: one color, an outline and a
gloss line. Each filled half of the product area already, so the shapes, their params and their
place on the sheet stay, and only the way they are drawn changes.

- **A book** (`kit_books.book_cover`) shows its back board and the edges of its pages, a rounded
  spine with two pairs of rules, the shadow the spine throws on the cover, and a sheen across the
  cover. Its emblem (or a Barry Plotter badge) and its title and author bars each throw a shadow.
- **A spiral notebook** (`kit_office.spiral_notebook`) shows its back board and sheets, a crease
  along the bound edge, and a steel coil: each loop passes through a punched hole, is dark on its
  underside and has a glint on its crown. The panel of its ruling throws a shadow.

The light is in `paper_light.py`: three gradients (`LIGHT`), the box that lays one over a part
(`lit`), a panel's shadow (`cast`) and the sheets that show past a cover (`page_edges`). The
gradients are white and black at part strength over the cover's own color, so a red notebook is
painted in the same red as before. The shadow on the ground is `ground_shadow.ellipse`, which the
fill measure does not count.

`tests/test_paper_goods_texture_1548.py` holds both shapes to a highlight, a shadow and half of the
product area at every format and pack they are sold in, read with the sweep that called them flat
(`scripts/picture_fill_1129.py`). It samples the books: one for each genre, layout, motif and cover
color.

The other eight categories of gen#1548 (games, a jigsaw, role play, gift cards, learning toys and
craft kits) are its slices 2 and 3.

![Books and spiral notebooks, before and after](../images/paper-goods-1548.png)
