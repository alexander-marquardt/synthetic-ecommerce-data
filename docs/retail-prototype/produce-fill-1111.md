# Produce that fills its picture (gen#1111)

A pack of loose fruit or vegetables (`kit_produce.produce_pile`: loose, in a net or in a
clear bag) is drawn big, round and fresh. Each layout in `PILES` (1 to 7 fruits) gives its
fruits one size, and every fruit is scaled to the same painted area at that size whatever its
own shape's size, so a lemon and a grape fill the same space. Each fruit carries a gloss (a
radial highlight up-left and a shade down-right over its body), and the pile stands on a
`class="ground"` shadow, which stays flat when the pile is turned (gen#1182, docs/images.md). The
bag and the net are enlarged round the bigger pile.

**Fill is measured against the product area**, the plain sheet's 344 x 334 box
(`house_styles.TURN_AREA`), and counts only the fruits (`<g class="fruit">`): a bag's film, a
net, a tag and the shadow do not count. `sheet_cover.cover` rasterizes the SVG on a grid and
returns the painted share of a box. A share of the whole 400 x 400 image cannot reach one half
for a round fruit once a house style frames it, so the contact sheets report both.

| shapes | floor | measured (counts 3-7, and 1-2 for a round body) |
|---|---|---|
| orange, lemon, apple, strawberry, tomato, onion, potato | 0.50 | 0.52 to 0.79 |
| banana, carrot, cherries, 3 to 7 (a hand, a bunch, a heap) | 0.50 | 0.51 to 0.71 |
| banana, carrot, cherries, 1 or 2 alone | 0.25 | 0.28 to 0.43 |

`tests/test_produce_fill_1111.py` pins the floors over every `FRUIT` x pack form x count, the
gloss on each fruit and the ground shadow.

**Each product's fruit is its own (gen#1311).** Before it, every product of one fruit drew one
fixed figure, so a search for "orange" showed the same orange in a few frames. `produce_variation.of`
now hashes the product id into five levers, each within the fruit's natural range: shade (the hue
turned up to 10 degrees, lightness up to 0.06), size (0.92 to 1.08), shape (one axis 0.92 to 1.0 of
the other, a lean up to 3 degrees), leaf and stem (0, 1 or 2 leaves drooping up to 24 degrees, the
stem leaning up to 10), and surface (each dimple, seed or eye and the highlight moved). A motif
marks its parts `class="leaf|stem|speck|shine"` and `produce_variation.vary` acts on the marks, so
no fruit is varied by its own code. The smallest size is the figure as drawn and the other axis of
a squash is drawn longer, so a varied pile still holds its floor: over 40 product ids per fruit and
count, the lowest fill is 0.97 of its floor, where the one fixed figure's was 0.93. A hand, a bunch
or a heap keeps the motif's size, shape and stem (`kit_produce.arranged`), since it is fitted whole
to its room. Every SKU of a product shares its fruit (`grocery` seeds a punnet by the product id
too). `tests/test_produce_variation_1311.py` checks that two products of one type differ in at least
3 of the 5 levers on 95% of pairs, measured on the drawn fruit, and that each lever stays in range.

The tiles below are released images, not new renders. Before is `images-528823-20261202b`
(generator 8ede2c5c), drawn before gen#1311's no-dash fix (#1313) and variation (#1321). After is
`images-528823-20261204` (generator 588c309b, which contains both), the bundle
elastic/prism-retail-and-industrial pins. Each sheet covers one search word, orange (`GRC-ORA-`),
apple (`GRC-APP-`) or lemon (`GRC-LEM-`): the first 12 fresh-fruit products by id, and for each
product its first SKU file by name, read unchanged from each `images.tar.gz`. Both bundles hold
the same files for these products. The SVG sheet places each file at 200 px with its product id
underneath, and `rsvg-convert` turns it into the PNG.

