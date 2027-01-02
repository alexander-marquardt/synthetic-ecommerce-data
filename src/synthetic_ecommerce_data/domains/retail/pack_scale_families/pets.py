"""A pet food, treat, litter or supply bag keeps half its product area at every size it sells
(``kit_pets``, gen#1199).

The general floor of 0.6 drew a 2 kg bag of a line whose largest is 15 kg at about a third of the
largest's area, 18% of the product area. Each size is drawn at 0.92 of its line's largest or more,
still the smaller bag.
"""

from __future__ import annotations

FLOORS = dict.fromkeys(("cat_litter", "dog_treats", "dry_pet_food", "small_pet_supply"), 0.92)
