# Swimwear that fills its picture (gen#1200)

**In short:** swimwear and changing robes fill their picture.

gen#1200 redraws the underwear and the swimwear. This half is the nine swimwear types of
`swimwear_rows.py`. Each was a small outline in one flat color, or a pair of strokes for a triangle
bikini top.

**Each is drawn as the garment alone, laid flat** (`kit_textured_swimwear.py`): outlined in the
kit's ink, so a house style draws it in its brand's color and hand, in a knitted or woven cloth with
a highlight and a shadow, and with its lining seen in the neck, the waist or the legs. A dark garment
has a fine light line inside its outline. What the record states is drawn:

- **Swimsuits**: a scoop, plunge, halter or one-shoulder neck, a regular or high leg, a gathered
  panel for tummy control, and the seams of removable pads. A halter ties in a bow.
- **Bikini tops**: sliding triangles on a cord with their ties, a gathered bandeau with its
  removable neck tie, a balcony, or an underwired top with the casing of its wires. A padded top
  shows the seams of its pads (the row's `padded` is now a drawing param).
- **Bikini bottoms and swim bottoms**: bikini bottoms have a narrow turned waist at their rise, and
  gathered or tied sides. Swim bottoms have a deep waistband, front seams and a metal tab.
- **Tankinis**: crop, hip or long on two adjustable straps, plain, with a shelf band, or wired.
- **Swim shorts**: short, mid or long, with a mesh liner, pockets, and a drawstring or an elastic
  waist. The cord is grey on white shorts.
- **Kids' swimsuits**: a plain swim-school suit with short legs: a sleeveless tank, or a zipped sun
  suit with short or long sleeves. A UPF suit has a sun badge, a nappy friendly one doubled leg bands.
- **Cover-ups**: a V neck kaftan, mini, midi or maxi, in slubbed cotton or pleated voile (the row's
  `fabric` is now a drawing param).
- **Changing robes**: hip, knee or full length, with a raised hood round a deep opening, and a pale
  fleece or towelling lining in the hood and cuffs. A waterproof one has a storm flap with press studs.

A part a title names (straps, a waistband, a hem) is colored on the drawing's own outline, with its
stitching over the color. A swimsuit's hem is its gusset. The smallest size is drawn at 88/90 of the
largest (`size_ladder.BOTTOMS`).

| Type | SKUs | Fill before | Fill now |
| --- | --- | --- | --- |
| Bikini Bottoms | 222 | 4.5% to 26.2% | 43.9% to 63.2% |
| Bikini Top | 294 | 2.2% to 12.8% | 55.8% to 63.5% |
| Changing Robe | 170 | 12.3% to 49.2% | 41.6% to 61.8% |
| Cover-Up | 170 | 10.6% to 41.2% | 47.4% to 65.2% |
| Kids Swimsuit | 161 | 7.5% to 26.4% | 51.4% to 66.7% |
| Swim Bottoms | 198 | 6.5% to 24.2% | 52.4% to 65.1% |
| Swim Shorts | 205 | 9.6% to 46.7% | 71.7% to 80.2% |
| Swimsuit | 1,392 | 6.9% to 22.2% | 38.4% to 42.3% |
| Tankini | 192 | 5.4% to 27.1% | 51.4% to 58.8% |

The fill is measured on the plain sheet, over every SKU of the built templates; none is sold in a
pack, and none is flat now.

**A garment keeps its true proportions**, so some have a floor of their own under 50%. A first
version stretched them to fill the square, and a full-length robe then looked like a short jacket.
`FLOORS` in `tests/test_swimwear_fill_1200.py` names each:

| Garment | Floor | Why |
| --- | --- | --- |
| Swimsuit | 38% | one and a half times as long as it is wide, with a bare neck and legs |
| Bikini bottoms, mid and low rise | 48% and 43% | wide and short, and cut away at the legs |
| Maxi kaftan | 47% | ankle length, about 1.4 times as long as its sleeves are wide |
| Full-length changing robe | 41% | long and narrow under a raised hood |

`PROPORTIONS` there bounds the height of a garment over its width, so it cannot be stretched to fill
the square again. Every other picture is held to 50%, and all of them to a highlight and a shadow.

![Two SKUs or more of most of the nine types, before (top) and after (bottom)](../images/swimwear-1200.png)
