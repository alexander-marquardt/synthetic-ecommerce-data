# The drawings: how a SKU record becomes an SVG

This is the developer's view of `src/synthetic_ecommerce_data/core/drawing/`:
what runs, in what order, and where to change it. The
[images reference](images.md) states what the drawings promise. The
rulings behind them (one drawing per SKU, no text but the brand plate, one
scale per type, the magnifier) are on
[elastic/prism-industrial-products#103](https://github.com/elastic/prism-industrial-products/issues/103),
and this page does not argue them again.

Paths below are relative to `src/synthetic_ecommerce_data/` unless they
start with `tests/` or `scripts/`.

## The pipeline

```
SKU record (attribute name -> published string)
  -> domain.figure(product_type)                 core/domain.py (the registered domains)
  -> FIGURES[product_type]                       domains/industrial/drawing/figures.py
       -> figure function, e.g. fastener()
            -> domains/industrial/geometry/<kind>.geometry_from_record()   (six kinds, see below)
            -> Figure: polygons, discs, lines, dots, in INCHES   core/drawing/model.py
  -> type_scale(extent)                          core/drawing/sheet.py
  -> paint(figure, house_style, fill, hatch, scale)
       -> magnifier(...) decides plain or lensed
       -> drawing.svg.Svg collects the elements and writes bytes
  -> (svg_bytes, source)   source is "record", "partial" or "nominal"
```

Step by step:

1. **The record.** `core/emit.py` `drawing_record()` builds the input from
   the catalog: the product's and the SKU's published attributes merged, name
   to value, with a multi-valued attribute joined by `", "`. The bundle
   rebuild (`core/bundle.py` `_record()`) builds the same dict from the
   committed `nested.jsonl`. The two must agree byte for byte, because the
   digests they produce are compared (see [Determinism](#determinism-and-the-publish-gate)).
2. **Dispatch.** `drawing.draw_product(product_type, brand, records)` looks
   the type up in `FIGURES` and draws every SKU of one product at one scale.
   `draw_sku()` is the same call for a single SKU. Both live in
   `core/drawing/__init__.py`.
3. **Geometry.** The figure function reads the dimensions it draws. For six
   kinds it does not parse anything itself. It calls the
   `geometry_from_record()` of the matching module in `domains/industrial/geometry/` (`endmill`,
   `drill`, `tap`, `fastener`, `washer` and `flapdisc`). That package parses
   and checks a record and draws nothing; `drawing/` is the only renderer.
   The hammers, the five types added under #103 (`hex_nut`, `bearing`,
   `depressed_wheel`, `hex_key`, and the kit, now in `case_figures.py`) and the breadth shapes have no
   `domains/industrial/geometry/` module. The nut, bearing, wheel and hex key read their lengths
   inline with `_length_or()` in `figures.py` (a `dimensions.parse_length`
   wrapper). A hammer reads its overall length
   ([Hammers](#hammers-the-real-kind-large-and-lit-1215)), the kit draws one item per size it counts, and the breadth shapes
   read nothing (see [Breadth types](#breadth-types-fixed-shapes)).
4. **Figure.** The function returns a `Drawn(figure, source)`. A `Figure`
   (`core/drawing/model.py`) holds shapes in **inches**: `Poly` (also used for
   rectangles), `Disc`, `Discs` (many discs of one radius, a bearing's balls:
   one painted `<g>` of bare `<circle>`s, so the repeats stay under the size
   cap, #50), `Lines` (line work: flutes, thread crests) and `Dots`
   (grit texture), plus `size_in`. Each `Poly`, `Disc` and `Discs` has a paint *role*:
   `part`, `plain`, `hole`, `dark`, `handle` or `grip`. Geometry stays in real
   units until the last step, so "a longer length of cut is drawn longer" holds
   by construction.
5. **Scale and layout.** `core/drawing/sheet.py` `type_scale()` turns the type's
   declared extent into sheet units per inch. `paint()` draws the brand frame,
   registers the material's hatch pattern, then either centres the figure on
   the sheet or, when `magnifier()` says the part is too small to see, draws
   it at true scale near the bottom with an enlarged copy inside a lens.
6. **Style.** `core/drawing/style.py` supplies the brand's house style (`ink`,
   `frame`, from the brand book in `core/brands.py`; the `paper` is the one
   every brand shares, `core/drawing/product_look.PAPER`, #849), the part fill
   (the published finish's color, else the bare material's; a `part` the figure
   gives a `fill` of its own, such as the record's `Color`, is painted in that
   fill instead, under the same hatch, #1577) and the section
   hatch (the material's). A brand, finish or material with no entry raises
   `UnknownStyleError` instead of falling back to a default color.
7. **SVG bytes.** `core/drawing/svg.py` is the writer. It uses no figure library
   and no XML library: `Svg` keeps an ordered list of element strings plus a
   `<defs>` map, and `to_bytes()` joins them into UTF-8 bytes. The module
   docstring says why matplotlib was dropped. Every coordinate goes through
   `num()` (one decimal, no trailing `.0`, no `-0`). Attributes are written in
   sorted order and `<defs>` entries sorted by key, so call-site keyword order
   cannot change the bytes. The root always carries `width="200"
   height="300" viewBox="0 0 200 300"`. The only XML library involved is the
   checker: `svg_problems()` in `core/drawing/__init__.py` parses the output with
   `xml.etree.ElementTree` to apply the allow-list.

## The registry and dispatch

`FIGURES` in `domains/industrial/drawing/figures.py` maps a product type key to
`(figure_function, (width_in, height_in))`. The pair is the type's largest
drawn bounding box, in inches, with a little headroom. Core does not import it:
`domains/industrial/__init__.py` registers it, and `PACK_TYPES`, with
`core/domain.py`, and `core/drawing` asks the registry (#128). A second domain
that draws through core registers its own figures there.

* `_FIGURES` holds eleven of the original twelve types. The screw and bolt
  types go through `_broken(width, height)`, which wraps `fastener()` with the
  type's extent height so an overlong part is drawn broken (below).
* `FIGURES.update(...)` adds the five types from #103:
  `kit_assortment`, `nut_hex`, `bearing_radial_ball`,
  `wheel_depressed_center` and `hex_key`.
* A type declared in its own module (`domains/industrial/product_types/`) is **not written in
  `figures.py`**: its `TypeSpec` carries `figure` and `extent`, and
  `typespec.register` hands the spec to the domain's writer
  (`domains/industrial/type_tables.py`), which writes the pair into `FIGURES`. `screw_socket_head`
  (the twelfth original type) and `lock_nuts_nylon_insert` (which reuses
  `hex_nut`) are declared this way.
* The breadth types (`figures.catalog.breadth_categories` in `golden-catalog/stats.json`) are not written in `figures.py` either.
  `domains/industrial/breadth.py` `register()` adds one `FIGURES` entry per breadth row,
  pointing at one of the fixed shapes in `domains/industrial/drawing/breadth_shapes.py`. It
  also fills `taxonomy.LEAVES`, `taxonomy.DRAWING`, `STANDARDS_FAMILY` and
  `VOCAB`.
  `FIGURES` is a `RegistryTable`: its first read registers every type module
  and breadth row, so a script that imports only
  `synthetic_ecommerce_data.core.drawing` still sees every type.

Dispatch is a dictionary lookup (`_figure()` in `core/drawing/__init__.py`). An
unknown type raises `UnknownTypeError`. Nothing falls back to a generic shape.
`tests/test_sku_drawings.py::test_every_product_type_has_a_figure` holds that
`FIGURES` and `VOCAB` have the same keys.

## Walkthrough: one socket head cap screw

SKU `7CJ54` in the committed catalog, product `TER-ASMEB18.3-85-1258`, brand
Tervasko. The figures below were measured by calling the code on that record.
The record, as the drawing receives it:

```
Head Type          Socket            Dia./Thread Size   5/16-18
Drive Type         Hex Socket        Length             1/2"
Material           Grade 8 Alloy Steel                  Thread Length      1/2"
Finish             Black Oxide       Head Dia.          0.4690"
Head Height        0.3090"           Drive Size         1/4"
(plus Thread Type, Standards)
```

`FIGURES["screw_socket_head"]` is `_broken(2.75, 5.95)`, so `fastener(record,
max_height=5.95)` runs. It calls `domains/industrial/geometry/fastener.geometry_from_record()`,
which reads the record into a `FastenerGeometry`:

| attribute | geometry | what it becomes in the drawing |
|---|---|---|
| `Head Type` = Socket | `head_style`, in the `CYLINDRICAL` set | a rectangular head. `Flat` is a cone, `Button` a dome, `Hex` a rectangle plus a hexagon end view |
| `Dia./Thread Size` = 5/16-18 | `thread.major` 0.3125 in, `thread.pitch_in` 1/18 in | shank half-width 0.15625 in; one thread crest every 0.0556 in; the end chamfer is one pitch |
| `Length` = 1/2" | `length` 0.5 in | `total_height` = length + head height = 0.809 in, because a socket screw's length is measured under the head (a countersunk one's is over it) |
| `Thread Length` = 1/2" | `threaded_length` = min(thread length, shank) = 0.5 in | threaded all the way up to the head: no plain shank section |
| `Head Dia.` = 0.4690" | `head_dia` | head width; also the end-view disc's diameter |
| `Head Height` = 0.3090" | `head_height` | head height |
| `Drive Size` = 1/4" | `drive_size` | a hexagon of that size across the flats, in the `dark` role, inside the end view |
| `Material` = Grade 8 Alloy Steel | | section hatch, from `style.MATERIAL_HATCH` |
| `Finish` = Black Oxide | | part fill, from `FINISH_TINT` |

The figure has the head at y = 0 and the threaded shank below it, with the end
view of the head beside it at x = max(head dia., major) x 1.25. Its bounding
box is 1.055 in wide and 0.809 in tall.

The type's extent is (2.75, 5.95) in, so its scale is
`min((200 - 36) / 2.75, (300 - 36) / 5.95)` = 44.37 sheet units per inch. Every
`screw_socket_head` SKU is drawn at that scale. This one is 46.8 x 35.9 sheet
units. That is wider than the magnifier's 40-unit threshold, so it is drawn
plain and centred. The output is 1,470 bytes. Its sha256 (`c88e5450...`) equals
the `images.jsonl` row for `7CJ54`, and drawing the record twice gives the same
bytes. Its sibling `27ED43` publishes `Length` 3/4", so it is drawn longer at
the same scale and has a different digest.

## Scale, the magnifier, and the only text

**One scale per type.** `type_scale(extent)` is the usable figure area (the
200 x 236 sheet above the brand plate, `FIGURE_HEIGHT`, minus an 18-unit
margin on every side) over the type's extent: the smaller of
the width and height ratios. `product_scale_for()` ignores the records it is
given, so nothing about a particular product's SKUs can change its scale. Two
parts of one product are therefore in true proportion, and a head or bore that
siblings share is drawn identically. The one step off it is a breadth product's
size rung (see "Breadth types" below), whose fixed shape has no dimension to draw.

**One angle per product (#849).** `draw_product(..., product_id)` turns every
SKU's figure by `product_look.angle_of(product_id, orientation)`, so two
products of one type do not draw the same picture. The orientation is the
type's, from `domains/industrial/orientation.py` (through
`core.domain.orientation`): `any` turns a part with no natural up (a screw, a
nut, a glove) to one of the 24 clock positions, `upright` turns the rest within
-36 to 36 degrees in steps of 12, `slight` (clothing) within -15 to 15 in
steps of 5, `diagonal` (safety glasses) 54 to 66 degrees to either side in steps of 6 (#1217),
`steady` (a product drawn to fill the figure area, #1216) within -6 to 6 in
steps of 3, and `level` (a set or kit) not at all (#884). A product with a SKU of more than one unit on a pack type is
drawn level whatever its type's orientation (`product_angle`), so a fan of
end mills is not tilted as a whole. At 90 or 270 degrees a tall figure is drawn at 0.82 of its upright
scale, and the worst angle, near 45 degrees, takes a squat one to 0.65. The scale is the type's extent turned by that angle over the figure
area, so a turned part and its dimension lines stay inside it (a product at
0 degrees keeps the type's scale). The magnifier's too-small rule reads the
part's upright size, and its layout the box the turned part covers. A caller
that names no product id draws upright. One type takes its scale another way: a figure with
`Figure.fit_turned` set (the pair of cut-resistant gloves, #1217) is drawn as large as its own
outline, turned, fits the figure area, and centred by that outline (`sheet.outline_scale`), so a
size of it is not drawn smaller than another; the size shows in the pair's proportions.

**A pack card fans its items.** For a type in `pack.AXES`, `_draw` passes a figure through
`fan()` (`core/drawing/model.py`) when the record's `Units per Pack` is above 1: the part stays
whole and upright, and the other N - 1 are tilted bounding outlines in one `Outlines` path, so a
card of 50 stays small. The card's scale is the type's or what fits the fan, whichever is
smaller. Besides the product's angle above, it is the only rotation in the drawings
([package quantity](package-quantity.md)).

**Overlong fasteners are broken, not shrunk.** When a screw or bolt's total
height exceeds 90% of its type's extent height (`BREAK_START`), `fastener()`
draws the shank cut between two zigzag break lines. The visible height still
grows with the true length, up to 97% of the extent (`BREAK_VISIBLE`), so two
lengths never draw alike. The extents are the pre-100K ones on purpose; the
comment above `FIGURES` explains why.

Each cut must read as a zigzag at card size (about 170 px wide), or the part looks
snapped in two (#822). `primitives.drafting_break` draws it: four strokes reaching
1.3 shank radii either side of the axis, `BREAK_AMPLITUDE` (a quarter of the gap)
above and below the cut, stroked at the brand's outline weight and never dashed
(the `break` role). The gap between the two cuts is `BREAK_GAP` (8%) of the extent
and is paper across the shank (the `gap` role). Each section is drawn one amplitude
past its cut and the gap trims it back, so the shank ends on its zigzag instead of
a flat edge. Threaded rod draws the same break across its continuous body.
`test_each_break_reads_as_a_zigzag_at_card_size` holds a tooth to at least 3 px tall
and each stroke to at least 2 px across at that size.

**The magnifier.** `sheet.magnifier(width, height)` takes the part's drawn size
in sheet units. It returns `None` (draw plain) unless the part is at most 1/5
of the sheet's width **and** at most 1/6 of its height. A lensed part is drawn
at true scale near the bottom, and the same `Figure` is painted a second time,
`k` times larger, inside a white lens. The handled glass is used when it
reaches `MIN_ENLARGEMENT` (x2.5); otherwise the larger, handle-less lens. The
[images reference](images.md) has the full rule. This command
prints, for the committed catalog, how many drawings each lens takes and the
enlargement range of each:

```sh
uv run --directory tests python -c "
from test_sku_drawings import _golden_skus, _drawn_size
from synthetic_ecommerce_data.core.drawing.sheet import magnifier
lens = [m for m in (magnifier(*_drawn_size(p['product_type'], r)) for p, _, r in _golden_skus()) if m]
for kind in (True, False):
    k = [m.k for m in lens if m.handle is kind]
    print('handled' if kind else 'handle-less', len(k), f'x{min(k):.2f} to x{max(k):.2f}')"
```

**No text but the brand plate.** Figures only have `Poly`, `Disc`, `Discs`, `Lines`
and `Dots` to draw with. The one `<text>` a drawing carries is the brand's
wordmark, which `paint()` sets with its mark in the plate under the figure
(`PLATE_BOX`, #132). `core/drawing/brand_mark.py` draws both, and
`domains/industrial/drawing/brand_marks.py` declares each brand's motif.
The plate is 56 units tall: the 32-unit mark, a 2-unit gap and one line
under it at `NAME_MIN` with its descender. `lockup()` sets the full name in
the first of four layouts that reaches `NAME_MIN` (beside the mark, two
lines beside it, split around it, under it) and raises if none does; there
is no shortened wordmark. `NAME_MIN` (23.3 units) is where the capitals are
10 px tall at the Studio tile's 0.6 px a unit (`sheet.MIN_NAME_PX`,
`brand_mark.CAP_HEIGHT` = 0.716). The gate is `svg_problems()`, an allow-list of
elements, attributes and attribute-value grammars that also refuses comments,
processing instructions, entities and character data. A `<text>` passes only
when its words, joined, are a brand's wordmark (`sheet.wordmark_of`). Its own
docstring states the one gap: a letter's outline drawn as a plain `<path>`
would pass.

## Provenance: record, partial, nominal

Every figure returns a `source` alongside the figure, and `images.jsonl` records
it per SKU as `geometry`. A drawing has no text but its brand's, so a nominal proportion never
prints a number that contradicts the record. The source field is there so the
share of guessed geometry is visible.

For the six kinds that use `domains/industrial/geometry/` geometry, `_read()` in `figures.py` tries
these in order and stops at the first that parses:

1. **The record as published.** `record`.
2. **Absent attributes filled in** from the kind's `*_DEFAULTS`, each a
   proportion of the record's own primary dimension (an end mill's missing
   length of cut is 2.5 x its diameter). `partial`.
3. **Every defaultable attribute rebuilt** from the defaults, published or
   not, for when a published value contradicts another (a length of cut
   longer than the overall length). `partial`.
4. **Only the primary dimension kept** (`Milling Dia.`, `Size`, `Thread Size`
   or `Dia./Thread Size`), everything else from the kind's `*_NOMINAL` shape,
   for when some other published value is the conflict (a ball nose with a
   corner radius). Siblings of different sizes still draw different sizes.
   `partial`.
5. **The nominal shape.** `nominal`. This is the only rung where the record's
   primary dimension itself could not be used.

Rungs 3, 4 and 5 take every extent from the defaults or the nominal shape, but never
a *form* the record publishes: `_read()`'s `form` argument carries those values (an end
mill's `Single End/Double End` and `Coolant Fed`, #9, and its `Number of Flutes` and
`Cutting Direction`, #10) into all three, so a double-end mill whose dimensions cannot be
drawn as published is still drawn with two cutting ends, its published flute count, its
published hand and, on a `Coolant Through` mill, one coolant outlet per flute on its end
view. A flute count that is not a count, a hand that is not `Right Hand` or `Left Hand`
and a coolant value that is neither `Coolant Through` nor `Non-Coolant Through` are not
carried. The fasteners' `Thread Direction` and the drill's and tap's cutting
direction have no drawing channel (only an end mill draws a hand), and
`tests/test_sku_channels_10.py` names them in one exact set. Each named pair is
measured on every record of its type that the small catalog builds, with each hand set
in turn. A type publishes its direction line by line (a stud at 0.55), so a seed can
build a type none of whose lines publish it (#50). A named pair must be one its type's
vocabulary can publish, and the catalog must build that type.

A "contradiction" is any exception in `domains/industrial/geometry/attrs.py` `REFUSALS`:
`MissingAttributeError`, `ImpossibleGeometryError`, `UnsupportedFeatureError`
and `DimensionParseError`.

The figures without `domains/industrial/geometry/` geometry decide per attribute. `_length_or()`
returns the parsed value or a proportional fallback. The result is `record` if
every drawn value parsed, `partial` if the primary parsed, and `nominal` if it
did not. A hammer is never `nominal`: a missing overall length makes it
`partial`. Its head weight is not drawn (`hammer_figures.py`'s docstring explains why).
A kit is `record` when it publishes `Sizes Included`, `partial` otherwise. The
breadth shapes are always `nominal`.

How many of the committed catalog's drawings take each rung is
`figures.drawings.geometry` in `golden-catalog/stats.json`, which the build
measures on `images.jsonl` (#103). Every `nominal` row is a breadth SKU; no
depth SKU falls back to nominal geometry.

## Hammers: the real kind, large and lit (#1215)

The seven hammers (`domains/industrial/drawing/hammer_figures.py`) are seen from the head end: the
head lies across the sheet and the handle comes toward the viewer, so it is short and stout. The
side view it replaced, true to its length, filled 2 to 21% of the figure area. Each kind has
its own head (a ball, a curved or a straight claw, a chamfered block, a rubber barrel, a molded
dead blow head), a highlight and a shadow (the `gloss` and `shade` roles). The record says the
rest: a milled `Face Type` is checkered, `Handle Material` gives the color and a wood one its
grain, `Handle Grip Material` adds a ribbed grip.

The whole drawing is scaled by the published `Overall Length`, from 0.95 of full size at the kind's
shortest to 1 at its longest (`SMALLEST`), so siblings draw apart and the shortest keeps 90% of the
area. A record without one is placed by its `Handle Length`, else its `Face Dia.`, and is `partial`.
A hammer is `steady`, and its scale is fitted to its turned outline
(`product_look.OUTLINES`). `tests/test_fill_hammers_1215.py` draws every size of every kind, in
every handle, grip and face, at every angle, and holds each to 50% of the figure area, or to the
kind's own floor where its true outline cannot reach that (`FLOORS`: the ball pein, the claw and
the framing hammer). Before and after: [the sheet](images/hammers-fill-1215.png).

## Tool sets, assortment kits and picture hangers: open, large and lit (#1215)

A household tool set and an assortment kit (`domains/industrial/drawing/case_figures.py`) are drawn
as their `Container Type`, open, with what they hold in it. The set's container is in its `Color`
and holds a hammer, pliers, screwdrivers and a wrench in its `Material`, and one bit for each piece
it counts. The kit's holds one item for each listed size, up to 15, each drawn as its `Type`: hex
keys, drills, taps, or compartments of screws. A picture hanger (`hanger_figures.py`) is drawn face on as its `Style`, in
its `Color`; a higher `Load Capacity` is larger and has more nails or screws, and it is `steady`.

Every body carries a highlight and a shadow (`lit.py`). The smallest set and the lightest hanger
are drawn at 0.95 of the largest, so siblings draw apart. `tests/test_fill_tool_sets_1215.py` draws
every container, style, color, count and rating at every angle and holds each to 50% of the figure
area, and the largest to the byte budget of a drawing. The Sawtooth Hanger is the one named
exception (`FLOORS`): a strip over twice as long as it is deep fills the width of the portrait area
only. Before and after: [the sheet](images/tool-sets-fill-1215.png).

## Breadth types: fixed shapes

The breadth categories (row files in `data/breadth_categories/` and breadth modules; every
breadth line is published with `spec_quality: "fast_and_cheap"`, set by
`domains/industrial/breadth.py` `SPEC_QUALITY`) draw one of eleven shapes from
`domains/industrial/drawing/breadth_shapes.py`, all drawn in code: six plain solids (`sphere`,
`cylinder`, `block`, `disc`, `tube` and `bracket`) and five products (`c_clamp`, `ball_valve`,
`bench_vise`, `pitch_gage` and `t_slot_nut`).
Each YAML row names its shape with `shape:`. A shape function
discards the record (`del record`) and returns the same geometry every time, with its own fixed
extent in `BREADTH_SHAPES`. Brand, material and finish still apply, because
they come from `paint()` and not from the figure, so the outline is fixed but
the colors are not. `tests/test_sku_drawings.py` exempts breadth from the
"siblings must differ" and "nominal stays rare" checks.

A product's sizes are still apart (gen#719): `draw_product` draws the fixed shape at
`breadth_rungs.ratios` of the type's scale, the size's rank in the product's own ladder on the
one rule retail reads (`core/size_rungs.py`), from 55/90 of the full drawing (the smallest) to
all of it (the largest). The rank says bigger or smaller and no dimension. A row whose size
attribute is no size of the part (`breadth_rungs.NOT_SIZES`: a type, a piece count, a
rating) keeps one picture, and so does a figure drawn from its own dimensions: a longer bolt is
already a longer drawing, and a rank on top would shrink it twice.

### A breadth type drawn as its own product (#1216)

A type named in `BREADTH_PRODUCTS` (`domains/industrial/drawing/breadth_products.py`) draws the
product it is sold as, in place of its row's `shape`: a jaw puller, a grease tub, an eye bolt.
The second slice's drawings (hand tools, hardware and storage) are in `breadth_hardware.py`, the
third's (shop tools, fasteners and power transmission) in `breadth_shop.py`, and the light and the
parts they share in `breadth_light.py`. The geometry is still fixed, but it has the product's own
parts and colors, a highlight and a shadow (the `gloss` and `shade` roles: translucent,
unoutlined), and it is laid out to fill the figure area. A drawing reads the record only where a
value is a different product to look at, inside the same outline: `foam_ear_plugs` the cord of a
`Corded` pair; `center_punches`, `hose_clamps`, `shaft_collars` and `timing_pulleys` their `Style`;
`seal_pick_sets` and `fastener_extractors` a tool for each piece of their `Piece Count`. Three
things keep it large:

* it is `steady`, turned by 6 degrees at most (a kit is `level`);
* its scale is fitted to its own turned outline (`product_look.OUTLINES`), not to its turned box;
* its size ladder starts at 0.93 of the full drawing (`breadth_rungs.PRODUCT_BOTTOM`).

`tests/test_fill_breadth_1216.py` draws every size at every angle and holds each to 50% of the
figure area, measured as [the picture sweep](retail-prototype/picture-fill-1129.md) does, or to
the type's own floor where its true outline cannot reach that (`FLOORS`: a rod, an open clamp). It
also holds each type's largest drawing, over every brand, material, size and angle, under the
8,000-byte cap: a small part (a bolt head, a bit in a set) is drawn in few points and few shapes.
Before and after: [slice 1](images/breadth-fill-1216.png),
[slice 2](images/breadth-fill-1216-slice-2.png) and
[slice 3](images/breadth-fill-1216-slice-3.png), the last.

### Every drawing is drawn by code (#803)

Every product drawing is original and made by code; no external image file is used. The C-clamp
was once a copied CC0 file from Wikimedia Commons, loaded through a normaliser and a license
manifest (#102). It is now a shape function like the others: a C frame, a threaded screw through
the boss on the lower arm, a swivel pad facing the fixed jaw, and a T-handle.
`tests/test_c_clamp_drawn_803.py` pins its parts and refuses any `.svg` file under `src/`, so a
copied drawing cannot come back unnoticed. A shape that is hard to draw is still drawn in code.
A dress's wrap front, tiers, pinstripes and other title words are code-drawn marks over the
shape: [retail-dress-features.md](retail-dress-features.md) (gen#922).

### A product that reads as a box gets its own shape (#873)

The maintainer found the ball valve and the glove "a bit too square" on the #860 contact sheet.
Four breadth types drew the generic `block`. Each now has a shape of its own: a ball valve (a
round body between two threaded pipe ends, with a lever in a red vinyl grip), a bench vise (two
jaws with the throat between them, the screw, its handle bar and a swivel base), a thread pitch
gage (toothed leaves fanned out of their case) and a T-slot nut (the T of its neck and flange,
with a tapped hole). Safety glasses also drew the block, but they are now a deep type with a
figure of their own (#863), so they have no breadth shape. Square bar stock is a block and
keeps it. The cut-resistant glove, a deep type with its own figure, is
drawn as the pair it is sold as (#1217), the back of one glove behind the coated palm of the
other, each one curved outline, with rounded fingertips and thumb and a palm that narrows to a
ribbed cuff, still hatched in its shell's knit. `tests/test_breadth_figures_873.py` checks each
shape's parts and checks the glove. Every SKU of a product shares its angle and look on the white
paper (#849). Before and after, the first product of each type and three of its SKUs:
[before](images/breadth-figures-873-before.svg), [after](images/breadth-figures-873-after.svg).

### A cleaning product is drawn as its own pack (gen#1028)

The maintainer, 2026-11-15: "laundry detergent should look different than a cup .. so should
dish soap". Liquid laundry detergent, fabric softener, dish soap and the grocery glass cleaners
drew the plain `bottle`. Glass wipes, toilet tablets, scent beads and dishwasher tablets drew
the retail `tub`, a tall open pot that reads as a paper cup. `kit_cleaning.py` adds two packs:
`jug` (a wide laundry jug, a grip hole through its upper right, a ribbed cap) and
`squeeze_bottle` (a waisted bottle under a flip cap). Each is drawn in the colorway's base, with
the cap in its accent. Liquid laundry detergent and fabric softener draw `jug`, and dish soap
draws `squeeze_bottle`, except the pump. Glass cleaner draws `trigger_spray`, except the refill
and the concentrate (bottles) and the wipes (`wipes_pack`). Toilet tablets come in a `box`, and
dishwasher tablets in `dishwasher_tablets`. Laundry pods and capsules and the gel air freshener
stay on `tub`, because they are real tubs. `tests/test_retail_cleaning_packs_1028.py` pins each
type's pack and both new shapes, and checks that no brand draws two products alike in a cleaning
leaf. `TUB_TYPES` in `tests/test_retail_supplement_bottle_1028.py` lists every type still drawn
as a `tub`, so a new one shows in review.

THE FILL (gen#1213, slice 1). Each `kit_cleaning` pack is drawn large, a little from its left so
its side shows, lit across its front and standing on a ground shadow. `angled_bottle` and `jug`
take a `kind` param: the washing machine cleaner draws `angled_bottle` `kind="machine"`, a squat
bottle, and every fabric softener draws `jug` `kind="softener"`, a bottle under a dosing cap.
A detergent jug paints 72% of the product area, a softener 59%, a machine cleaner 59% and a twin
rim block 64%; `pack_scale_families/cleaning.py` floors the jug at 0.93 and the rim block at 0.89,
so every pack size stays over half. A dish-soap squeeze bottle (34%) and a toilet cleaner's
bottle (40%) are narrower than half the area at its full height, so they take no pack factor and
`tests/test_fill_cleaning_1213.py` names each one's floor. Contact sheet:
[cleaning-fill-1213.png](images/cleaning-fill-1213.png).

THE FILL (gen#1213, slice 2). `kit_cleaning_care` and `kit_paper` are drawn the same way,
with slice 1's ground shadow and its light (`kit_cleaning._ground`, `_lit`, `_side`). A sponge
is a block seen from above, lit across its front and its top, so the scourer of a rear sponge
in a six-pack is not one solid color; a cloth lies folded flat. A box of tablets and a tub of
pods stand with one tablet or pod before them. A tissue box is seen a little from its left,
its top and side showing, and the flat box is drawn tall enough that a four- and a twelve-pack
still fill half. A roll of paper towels lies on its side, its first sheets unrolled before
it, because an upright roll is twice as tall as it is wide and painted under half; `roll_size`
(`TOWEL_SIZES`) is now the roll's girth. Over every built SKU the least each type paints is:
sponges and cloths 54%, tablets 57%, pods 56%, tissues 52%, paper towels 59%
(`tests/test_fill_cleaning_1213.py`, floor 0.50). Contact sheet, main above and this below:
[cleaning-paper-fill-1213.png](images/cleaning-paper-fill-1213.png).

THE FILL (gen#1213, slice 3). `kit_bags_wrap` is drawn the same way, so all 14 types of the
issue are now held at their floor. A trash bag stands full, a broad soft body out to its
shoulders, with its closure gathered at the neck; `use` still sizes it, from a bathroom bag
drawn at the floor to an outdoor bag near the area's edge. A food bag stands upright rather
than lying flat, its contents seen through the lit film and its seal track in the paint. A box
of food wrap is seen a little from its left, and a sheet pulled from under the lid's cutting
edge runs down its front and out on the counter before it, because the long, low box alone
paints under half. These shapes take no pack factor, since they carry no content, but a
multipack is drawn as copies (`pack_copies`), and a file of three long boxes is scaled down to
fit. Every SKU's render is measured for that reason. Over every built SKU the least each type
paints is: trash bags 53%, food wrap 57%, food storage bags 56% (`tests/test_fill_cleaning_1213.py`,
floor 0.50). Contact sheet, main above and this below:
[bags-wrap-fill-1213.png](images/bags-wrap-fill-1213.png).

### `tub` is drawn as a real lidded tub (gen#1028)

The maintainer: "that 'tub' drawing label feels a bit misleading if it looks like a cup". The
retail `tub` (`kit.tub`) is now short and wide. Its wall flares a little up to a lid with a rim,
in a light tone of the colorway's accent, where it used to be a tall open pot. Only real tubs
draw it: the two yogurt decoys, laundry pods and capsules, the gel air freshener pot and the car
wax pot. A yogurt of the grocery `Yogurt` family draws `kit_dairy.yogurt`: 4 foil-lidded pots in
a sleeve, or a 500g tub (gen#1128, [its page](retail-prototype/dairy-fill-1128.md)).
Butter and spreads draw the grocery `lidded_tub`, which is a taller pot with a snap-on lid and a
thumb tab. The one hot chocolate that drew `tub` (`PLT-HCORNG`) is a `tin`.
`tests/test_retail_tub_redraw_1028.py` pins the redrawn tub on a yogurt and checks the hot
chocolate leaf, and `TUB_TYPES` names only those real tubs.

## Determinism and the publish gate

A drawing is a pure function of `(product_type, brand, record)`. It does not
read the SKU, the product id or the title, and it uses no randomness, clock or
host state. The bytes are fixed by the writer as well: one-decimal
coordinates, sorted attributes, sorted `<defs>`, and hatch ids derived from
the hatch and ink (`h0-90s5` + the ink's hex). The same record therefore gives
byte-identical SVG on any machine. Two SKUs that publish the same drawn values
give the same bytes too, and that is correct, because the picture has nothing
to tell them apart by.

The drawings are not committed. What is committed is the digest:

* `ecom-generate build` writes `images.jsonl` (`core/emit.py`
  `iter_image_manifest()`), one row per SKU with `image_id`, `path`, `url`,
  `sha256`, `bytes` and `geometry`.
* `tests/test_catalog_golden.py` regenerates the catalog and compares every
  committed file by sha256, `images.jsonl` included. A change that moves any
  drawing turns it red until `golden-catalog/` is regenerated in the same
  commit.
* `ecom-generate images --catalog golden-catalog ...` (`core/bundle.py`
  `rebuild()`) redraws every SKU from the committed `nested.jsonl` and raises
  `BundleMismatchError` unless each drawing's sha256 equals its
  `images.jsonl` row, and every row names a SKU. Only then does it write the
  files and a deterministic archive (sorted members, zeroed times and owners,
  a gzip header without a timestamp).
* What a consumer pins is the **content digest**: the sha256 of the sorted
  `<member path>\t<file sha256>` lines (`bundle.content_digest()`). It can be
  computed from `images.jsonl` alone (`bundle.manifest_digest()`), and it does
  not depend on the zlib build, whereas the archive's own sha256 does.
* `scripts/check_determinism.py --images` builds twice in fresh interpreters
  with different `PYTHONHASHSEED` values and compares every emitted file,
  including the archive.

## How `tests/test_sku_drawings.py` enforces accuracy

The module builds two corpora. `DRAWINGS` is a freshly generated `SMALL`
catalog (160 lines plus the newer types and breadth). `GOLDEN_PRODUCTS` and
the other golden-catalog tests read the committed `golden-catalog/`. The tests
that matter most when you change a figure:

| test | what it holds | corpus |
|---|---|---|
| `test_elongated_parts_are_drawn_to_their_published_length` | for socket and flat screws, hex bolts, square end mills and drills drawn from the `record`, the on-axis extent equals the `domains/industrial/geometry/` geometry's length to 1e-6 | SMALL |
| `test_a_drawn_dimension_changes_the_drawing` / `test_an_attribute_no_drawing_shows_does_not_change_it` | a 9" screw draws differently; adding `Standards` changes no byte | SMALL |
| `test_siblings_whose_drawn_values_differ_never_draw_alike` | variants whose drawn values differ never share bytes. Attributes in `NOT_DRAWN_BY_ANY_FIGURE` are ignored, and breadth is exempt | golden |
| `test_no_product_exceeds_its_types_extent` / `test_every_drawing_fits_its_sheet` | the `FIGURES` extent really is the type's maximum, so its scale is a constant | golden |
| `test_siblings_are_drawn_at_one_scale_...` / `test_within_a_type_every_part_is_drawn_in_true_proportion` / `test_an_m3_washer_is_drawn_smaller_than_an_m16_in_true_proportion` | one scale per type, measured on the true-scale copy (an M3 washer is 7/30 of an M16) | golden + planted |
| the `test_the_lens_*` and `test_*lens*` tests, `test_no_outline_is_thinner_than_the_minimum_stroke` | the magnifier rule, enlargement floor (the catalog's measured minimum, `lens.min_enlargement` in `tests/data/golden_pins.json`), balance, ink and minimum stroke | golden + planted |
| `test_a_part_longer_than_its_extent_is_drawn_broken_and_fits`, `test_no_fastener_is_drawn_smaller_because_of_an_outlier`, `test_each_break_reads_as_a_zigzag_at_card_size` | the break convention, and that each cut reads as a zigzag at card size | planted |
| `test_no_drawing_carries_any_text_but_a_brands_wordmark`, `test_the_allow_list_refuses_every_planted_text_form` | the allow-list, against planted `<title>`, `aria-label`, comments, rasters, `@font-face`, glyph paths | SMALL + planted |
| `tests/test_brand_marks.py` | the plate (#132): marks unique and 24 px apart at 19 px; every name's capitals at least 10 px tall at the tile; the four layouts, and a name no layout fits refused; no figure reaches the plate; each drawing's text is its own brand's wordmark; the gate refuses any other text | golden + planted |
| `tests/test_end_mill_ends_drawn_9.py` | an end mill's cutting ends, counted off the figure's `part` polygons, equal its published `Single End/Double End` on every rung of `_read()` and on every end mill of `golden-catalog/` | planted + golden |
| `tests/test_coolant_fed_drawn_9.py` | an end mill's coolant outlets, counted off the figure's `hole` discs, are one per flute on a `Coolant Through` record and none otherwise, on every rung of `_read()` and on every end mill of `golden-catalog/` | planted + golden |
| `tests/test_thread_type_drawn_9.py` | a threaded rod or stud drawn at its crest cap still draws a fine thread finer than the coarse one of its diameter, at their true ratio (`geometry/thread.py` `capped_pitch()`): the crest spacing is measured off the figure | planted + golden |
| `tests/test_sku_channels_10.py` | the end view shows as many flutes as the record states, on every rung of `_read()` and on every end mill of the small catalog; a published `Left Hand` is the mirror of a `Right Hand` drawing; the hatch of each material is the one its convention says | planted + SMALL |
| `test_nominal_geometry_stays_rare` | at most 10% `nominal` per depth type | SMALL |
| `test_the_committed_catalog_rebuilds_into_its_recorded_drawings` and the bundle/digest tests | the publish gate above | golden |

`tests/test_breadth.py` runs every breadth drawing through `svg_problems()`.
No test draws two breadth records with different dimensions and compares the
bytes. The fixed-shape property holds by construction (`del record`) and is not
pinned by a test.

## Composing a figure from primitives

A sibling type's figure is composed from shared parts, not drawn from scratch (#74).
The parts are the functions of `domains/industrial/drawing/primitives.py`; the
declaration that strings them together is `domains/industrial/drawing/compose.py`.

**The primitives.** Each adds shapes to a `Figure` in inches and takes plain
dimensions. The axis of a long part is `x = 0` and `y` grows from a head's top toward
the point.

| Part | Primitives |
|---|---|
| Thread | `thread` (body, chamfered end, a crest per pitch), `thread_crests` (the strokes alone, a helper) |
| Head | `head_hex`, `head_socket`, `head_button`, `head_flat`, `head_pan` |
| Drive recess | `drive_recess` (a hex socket seen end on), with `hex_face` and `round_face` for the face itself |
| Flute | `helix_flutes` (side), `flute_end_view` (end), `coolant_outlets` (a hole per flute on the end view of a `Coolant Through` mill) |
| Shank and bodies | `shank` (plain, round), `round_body`, `hex_body` (side view, width across corners), `conical_end` (a drill's point) |
| Ring, tube, plate | `ring` (face), `tube` (cut through its axis), `plate` (with holes) |
| Chamfer | `chamfer` (a bar with its end cut; `thread` uses it) |
| Drafting break | `drafting_break` (both cuts and the paper gap between them), `break_mark` (one zigzag) |

**Declaring a figure.** A `Spec` lists the dimensions the figure reads (`Dim`: the
record attribute, how to read it, and its nominal value when the record omits it),
quantities derived from them, and the parts (`part("thread", r=..., y0=..., ...)`).
A parameter is a number, a role string or an expression over the named dimensions
(`Ref("major") * 0.7`). A spec is frozen data with no code in it, so the declarative
type spec (#72) can name a figure by its key and carry its parameters.
`compose(spec, record)` returns `(figure, source)`; wrap it as `Drawn(*compose(spec, record))`.
`check(spec)` refuses a primitive that does not exist, a wrong parameter, or a name no
dimension declares, so a typo fails when the spec is checked and not on the one record
that reaches it.

**Provenance.** A `Dim` the record publishes is read (a published value always wins).
One it omits takes its `nominal` expression, usually a proportion of a dimension that
was read, and the figure's `source` says so: `record` when every dimension was read,
`partial` when the first (the primary) was read and another was not, `nominal` when the
primary was not. `Dim(..., above="bore")` makes a pair that contradicts itself fall back
to the nominal value instead of drawing an impossible part.

**Steps for a new figure.**

1. Pick the primitives; if the part you need is a new shape that a sibling would also
   draw, add it to `primitives.py` (not to your figure) with a test that pins its
   geometry in `tests/test_drawing_primitives_74.py`.
2. Write the `Spec` in your type module (or `build(spec, values)` when a kind's geometry
   reader already supplies the numbers, as `DRILL_SPEC` in `figures.py` does).
3. Add the proportion test: a longer published length draws longer by exactly that
   much, a wider head draws wider, an omitted value is nominal and says so.
   `PAN_SCREW` in `tests/test_drawing_primitives_74.py` is a worked example.
4. A figure that moves onto the primitives must keep its SVG bytes: add its type to
   `PINNED_TYPES` in `tests/drawing_pins.py` and pin the digest in the test.

What is composed today: `fastener` (screws and bolts), `drill`, `washer` and `hex_nut`
use the primitives, and `end_mill` and `tap` use the flute and thread ones. The
older figures (`bearing`, `hex_key`, the set screw, key stock, O-ring and the rest)
still draw their own shapes and move onto the primitives as their types are touched.

## Adding a drawing for a new type

1. **Write the figure function** in `domains/industrial/drawing/figures.py`:
   `def my_type(record: Record) -> Drawn`. Draw in inches with `Figure`'s
   `poly`, `rect`, `disc`, `lines` and `dots`, and set `size_in`. If `domains/industrial/geometry/`
   already has a `geometry_from_record` for the kind, call it through `_read()`
   with a `*_DEFAULTS`, a `*_NOMINAL` and the primary attribute. Otherwise
   parse with `_length_or()`. Return `record`, `partial` or `nominal`
   truthfully.
2. **Declare it with its extent.** A type in its own module sets
   `figure=<function>` and `extent=(width, height)` on its `TypeSpec`; a type
   still in the shared tables gets a `FIGURES` entry. The extent is the
   largest bounding box any product of the type will draw, plus headroom: the
   measuring command and the headroom rule are in
   [How to add a product type](adding-a-type.md#the-rules-a-deepened-type-follows),
   "Figure and extent". Too small and `test_no_product_exceeds_its_types_extent`
   fails. Far too large and every part of the type is drawn needlessly small,
   or lensed. A breadth shape will not do for a modelled type: it draws every
   SKU `nominal`, and `test_nominal_geometry_stays_rare` allows a modelled
   type at most 10%.
3. **Keep the type keys in step.** A module's `TypeSpec` fills `DRAWING` and
   `VOCAB` itself; a type in the shared tables needs an entry in
   `domains/industrial/taxonomy.py` `DRAWING` and in `domains/industrial/vocab.py` `VOCAB`. The
   generator must build lines of it: `test_every_product_type_has_a_figure`
   requires `FIGURES` and `VOCAB` to have the same keys AND the generated
   `SMALL` catalog to draw every `VOCAB` type. This checklist covers the
   drawing only; the type's generator comes first.
4. **Give every published `Material` and `Finish` a color and a hatch**
   (`core/drawing/style.py` `MATERIAL_FILL`, `MATERIAL_HATCH`, `EXTRA_FINISH_TINT`,
   and `domains/industrial/geometry/palette.py` `FINISH_TINT`), or
   drawing raises `UnknownStyleError`.
   `test_every_published_finish_and_material_has_a_color_and_a_hatch` sweeps
   the default build's data. A value that only a larger build reaches (the last
   entry of a table a rotation draws from, such as `roll_pins.COMBOS`'s
   `420 Stainless Steel`, first drawn at 4000 lines) is swept by
   `tests/test_material_styles_949.py`, which reads the release-size build
   (`config.LARGE_BUILD_LINES`, through `tests/shared_builds.py`) and checks a
   rotated table entry by entry. The release workflow also builds at 2600, 4000,
   10000 and the release size and fails the tag when a build leaves a file out
   ([releasing.md](releasing.md), step 2).
5. **Do not widen the allow-list casually.** A new element or attribute in
   `svg_problems()` reopens a route for text. If one is truly needed, add a
   value grammar for it and keep the planted-text tests red-capable.
6. **Make every drawn attribute move the picture.** If siblings differ only in
   a value the figure ignores, either draw it or add it to
   `NOT_DRAWN_BY_ANY_FIGURE` with a reason. For a long part, add the type to
   `test_elongated_parts_are_drawn_to_their_published_length`.
7. **Regenerate and verify.** Run `uv run ecom-generate build --out golden-catalog`
   (the `images.jsonl` digests move), then
   `uv run ecom-generate images --catalog golden-catalog --out out/images --archive out/images.tar.gz`
   and `uv run python scripts/check_determinism.py --images`.
8. **Look at it.** `uv run python scripts/contact_sheet.py --catalog golden-catalog --out out/contact-sheets`
   puts twenty SKUs of every type on one HTML page.

A new **breadth** category needs no figure code: add a row file
`data/breadth_categories/<key>.yaml` with one of the six `shape:` values, give any new
`Material`/`Finish` a color and hatch (step 4), regenerate `golden-catalog/`,
and commit it. No pinned count moves: the golden test's expected size
(`tests/catalog_size.py`) reads one line and `breadth.sku_count(row)` SKUs
from each row.
