# Orange dresses for the "orange" demo (gen#1510)

`orange` is a fruit and a color. A demo of the color side filters `orange dress` to the Dresses
of Womens and of Kids > Girls with Color Orange, and the catalogue held one orange dress, so the
filtered set was one product. Fifteen dresses now sell in an orange, each in one color, which
its title names, and in every size of its section:

| Section | Products | Colors | SKUs | Source |
| --- | --- | --- | --- | --- |
| Womens > Dresses (Midi, Maxi, Mini, Slip, T-Shirt, Jumper, Shift) | 7 | 6 Orange, 1 Burnt Orange | 35 | `_ORANGE` in `womens_depth_rows.py` |
| Kids > Girls > Dresses | 8 | 7 Orange, 1 Bright Orange | 48 | `_ORANGE` in `kids_depth_rows.py` |

Thirteen carry the value `Orange` itself, so a filter on that one value finds at least ten; the
two shades are values the catalogue already uses. Each is an ordinary dress of its section's
grammar ("Womens Orange Crepe V Neck Midi Dress", "Girls Orange Tulle Short Sleeve Party Dress"),
with the fit, material, sleeve length and neckline the other dresses state, and is drawn in its
orange. No category, attribute or color value is new. The rows are templates only, like the
rest of both modules, so no derived style copies one into another color.

None is printed: the carrot-print dresses of gen#1511 are white, cream or navy, so they stay out
of `orange dress`.

The Dress type carries one more apparel decoy, an eighth of class 7 (`decoy_apparel._BRAND_DECOYS`),
so its 39 decoys stay at a tenth of its 389 styles (`tests/test_retail_apparel_decoys_311.py`).
Class 7 is the last class a type builds, so no other decoy moves to another exemplar.

`tests/test_retail_orange_dresses_1510.py` holds it on the ceiling build: at least ten dress
products with an `Orange` SKU, at least four in each section, and every dress whose title leads
with an orange shade is that shade in every SKU, sold in at least four sizes and drawn orange.
The search side (`orange dress` showing them in the filtered set) is checked where the catalogue
is served, after the usual catalogue roll.
