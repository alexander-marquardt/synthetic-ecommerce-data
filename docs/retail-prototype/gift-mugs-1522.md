# Gift mugs, everyday mugs and mugs that are both (gen#1522)

Before this change, every mug sat at both `Home > Kitchen & dining > Drinkware > Mugs` and
`Gifts > Mugs & drinkware`. A search for `mugs` reached only the Home node, because the Gifts node
was not named Mugs. The maintainer asked that some mugs be gifts, some be like any other kitchen
item and some be both. Now the mugs come in three kinds:

| Kind | Path | Products | SKUs (ceiling build) |
|---|---|---|---|
| Gift only | `Gifts > Mugs` | 15 | 90 |
| Everyday only | `Home > Kitchen & dining > Drinkware > Mugs` | 87 | 209 |
| Both | `Gifts > Mugs`, then the Home path | 7 | 42 |

- **The Gifts node is `Gifts > Mugs`** (`gifts_rows.MUG_PATH`), so the word `mugs` names a node in
  each tree. The two nodes overlap (the mugs at both paths) but neither holds all of the other.
- **Gift mugs** (`type_specs/gift_mug.py`) print a slogan or an occasion: Have a Lovely Day,
  Happy Birthday, You're the Best, World's Okayest Boss, Thank You Teacher, Happy Retirement,
  New Dad, Best Mum Ever, Best Grandad Ever, Mr and Mrs, Love You Lots, two birthday mugs of
  invented parody films, Star Warts and Lord of the Rinks (made-up names only), and a Barry
  Plotter Birthday mug ([the range](barry-plotter-925.md)). A personalised
  initial mug is a gift mug too. Each description says who the mug is for and the occasion, and
  each says gift.
- **Mugs at both paths** are the everyday mugs that are good gifts too (`gift_mug.EVERYDAY`): a
  handmade glazed mug, a hand-thrown spotted mug, a satin glaze stoneware mug, a fine ceramic mug,
  the enamel mugs and a spotted pattern mug, several sold in a gift box or tin. `multi_path.py`
  gives a mug at `Gifts > Mugs` its Home path only when `gift_mug.everyday_ids()` names it.
- **Everyday mugs** are every mug at the Home path (the tableware lines, the graphic mugs and the
  Barry Plotter mugs among them, and the two decoys of `decor_rows.py`). None gets a second path.

`tests/test_gift_mugs_1522.py` holds each mug to one of the three kinds, the SKU counts to the
issue's sizes, the mugs at both paths to `EVERYDAY`, and each gift description to its recipient,
and it checks that each slogan is printed as text on the drawing.

## The drawings

`gift_mug` draws a glazed body with a ground shadow and an empty, glazed inside: glossy ceramic,
speckled stoneware on a bare clay foot, or enamel with a steel rim. A gift mug prints its slogan as
text on the glaze (the row's `slogan` param), white on a dark mug and dark on a light one, so the
words can be read. gen#1194 redrew it ([before and after](textured-looks-1559.md)). Every mug row
of the spec as gen#1522 drew it, in the six SKU colors in turn:

![The gift_mug rows after gen#1522](../images/gift-mugs-1522.svg)
