# Picture styles: `technical` or `realistic` (gen#1516)

Every product type of both domains has a picture style:

* `technical`: bought on its specification, such as a bolt, a bearing or a tire. Its drawing is
  right as it is, so the type gets no redraw and no textured style.
* `realistic`: chosen by looking, such as food, clothing, decor and toys. A flat drawing of one is
  due a redraw.

Read it with `picture_styles.picture_style("bolt_hex")`. The styles are stored in
`src/synthetic_ecommerce_data/picture_styles.json`, one line per type: the style, how it was
decided, and the domain.

## The rule

`picture_styles.decide` reads the type's published products, never its name: the hardware nut
`nut_hex` is `technical`, and `Nuts & Popcorn` is `realistic`. A product is bought on its
specification when both of these hold:

* none of its SKU options is picked by looking (`LOOK_OPTIONS`: color, pattern, flavor and the
  like);
* every SKU has a manufacturer part number, or the product states a fact it must match to fit or
  work (`MATCH_FACTS`: a tire size, a bulb fitting, an oil's viscosity grade).

A type is `technical` when at least half of its products are. A measurement alone does not count: a
sofa states its width and is still chosen by looking.

`OVERRIDES` holds the odd case, each with its reason: work boots (`Safety Boots`), safety glasses
and cut-resistant gloves are worn, and the maintainer named the hammers as realistic.

## After adding or changing a type

Rebuild the stored styles (about 40 s) and commit the file:

    uv run python -m synthetic_ecommerce_data.picture_styles

`tests/test_picture_styles_1516.py` fails while the file differs from what the rule gives. When the
rule reads a type wrongly, add the type to `OVERRIDES` with the reason.
