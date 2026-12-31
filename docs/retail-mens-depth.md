# Retail clothing depth: the Mens slice (gen#310)

`src/synthetic_ecommerce_data/domains/retail/mens_depth_rows.py` adds Mens trousers and chinos, shirts, polo
shirts, coats and jackets, suits and tailoring, underwear and socks as distinct products, each
with fit, material and, where it applies, collar and sleeve length. The floors are pinned by
`tests/test_retail_mens_depth_310.py` over `scale.templates()`. Knitwear is gen#309; Womens and
Kids are later slices.

## Text-match decoys (gen#294)

Every added type carries three decoys of each of six classes, 216 in all: class 3 (an audience
word) is left out, because `decoy_apparel_words.AUDIENCE_TYPES` holds no Mens type and no men's
title borrows a women's or kids' word (#783). Until gen PR #306
(`decoy_rows.TABLE`) merges they are registered in `mens_depth_rows.TABLE`, with the class, the
misleading word, the query it targets and the policy that repairs it.

A decoy sits in a leaf its fields agree with (a "Wool-Free Coat" is not in Wool Coats), spread
over the type's sibling leaves, and carries the sleeve length of its leaf. Its color field is its
one true color: `main_colors.complete` skips decoys, and the real Socks rows offer Yellow. The
product floors count decoys; the tests also hold a floor without them.

| Class | Decoy | Example |
|---|---|---|
| 1 color | a trim names another color | "Mens White Chinos with Red Waistband" is white |
| 2 category word | another category's noun as a modifier | "Mens Shirt Collar Blazer" |
| 4 feature absent | a feature named and missing | "Mens Wool-Free Coat" |
| 5 shade in the description | a fancy title, the shade in the text | "Mens Moonbeam Chinos" are Ivory |
| 6 incidental word | a range name, carried as a `range` attribute | "Mens Kettle Hill Chinos" are not kettles; a range is a place, never a color (#446) |
| 7 invented brand | a brand holding a color or category word | "Black Curlew", "Yellow Plover", "Jacket Wren" |

The three class 7 brands each have a house style whose lockup text is the brand name. The text
agreement check (`standard.text_contradictions`) treats the document's brand as its own value, so
a brand such as "Black Curlew" is not read as naming a color.

## Suits and tailoring (gen#215)

`Mens/Suits & Tailoring` holds five product types, each drawn as its own shape by
`src/synthetic_ecommerce_data/domains/retail/kit_suits.py` (`suit_jacket`, `suit_trousers`, `waistcoat`,
`dinner_suit`) and `kit_formal_accessories.py` (`formal_accessory`,
[suits-fill-1204](retail-prototype/suits-fill-1204.md)), and each carrying its own decoys (the same six classes):

| Type (`product_type`) | Leaf | Key attributes (structured) | Shape params | SKUs |
|---|---|---|---|---|
| Suit Jacket | Suit Jackets, Blazers | `fit`, `material`, `lapel`, `buttons`, `occasion` | `fit`, `lapel`, `buttons` (two or three) | color x chest x `length` (Short, Regular, Long) |
| Suit Trousers | Suit Trousers | `fit`, `material` | `fit` | color x waist x `inside_leg` (Short/Petite, Regular, Long) |
| Waistcoat | Waistcoats | `fit`, `material`, `buttons` | `fit`, `buttons` | color x chest |
| Dinner Suit | Dinner Suits | `fit`, `material`, `lapel` | `fit`, `lapel` | color x chest |
| Formal Accessories | Formal Accessories | `material`, `accessory_type` (tie, bow tie, braces, cummerbund, pocket square) | `item` | color |

The kit draws three cuts (slim, tailored, regular), so a record of fit `Relaxed` is drawn regular.

Suit Trousers, Waistcoat, Dinner Suit and Formal Accessories are registered through spec files
(`type_specs/suit_trousers.py`, `waistcoat.py`, `dinner_suit.py`, `formal_accessories.py`, gen#351),
which read their generated rows and decoys back with `mens_depth_rows.spec_rows` and
`spec_decoys`; `mens_depth_rows.docs()` leaves them out. Suit Jacket is not yet a spec. A
one-size accessory states no `size` (the accessory convention, gen#207), so a Formal Accessories
SKU carries none.

A matching set is a jacket, trousers and waistcoat sharing one `suit_set` name, one brand, one
cloth (`material`), one fit and the same colors (`mens_depth_rows.SETS`, ten sets). The women's
trouser suit and the boys' suit (age sizes, two or three pieces) are in
[retail-suit-sets.md](retail-suit-sets.md). The trouser leg and the jacket length are SKU axes,
not style attributes, under the legwear rule of [retail-prototype.md](retail-prototype.md)
(gen#206): see the last paragraph of [retail-suit-sets.md](retail-suit-sets.md).
