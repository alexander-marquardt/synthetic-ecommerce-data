# Lighting and decor that fill their picture (gen#1205)

Before gen#1205 the lighting and decor of row 22 of the sweep
([picture-fill-1129](picture-fill-1129.md)) were small on the sheet: 12 types painted under half
of the product area, at a median of 21%, and every one was flat (outlines over one fill). Slice 1
redraws eight of them: the clock, artificial flowers, decorative tray and door stop of `kit_decor`,
and the floor lamp, desk lamp, ceiling light and wall light of `kit_lighting`.

**Each is drawn filled, lit and shaded** with `kit_toy_light`'s gradients over the record's own
fill, so the color still drives the drawing: a sheen over each face, a lit ball on each knob and
joint and a lit band across each pole and arm. A floor lamp and a desk lamp on a base also throw a
shadow on the floor; the other pieces draw none of their own.

- **Clock**: a wall clock's round frame fills the area; a mantel clock is an arched case on a
  plinth and an alarm clock twin bells on feet. Its smallest size draws at 0.86 of its largest
  (`size_ladder.BOTTOMS`).
- **Artificial flowers**: separate stems that meet at a tie and splay below it, or stand in a glass
  vase. Each of eight peony or rose stems ends in its bloom, over leaves; each of seven pampas stems
  in a feathery plume; each of seven eucalyptus stems carries five pairs of round leaves and one at
  its tip (`SPRAYS` holds every stem's lean and length). 0.86 at the smallest size.
- **Decorative tray**: seen a little from above, its rim and its floor lit, 0.86 at the smallest.
- **Door stop**: a wedge seen from its thin end, its ridged top lit, or a weighted stop with a
  handle, drawn across the area.
- **Floor lamp**: each style (arc, tripod, uplighter, task, mother-and-child) is drawn to the full
  height of the area, its shade as large as its pole allows, with its pool of light. A task lamp's
  pole and arm are one stroke, lit across each run, so its head joint is the top of its pole
  (gen#238).
- **Desk lamp**: a weighted base or a clamp, an arm or a neck, and a head, larger and lit. Most of an
  adjustable or clamp-on lamp's upper arm shows beside its shade, and its pool of light lies under
  its frame.
- **Ceiling light**: pendants, flush and semi-flush lights, chandeliers and spotlight bars, their
  shades lit and their light falling under them.
- **Wall light**: a sconce's drum shade, a swing arm's cone on its two arms, and a picture light
  over its frame, each on its lit back plate; a plug-in light's cable stays on the sheet.

**Fill is measured against the product area**, `house_styles.TURN_AREA`, by
`picture_fill_1129.measure`, on every SKU of the built templates (minimum, median, maximum). After
the redraw no SKU of these types is flat.

| type | SKUs | before | now |
|---|---|---|---|
| Artificial Flowers | 38 | 1.8% / 6.8% / 18.0% | 50.5% / 54.0% / 63.5% |
| Decorative Tray | 29 | 14.9% / 26.9% / 46.5% | 54.3% / 57.7% / 60.1% |
| Clock | 49 | 16.3% / 40.1% / 61.6% | 59.6% / 67.0% / 73.8% |
| Door Stop | 10 | 21.8% / 35.3% / 35.3% | 53.6% / 54.2% / 54.2% |
| Floor Lamp | 45 | 14.0% / 17.7% / 26.9% | 39.5% / 41.7% / 68.8% |
| Desk Lamp | 15 | 11.9% / 20.7% / 24.4% | 34.7% / 41.8% / 42.2% |
| Ceiling Light | 50 | 9.2% / 37.6% / 45.1% | 43.2% / 61.7% / 75.1% |
| Wall Light | 22 | 19.6% / 29.7% / 55.6% | 33.0% / 60.0% / 60.1% |

**The four lights are the test's named exceptions, each at its measured floor**
(`FLOORS` in `tests/test_lighting_decor_fill_1205.py`). A light is a thin frame (a pole, a neck,
arms or a back plate) under its shade, and open air around them; drawing the shade larger than its
frame allows would no longer read as the product.

- **Floor lamp, 0.39**: the task lamp, a cone on an angled arm, paints 39.5%; the arc and the
  uplighter about 41.5%.
- **Desk lamp, 0.34**: the gooseneck's slim head paints 34.7%; the adjustable and clamp-on arms
  about 42%.
- **Ceiling light, 0.40**: one spotlight on its bar paints 40.0%, a five-arm chandelier 43.2%;
  every pendant, flush and semi-flush light fills half.
- **Wall light, 0.33**: the swing arm, a back plate, two thin arms and a cone, paints 33.0%; the
  sconce and the picture light fill half.

The Desk Lamp and the Floor Lamp keep their rows in `tests/data/picture_fill_exceptions_1373.json`,
now naming the test that holds their floor; the Ceiling Light and the Wall Light leave it, their
common rows filling 56.5% and 60.0%, as do the four decor types.

Before on top, after below: the decor (`docs/images/decor-fill-1205.png`) and every form of the
four lights (`docs/images/lighting-fill-1205.png`; the ceiling row shows the first 15 of its 25
forms: pendants, flush and semi-flush lights).

![Decor before and after](../images/decor-fill-1205.png)

![Lights before and after](../images/lighting-fill-1205.png)

The rest of row 22 is a later slice: the lampshade (drawn to scale against a fixed fitting), the
wallpaper and the diary.

## In the redraw order

Rows are those of [the redraw order](picture-fill-1129.md#the-redraw-order). Row 22's first slice is
redrawn: the clock, artificial flowers, decorative tray and door stop of `kit_decor` fill half the
product area, and the floor lamp, desk lamp, ceiling light and wall light of `kit_lighting` are lit
and shaded, each held at its own measured floor.
