# Amish Oats: a brand whose name holds an ingredient (#1380, slice 1)

**In short:** Amish Oats, a made-up brand whose name holds an ingredient of all it sells (#1380).

The maintainer, 2026-12-14: "Please add made-up equivalents .. Amish Oats, Silver Chef, we already
have carrot and grape phones". elastic/prism#18262's word-meanings rules need a catalogue case of a
brand name that contains an ingredient: `amish oats` is the brand, and `granola without oats` must
still leave Amish Oats granola out, since every product the brand sells lists oats.

`Amish Oats` is a made-up grocery brand (`grocery_families.AMISH_OATS`) with four depth families
appended last to `grocery_families.FAMILIES`:

| Family | Type | Flavors | Packs |
|---|---|---|---|
| `AOP` | Porridge | Original, Golden Syrup, Apple & Cinnamon | 500g, 1kg |
| `AOB` | Cereal Bar (oat bars) | Honey, Apple & Cinnamon, Chocolate Chip | 5 x 30g |
| `AOG` | Granola | Honey & Almond, Apple & Cinnamon, Fruit & Nut | 400g, 750g |
| `AOD` | Plant Milk (oat drinks) | Oat, Barista Oat, Chocolate Oat | 1L, 500ml, 2L |

- **Nothing else moves.** A family's `models` holds its own range words (`Farmstead`, `Homestead`,
  `Hayloft`): its styles take those, outside the grocery range deal and the food name deals, and the
  families sit outside every budget's total, keeping their build-size share in the 50K tier too.
  They draw last, from the depth stream. Of the 27,777 template styles before, none changes its id
  or title; the build gains 16 Amish Oats styles. `tests/test_amish_oats_1380.py` holds the old
  porridge, cereal bar, granola and plant milk titles by id (`tests/fixtures/oat_type_ids_1380.json`).
- **Titles.** Every title leads with the brand (`Amish Oats Hayloft Organic Honey & Almond Granola`),
  so `amish oats` finds each product on its title. Two styles that differ only by the range word
  would read as one listing (`scale.twin_key`), so the build makes no second.
- **Ingredients.** `grocery_ingredients.py` gives each flavor a list that opens with oats (`rolled
  oats (51%)`, or `oats (12%)` in a drink).
- **Granola's home.** Granola was a pantry type only (`type_specs/granola.py`, gen#964); its spec now
  names `Home("grocery", False)` too, so the grocery rows stay templates, as cereal's do.
- **Mark.** `oat_spray`: one oat stalk with three grains hanging from it, used by no other brand
  (`grocery_brand_styles.py`):

  ![Amish Oats porridge](../images/amish-oats-1380-porridge.svg) ![Amish Oats oat bars](../images/amish-oats-1380-oat-bars.svg) ![Amish Oats granola](../images/amish-oats-1380-granola.svg) ![Amish Oats oat drink](../images/amish-oats-1380-oat-drink.svg)

- **Search, text score alone** (`baseline_rank`, `popular=False`, the ceiling build). `amish oats`
  returns twelve Amish Oats products; `amish oats granola` returns the brand's five granolas first.
  `granola without oats` has no negation in the baseline, so the brand's granola leads it: the case
  elastic/prism#18262 has to turn around.

Slice 2, `Silver Chef` cookware (a brand and a material together on some products), is
[silver-chef-1380.md](silver-chef-1380.md). Slice 3, `Cotton` plant milks (a brand that is a fabric
value and never occurs with it), is [cotton-plant-milk-1380.md](cotton-plant-milk-1380.md).
