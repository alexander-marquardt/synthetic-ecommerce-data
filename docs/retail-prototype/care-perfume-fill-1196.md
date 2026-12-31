# Body care, face and fragrance bottles, each in its own pack (gen#1196)

Eight types drew two shapes of `kit_packs`, tinted: Body Lotion, Shower Gel, Hand Wash, Skin Tint and
Face Oil the one `bottle`, and Body Oil, Perfume and Eau de Parfum the `fragrance` flacon. Each now
has a look of its own. `care_looks.LOOKS` picks it by the product type and the words of the title,
because one type is sold in unlike packs: a hand wash comes in a pump bottle, a foamer, a refillable
glass bottle or a refill. A derived style keeps its template's title, so it keeps the look.
`kit_care_bottles` and `kit_scent_bottles` draw the looks with the parts in `kit_care_parts`.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Body Lotion | an opaque waisted bottle under a disc-top cap | 10% to 27% | 53% to 57% |
| Shower Gel | a clear bottle of gel standing on its flip cap | 13% to 27% | 57% to 61% |
| Hand Wash | a clear pump bottle; a foamer, a glass pump bottle or a refill with a screw cap where the title says so | 10% to 27% | 52% to 57% |
| Skin Tint | a frosted airless pump in a clear overcap; a carton with a swipe of the tint | 12% to 27% | 64% to 73% |
| Face Oil | a round glass dropper bottle; a carton with a sprig | 12% to 27% | 62% to 71% |
| Body Oil | a glass bottle under a gold spray head and a clear cap; a carton | 15% to 38% | 63% to 74% |
| Perfume | a clear flacon; a carton with its emblem | 16% to 37% | 62% to 74% |
| Eau de Parfum | a wide flacon in black glass with a satin bow | 38% | 59% |

The fill is the least and the most over every SKU of the built templates, on the plain sheet. None of
the 642 pictures is flat now. No type needs a floor under half.

- **Color**: the record's color is what the bottle holds, or the lotion bottle itself. Its accent
  colors the pump or the cap. A white accent on a shower gel gives a dark cap in the gel's color.
- **Label**: the label word, the range and the scent's color print as before. A product with no label
  word had a blank panel. It now prints its kind, and a lotion what its title or its description
  names: a coconut, a sun with `SPF 15`, or wild strawberries.
- **Strength**: every flacon was stamped `EAU DE PARFUM`, the body oil spray and the eau de toilette
  too. Each now prints what it is.
- **A line's perfume**: the flacon's form, cap, emblem and trim are still its line's
  (`pack_looks.py`).
- **Size**: a line's smallest size is drawn at no less than 0.92 of its largest beside a carton, and
  0.96 alone (`care_looks.PACK_BOTTOMS`). Each size keeps a scale of its own.

A slim face or scent bottle covers well under half of the area, so it stands beside the carton it is
sold in, as a Foundation does. The records do not mention a carton.

Sun Cream was on the issue's list as a `bottle`. It has had a shape of its own, `sun_cream`, since
gen#214, which fills 55% to 63% and is not flat, so it is not redrawn here.

`tests/test_personal_care_fill_1207.py` holds every SKU to a highlight, a shadow, 50% and the sheet's
edge, and the pictures of Foundation and the household and car types in a `bottle` to the bytes they
had before. A slice that redraws one takes its line out of `KEPT_BOTTLES` there.

![The eight types, before (top of each pair) and after](../images/care-perfume-fill-1196.png)
