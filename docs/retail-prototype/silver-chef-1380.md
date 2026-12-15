# Silver Chef: a brand that shares a word with a material (#1380, slice 2)

The maintainer, 2026-12-14: "Please add made-up equivalents .. Amish Oats, Silver Chef, we already
have carrot and grape phones". elastic/prism#18262's word-meanings rules need a catalogue case where
a brand and a material occur together on some products: `silver chef` is the brand, `silver` is
also a material, and on Silver Chef's silver-plated pieces both meanings sit on one product, so
`silver` alone must ask "did you mean", not filter to both.

`Silver Chef` is a made-up cookware brand (`household_rows.SILVER_CHEF`). It sells nine styles, every
title leading with the brand:

| Code | Type | Title | Material | Finish |
|---|---|---|---|---|
| `SLCFRY` | Frying Pan | Silver Chef Tri-Ply Stainless Steel Frying Pan | Stainless Steel | Polished |
| `SLCSPN` | Saucepan | Silver Chef Stainless Steel Saucepan with Glass Lid | Stainless Steel | Brushed |
| `SLCLDL` | Kitchen Utensil | Silver Chef Stainless Steel Ladle | Stainless Steel | Polished |
| `SLCWHK` | Kitchen Utensil | Silver Chef Stainless Steel Balloon Whisk | Stainless Steel | Polished |
| `SLCTRN` | Kitchen Utensil | Silver Chef Stainless Steel Slotted Turner | Stainless Steel | Brushed |
| `SLCKNF` | Cutlery | Silver Chef Stainless Steel Dinner Knives | Stainless Steel | Polished |
| `SLCFRK` | Cutlery | Silver Chef Silver-Plated Dinner Forks | Silver-Plated Brass | silver |
| `SLCSRV` | Cutlery | Silver Chef Silver-Plated Serving Spoon | Silver-Plated Brass | silver |
| `SLCSLD` | Kitchen Utensil | Silver Chef Silver-Plated Soup Ladle | Silver-Plated Brass | silver |

- **Nothing else moves.** The rows are household templates (`household_rows.py`), which no derived
  style copies, so the seeded derivation is what it was. The cutlery and utensil specs name
  `Home("household_rows", False)` beside their breadth home, so Silver Chef's pieces of those types
  stay templates too. Against main, `scale.templates()` and the ceiling build each gain the nine
  `BRD-SLC*` records and change none of the others. `tests/test_silver_chef_1380.py` holds the old
  frying pan, saucepan, cutlery and kitchen utensil titles by id
  (`tests/fixtures/cookware_ids_1380.json`).
- **Mark.** `toque`: a chef's hat, three puffs over a band, used by no other brand
  (`appliance_brand_styles.py`):

  ![Silver Chef frying pan](../images/silver-chef-1380-frying-pan.svg) ![Silver Chef saucepan](../images/silver-chef-1380-saucepan.svg) ![Silver Chef silver-plated forks](../images/silver-chef-1380-forks.svg) ![Silver Chef silver-plated soup ladle](../images/silver-chef-1380-soup-ladle.svg)

- **Search, text score alone** (`baseline_rank`, `popular=False`, the ceiling build). `silver chef`
  returns the nine Silver Chef styles first; `silver chef frying pan` returns the brand's frying pan
  first. `silver` and `silver cutlery` lead with the three silver-plated pieces, ahead of the
  sterling silver keyrings and the `Silver Sedge` sugars: the baseline cannot tell the brand from
  the material, which is the case elastic/prism#18262 has to ask about. `silver necklace` leads with
  the same three pieces for the same reason, so `tests/test_retail_jewellery_watches_423.py` ranks
  that query without the Silver Chef brand.

Slice 3, `Cotton` plant milks (a brand that is a fabric value and never occurs with it), is
[cotton-plant-milk-1380.md](cotton-plant-milk-1380.md); the BRAND short-name rows are
elastic/prism-retail-and-industrial#2904.
