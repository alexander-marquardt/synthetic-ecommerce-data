# Car care and car accessories (gen#1206)

Eight types were flat line drawings that filled 7% to 64% of the product area. Each is now drawn
as the product in the textured style of gen#1516. `car_goods_looks.LOOKS` names their looks,
`kit_car_goods` draws the air fresheners, cloths, mitts and the jug, and `kit_car_cabin` the phone
mounts, seat covers, steering wheel covers and sun shades.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Car Air Freshener | a die-cut card on its elastic; a clip on an air vent; a gel can under a slotted lid | 10% to 32% | 58% to 76% |
| Microfiber Towel | a drying towel folded in layers; a pack of folded cloths | 37% to 64% | 71% to 92% |
| Wash Mitt | rows of chenille noodles, or locks of lambswool, on a ribbed cuff | 38% | 63% to 67% |
| Windshield Washer Fluid | a jug with an open handle and a level strip | 14% to 39% | 61% to 69% |
| Phone Mount | a phone held crosswise over the mount's own clip, blade, cup, base or pad | 18% to 30% | 54% to 71% |
| Seat Cover | a front seat with its headrest; a rear bench with three | 37% to 46% | 64% to 87% |
| Steering Wheel Cover | a covered rim round the wheel's spokes and hub | 7% | 58% |
| Sun Shade | pleated or bubble foil; two twist-fold rounds and their pouch; an umbrella; window mesh | 28% to 60% | 55% to 82% |

Every picture was flat and none is now. The fill is the least and the most over every SKU of the
built templates, on the plain sheet. No type needs a floor under half.

- **The record decides, not the title.** `car_goods_looks.params` passes the scent, the cloth's type,
  the fluid's blend and form, the mount's position and hold, and the cover's material. "Vanilla Sky
  Pine Hanging Car Air Freshener" shows pine. Three makes that no field states are read from the
  title: a long arm, wireless charging and bubble foil.
- **Materials.** Faux leather is pleated on a seat and laced on a wheel. Mesh has its holes, canvas
  its weave, neoprene its fine dots, sheepskin its locks, suede its nap, and silicone and rubber
  their molded ridges.
- **Packs.** A cloth pack used to draw three cloths for each one sold. It now draws one cloth for
  each, so a 6 pack shows six.
- **Sizes.** A jug's sizes are drawn between 0.94 and 1.0 of the largest, each at a scale of its own.
- **Color.** The record's color is the card, clip or can, the cloth, the pile, the jug, the mount and
  the cover. On a sun shade it is the binding.
- **Motor Oil and Coolant** share the jug's shape and keep their pictures: they are `technical`.

`tests/test_car_goods_fill_1206.py` holds every SKU to a highlight, a shadow and 50%.

![Each product, before (top) and after (bottom), in three blocks](../images/car-goods-fill-1206.png)
