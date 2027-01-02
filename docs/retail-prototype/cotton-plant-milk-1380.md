# Cotton: a brand that is a fabric and never occurs with it (#1380, slice 3)

**In short:** Cotton, a made-up plant-milk brand that is a fabric value and never holds the fabric (#1380).

The maintainer, 2026-12-14: "we could create a plant milk product called velour or cotton or
something". elastic/prism#18262's word-meanings rules need a catalogue case where a one-word brand
is a fabric value and no product holds both: `cotton oat milk` is the brand, `cotton dress` the
fabric, and `cotton` alone asks. `Cotton` was chosen over `Velour`: on main `cotton` is a value of
`Material` (350 styles) and `Fabric` (327), while `velour` is a fabric only as a tracksuit's weave
and a pillow's cover (3 each).

`Cotton` is a made-up plant-milk brand (`grocery_families.COTTON`), built as Amish Oats' drinks are
([amish-oats-1380.md](amish-oats-1380.md)): the family `CTD` has one brand, its own range words
(`Fairlea`, `Quillfield`, `Sunfold`) and is outside every budget's total, appended last on the depth
stream. It builds six styles, two of each drink, every title leading with the brand:

| Id | Title |
|---|---|
| `GRC-CTD-0001` | Cotton Quillfield Almond Drink |
| `GRC-CTD-0002` | Cotton Quillfield Organic Soya Drink |
| `GRC-CTD-0003` | Cotton Fairlea Oat Drink |
| `GRC-CTD-0004` | Cotton Fairlea Soya Drink |
| `GRC-CTD-0005` | Cotton Sunfold Organic Almond Drink |
| `GRC-CTD-0006` | Cotton Quillfield Organic Oat Drink |

- **Never the fabric.** No Cotton product has a `fabric` or `material` attribute, and no ingredient
  names cotton (`grocery_ingredients.HEAD`, the `CTD` rows).
- **Nothing else moves.** Against main, `scale.templates()` gains the six `GRC-CTD-*` records and
  changes no other plant milk's title (`tests/fixtures/plant_milk_ids_1380.json`).
- **Mark.** `cotton_boll`: three round puffs over a husk on a stem, used by no other brand
  (`grocery_brand_styles.py`):

  ![Cotton oat drink](../images/cotton-1380-oat-drink.svg) ![Cotton almond drink](../images/cotton-1380-almond-drink.svg) ![Cotton soya drink](../images/cotton-1380-soya-drink.svg)

- **Search, text score alone** (`baseline_rank`, `popular=False`, the ceiling build). `cotton oat
  milk` returns Cotton's two oat drinks first, then Amish Oats' drinks. `cotton dress` returns
  twelve cotton dresses of other brands. A lone `cotton` returns twelve cotton garments and laces:
  the baseline reads only the fabric, the case elastic/prism#18262 has to ask about.
  `tests/test_cotton_plant_milk_1380.py` pins all of it.

The BRAND rows these brands need in elastic/prism-retail-and-industrial (`silver` as a short name of
Silver Chef; a row each for Cotton and Amish Oats) are elastic/prism-retail-and-industrial#73.
