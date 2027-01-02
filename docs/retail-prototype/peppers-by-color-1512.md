# Fresh peppers by color, in a Peppers category (#1512)

**In short:** Fresh peppers by color, in a Peppers category under Fresh Vegetables (#1512).

A shopper's `green pepper` is answered by the color filter, and before #1512 no food carried a
color: the filter found green clothing. Fresh peppers now carry the catalog's own color value and
sit in one category, Food & Drink > Fruit & Vegetables > Fresh Vegetables > Peppers, as Carrots
do.

- **The category.** VEG's Sweet Peppers file under Peppers through `Family.children`, which may now
  name a child for some flavors only: a flavor it names none for stays in the family's path
  (`Family.path_of`), so VEG's other varieties stay in Fresh Vegetables and no draw moves.
- **The peppers.** The family `PEP` holds Green, Green Bell, Red, Red Bell, Yellow and Yellow Bell
  Peppers and Mixed Peppers, each product in a 3 pack and a 500g pack. A single-color pepper
  carries `color` (Green, Red or Yellow), the value the clothes already use, so the existing
  filter finds it; Mixed Peppers carry none. It states its count (`styles=42`) and is built last
  on the depth stream, so no other product's id, title or draw moves.
- **The picture.** A pepper's punnet holds peppers of its own color (`kit_punnet.PRODUCE`:
  `pepper` red, `green_pepper`, `yellow_pepper`); a mixed punnet (`kit_punnet.MIXED`) takes a
  red, a yellow and a green one in turn.

`tests/test_peppers_by_color_1512.py` pins all of it.
