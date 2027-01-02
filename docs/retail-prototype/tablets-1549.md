# Tablets drawn lit and shaded, with a live screen (gen#1549)

**In short:** tablets, drawn with a live screen, fill their picture.

The last slice of gen#1549, after the fridges and dishwashers
([large-appliances-1549.md](large-appliances-1549.md)) and the cooking appliances
([cooking-appliances-1549.md](cooking-appliances-1549.md)). Every tablet was a flat frame round an
empty dark screen. `kit_electronics.tablet` now draws the real product, from the parts in
`kit_tablet.py`; the light on the body is `appliance_finish.py`'s.

- **The color shows.** A `standard` and a `pro` tablet stand before the back of the same model, as a
  shop shows one: the record's color is on the whole back and on the lit edge round the glass. It is
  one tablet seen from both sides, not a pack of two. The back was not in the old picture.
- **Body.** Rounded corners, a lit metal edge, power and volume buttons and a raised camera on the
  back: one lens on a `standard`, two on a `pro`. The front camera is on the long edge.
- **Screen.** Black glass with a slanted reflection over a picture: a music player over a lake
  (`standard`), a painting under way (`pro`, whose border is thinner) or a balloon game (`kids`).
  The screens are invented: no words, no logo and no maker's interface.
- **Kids.** The tablet sits in a thick foam case in the record's color, with a handle and a ridged
  rim.

Storage and screen size are not drawn, as before: the title and the attributes state them, and a
tablet's SKUs of one color share a picture.

Fill of the product area on the plain sheet, the same for every SKU of a form:

| form | SKUs | before | now |
|---|---|---|---|
| standard | 99 | 57% | 86% |
| pro | 30 | 57% | 86% |
| kids | 8 | 69% | 66% |

The kids tablet fills a little less because its case is now portrait, with a carrying handle.

`tests/test_tablet_texture_1549.py` holds every SKU to a textured reading, a highlight, a shadow and
half the product area, inside its picture, and each form to its own parts.

Ten tablets before (top, main at `6f96755ea`) and after:

![Ten tablets in nine colors, 8 to 12.9 inches, before and after](../images/tablets-1549.png)
