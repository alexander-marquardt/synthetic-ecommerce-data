# Luggage fills half the product area, lit and shaded (gen#1198, slice 1)

gen#1198 redraws the accessories, jewellery and luggage kits so each picture fills at least half
of the product area (`house_styles.TURN_AREA`), lit from the upper left and standing on a ground
shadow. Slice 1 is the luggage kit, `kit_luggage.py`. Each drawing is lit as a bag is
(`bag_light.body`): the record's own fill, lighter at the left, shaded at the right and along the
bottom.

- **Suitcase and cabin case**: the case is drawn tall, its right side showing in shade. A hard
  shell keeps its ribs (`class="rib"`) and gains metal corner guards. A soft shell has a stitched
  edge and a zipped front pocket. Four spinner wheels are drawn as a twin wheel under each corner.
  The telescopic handle and the carry handle are drawn on top. A carry-on has a front flap, and an
  under-seat case is squat, with a grab handle.
- **Holdall**: a barrel bag with an end panel at each side, two wrapped handles, a zipped top, a
  zipped front pocket and the shoulder strap on its rings.
- **Weekend bag**: a rounded duffel with leather corner patches. It keeps its end pockets
  (`class="pocket"`) and its trolley sleeve.
- **Luggage set**: two or three cases of falling height, each standing a little in front of the one
  behind it (`class="piece"` each).
- **Travel organizer**: packing cubes with a mesh lid (`class="cube"` each), a passport holder with
  a window and a crest, a toiletry roll with two straps, and an adapter case with its plugs behind a
  mesh window.
- **Neck pillow**: a U-shaped pillow with a snap strap across its open ends, and a hood behind it
  when the pillow has one.

A suitcase's and a holdall's smallest capacity is drawn at 0.86 / 0.90 = 0.96 of the line's
largest (`size_ladder_families/luggage.py`). Before, it was drawn at 0.61, which put a cabin
suitcase at 11% of the area.

| Type | Shape | Fill before | Fill now |
| --- | --- | --- | --- |
| Suitcase | `suitcase` | 11% to 29% | 56% to 60% |
| Cabin Case | `cabin_case` | 21% to 23% | 57% to 62% |
| Holdall | `holdall` | 12% to 32% | 53% to 59% |
| Weekend Bag | `weekend_bag` | 36% | 60% |
| Luggage Set | `luggage_set` | 27% to 39% | 71% to 72% |
| Travel Organizer | `travel_organizer` | 18% to 44% | 59% to 70% |
| Neck Pillow | `neck_pillow` | 26% to 29% | 64% to 71% |

Before, every picture of these seven types was flat. None is now. Both columns are measured on the
plain sheet over every SKU of the built templates, with `picture_fill_1129.measure`.

![Each form, before (top of each pair) and after (bottom)](../images/luggage-fill-1198.png)

`tests/test_luggage_fill_1198.py` holds every SKU and every form of these shapes to 50%, with a
highlight and a shadow. The accessories, jewellery, belt, gloves, hat, scarf, sunglasses and
wallet types are the next slices. They stay in `tests/data/picture_fill_exceptions_1373.json` until
then.
