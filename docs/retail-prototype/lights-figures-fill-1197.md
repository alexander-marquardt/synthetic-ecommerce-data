# Night lights, toy figures and toy vehicles (gen#1197)

**In short:** night lights, toy figures and toy vehicles fill their picture. As a pouch's look is picked by its title, so is a night light's, a toy figure's or a toy vehicle's, in `light_figure_looks.LOOKS`.

Three types drew the motifs of `kit_motifs`, so a dinosaur night light, a dinosaur figure and the
dinosaur printed on a T-shirt were one flat outline. Each product now has a drawing of its own, picked
by its type, its shape and the words of its title in `light_figure_looks.LOOKS`. `kit_night_lights`,
`kit_play_figures` and `kit_play_vehicles` draw them, and `kit_play_parts` holds the outlines, the
light and the wood grain they share.

| Product | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Night Light (bird) | a silicone bird on a battery base with its sleep timer's button | 24% | 63% |
| Night Light (cat) | a sleeping cat on a battery base with a timer | 25% | 63% |
| Night Light (dinosaur) | a long-necked dinosaur on a touch base; the USB one has its lead and three level dots | 19% | 58% to 59% |
| Night Light (star) | a silicone star on a charging base; a folded lantern in a metal frame; a star on its wall plug, with the film's badge | 21% | 54% to 62% |
| Night Light (whale) | a silicone whale with its lead and two-pin plug | 27% | 64% |
| Toy Figure (bird) | a rubber robin on a flat base | 24% | 58% |
| Toy Figure (cat) | a sitting cat in painted resin; a standing cat sawn from wood | 25% | 56% to 61% |
| Toy Figure (dinosaur) | a painted T. rex with a hinged jaw; a stitched felt stegosaurus on a flat base; six chunky plastic dinosaurs | 19% to 35% | 52% to 69% |
| Toy Figure (whale) | a carved wooden whale; a round rubber one | 27% | 61% to 63% |
| Toy Vehicle (car) | a wooden racing car with its driver, a police car, a vintage car, a tow truck, a fire engine, a London taxi; packs of 3 and 5 | 24% to 32% | 55% to 63% |

All 117 pictures were flat and none is now. The fill is the least and the most over every SKU of the
built templates, on the plain sheet. No product needs a floor under half.

- **Lit from inside.** Only a night light has a lamp behind its shell (`play-glow`) and throws a
  light on what is round it (`class="halo"`). That light is not the product, so the fill in the
  table and in the test leaves it out.
- **Color.** The record's color is the shell, the figure's body or the vehicle's paint. A robin's is
  its breast, over its record's brown.
- **Packs.** Cars are low and wide, so a pack at the usual steps filled 44% to 56%. `pack_copies.RISING`
  spreads a pack of them up the sheet until it is the shape of the product area.
- **Material and power.** The scaled build sells one figure in felt, resin, rubber or wood, one vehicle
  in die-cast metal, wood, bamboo or recycled plastic, and one lamp with a battery, a charging port, a
  USB lead or a plug. `light_figure_looks.params` passes what the record says, and the drawing shows it:
  `kit_play_parts.skin` lays wood grain, bamboo's fibers, felt's fuzz, rubber's pimples, plastic's flecks
  or a sheen over the paint, and only a felt stegosaurus is sewn.
- **Level.** These products stand on a base, on their feet or on wheels, so `orientation.level_because`
  draws them level. The night lights and figures were turned by up to 36 degrees.
- **The badge.** The Barry Plotter badge on a star is larger (`film_emblems.PLACES`), as the star is.

`tests/test_lights_figures_fill_1197.py` holds every SKU to a highlight, a shadow and 50%, and the
pictures of the other types of these shapes to the bytes they had before. A slice that redraws one takes
its line out of `KEPT` there.

![Every product, before (top) and after (bottom), in three blocks](../images/lights-figures-fill-1197.png)
