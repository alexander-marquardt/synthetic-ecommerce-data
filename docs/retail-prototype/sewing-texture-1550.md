# Pins, needles, embroidery kits and fabric in their own materials (gen#1550)

**In short:** sewing pins, sewing needles, embroidery kits and fabric are lit and drawn in steel, felt, linen, floss and woven cloth.

Before gen#1550 these four categories were flat line drawings, while the fruit, the chocolate and
the colas beside them were lit and textured. The shapes, their params and what each param draws are
as they were ([sewing-knitting-1118](sewing-knitting-1118.md)). Now each has a highlight, a shadow
on the ground and the materials of the real product:

| Type | Shape | Materials drawn |
|---|---|---|
| Sewing Pins | `kit_sewing_notions.sewing_pins` | steel shafts run under raised paper ridges, each pin's shadow on the card, rounded heads |
| Sewing Needles | `kit_sewing_notions.sewing_needles` | a stitched cover with a steel snap, a felt page with a pinked edge and loose fibers, steel needles under a felt strap |
| Embroidery Kit | `kit_sewing_notions.embroidery_kit` | the hoop's wood grain, woven linen shaded by the hoop, crosses or satin stitches in floss, skeins of strands |
| Fabric | `kit_sewing.fabric` | the weave of its `style` thread by thread, two plies to a layer that turn at the fold; slubs on a linen, a gleam on a polyester or a viscose |

- **The light is shared.** `sewing_light.py` holds the gradients, the steel, the threads and the
  cast shadows. Each light is a wash of white and black over the SKU's own paint, so the color
  stays the one the SKU names, on a pattern too.
- **A drawing that uses a wash starts with `LIGHT`**, which defines the gradients the wash names.
- **No other shape changed.** Thread and yarn share the kit with fabric and are drawn as before.

`tests/test_sewing_texture_1550.py` holds every product of the four types to a highlight, a shadow
and at least half of the product area at every pack it sells, in the SKU's color, and each shape
to its own materials. The sweep (`scripts/picture_fill_1129.py`) reads all four as textured.

The other categories of gen#1550 (costumes, masks and accessories; drill bit sets, cable ties and
fridge magnets) are still flat.

Eight products before (main at `3d4fb696`) and after:

![Two embroidery kits, two fabrics, two needle books and two pin cards, before and after](../images/sewing-texture-1550.png)
