# Goga Cola and Schlepsi Cola: two made-up cola brands (#1462)

**In short:** Goga Cola and Schlepsi Cola, two made-up cola brands in the soft drinks (#1462).

The demo maps a shopper's cola words to products with a synonym, and no brand in the catalogue was a
cola. `Goga Cola` and `Schlepsi Cola` are invented (`grocery_families.GOGA_COLA`, `SCHLEPSI_COLA`),
and no field of any product holds a real cola's name: the synonym lives in the product repo
(elastic/prism-retail-and-industrial#238).

Each brand sells five products under Food & Drink > Drinks > Soft Drinks, titled with the brand and
the flavor (`Goga Cola Zero Sugar`): Original, Zero Sugar, Diet, Cherry and Vanilla. Each product has
six packs, its variants: 330ml, 500ml, 1.5L, 2L, 6 x 330ml and 12 x 330ml. That is 30 SKUs a brand.

- **The brand is the range.** The families `GGC` and `SLC` name the brand as their own range word
  (`Family.brand_range`), so a title carries no invented place word. Each flavor is built once, at
  every build size, with no random draw, so no other product moves.
- **Sugar.** Zero Sugar and Diet list sweeteners and no sugar, and carry nutrition grade B
  (`F.grade`); the other three are grade E.
- **The label.** `drink_liveries.LIVERIES` holds each brand's printed label: Goga red with a cursive
  "Goga" in pen strokes, Schlepsi blue with an amber disc of bubbles. `kit_soft_drinks` prints it on
  the can, the bottle's wrap and cap, and the multipack's carrier, over a band in the flavor's color
  that names the flavor. Both marks are drawn by code and copy no real logo.
- **The 12-pack.** A pack of nine cans or more stands in three rows
  (`kit_soft_drinks.THREE_ROWS`), so its cans are not drawn small. A multipack's card is a shade
  darker than its cans, so the two read apart.

![Goga Cola can](../images/goga-cola-1462-can.svg) ![Goga Cola 12-pack](../images/goga-cola-1462-12-pack.svg) ![Schlepsi Cola can](../images/schlepsi-cola-1462-can.svg) ![Schlepsi Cola bottle](../images/schlepsi-cola-1462-bottle.svg)

`tests/test_cola_brands_1462.py` pins all of it.
