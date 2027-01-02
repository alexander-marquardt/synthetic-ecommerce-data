# Floor mats, trunk liners and leather gift sets (gen#1206, gen#1192)

Three types filled half of the product area and were still flat. Each is now drawn in the textured
style of gen#1516. `mat_gift_looks.LOOKS` names their looks, `kit_car_mats` draws the mats and the
liners, and `kit_leather_gifts` the gift sets.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Floor Mat, front pair | two shaped mats, the passenger's a mirror image of the driver's | 55% | 68% |
| Floor Mat, 4-piece set | the front pair and two notched rear mats | 55% | 70% |
| Trunk Liner | a molded tray; a sheet of woven cloth; a quilted liner with its flap | 59% to 64% | 78% to 82% |
| Gift Set (`wallet`) | two leather pieces in an open presentation box | 60% | 88% |

The fill is the least and the most over every SKU of the built templates, on the plain sheet. No
type needs a floor under half.

- **A set shows its mats.** Every picture showed one mat. The SKU's `coverage` now says how many are
  drawn: two for a front pair, four for a 4-piece set.
- **The record decides, not the title.** `mat_gift_looks.params` passes the material, the mat's and
  the liner's type and the coverage. "Carpet Saver All-Weather Rubber Floor Mats" are rubber.
- **Materials.** All-weather rubber has deep channels, a trim-to-fit mat its cutting lines, and the
  thermoplastic liner a raised lip. Nylon carpet has a bound, sewn edge. Plush carpet is brushed in
  stripes, and its driver's mat has the heel pad its title names.
- **Trunk liners.** The tray has walls and a tread. The waterproof cloth holds beads of water. Only
  the liner sold with a bumper flap has one; the plain cloth used to be drawn with it too.
- **Gift sets.** The pieces are the ones the record names: a wallet and a card holder, or a card
  holder and a coin purse.
- **Not drawn:** the vehicle size of a trunk liner, as before.

`tests/test_mats_gifts_fill_1206.py` holds every SKU to a highlight, a shadow and 50%.

![Each product, before (top) and after (bottom), in two blocks](../images/car-mats-gifts-fill-1206.png)
