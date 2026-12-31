# Bras and underwear that fill their picture (gen#1200)

gen#1200 redraws the underwear and the swimwear. This half is the bra, and the knickers, pants,
boxers, vests, slips, shapewear, tights and dressing gowns of `underwear_rows.py`. Every bra was one
small flat picture before, whatever its record said, and most of the others filled under a third
of the area.

**Each is drawn as the garment alone, laid flat**: outlined in the kit's ink, so a house style draws
it in its brand's color and hand, in a woven or knitted cloth with a highlight and a shadow. A dark
garment has a fine light line inside its outline.

- **Bras** (`kit_textured_bras.py`) are drawn by kind, 21 of them: balcony, plunge, full cup,
  longline, strapless, racerback, sports and so on. The kind, the fabric and the wiring are read from
  the record's own attributes (`underwear_looks.py`). An underwired bra shows the casing of its wire,
  lace has a scalloped edge, a nursing bra its clips, a front-fastening one its clasp. The straps,
  band, cups and bow that a title names are colored on the drawing's own outline.
- **Knickers and pants** share a shape and have a drawing each. Knickers have a fine elastic edge
  and a bow; everyday pants (the look `everyday pants`) have a deep waistband and bound legs. Both
  keep the cuts of their records.
- **Boxers** are trunks, woven boxer shorts or Y-front briefs; **vests** strappy, camisole, crop,
  sleeveless or thermal; **slips** and **dressing gowns** hang at their record's length; **shapewear**
  shows its control bands and seams; **tights** are laid flat to their reinforced toes, and the paper
  shows through a low denier.
- **A pack of knickers** steps down to the lower right, each pair on the one before it, so every
  waistband shows. The other packs stand as they did, and each draws its count.
- **The smallest size** is drawn at 88/90 of the largest (`size_ladder.BOTTOMS`).

| Type | Pack | SKUs | Fill before | Fill now |
| --- | --- | --- | --- | --- |
| Boxers | 1 | 420 | 7.5% to 40.0% | 57.3% to 85.5% |
| Boxers | 2 | 96 | 9.8% to 48.1% | 68.1% to 80.4% |
| Boxers | 3 | 114 | 11.8% to 57.1% | 50.8% to 71.1% |
| Boxers | 5 | 66 | 19.6% to 61.6% | 56.2% to 73.4% |
| Bra | 1 | 22,520 | 7.5% to 19.8% | 61.7% to 80.3% |
| Dressing Gown | 1 | 208 | 11.7% to 46.1% | 58.8% to 64.9% |
| Knickers | 1 | 256 | 3.3% to 36.7% | 52.1% to 71.9% |
| Knickers | 3 | 280 | 7.4% to 60.5% | 55.3% to 82.2% |
| Knickers | 5 | 210 | 7.0% to 37.1% | 52.0% to 77.9% |
| Knickers | 7 | 84 | 9.4% to 28.7% | 52.2% to 55.5% |
| Pants | 1 | 376 | 6.1% to 36.7% | 57.4% to 71.9% |
| Shapewear | 1 | 160 | 6.1% to 34.2% | 54.2% to 82.3% |
| Slip | 1 | 128 | 5.7% to 29.2% | 55.3% to 59.8% |
| Tights | 1 | 114 | 10.1% to 29.8% | 64.2% to 68.2% |
| Tights | 2 | 114 | 15.7% to 44.1% | 64.4% to 68.7% |
| Tights | 3 | 48 | 19.4% to 54.9% | 59.0% to 61.8% |
| Vest | 1 | 296 | 4.5% to 33.6% | 54.5% to 65.8% |
| Vest | 2 | 178 | 6.5% to 42.6% | 61.6% to 68.5% |
| Vest | 3 | 158 | 15.2% to 46.2% | 68.8% to 72.2% |

The fill is measured on the plain sheet, over every SKU of the built templates. None is flat now, and
none needs a floor of its own. `tests/test_retail_underwear_208.py` holds every picture of the nine
types, at every pack sold, to a highlight, a shadow and 50%.

![One or more SKUs of each of the nine types, before (top) and after (bottom)](../images/underwear-1200.png)
