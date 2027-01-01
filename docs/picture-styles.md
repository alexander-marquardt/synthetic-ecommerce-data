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

## Flat or textured

The sweep (`scripts/picture_fill_1129.py`) calls a picture **textured** when it has both a highlight
and a shadow, and either no solid color paints more than half of it or gradients paint at least a
tenth. Every other picture is **flat**. gen#1516 checked the reading by eye against the drawings
and corrected it in two ways:

* a highlight alone (one gloss line on a spray bottle, a watch, a highlighter compact) or a shadow
  alone (a swimsuit, a mattress, a beach towel) is flat, not textured;
* a chocolate bar, an alternator and a radiator are textured: their shading is drawn in gradients
  beside one large plain part.

## The stock table

[picture-stock-1516.md](picture-stock-1516.md) lists every category (a product type and the shape
that draws it) with its kit, products, SKUs, style, flat or textured, fill, top-12 slots in the
demo's seed queries and open redraw issue. Flat `realistic` rows come first, most products first. It
is a record of the commit it names. To make it again (about 7 minutes, nearly all of it the
full-size build):

    uv run python scripts/picture_fill_1129.py --out .agent/stock --skus 500000
    gh issue list --state open --limit 1000 --json number > .agent/open.json
    uv run python scripts/picture_stock_1516.py --rows .agent/stock/rows.json \
        --open-issues .agent/open.json --commit <sha> --out docs/picture-stock-1516.md

A row's redraw issue is the one its group names in `scripts/redraw_order_1129.py`, when that issue
is open. A group that names the row's own shape (`kit:shape`) wins over the group of its whole kit.
`to file` means no open issue covers the row: file one that asks for the textured style and for
before/after pictures, and give the shape a group there. A `technical` type gets no redraw issue,
flat or not, unless its picture is found broken.

The page opens with the ten to redraw first: the flat `realistic` rows with the most top-12 slots,
then those with the most products.

## A textured look for one category of a shared shape

Several product types can share a shape. To redraw one and leave the others as they are, give it a
look: a drawing in the `DRAWINGS` of `kit_textured`, `kit_textured_bedding`, `kit_textured_gifts`,
`kit_textured_outfits`, `kit_textured_shoes` or
`kit_spirits_oils`, and a line in `textured_looks.LOOKS` that names the look for the (product type, shape). The shape's name does not change
([textured-looks-1559](retail-prototype/textured-looks-1559.md)).
Where one type holds unlike products,
`household_car_looks` picks the look by the title too
([household-car-fill-1196](retail-prototype/household-car-fill-1196.md)).
A pouch's look is picked by its title too, in `pouch_looks.LOOKS`
([pouches-fill-1194](retail-prototype/pouches-fill-1194.md)).
So is a night light's, a toy figure's or a toy
vehicle's, in `light_figure_looks.LOOKS` ([lights-figures-fill-1197](retail-prototype/lights-figures-fill-1197.md)).