![Orange products before gen#1311: one fixed orange per frame, Freshfold's dashed](../images/produce-search-1311-orange-before.png)

![Orange products after gen#1311: each product its own shade, size, shape, leaf and stem](../images/produce-search-1311-orange-after.png)

![Apple products before gen#1311](../images/produce-search-1311-apple-before.png)

![Apple products after gen#1311](../images/produce-search-1311-apple-after.png)

![Lemon products before gen#1311](../images/produce-search-1311-lemon-before.png)

![Lemon products after gen#1311](../images/produce-search-1311-lemon-after.png)

**A banana, carrot or cherry pile has its own arrangement (slice 3, first cut).** `PILES`' grid
leaves a long or forked fruit's box mostly empty (0.38 to 0.57 before), so three or more of
them are laid out by `kit_produce.ARRANGE` and the whole arrangement is scaled to fill `ROOM`:

- a **hand** of bananas: every banana turns about its stalk, fanned over 55 degrees, so the
  hand hangs from one crown;
- a **bunch** of carrots: every carrot turns about its top, the tops side by side and the roots
  fanned out, the middle carrot in front; each carrot carries filled leafy tops
  (`CARROT_TOPS`) under its frond lines, so the bunch is green at its tie;
- a **heap** of cherry pairs in rows narrowing to the top (`HEAP_ROWS`): the front row stands
  stalk up over the fruit behind it, and each pair behind lies stalk down, its stalk hidden.

Each fruit still turns a little by the product's hash (`jitter`), so two products' hands
differ. The test also checks that a hand's stalks meet (they span at most a quarter of what its
tips span) and that a bunch's tops are tied closer than its roots spread. One or two long
fruits alone (a Single banana) keep slice 1's drawing and its 0.25 floor. The punnet and the
single motifs follow in slice 4 below, and distinct heaps for the small-fruit weights in slice 5.

![Banana, carrot and cherry piles of 1 to 7 before the arrangements](../images/produce-arranged-1111-before.png)

![Banana, carrot and cherry piles of 1 to 7 as a hand, a bunch and a heap](../images/produce-arranged-1111-after.png)

**Each carrot product draws its own bunch of its own kind (gen#1387, slice 1).** The bunch above
was one figure: every carrot pack is three or more carrots, the fit to `ROOM` undid #1311's size
and shape levers (`arranged` resets them), the carrot had no leaf to vary and the fan took no
seed, so every carrot product drew the same bunch in a hue a few degrees apart. `kit_carrot.look`
now hashes the product id into a `Look`: the root's girth, length, tip and bend; its top (a long
feathery fern, a short tuft, a few stalks, or cut off) with its own height and spread; and how
the bunch lies (a fan tied at its tops, a row side by side, or a crossed pile), with its own
opening and turn. A fan or heap needs five roots; three or four lie in a row.

A kind the title names (`kit_carrot.KIND_WORDS`, read by `kind_of` from the title's words, never
named per product) sets the ranges the id picks from, so two Chantenay products are two different
short, broad carrots:

| kind | girth | length | tops | laid as |
|---|---|---|---|---|
| plain | 1.0 to 1.4 | 200 to 260 | any | any |
| rainbow (purple, yellow, white and orange roots) | 1.0 to 1.3 | 200 to 240 | any | any |
| Chantenay | 1.7 to 2.0 | 120 to 150 | any | any |
| baby | 1.05 to 1.25 | 110 to 140 | none or a tuft | a heap, two to a tier |
| large | 1.5 to 1.7 | 280 to 320 | a tuft, stalks or none | any |

A bunch still holds the 0.50 floor. Its roots are spaced to the room's shape (`spaced`), and
`kit_produce._bunch` measures each drawing with `sheet_cover.cover` and takes the first of
`kit_carrot.STEPS` that paints `FILL` (0.51) of the product area: as drawn, then the roots up to
1.2 times wider, then a tall sparse top cut to 0.8 and 0.65 of its height. Most bunches hold it
as drawn; the steps are fixed, so a product draws the same bunch every build. Over 40 product ids
x every kind x 3 to 7 roots (the roots alone are measured, so the pack does not change it), none
is under the floor: the least is 0.50, and the mean by top or by arrangement 0.63 to 0.71.
`tests/test_carrot_look_1387.py` pins twenty ids drawing twenty different bunches, a fan's roots
splaying wider at their tips than at their crowns, the build's carrots each drawing their title's
kind, rainbow roots in three or more colors, the kinds' order (Chantenay the least long for its
width, baby the shortest, large the biggest) and the floor for every kind and count. A carrot
bunch is no longer always tied at its tops (a row or a crossed pile is not), so
`test_produce_fill_1111.py`'s tied-tops check now holds bananas only.

**Each potato and onion product draws its own pile of its own kind (gen#1387, slice 2).** Every
potato pack in the build was a bag of 6 and every onion pack a bag of 3, each one fixed motif on
`PILES`' one grid, so every potato product drew one picture and every onion product another:
#1311's levers (a few degrees of hue, under 8% of size and squash, a 3 degree lean) were too
small to see at tile size. `kit_pile_look.look` now hashes the product id (blake2b: crc32 is
linear, and moved every field of one name length alike) into a `Look`: the body's form (a potato
round, oval, long or kidney; an onion a globe, flat or a torpedo), its width over its height and
its lumps; a potato's skin (smooth, russet, patched or flaky) and eyes, or an onion's neck (long,
short or trimmed) and root; and how the pile lies (tidy, tumbled each its own way, or turned
whole), mirrored or not.

A kind the title names (`kit_pile_look.KIND_WORDS`, read by `kind_of` from the title's words)
sets the ranges the id picks from, its paint and one fruit's weight, so a kilo of baby potatoes
is more, smaller potatoes and a kilo of baking potatoes fewer, larger ones (`fruit_count`,
`weight_counts`):

| fruit | kind (title words) | one fruit | forms | skin or neck | most drawn |
|---|---|---|---|---|---|
| potato | plain | 180 g | any | any | 7 |
| potato | baby (baby, new, salad) | 40 g | round, oval | smooth, flaky | 10 |
| potato | baking (baking, jacket, large) | 300 g | long, oval | russet, smooth | 7 |
| potato | red | 180 g, red skin | round, oval | smooth, patched | 7 |
| onion | plain | 150 g | any | any | 7 |
| onion | shallot | 40 g | a tall shallot | long, short | 10 |
| onion | large (Spanish, large) | 300 g | globe, flat | short, trimmed | 7 |
| onion | red | 150 g, red skin | globe, flat | any | 7 |

Past 7 a small kind lies on `SMALL_PILES` (8 to 10). A pile still holds the 0.50 floor:
`kit_produce._looked` takes the first of `kit_pile_look.STEPS` that paints `FILL` (0.51) of the
product area: as drawn, then tidy, then a long, flat or tall body drawn half as far from round
(a long neck short), then round (a neck trimmed). Over 20 product ids x every kind x every count
it draws, in a bag, none is under the floor: the least is 0.51. In the build, a potato line
draws 3 (baking), 6 or 8 (baby) and an onion line 2 (Spanish) or 3. `pack_copies.pile_count`
passes the kind on, so a second SKU keeps its kind's count. `tests/test_pile_look_1387.py` pins
twenty ids drawing twenty different piles with every skin or neck and lay, the title words, the
build's piles drawing their title's kind, smaller baby and shallot fruit and larger baking and
Spanish ones at one weight, red kinds' red paint, the floor for every kind and count, and the
counts by weight.

**The released carrots, potatoes and onions, before and after (gen#1387, slice 3).** The tiles
below are released images, not new renders. Before is `images-572935-20261216` (generator
44b5e9b0, before #1390); after is `images-572931-20261218` (generator 7700e23a, the merge of
#1391, which contains #1390). elastic/prism-retail-and-industrial publishes both, from v3's
catalogue load. Each sheet covers one search word: carrot (`GRC-CAR-`), potato (`GRC-POT-`) or
onion (`GRC-ONI-`). It shows the first 12 products by id, and for each product its first SKU
file by name, read unchanged from each `images.tar.gz`, as gen#1311's sheets above. Across the
two bundles' `images.manifest.gz`, every file of the three types changed and none was added or
dropped: 46 carrot files (`GRC-CAR-0001` to `GRC-CAR-0023`, two SKUs each), and 46 potato and
46 onion files the same way. Before, every carrot product drew one upright bunch under one fern,
only tilted and tinted. After, each draws its own bunch: the two rainbow bunches (GRC-CAR-0002
and 0003) have purple, yellow, white and orange roots, the baby bunches small topless roots, and
the roots' thickness, top and lay differ from tile to tile. Each potato and onion product draws its
own pile, and red, new, white and Spanish draw their kind.

![Carrot products before gen#1387: one bunch, one fern, one tilt](../images/produce-search-1387-carrot-before.png)

![Carrot products after gen#1387: each product its own roots, top and arrangement, rainbow and baby drawn as named](../images/produce-search-1387-carrot-after.png)

![Potato products before gen#1387](../images/produce-search-1387-potato-before.png)

![Potato products after gen#1387](../images/produce-search-1387-potato-after.png)

![Onion products before gen#1387](../images/produce-search-1387-onion-before.png)

![Onion products after gen#1387](../images/produce-search-1387-onion-after.png)

**The punnet and the single motifs fill their picture too (slice 4).** Before it, a punnet
(`kit_punnet.punnet`, the GRC-VEG lines) drew eight small items peeking over an opaque tray
under a wide label band, and a fruit or vegetable motif drawn alone (`kit_motifs`: orange,
lemon, apple, strawberry, cherries, carrot, mushroom; a strawberry plant's or a growing kit's
picture) covered 0.12 to 0.35 of the product area.

- A **punnet** is a heap of 16 items (`HEAP`) behind a clear tray: the back row stands over
  the rim and the rest shows through the tray's film. Every item is drawn to the same painted
  area (`ITEM_AREA`) whatever its own size, no longer than `ITEM_LONGEST`, and a baby carrot
  or a bean is drawn chunkier (`STRETCH`). Each carries the produce kit's gloss, and the label
  is a small sticker on the tray's front (`class="label"`).
- Each **motif** is redrawn large, keeping its highlight; the carrot lies on the diagonal with
  filled leafy tops. A produce pile keeps drawing the small fruit its layouts are in the units
  of (`kit_motifs.PILE_FRUIT`), so no pile changes.

| drawing | floor | before | after |
|---|---|---|---|
| punnet, produce shown (not under the label), each of 7 `PRODUCE` | 0.50 | none measurable: under 0.35 with the tray | 0.51 to 0.58 |
| orange, lemon, apple, strawberry, cherries, mushroom motif | 0.50 | 0.19 to 0.35 | 0.53 to 0.55 |
| carrot motif (long, drawn alone) | 0.25 | 0.12 | 0.29 |

`tests/test_produce_fill_1111.py` pins both floors, and checks that nothing opaque but the label
is drawn over a punnet's produce. Distinct heaps for the small-fruit weights follow in slice 5.

![Punnets and fruit and vegetable motifs before slice 4](../images/produce-punnet-motifs-1111-before.png)

![Punnets and fruit and vegetable motifs after slice 4](../images/produce-punnet-motifs-1111-after.png)

**Each SKU draws its own pack (slice 2).** A grocery line's drawing is made from its first
pack, and before slice 2 every other SKU kept it: a Single lemon drew a pile of 3, a 1 kg bag
drew the Single's 3 loose fruit, and a 4 pack lay loose. `kit_produce.sku_pile` now reads a pack's
form and count from its own `pack_size` (`pack_form`: a Single lies loose, a count pack is netted,
a weight is bagged) and its `units_per_pack` or `net_weight_g`; `grocery._drawing` uses it for the
first pack and `pack_copies.pile_count` for every other. `fruit_count` draws a count pack from 1
(a Single is one fruit) and clamps only a weight to 3-7. `pack_scale.factor` gives a
`produce_pile` no factor: its count shows its size, where a factor set a Single's count of 1
against 1 kg's 1000 g and drew the one fruit at 0.6.

A product of one pack (PLT-LEMONS, the class-model and authored piles) keeps its own pile.
**A line's weights are counted together (slice 5).** A weight's own count is its grams over one
fruit's, clamped to 3-7, so before slice 5 a line of small fruit (grapes, berries, cherries,
carrots), whose every weight holds 7 or more, drew one identical 7-fruit bag at 250g, 500g and
1kg. `kit_produce.weight_counts` now counts a line's weights together: the largest draws its own
count; a smaller weight whose own count reaches 7 draws `FEWER_PER_HALVING` (2) fewer per halving
below the largest; and every weight draws at least one fewer than the next size up, never below 3.
`grocery._drawing` and `pack_copies.pile_count` pass `sku_pile` the line's weights. A weight under 7
keeps its own count (onions 500g / 1kg still draw 3 / 7, potatoes 1kg / 2kg 6 / 7), and a line of
one weight draws as before.

| line | weights | fruits before | fruits after | share of the product area after |
|---|---|---|---|---|
| GRC-GRP-0001 grapes | 250g / 500g / 1kg | 7 / 7 / 7 | 3 / 5 / 7 | 62% / 67% / 70% |
| GRC-BLK-0001 blackberries | 150g / 300g | 7 / 7 | 5 / 7 | 71% / 70% |
| GRC-CHY-0001 cherries (pairs) | 250g / 400g / 500g | 7 / 7 / 7 | 5 / 6 / 7 | 52% / 63% / 70% |
| GRC-CAR-0001 carrots | 500g / 1kg | 7 / 7 | 5 / 7 | 69% / 71% |

`tests/test_produce_served_1111.py` pins it over every GRP, BLK, CHY and CAR line of a grocery
build: each line's weights serve distinct pictures, a larger weight more fruits, each at half the
product area or more; and `weight_counts` on its own for grapes, cherries, carrots, onions,
potatoes and one lemon weight.

![GRP, BLK, CHY and CAR weight packs before slice 5: one picture per line](../images/produce-weights-1111-before.png)

![GRP, BLK, CHY and CAR weight packs after slice 5: a heap per weight](../images/produce-weights-1111-after.png)

`tests/test_produce_served_1111.py` pins it over `image_release.render`'s plain-sheet output for
the lemon, orange, apple and onion lines and PLT-LEMONS: each pack's own count and form, a
different count per pack of a line, no `pack_scale` factor, and fruit over half the product area.

| SKU | before slice 2: fruits, factor, product area | after |
|---|---|---|
| GRC-LEM-0001 Single / 4 pack / 1kg | 3 at 0.6, 21% / 4 at 0.6, 26% / 3, 58% | 1, 56% / 4 netted, 71% / 7 bagged, 61% |
| GRC-ORA-0001 Single / 4 pack / 1kg | 3 at 0.6, 23% / 4 at 0.6, 26% / 3, 64% | 1, 58% / 4 netted, 73% / 5 bagged, 68% |
| GRC-APP-0001 Single / 4 pack / 1kg | 3 at 0.6, 24% / 4 at 0.6, 26% / 3, 66% | 1, 59% / 4 netted, 73% / 6 bagged, 74% |
| GRC-ONI-0001 500g / 1kg | 3 at 0.79, 39% / 3, 61% | 3, 61% / 7, 66% |
| PLT-LEMONS (a bag of 4) | 68% | 68% (unchanged) |

Served before and after slice 2 (house style on, captions give both shares):

![Served produce before gen#1111 slice 2](../images/produce-served-1111-before.png)

![Served produce after gen#1111 slice 2](../images/produce-served-1111-after.png)

Slice 1's served images (`image_release.render`), share of the whole image the fruit paints:

| SKU | before | after slice 1 |
|---|---|---|
| GRC-LEM-0011 Single / 4 pack / 1kg | 1.6% / 2.2% / 4.4% | 10.8% / 13.2% / 29.9% |
| GRC-ORA-0001 Single / 4 pack / 1kg | 1.9% / 2.5% / 5.1% | 12.8% / 14.5% / 35.3% |
| PLT-LEMONS (a bag of 4) | 4.9% | 30.5% |

Before:

![Produce piles before gen#1111](../images/produce-fill-1111-before.png)

After slice 1:

![Produce piles after gen#1111 slice 1](../images/produce-fill-1111-after.png)
