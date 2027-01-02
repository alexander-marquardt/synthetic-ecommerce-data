# Fridges and dishwashers drawn lit and shaded (gen#1549)

**In short:** fridges, freezers and dishwashers are drawn lit, in brushed steel or enamel.

Before gen#1549 every fridge, freezer and dishwasher was a flat outline with no shadow, and four
forms filled well under half of the product area. Each is now drawn as the real product: doors
that stand proud of a dark carcass, steel bar handles that throw a shadow, dark glass displays, a
plinth or feet, on a `class="ground"` shadow. `kit_large_appliances.fridge` and `.dishwasher`
draw the forms; the light and the finishes are in `appliance_finish.py`.

- **The finish follows the color.** A steel grey is brushed (fine level lines, `class="brushed"`);
  any other color is enamel and takes the sheen alone. `appliance_finish.is_steel` reads it from
  the record's fill, so a new grey needs no entry anywhere.
- **Each form keeps what tells it apart.** Every door, lid or drawer front is a `class="front"`:
  two on a fridge freezer (70/30 or 50/50) and on a side-by-side, five drawers on an upright
  freezer, one on the rest. A side-by-side has its ice and water dispenser, an integrated fridge
  its hinges and cabinet panel, a table-top dishwasher the worktop it stands on.
- **One set of gradients.** `appliance_finish.LIGHT` is drawn once in each picture, and every part
  takes its light from it, so another appliance kit can use the same parts: the cooking
  appliances do ([cooking-appliances-1549.md](cooking-appliances-1549.md)).

Fill of the product area on the plain sheet, the same for every SKU of a form:

| form | SKUs | before | now |
|---|---|---|---|
| fridge freezer, 70/30 and 50/50 | 131 | 57% | 59% |
| chest freezer | 112 | 38% | 70% |
| upright freezer | 112 | 51% | 58% |
| side-by-side | 66 | 71% | 77% |
| larder fridge | 57 | 51% | 58% |
| integrated fridge | 56 | 51% | 58% |
| under-counter fridge | 56 | 26% | 61% |
| full-size dishwasher | 56 | 54% | 68% |
| integrated dishwasher | 56 | 54% | 66% |
| slimline dishwasher | 56 | 34% | 54% |
| table-top dishwasher | 56 | 27% | 75% |

`tests/test_appliance_texture_1549.py` holds every SKU to a textured reading, a highlight, a
shadow and half the product area, and each form to its own doors and finish.

Nine products before (top, main at `b26a1849`) and after:

![Six fridges and freezers and three dishwashers, before and after](../images/large-appliances-1549.png)
