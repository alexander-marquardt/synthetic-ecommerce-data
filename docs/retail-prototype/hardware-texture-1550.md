# Drill bit sets, cable ties and fridge magnets in the textured style (gen#1550, slice 3)

Before gen#1550 the pictures of Drill Bit Set (`kit_drills.drill_bit_set`), Cable Ties
(`kit_goods.cable_ties`) and Fridge Magnets (`kit_large_appliances.fridge_magnet`) were flat line
drawings: 13 products, 19 SKUs. Each now has a highlight, a shadow and its own materials:

| Shape | Drawn as |
|---|---|
| `drill_bit_set` | a pebbled, molded case with a rubber rack; every bit is a steel rod with a flute wound round it and a ground point, thin to thick along the case. A hex shank has flats and a ball groove, an SDS shank two slots, a round shank is plain |
| `cable_ties` | nine molded nylon ties: a ratchet head with its slot, a toothed track down the strap, a pointed tail, and a paper band round the bundle |
| `fridge_magnet` | one glazed, domed magnet on its dark ferrite disc, holding up a handwritten note |

- **A set of magnets shows its count.** The shape drew a card of three magnets, so a set of 8 was
  8 cards and 24 magnets. It draws one magnet now, so a set of 8 shows 8.
- **The bit count is as it was.** A case still draws one bit per slot, up to 23, and the shapes'
  params and catalogue data are unchanged.
- **The light is shared.** `hardware_light.py` holds the gradients, the pebble tile, the bit, the
  tie and the magnet. Each light is white and black over the SKU's own paint, so the color stays
  the one the SKU names. A drawing goes through `with_defs`, which puts the lights it uses in
  front of it, each once.
- **No other shape changed.** Of the kit's 646 shapes, only these three draw differently.
- **The box behind a pack of 100 ties** is the shared pack drawing (`pack_copies.py`), which every
  large pack uses, so it is as it was.

`tests/test_hardware_texture_1550.py` holds every product of the three types to a highlight, a
shadow and at least half of the product area at every pack it sells, in its own color. The sweep
(`scripts/picture_fill_1129.py`) reads all three shapes as textured.

Eight products before (main at `6c117af5`) and after:

![Four drill bit sets, two packs of cable ties and two sets of fridge magnets, before and after](../images/hardware-texture-1550.png)
