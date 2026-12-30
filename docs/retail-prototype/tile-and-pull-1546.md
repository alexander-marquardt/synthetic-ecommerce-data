# Tiles drawn glazed and in relief, cabinet pulls as lit metal (gen#1546)

Before gen#1546 tiles and cabinet pulls were flat shapes with an ink outline. They are now drawn by
`kit_bath_kitchen.tile` and `kit_bath_kitchen.cabinet_pull`, from the surfaces in `kit_glaze_metal`.

- **The product keeps the record's color.** The light, the shade and the specks are thin washes over
  it, so Black reads black and White reads white.
- **A tile stands proud of its grout** (`kit_glaze_metal.tile_face`). Its beveled edges are lit
  where they face the light (`class="lit-edge"`) and in shade where they turn from it
  (`class="dark-edge"`), and it throws a shadow on the grout (`class="tile-shadow"`).
- **The glaze is lit from the upper left**, softly on a matte tile and strongly on a gloss one, which
  also reflects a window (`class="gloss"`). Each tile has its own specks or marble vein and a small
  change of tone. A motif is raised, with bevels of its own.
- **A pull is polished metal** (`kit_glaze_metal.pull`), with a bright band and a dark one. A bar
  stands on two posts, a cup and an edge pull show their screws, and a backplate is a flat sheet
  of the same metal.
- **The door takes the pull's shadow** (`class="cast-shadow"`), down and to the right. The door has a
  frame round a panel set back from it.

The params are unchanged. All 937 SKUs of the built templates (703 tiles, 234 pulls) now read as
textured; none did before. The fill is unchanged: a tile panel paints 65% of the product area,
`house_styles.TURN_AREA`, and a pull with the door it is on 62%.

`tests/test_tile_and_pull_1546.py` holds every SKU, and every variant either shape draws, to half of
the product area, a highlight, a shadow and the textured reading. It measures a pull's metal
without the door too.

Eight products before (top) and after (bottom):

![Four tile panels in white, blue, dark brown and black and four bar pulls in silver, gold, black and white, before and after](../images/tile-and-pull-1546.png)
