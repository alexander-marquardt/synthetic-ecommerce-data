# Household cleaners, air fresheners and car care, each in its own pack (gen#1196)

Ten types drew the one `bottle` of `kit_packs`, tinted: a plug-in diffuser, an aerosol and a car wax
were the same long-necked bottle. Each product now has the container, closure and label it is sold
with. The record's base color is the bottle, or the liquid in a clear one, and its accent the cap.
A label word, range name and scent color in the record are still printed.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Air Freshener | a wall plug-in with its refill in it; an aerosol can beside its cap; a clear room spray under a fine-mist pump | 27% | 55% to 59% |
| Bathroom Cleaner | a waisted trigger bottle with a foam nozzle; the limescale gel in a bottle with a bent neck | 17% to 27% | 55% to 59% |
| Dish Soap | a clear bottle under a lotion pump; the rinse aid under a flip cap | 27% | 54% |
| Floor Cleaner | a handled bottle under a measuring cap | 13% to 27% | 54% to 59% |
| Glass Cleaner | a square refill bottle under a screw cap; a concentrate under a measuring cap; the wine stain remover in a trigger bottle | 27% | 57% to 59% |
| Kitchen Cleaner | a square-shouldered trigger bottle | 17% to 27% | 56% to 59% |
| Surface Spray | a clear, round trigger bottle | 27% | 57% |
| Car Polish | a compound in a straight bottle; a scratch remover's tube, box and pad; a headlight restorer in a waisted bottle | 10% to 27% | 55% to 68% |
| Car Shampoo | a flask with a molded grip, its label by formula; snow foam in a canister with a handle | 10% to 27% | 55% to 61% |
| Car Wax | a glossy bottle broad at the shoulder | 10% to 27% | 54% to 60% |

All 392 pictures were flat and none is now. The fill is the least and the most over every SKU of the
built templates, on the plain sheet. The bottles are drawn broader than most real ones, as the
trigger sprays of gen#1194 are: a bottle as slim as the usual 750 ml one cannot fill half of the
area.

![The 21 drawings, before (top) and after (bottom) in each block](../images/household-car-fill-1196.png)

`household_car_looks.LOOKS` names the drawing by product type and then by the words of the title,
since one type holds unlike things. The words are whole product names: a "Headlight Line Scratch
Remover" is a scratch remover, and a "Ceramic Coast pH Neutral" shampoo is a pH-neutral one. The
drawings are in `kit_home_cleaning.py` and `kit_car_care.py`; `kit_plastic_bottle.py` holds the
parts they share: the molded bottle, a trigger head, a screw cap, a flip cap and the label.

Only the lemon surface spray, a single product, has its scent on its label. The other packs are sold
in several scents, and a derived style keeps the drawing.
A line's sizes are drawn between 0.95 and 1.0 of the largest, each at a scale of its own.

`tests/test_household_car_fill_1196.py` holds every SKU to 50%, a highlight, a shadow, the record's
colors and words, its sheet and its logo's clearance. It checks that no other product takes one of
these drawings, and holds Foundation to the bytes it had.
