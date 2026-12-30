# Cotton pads, cotton wool, false nails and eye patches (gen#1547)

These four were flat line drawings with no shadow. They are drawn as the real products now, lit
from the upper left.

- **Cotton Pads** (`cotton_pad_pack`) are a clear film bag with a crimped seal, creases and a streak
  of gloss. The stack of soft pads inside casts a shadow on the film; the front pad is still round,
  oval or square, and quilted, smooth or dotted.
- **Cotton Wool** (`cotton_wool_bag`) is a colored film bag with fluffy balls, a folded pleat or a
  rolled sheet in its window. Organic wool is unbleached, and its bag keeps the leaf.
- **False Nails** (`false_nails`) are one tray that holds the nails sold: 24 or 30 glossy nails, in
  the tip shape and color of the SKU. A pack of 24 used to be drawn as 24 cards of ten nails. The
  shape draws its own count (`pack_copies.SELF_DRAWN_SHAPES`), from `units_per_pack`.
- **Eye Patches** (`eye_patches`) are sachets of one pair each, so a pack of 6 draws 6 sachets; it
  used to draw 6 jars. Hydrogel patches are wet and glossy, cloth ones are woven. A pack above 24
  is still its outer box with loose sachets in front.

A small bag of cotton wool was drawn so much smaller than the largest of its line that it filled
22% of the product area. It is now drawn at no less than 0.84 of the largest
(`pack_scale_families/beauty.py`).

| type (shape) | area before, lowest % | area now, lowest % |
|---|---|---|
| Cotton Pads (`cotton_pad_pack`) | 62 | 77 |
| Cotton Wool (`cotton_wool_bag`) | 22 | 54 |
| False Nails (`false_nails`) | 61 | 77 |
| Eye Patches (`eye_patches`) | 60 | 57 |

`tests/test_personal_care_fill_1207.py` holds every style of the four, at every pack sold, to at
least half of the product area, a highlight, a shadow and not being flat
(`picture_fill_1129.measure`).

Eight products before (main at `dd7f91ee`, top row) and after (bottom row):

![Cotton pads, cotton wool, false nails and eye patches, before and after](../images/cotton-nails-patches-1547.png)
