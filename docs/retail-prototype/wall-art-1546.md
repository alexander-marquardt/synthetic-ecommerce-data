# Wall art drawn as a painted canvas (gen#1546)

**In short:** wall art, a painted canvas with a shadow on the wall, fills its picture.

Before gen#1546 wall art was flat shapes with an ink outline. It is now drawn as a picture on a
wall by `kit_decor_pieces.wall_art`, from the parts in `kit_wall_art`.

- **The ground keeps the record's color.** The brush marks, the weave and the light are thin
  washes over it, so Black reads black and White reads white.
- **The canvas is woven** (`kit_wall_art.surface`): threads across and down each panel, over the
  paint, with light falling from the upper left.
- **The subject is paint** (`kit_wall_art.subject`): each shape has the marks of its brush, a lit
  side and a small shadow on the canvas. The four subjects keep their colors.
- **The edge is lit.** A canvas shows its right side and underside, turned from the light. A thin or
  wide frame is a mitred moulding, its top and left lit, that shades the mat or picture inside it.
- **The wall takes a shadow** (`class="wall-shadow"`), down and to the right. It is not the floor
  shadow (`class="ground"`), which `ground_shadow` lays flat under a standing product.

The panel count, subject and frame params are unchanged. All 658 SKUs of the built templates now
read as textured (none did before). Each fills 69% of the product area, `house_styles.TURN_AREA`,
not counting the wall shadow; it was 67%.

`tests/test_wall_art_1546.py` holds every SKU, and every panel count, subject and frame, to half of
the product area, a highlight, a shadow and the textured reading.

Six products before (top) and after (bottom):

![Six canvases in blue, natural, black, white, pink and grey, before and after](../images/wall-art-1546.png)
