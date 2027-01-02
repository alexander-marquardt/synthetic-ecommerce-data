# Each product sold as a pouch is drawn as itself (gen#1194)

**In short:** each product sold as a pouch fills its picture. A pouch's look is picked by its title too, in `pouch_looks.LOOKS`.

Nine product types shared the `pouch` shape, one flat zipped bag at 40% of the product area. By
their records the 28 products are different things: the Dish Soap row is a 2 kg bag of dishwasher
salt, the Foot Cream row is a pair of foot peel socks, and Travel Cases holds a laptop sleeve, a
passport pouch and eight others. Each product now has a drawing of its own, lit from the left on a
ground shadow.

| Type | Products | Fill before | Fill now |
| --- | --- | --- | --- |
| Dish Soap | a bag of dishwasher salt | 40% | 78% |
| Foot Cream | a sachet and its pair of peel socks | 40% | 71% |
| Gift Set | a make-up set, a velvet drawstring set, a beach bag set | 40% | 70% to 74% |
| Hospital Bag | a zip bag and its eight items | 40% | 70% |
| Make-Up Bag | quilted, gathered, for a lipstick, for brushes | 40% | 65% to 78% |
| Travel Cases | two bra cases, a card case, a laptop sleeve, a gift card case, a nightwear case, a memory card wallet, a cosmetic case, a passport pouch, an organizer | 40% | 67% to 78% |
| Travel Set | six minis in a clear bag | 40% | 72% |
| Waist Bags | a leather belt bag, a phone armband, a running pack, a half-moon bag, a canvas bag | 40% | 59% to 70% |
| Wash Bag | waffle cotton, coated nylon with a mesh pocket | 40% | 74% to 77% |

Every one of the 39 SKUs was flat before and none is now. The fill is measured on the plain sheet
with `picture_fill_1129.measure`, over every SKU of the built templates. No type sells a second
size or pack.

![Each product, before (top) and after (bottom)](../images/pouches-fill-1194.png)

## Which product gets which drawing

`pouch_looks.LOOKS` names the look by product type and by words of the title, and
`textured_looks.look` asks it for every `pouch`. A derived style keeps its template's title after
its own brand and range, so it keeps the look. The last row of a type is the drawing of any other
product of that type. A product type that is not listed keeps the flat pouch of `kit_round4`.

The drawings are in `kit_pouch_bags` (wash, make-up and waist bags), `kit_pouch_sets` (sets, salt
and socks) and `kit_pouch_cases` (travel cases). `kit_pouch_parts` holds what they share: the
light, the zips and straps, and the small goods of a set. A set draws one `class="item"` group for
each item its record counts. A product with no label no longer has a blank panel.

`tests/test_pouches_fill_1194.py` holds every SKU to 50%, a highlight and a shadow, and checks the
looks, the item counts, the labels, the colors, the sheet's edge and the brand's logo.
