# Coffee, seasoning, baby food, bath salts, candles, diffusers and storage jars (gen#1196)

Seven types drew the one `jar` of `kit`, tinted: Coffee, Seasoning, Baby Food, Bath Salts, Scented
Candle, Air Freshener (its reed diffusers) and Storage Jar. Each product now has a look of its own,
picked by its type and the words of its title in `jar_goods_looks.LOOKS`. `kit_jar_goods` and
`kit_jar_scents` draw them, and `kit_dry_jar_parts` holds the glass, the grain of what is in it, the
label and the screw lid. The record's color is what the jar holds; a potted candle's is its
stoneware, and an empty storage jar's its glass.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Coffee, instant | a waisted glass jar of granules under a ribbed lid | 23% to 36% | 57% to 60% |
| Coffee, ground | a straight glass jar of fine grounds under a metal lid; hazelnuts printed on a hazelnut one | 23% to 36% | 60% to 64% |
| Seasoning | a rub in a flip-top shaker; whole peppercorns in a spice jar; fried onions in a tub | 23% to 36% | 55% to 64% |
| Baby Food, 120g | a squat jar of purée under a twist lid, its flavor printed on it | 15% | 63% |
| Baby Food, 4 x 120g | four of them | 78% | 83% |
| Bath Salts | crystals in the line's own form of jar, lid and emblem | 28% to 45% | 57% to 72% |
| Scented Candle | a lit tumbler of wax; also a three-wick glass, a boxed set of three votives, a stoneware pot, a pillar on a dish and a kit of three | 13% to 36% | 57% to 89% |
| Air Freshener | a reed diffuser with its eight reeds, before its carton | 36% | 69% |
| Storage Jar | an empty glass jar with a clip lid and a rubber seal | 13% to 36% | 54% to 64% |

All 401 pictures were flat and none is now. The fill is the least and the most over every SKU of the
built templates, on the plain sheet.

The smallest size of a line is drawn at no less than 0.94 of its largest (a candle 0.93, a storage
jar 0.91), in `jar_goods_looks.PACK_BOTTOMS` and `BOTTOMS`. The records do not mention the
diffuser's carton. A candle and a diffuser print their scent under the word, so two of one color
can be told apart. A product with no label word prints a picture in its place. One decaf coffee's
color is its pack's orange, so its lid is orange and its granules are brown.

A lit candle and an open diffuser stand level in every house style (`jar_goods_looks.LEVEL`, read by
`orientation.level_because`). The closed jars keep their tilt.

`tests/test_jar_goods_fill_1196.py` holds every SKU to a highlight, a shadow and 50%, and the pictures
of the other `jar` types to the bytes they had before. A slice that redraws one takes its line out of
`KEPT` there.

![The seven types, before (top) and after (bottom), in two blocks](../images/other-jars-fill-1196.png)
