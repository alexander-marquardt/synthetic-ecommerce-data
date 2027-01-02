# Bags of nuts and popcorn that show what they hold (gen#1515)

**In short:** nuts, popcorn and coconut chips draw a `snack_bag` (a foil bag, its contents in a window and spilled in front).

Before gen#1515 every Nuts & Popcorn product was a flat outline with a label: the grocery kit's
generic `bag` (one was the `pouch`), under half of the product area, with no nut or kernel in
sight. Every one is now a **`kit_snacks.snack_bag`**: a foil bag crimped at both ends and lit from
the left, its label, a window onto the pile it holds, its pack size, and seven pieces spilled at
its foot, on a `class="ground"` shadow.

- **The words name the contents.** `kit_snacks.contents` reads the pieces (`PIECES`) and what
  coats them (`COATS`) from the flavor, so a new flavor in these words draws itself. A flavor
  whose piece no word names is refused, never drawn as another nut: add its word to `PIECES`.
  A bag with no flavor and no label at all holds mixed nuts.

  | flavor | pieces | coat |
  |---|---|---|
  | Salted Peanuts | peanuts | salt crystals |
  | Honey Roast Cashews | cashews | a honey glaze |
  | Mixed Nuts | peanuts, almonds, cashews, hazelnuts, brazil nuts | none |
  | Sweet & Salty Popcorn | popped corn | sugar and salt |
  | Toffee Popcorn | popped corn | toffee |
  | Coconut Chips | curved chips, brown at the rind | none |
  | Roasted Almonds | almonds | none |

- **The bag is its brand's color** (`house_styles.HOUSE_STYLES`) with the brand's mark on a white
  disc; the flavor's color is the band under the top seal. `snack_packs.params` adds the brand
  as the image is drawn, since a scaled style takes its template's drawing under another brand.
  A bag of a brand with no row keeps the flavor's color and carries no mark.
- **A bag shows its own weight.** Its size is printed at the window's corner, and a bag under
  200g is drawn smaller by the cube root of its weight, never under 0.92 of the full bag. The
  pack scale (gen#543) gives it no factor (`pack_scale_families/snacks.py`).
- **Two ranges do not show one pile.** The pile is laid out by the product's range name; the
  sizes of one product show the same pile.

`tests/test_nuts_popcorn_1515.py` pins this over the built templates: the shape of every product
of the type, and for each flavor at least half of the product area at each pack size, a highlight
and a shadow, its own pieces and coat, and the printed name, mark and pack size.

Seven products before (main at `3aa254d4`) and after:

![Popcorn, peanuts, cashews, mixed nuts, coconut chips and almonds, before and after](../images/nuts-popcorn-1515.png)
