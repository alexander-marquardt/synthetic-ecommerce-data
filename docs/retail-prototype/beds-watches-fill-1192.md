# Beds, mattresses, bodysuits, watches, keyrings, key clips, chargers and trophies (gen#1192)

Eight of the types `kit_more` draws were small flat line drawings. Each is now drawn as the real
product: textured, with a highlight and a shadow. `kit_more` still names the shapes; the drawings are
in `kit_beds`, `kit_bodysuits`, `kit_keyrings` and `kit_watches`.

**What a picture shows is read from its record.** `bed_watch_looks.ROWS` maps the words of a title or
a description to a drawing param, and `bed_watch_looks.params` adds it, with the SKU's bed size, as
the image is drawn.

- **Bed**: made up with white bedding, seen from its foot. Timber shows its grain, painted timber none;
  metal spindles are round bars; a padded headboard is buttoned, and its cloth is velvet, boucle or a
  plain weave. An ottoman has a deep base with a lift seam and a pull, a sleigh bed scrolled ends.
- **Mattress**: a quilted top with its comfort layer, taped edges, and a border with handles and
  vents. Each make is quilted its own way: tufted pocket springs, waves on foam, close diamonds on a
  firm one. A rolled mattress still curls up at its far end. The depth is drawn at 4 px a centimeter.
- **Bodysuit**: laid flat, with no body in it, in the cloth, lining and light of the swimsuits
  ([swimwear-1200](swimwear-1200.md)). It has a boat or a square neck, its stated sleeves, and poppers
  at the gusset. Ribbed, modal, leather-look and the other fabrics differ. A colored hem is the
  binding of the legs and the gusset.
- **Watch**: from the front, under a glass, its strap curving away. The slim one has a mesh strap, the
  bracelet links and a sunray dial, and the one rated to 50 m a diver's bezel and "50 M" on its dial.
- **Keyring**: the charm its record names (fox, hare, bee, hedgehog, two owls) or a leather fob, in the
  record's color, in the gift box or on the gift card the record sells it in. The owls have neither,
  so they are drawn alone.
- **Key Clips**: a leather belt loop, a leather tab, a brass trigger clip or a carabiner. Keyrings and
  key clips share the `keyring` shape, and its `kind` tells them apart. A clip is long and thin, so it
  is drawn on a hanging card, **which its record does not mention**.
- **Wireless Charger**: a broad rim in the record's color round a soft surface, with its cable.
- **Trophy**: a two-handled cup, engraved with a wreath, on a wooden plinth with a plate.

**A bed size is drawn as a width, not only as a scale.** A single used to be a small copy of a super
king. Now it is narrower, by `kit_beds.WIDTHS` and `MATTRESS_WIDTHS`, and has fewer pillows: one on a
single, two on a double, four on a king, five on a super king. A mattress prints its size and depth on
its label. The true widths run from 0.5 to 1, which would leave a single under half of the area, so
they are drawn closer together. On top of that the smallest size is drawn at 88/90 of the largest
(`size_ladder_families/beds_bodysuits.py`).

| Type | SKUs | Fill before | Fill now |
| --- | --- | --- | --- |
| Bed | 55 | 14.2% to 56.0% | 50.7% to 78.6% |
| Mattress | 36 | 15.3% to 41.5% | 55.3% to 85.6% |
| Bodysuit | 152 | 10.7% to 39.6% | 36.3% to 59.4% |
| Watch | 5 | 23.2% | 52.1% to 52.3% |
| Keyring | 15 | 12.8% | 54.9% to 90.6% |
| Key Clips | 4 | 12.8% | 79.4% |
| Wireless Charger | 7 | 24.2% | 59.9% |
| Trophy | 1 | 23.0% | 52.7% |

The fill is measured on the plain sheet, over every SKU of the built templates; none is sold in a
pack.

A bodysuit keeps its true proportions, one and a half times as long as it is wide, so two have a
floor of their own under 50%: 40% for one with no sleeves and 36% for one on thin straps.

`tests/test_bed_watch_fill_1192.py` holds every SKU to its floor, a highlight and a shadow, and the
bed sizes to their widths. Each form's digest is pinned in `tests/data/bed_watch_drawings_1192.json`:
a changed drawing fails there until it is looked at and pinned again.

![Thirty-two products of the eight types, before (top) and after (bottom)](../images/beds-watches-fill-1192.png)
