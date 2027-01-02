# Toilet paper drawn as a soft roll (gen#1547, slice 1)

**In short:** toilet paper is a soft embossed or quilted roll, its last sheet loose.

Before gen#1547 `kit_paper.toilet_roll` was white line art: one solid white over 95% of the
figure, a gloss line and no shadow. It is now lit from the left by three gradients (round the
body, over the top face, across the loose sheet) and stands on a `class="ground"` shadow.

- **The finish is in the paper.** Ultra Soft and Ultra Strong are embossed with small dimples,
  Quilted is stitched in diamonds, and Recycled adds fibres and its leaf mark. The marks follow
  the roll round, closer together toward its sides. Soft and strong are a feel, not a look, so
  they still draw the same.
- **The ply is at the loose sheet.** The last sheet comes away at the right along its
  perforation and parts into 2, 3 or 4 plies; the same plies ring the top face.
- **The size is the roll's width and height** (`TOILET_SIZES`). Double and mega rolls are drawn
  taller than before: that keeps the 18-pack of mega rolls, four across, above half of the area.

`tests/test_toilet_paper_1547.py` holds every size, ply and finish, at every pack sold (4 to 24
rolls), to a highlight, a shadow and at least half of the product area.

Six products before (main at `b26a1849`, top) and after (below):

![Toilet paper in packs of 4 to 18 rolls, before and after](../images/toilet-paper-1547.png)
