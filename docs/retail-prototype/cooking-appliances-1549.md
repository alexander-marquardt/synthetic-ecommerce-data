# Hobs, built-in ovens and range cookers drawn lit and shaded (gen#1549)

**In short:** hobs, built-in ovens and range cookers are drawn lit too, in brushed steel or enamel.

Slice 2 of gen#1549, after the fridges and dishwashers
([large-appliances-1549.md](large-appliances-1549.md)). Every hob and built-in oven and 89 of the
113 range cooker SKUs were flat outlines with no shadow. `kit_cooking.range_cooker`,
`.built_in_oven` and `.hob` now draw them as the real product. The fronts, bar handles and glass
come from `appliance_finish.py`, the wood and the knobs from `wood_finish.py`.

- **The finish follows the color**, as on a fridge: a steel grey is brushed, any other color is
  enamel. An induction or ceramic hob is black glass in every finish.
- **Range cooker.** One door for each oven (`class="front"`), each with a bar handle and a dark
  window (`class="window"`) that shows the racks, over a storage drawer. A dual fuel range has
  burners under cast-iron pan supports and six knobs; an induction one has printed zones and a
  touch strip. A 90, 100 or 110 cm range is drawn 270, 298 or 326 units wide.
- **Built-in oven.** One door or two in a grained wood housing, a clock between two knobs.
- **Hob.** Seen from above in a wood worktop, 236 units wide at 60 cm to 314 at 90 cm. It shows as
  many zones as it has: outlines on glass (induction), glowing rings (ceramic) or burners under
  iron supports, with a knob for each (gas).

Fill of the product area on the plain sheet, the same for every SKU of a form:

| form | SKUs | before | now |
|---|---|---|---|
| hob, every kind and width | 89 | 69% | 80% |
| built-in oven, single and double | 113 | 59% | 68% |
| range cooker, 90 cm | 57 | 58% | 70% |
| range cooker, 100 cm | 38 | 66% | 77% |
| range cooker, 110 cm | 18 | 73% | 85% |

`tests/test_appliance_texture_1549.py` holds every SKU to a textured reading, a highlight, a
shadow and half the product area, and each form to its own doors, zones, burners and knobs.

Nine products before (top, main at `411b9c003`) and after:

![Three range cookers, two built-in ovens and four hobs, before and after](../images/cooking-appliances-1549.png)
