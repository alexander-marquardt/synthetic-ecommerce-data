# Each product sold in the `tin` shape is drawn as itself (gen#1195)

Nine product types shared the `tin` shape, one flat can at 16% to 40% of the product area for a
single tin. By their records they are unlike things: beans in a can, sardines in a flat tin, oil,
paint, polish, candles, and some that are no tin at all, such as the rooibos in a resealable pouch
and the black shine sponge. Each now has a drawing of its own, lit from the upper left on a ground
shadow.

| Type | Products | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- | --- |
| Coffee | 2 | a round tin with a press-on lid, beans on its label | 25% to 40% | 60% to 63% |
| Fabric Softener | 1 | a low screw-lid tin of softening cream, a jumper on its lid | 40% | 72% |
| Olive Oil | 1 | a tall oblong tin with a pouring spout, an olive branch on its front | 25% to 40% | 63% to 66% |
| Paint | 7 | a lever-lid tin with a wire handle; the label shows the surface it is for, in the shade | 40% | 54% to 71% |
| Scented Candle | 6 | wax and its wick in an open tin, a travel tin with its lid, a bare refill | 40% | 59% to 71% |
| Shoe Care Kit | 6 | each thing the record names, or the black hinged tin | 40% | 57% to 72% |
| Shoe Polish | 7 | a shallow wax tin with a twist key, a deeper cream tin, a sponge in its case | 40% | 62% to 74% |
| Tea | 3 | a square caddy, a gift tin with a ribbon, a resealable pouch | 40% | 62% to 69% |
| Tinned Food | 199 | a ribbed can with a ring pull, a squat fish can, a flat sardine tin | 16% to 84% | 54% to 77% |

Every one of the 427 SKUs was flat before and none is now. The fill is measured on the plain sheet
with `picture_fill_1129.measure`, over every SKU of the built templates, at every pack sold.

![Each type, before (top) and after (bottom)](../images/tins-fill-1195.png)

## Tinned food

The paper label is the record's color. It holds a picture of the food, its name, how it is packed,
the range's name and the size the record states. The border at its two edges is its brand's
(`tin_looks.trim`), so two brands of one food differ before their names are read. A 400 g can keeps the 73
by 110 mm of a real one. A fish can is squat, so it is seen from higher up, over its lid. A pack of
four draws four cans and a pack of three draws three.

## Which product gets which drawing

`tin_looks.LOOKS` names the look by product type and by words of the title, and
`textured_looks.look` asks it for every `tin`. A derived style keeps its template's title after its
own brand and range, so it keeps the look. The last row of a type is the drawing of any other
product of that type. A product type that is not listed keeps the flat can of `kit`.

The smallest size of a line is drawn at 0.95 of the largest (`tin_looks.PACK_BOTTOMS`), so a single
can is not shrunk beside its multipack. An open tin, a paint tin with its handle up and a kit laid
out are not turned by a house style's angle (`tin_looks.LEVEL`).

The drawings are in `kit_tin_foods` (its food pictures in `kit_tin_food_pictures`),
`kit_tin_goods` and `kit_tin_shoe_care`; `kit_tin_parts` holds the steel, the light and the borders
they share.

`tests/test_tins_fill_1195.py` holds every SKU to 50%, a highlight and a shadow, and checks the
looks, the counts, the printed sizes, labels and scents, the colors, the sheet's edge and the
brand's logo.
