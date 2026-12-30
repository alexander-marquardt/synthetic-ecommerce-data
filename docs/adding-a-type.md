# How to add a product type

A retail type is one spec file: see [new-type-quick-path.md](new-type-quick-path.md) first.
This page is the reference for the industrial catalog.

A product type is one leaf of the category tree, such as `screw_socket_head` or
`ball_stock_precision`. Each type is declared in a module of its own under
`src/synthetic_ecommerce_data/domains/industrial/product_types/`. A breadth type is one new
file plus the generated output; a modelled type is one module too, and edits no
shared table (#48, #61). The files that stay shared are listed under
[What is still shared](#what-is-still-shared).

The build finds the modules by walking the package
(`core/typespec.py`, `discover`). Core does not name it: `domains/industrial/__init__.py`
registers it with `core/domain.py` as the domain's `types_package`, beside
`register_type` (`domains/industrial/type_tables.py`), which writes a spec into the
industrial tables while `typespec.register` writes core's (#128). A second domain that
declares types through core registers its own package and writer the same way. The first
read of any shared, type-keyed
table (`LEAVES`, `DRAWING`, `VOCAB`, `STANDARDS_FAMILY`, `USE_LINES`,
`FIGURES`, or the breadth rows through `breadth.rows()`) registers every module
into those tables, so no caller has to call a registration step before it
reads them. A type module can also be the first thing a process imports, which
is what a builder's own test does.

## A type as one data file (#72)

**Start here when the type is a kind of thing a builder already builds.** A hex
socket set screw is
`product_types/fasteners/set_screws_hex_socket.yaml`: 83 lines of data in
place of the 394-line module it replaced, with a build byte-identical to
`golden-catalog/` (`diff -rq` clean). The code it needs is written once, for the
kind: `domains/industrial/typefile.py` (the loader and the `pointed_screw`
builder) and `domains/industrial/drawing/headless.py` (the geometry). A second
one (a stainless one, a square-head one) is one more file beside it and **no
edit to any other file**: `tests/test_type_file_72.py` plants one in a copy of
`src` and holds it to every per-type gate of `tests/type_gates.py`.

The file is YAML, not a Python literal, because the breadth rows already are
YAML, because a data file imports nothing (so it cannot make an import cycle), and because the fitted price numbers stay a block
`scripts/fit_price_model.py` rewrites between its `# @fit-begin` and `# @fit-end`
comment lines. It is named after the type key (`<key>.yaml`) and the key is its
first field. It is refused at discovery, naming the file, when it is not YAML,
is not a mapping, names another key, carries a field nobody owns, or lacks one.

| Field | What it declares |
|---|---|
| `key`, `label`, `category`, `share`, `standards_family`, `key_attributes`, `threaded`, `fastener`, `use_lines` | The `TypeSpec` fields of the same name |
| `vocab` | The attributes, each `name`, `scope` (`line` or `sku`), `presence`, `kind` |
| `price` | The `PriceModel` fields; `endings` names a table of `price.ENDINGS` |
| `compat`, `near_miss_period` | The compat and noise relations (#75) |
| `extent`, `figure` | The sheet, and the geometry that draws it (`headless_screw`, in `drawing/headless.py`) |
| `kind` | The builder: `pointed_screw` adds `item`, `table`, `inch_table`, `points`, `metric_sizes`, `inch_sizes`, `materials`, `claims` and `price_basis` |

The standards tables are named, never copied: the builder reads `table` from
`core/standards_library` (#73) for each size's pitch, key and lengths, so a row
corrected there is corrected for every type that names the table.

**Code is written only for a new kind of geometry or a new rule.** A new kind of
builder is an entry in `typefile.KINDS`; a new geometry is a function in
`drawing/` registered in `typefile._geometries`. Neither is written per type. The
pilot's figure is not a `compose` spec (#74): its drawing needs `exp`, `min` and
a loop, which the compose layer's `+ - * /` does not offer, so it is a geometry
(`headless_screw`) every headless screw shares. A type whose figure fits
`compose` states it as primitives and parameters.

A type whose builder is its own kind of thing (the lock nut's series tables, a
table type) stays a module, as the sections below describe. They apply to a type
either way; read "module" as "data file" where they say where a field lives.

## The files

| File | When |
|---|---|
| `domains/industrial/product_types/<family>/<type_key>.py` | Every type. The file name must equal the key, or discovery refuses it. |
| `domains/industrial/product_types/<family>/__init__.py` | Once per family, with a one-line docstring. |
| `domains/industrial/names.py` head-noun list | Only when the leaf's last word (`Ball`, `Bar`, `Screw`) is not listed yet. |
| `golden-catalog/*` and `src/prism_synthetic_industrial/data/field_weights/synthetic_industrial_flat.yaml` | Every new type. Both are written by the build; never edit them by hand. |

A module declares one `SPEC = TypeSpec(...)`, of one of two kinds:

* **Breadth type.** One `BreadthRow`, with the same fields as a row file
  `data/breadth_categories/<type_key>.yaml`. The leaf, the drawing, the vocabulary and
  the brand family all follow from the row. `shape` is one of the
  shapes in `domains/industrial/drawing/breadth_shapes.py`: `sphere`, `cylinder`, `block`,
  `disc`, `tube`, `bracket` or `c_clamp`, each drawn in code; a new shape is drawn in code
  too, never copied from an image file (#803). Example:
  `domains/industrial/product_types/raw_materials/ball_stock_precision.py`.
* **Modelled type.** `category`, `standards_family`, `vocab`, `figure` and
  `extent`, `make`, `share`, `price` and `key_attributes`, the facts the tests
  hold it to (the Facts item below), and optionally `use_lines`. `make` is the
  builder: `make(gen, type_key, category)` drafts one line. A module must
  never import `domains/industrial/generate.py` at module level (that is an import
  cycle); a builder that needs `LineDraft`, `ChildDraft` or `BRANDS` imports
  them inside the function. Examples:
  `domains/industrial/product_types/fasteners/lock_nuts_nylon_insert.py` (its own builder, the
  pattern for a deepened type) and
  `domains/industrial/product_types/fasteners/screw_socket_head.py` (a family builder on
  `Generator`).

`part_number_block` is left unset unless `ecom-generate block` says otherwise
(the Block item below).

The five newer types (`nut_hex`, `bearing_radial_ball`, `wheel_depressed_center`,
`hex_key`, `kit_assortment`) are modelled types like the rest: each module declares
`newer=True`, and its builder function lives in `domains/industrial/newtypes.py`. A
newer type's `share` is its fraction of the lines (`config.new_type_share`, derived
from the specs), not a weight, and its line count is `round(lines * share)`.
A modelled type drafts exactly `max(1, round(lines * share))` products, and a newer
type `round(lines * share)`, before grouping, must-stock lines and packs add lines of their
own. `test_a_type_modules_share_sizes_its_type` holds that for each type, so a type's size
changes only through an edit to its `share` (#10).

## Where a modelled type's builder lives

**A deepened type, or any type whose family has no builder yet, keeps its
builder in its own module.** `lock_nuts_nylon_insert.py` is the pattern: its
spec space (the series tables, the stocked combinations, the vocabulary) and
its `build` function are module-level, and `SPEC.make = build`. Nothing in
`domains/industrial/generate.py` changes. Write a new `Generator` method only when two or
more types share one builder.

A module builder calls only this generator API, which is what the lock-nut
builder uses. Several names are private (leading underscore) because the API
was written for `generate.py`; a module may call them, and should call nothing
else private:

| Name | What it does |
|---|---|
| `gen.rng` | The type's own random stream. The ONLY source of randomness: never the module-level `random`, and never iterate a `set` (its order follows `PYTHONHASHSEED`, so only a check run in a fresh process sees the drift: `type_gates.builds_under_two_hash_seeds` builds the type in two processes, under `PYTHONHASHSEED` 0 and 1, and the `two_builds` gate compares them with `type_gates.difference`, which compares sha256 digests first and walks the records only on a mismatch to name the first differing SKU, so a new type's gates use it rather than a bare `==`; the golden slice sees it too). |
| `brands.pick_brand(gen.rng, type_key, gen._exhausted)` | The line's brand, skipping a brand whose spec space for the type is spent. |
| `gen._rotate(key, count)` | The next index of a deterministic rotation; use it, not `rng.choice`, for any choice the catalog must cover in full (a range, a size window's start). Each type has its own `Generator`, so the key only has to be unique within the type. |
| `gen._variant_count()` | How many SKUs the next line offers. |
| `gen._publish(inches, style)` | A length published in the brand's feed style; `style` is `newtypes.feed_style(brand, system, BRANDS)`. |
| `newtypes._window(gen, key, rows, count)` | A contiguous run of `count` rows at a rotating start. |
| `newtypes._weighted(gen.rng, table)` | One value from `((value, weight), ...)`. |
| `newtypes._nominal(thread)` | `M12x1.75` to `M12`, `1/2-13` to `1/2`. |
| `newtypes.table_provenance(...)`, `newtypes.GENERATED_PROVENANCE`, `newtypes.MM_PER_INCH` | The provenance string for dimensions read from a standard's table (`table_provenance` pairs each dimension with its standard), the one for generated rows (see [Sources](#sources-and-provenance)), the unit factor. |
| `model.keyword_attribute`, `model.length_attribute` | The attribute constructors. |
| `generate.LineDraft`, `generate.ChildDraft`, `generate.BRANDS` | The draft types and the brand list, imported inside the builder. |

A module may also import a sibling family's data table from
`domains/industrial/newtypes.py` (the lock nut reads `_NUT_UNC`, the hex nut's inch
widths across flats) rather than copy it.

**A sibling of an existing family builder** uses that builder. Only the
socket-screw family takes its type's details from the module: its builder,
`Generator._build_socket_screw`, reads one `standards.SocketScrewLine` (the
metric and inch standards, the head style and name, the head accessor, and
whether length is measured over the head). `screw_socket_head.py` declares its
own as `LINE` and passes it through `make`. A sibling socket screw does the
same and edits nothing in `generate.py`.

Every other family's builder still branches on the type key inside
`domains/industrial/generate.py`, so a new sibling of that family also edits the
builder's type-keyed tables and conditions (for example
`END_MILL_SERIES_LETTERS[type_key]`, `taxonomy.END_MILL_MATERIALS[type_key]`,
`type_key == "end_mill_ball"`).

A type built to a standard that has no extraction yet also needs that
standard's rows in `core/standards_library/tables/fastener_standards.json`; until then the build stops
with `StandardsDataError: no extraction for '<standard>'`. A module may
instead carry the table itself, as the lock nut does (see
[Sources](#sources-and-provenance)).

A threaded type that authors `Dia./Thread Size` or `Thread Size` and whose
standard has no extraction declares the sizes that standard offers in its
`SPEC`, as `sizes={standard: (size, ...)}`, stated apart from its table. The
thread-size sweep in `tests/test_catalog_coverage.py` holds every declared size
to reaching a document, and it fails, rather than skips, a standard that has
neither an extraction nor a declaration. Both names are published as
`thread_designation` (`1/4-20`) and `thread_size` (its diameter, `1/4`; #1408), so
the sweep tells them apart by the name the type authored: it reads a
`Dia./Thread Size` from every type, and a `Thread Size` only from a type that
declares `sizes`, because the breadth rows author `Thread Size` too and are built
to no standard. A coarse
row is declared by its diameter (`M24`, `1/4`); a fine-pitch row by its whole
designation (`M10x1`, `1/4-28`), because it is a size of its own. When the
type's `dimension_provenance` is a sentence rather than a bare standard name,
it either declares `line_standard`, which reads a record's standard back from
its published attributes (`set_screws_hex_socket`), or names its one table as
`read from the <standard> table`, which the sweep reads (the lock nut).

## The steps

### A new type

- **Module.** Write the module. Copy the example of the matching kind and change every
   field.
- **Block.** Check the type's part-number block: `uv run ecom-generate block <type_key>`.
   It prints the block the key derives and, when another type already uses it,
   the first free block. In that case set `part_number_block=<block>` on the
   new type's `TypeSpec` (not on its `BreadthRow`): about one new type in 135
   collides at the catalog's current type count (`figures.catalog` in `golden-catalog/stats.json`). Another open pull request can take the same
   block; `scripts/merge_pr.sh` re-checks it on the merged tree.
- **Names.** If the leaf's head noun is new, add it to `PRODUCT_NOUNS` in
   `domains/industrial/names.py`. Also give the type its shopper-readable
   name as `label="..."` on its `TypeSpec` (singular, except a pair sold as a
   pair such as Safety Glasses; plain English, capitalised, no `_`, unique):
   every product carries it as `product_type_label` beside the unchanged id,
   and a type without one stops the build (#331). Do not add the type to
   `PRODUCT_TYPE_LABELS` in `domains/industrial/type_labels.py`: that table
   keeps the labels of the older types, `register` refuses a key in both, and
   a line added to it conflicts with the next type's (#103).
- **Attribute keys (#497).** One concept is one key and one display name
   catalogue-wide, and no attribute repeats the product type. Do not publish
   `Item`, a `<Type> Style` or `Type` that equals the type's label, or a second
   spelling of a name another type already uses (`Length`, `Standards`,
   `Hardness`, `Diameter`, `Units per Pack`, `Piece Count`, `Measurement System`);
   when two concepts share a word, split them (`Grade` is a bolt's strength,
   `Wheel Grade` an abrasive's coarseness). The `one_key_per_concept` rule
   (`src/synthetic_ecommerce_data/domains/retail/rules.py`, run by `tests/test_rules_538.py`) reads the
   committed `golden-catalog/nested.jsonl` and fails on a removed key,
   a merged-away key, or one name on two keys.
- **Golden.** Build the catalog and regenerate the committed one:
   `uv run ecom-generate build --out golden-catalog`. Only the new type's
   records and the field-weights YAML should change, and `golden-catalog/stats.json`
   with them: it is a golden file like the others, committed with the PR that moves
   it (gen#536 removed the roll that used to rewrite it at the merge). The
   independence tests below enforce this.
- **Facts.** A modelled type only: declare the type's size and facts on its
   `TypeSpec` (#61). The tests read them from there, so no test file and no
   shared table is edited. `register` writes each one into its table and
   refuses a key that a table also lists:
   * `claims`: the standards a line claims, as
     `claims(facts, *, metric, provenance, standard)`; `conformance.applicable`
     calls it. Leave it unset for a type that claims nothing.
   * `may_claim`: every standard a record may claim, each one cited in the
     module; `frozenset()` for a type that claims none.
     `test_every_claimed_standard_applies_to_the_part` holds each published
     `Standards` value to it. The build never reads it, so a `claims` that
     returns a standard missing from it reds.
   * `key_attributes`: the type's key dimension, normally its size attribute.
     The price census keys the type on it (`price.KEY_ATTRIBUTES`) and every
     title names it (`test_every_title_names_its_key_dimension`). `register`
     refuses a modelled type without one. When one line can hold two SKUs
     that share the key dimension (key stock's square bar and the rectangular
     bar of its width), the builder sets `ChildDraft.also` to the second
     dimension on the SKU that needs it, and that SKU's title names both.
     Both is still nothing of its own when each dimension is a sibling's (a
     1/4" x 3/16" bar beside the 3/16" and 1/4" squares): the builder leaves
     such a SKU out of the line, as `key_stock.line_sections` does (#50).
   * `title_attributes`: only for a type whose title names another attribute
     than its price key; the title test then reads it in place of
     `key_attributes`. An O-ring is priced on its cross-section (`Width`) and
     titled by its nominal `Size`.
   * `threaded`, `fastener` and `unit_primary`: the description sentences the
     type joins ([Family tables](#family-tables)).

   The type's `share` is its own and is added on top
   ([Share](#share)): never lower another type's share to make room, because
   that moves the other type's output and breaks byte-identity. The size test
   (`test_the_catalog_is_the_size_it_was_asked_for`) sums every modelled
   share, so a total above 1.0 is expected. A breadth type edits no pinned
   count: the breadth part of the catalog's size is read from the rows.
- **Gate test.** A modelled type only: copy `tests/test_type_lock_nuts_nylon_insert.py` to
   `tests/test_type_<type_key>.py` and change `KEY` and `DEFAULT_SKU_FLOOR`
   ([SKU floor](#sku-floor)). It is the per-type gate template: uniqueness,
   census names, determinism and a committed golden slice. Two whole-build
   checks need no line here: `tests/test_type_seam.py` runs each once for every
   type (#790). That the type builds the same alone as in the whole build, so
   building it or leaving it out moves no other type, is
   `test_every_type_built_alone_is_its_slice_of_the_whole_build`; that every
   type still builds as the committed golden has it, naming each type that
   moved, is `test_every_type_builds_as_the_committed_golden_has_it`.
   Write the slice with
   `uv run python tests/test_type_<type_key>.py`.
- **Price.** Declare a price model (`price=` on the `TypeSpec`; `register` refuses a
   modelled type without one). It is keyed on `key_attributes` (the Facts item). A
   type that publishes its material under another name than `Material` names
   it in `MATERIAL_ATTRIBUTES` in `core/price.py` (a wheel's is its
   `Abrasive Material`), since the census spec is the key in one material. A
   brand-census type also names the attribute the census puts in its spec
   (flutes, grit, closure) in `SPEC_ATTRIBUTES`; a SKU sparsity leaves
   without one is in no spec and the row's note counts it. A type the census has no prices
   for declares `measured=False`; one it has prices for restates its census
   rows and is fitted ([Price](#price)).
- **Figures.** Restate the published figures the type moves
   ([Figures to restate](#figures-to-restate)).
- **Checks.** Run the checks.
- **Merge.** Merge with `scripts/merge_pr.sh <PR number>`, never with the GitHub button
   or `gh pr merge` (see [Merging](#merging-every-type-pr-goes-through-merge_prsh)).

### Deepening an existing breadth type

A breadth key (a row file in `data/breadth_categories/` or a breadth module)
becomes a modelled type with many SKUs. The other types must stay
byte-identical; only this type's records change. Each step below names the
rule it follows; the rules are in
[The rules a deepened type follows](#the-rules-a-deepened-type-follows).

1. Survey the spec space before writing code: the series a distributor
   stocks, the standard or table each series' dimensions come from
   ([Sources](#sources-and-provenance)), and the stocked material, finish and
   grade combinations of each.
2. Write the modelled module under the same key, with its own builder
   ([Where a modelled type's builder lives](#where-a-modelled-types-builder-lives)).
   Example: `domains/industrial/product_types/fasteners/lock_nuts_nylon_insert.py`. Carry over
   what the breadth row fixes ([What to keep from the breadth row](#what-to-keep-from-the-breadth-row)),
   Name each attribute as the census does: `vocab` names must pass
   `test_every_published_name_passes_the_census_gate` (look a name up in
   `reference-statistics/00_attribute_name_census.json`), and a name may not
   repeat the leaf's own noun (the lock nut publishes `Type`, because
   `Nut Style` is refused). Set the share ([Share](#share)), the figure and `extent`
   ([Figure and extent](#figure-and-extent)) and the price model
   ([Price](#price)).
3. Delete the key's breadth row file (or breadth module). The key keeps its
   derived part-number block, so `ecom-generate block <type_key>` says to leave
   `part_number_block` unset.
4. Declare `claims`, `may_claim`, `key_attributes` and the family sentences
   it qualifies for on the `TypeSpec` (the Facts item of [A new type](#a-new-type));
   `key_attributes` is the breadth row's `size_attr`. Then add the type to the
   shared tables it needs (none: the `TypeSpec` carries all of it).
5. Do the Names, Golden, Facts, Gate test, Price, Figures and Checks items of
   [A new type](#a-new-type).
6. Check that every other type is byte-identical, at both sizes, with the
   command in [Comparing the other types](#comparing-the-other-types). Only
   the deepened key may differ.
7. Put the measured facts in the pull request body: the type's SKUs and
   products at both sizes, the line fill ([Share](#share)), the breadth
   row's sizes found ([What to keep](#what-to-keep-from-the-breadth-row)),
   the price rows for a measured type ([Price](#price)) and the comparison's
   output.

### Moving an existing type into its own module

The output must stay byte-identical.

1. Find every entry for the key:
   `grep -rn '<type_key>' src/synthetic_ecommerce_data/core src/synthetic_ecommerce_data/domains/industrial`.
   For a modelled type, the entries are in `LEAVES`, `DRAWING` (identity
   pairs), `VOCAB`, `STANDARDS_FAMILY`, `FIGURES`, `USE_LINES`, `price.KEY_ATTRIBUTES`,
   `noise.THREADED`, `noise.FASTENERS`, `noise.UNIT_PRIMARY`, `noise.CUTTING`,
   `compat.RELATIONS` and `compat.NEAR_MISS_PERIOD`. These become the `TypeSpec`
   fields `category`, `figure`, `vocab`, `standards_family`, `use_lines`,
   `key_attributes`, `threaded`, `fastener`, `unit_primary`, `cutting`, `compat` and
   `near_miss_period`, plus `make` (the builder), `share`, `claims`, `may_claim` and
   `title_attributes` (the Facts item of [A new type](#a-new-type)). `tests/type_facts.py`
   keeps no per-type table: it reads the spec. For a breadth type, the entry is its row file
   `data/breadth_categories/<type_key>.yaml`.
2. Move each entry into the module's `SPEC`, and delete it from the shared
   table. A key that is declared in both places is refused.
3. Build into a scratch directory and compare:
   `uv run ecom-generate build --out /tmp/out && diff -rq golden-catalog /tmp/out`.
   The diff must print nothing.

No test table is edited: the discovery, fresh-reader and first-import tests
are parametrized over `typespec.discover()`, so they pick up the moved module
on their own.

### Table types

Use a table type (`domains/industrial/tabletype.py`, #101) when a type does not parameterise easily: a dozen real sizes from one published chart, a few materials, a few packs. Examples: `domains/industrial/product_types/fasteners/cotter_pins.py` and `retaining_rings_external.py`. A type exists once, so delete its breadth row file in the same PR.

* **Fields.** `columns` (the published name of each chart column, the size first) and `rows` (one real size per row, rising); `variants` (material, finish, price factor, cheapest first at 1.0); `packs`; `base_price`, `size_slope`, `pack_slope`; `draw` and `extent`; `share`; `unit` (`"mm"`, or `"in"` for an inch chart). `spec(TABLE)` refuses a table that breaks an order.
* **Facts.** Publish only what the chart gives, and cite the chart and the day it was read in the module docstring. Say so if the standard itself was not read. A column the chart lacks (a cotter pin's length) is not published.
* **A chart that names no standard.** Leave `standard` empty and state `source`, the supplier's chart: the provenance names it, and a record claims no standard (`Standards` is not published). `spec(TABLE)` refuses a table that states both or neither. The nails do this (gen#751, below).
* **A column another type publishes.** Use that type's name and spelling (a sprocket's `Pitch` is the roller chain's). Every column is a length of this type only: the unit-mixing defect reads a type's own lengths, so a name that is a length here and not there moves nothing there. `moved_from_the_golden` in `tests/type_gates.py`, run once by `test_every_type_builds_as_the_committed_golden_has_it` in `tests/test_type_seam.py`, is the gate. The defect restates the published figure in the other system, so a builder whose spelling rounds a table value (a nut's 7/16" height published as `0.438"`) records the value in `ChildDraft.exact`; restated from the rounded figure, it reads `11.13mm` where the table's 7/16" is 11.11 mm (#50).
* **Attributes the table cannot state.** A `Variant` is a material. For a style with its own columns (a turnbuckle's end fittings, a shackle's body), wrap the `make` of `spec(TABLE)` with `dataclasses.replace` and add the attributes there, as `turnbuckles.py` does. The type is still a table type: `tabletype.tables()` records it by its key, so nothing else is written. A measurement two types publish under one name carries one unit in both (`Load Capacity` is in lbf): `tests/test_nested_entry_contract.py` is the gate.
* **A quantity drawn from a range.** Every quantity a type publishes is `tabled` unless its `AttrSpec` says `source="drawn"` (`vocab.py`): the facet rule reads that word, not the dispersion ratio, to offer a list or a range (gen#95). The one tabled quantity offered as a range is `Units per Pack`, a threshold (`RANGE_QUANTITIES`, [package quantity](package-quantity.md)). A table type's columns are tabled. Declare `drawn` only for a value the builder draws from an interval (none does since an end mill's Neck Length became a standard reach, #859); `test_every_declaration_agrees_with_the_data_it_describes` reds if the data disagrees.
* **Price.** A declared estimate, not a measurement: `base_price` is the first row in the first material and pack, a larger size costs more, a later material costs its factor, and a larger pack costs more in total and less a piece. There is no census row, no borrowed model, no noise and no fit.
* **Drawing.** `draw(values)` gets each column's length in inches from the SKU's own record and returns a `Figure` scaled from them. It carries no text; a proportion no column gives is a named constant in the module.
* **Share.** Two rules, both at the default build, where a type's product count is its `lines_by_type` and its SKU count its `skus_by_type` in `golden-catalog/stats.json`:
  * **At least 5 SKUs per table row.** A size column no other type publishes has a dispersion of rows / SKUs, and a dozen sizes over too few SKUs reads 0.44 to 0.48 at 13 products against the 0.50 threshold. Since gen#95 this no longer decides the control: a table column is declared `tabled` (below), so it is offered as a list at any share. The rule stays so that each size is carried by several products.
  * **At least 40 products.** `smallest_faceted` in `prism/derive.py` pins the faceted quantity on the fewest products (a roller chain's Roller Dia., on 30), with ties broken by attribute key order. A type at 40 or more never takes that pin, so it is one shared line fewer to edit.
  * A share of 0.016 gives 42 products and suits a table of up to about 13 rows. A 20-row table needs about 60 products, a share of about 0.023.
* **Tests.** Copy `tests/test_type_cotter_pins.py`, restate the table in it, and write the slice with `uv run python tests/test_type_<key>.py`. `tests/table_gates.py` holds the shared size, price-order and drawing gates.

**What a table type's PR edits.** Its own files, which no other PR touches:

* `src/synthetic_ecommerce_data/domains/industrial/product_types/<family>/<key>.py` (new)
* `tests/test_type_<key>.py` (new)
* `tests/data/golden_slices/<key>.jsonl` (new, written by the test module; `scripts/measure_pins.py` rewrites it on every regeneration)
* `src/synthetic_ecommerce_data/domains/industrial/data/breadth_categories/<key>.yaml` (deleted, when the type had a breadth row)

Generated files. Rebuild them with `uv run ecom-generate build --out golden-catalog`, and for the measured builds the command beside the last item below; `scripts/merge_pr.sh` rebuilds them again at merge, so a conflict in one is never resolved by hand. The retail totals are not here: nothing under `golden-retail/` is committed (gen#536), and a test measures them with `retail_figures.figures()`:

* `golden-catalog/*`
* `src/synthetic_ecommerce_data/core/data/measured_builds.json` (the pinned price figures and the 100K build's sizes, gen#85; `uv run python -m synthetic_ecommerce_data.domains.industrial.measured_builds`, about 40 s)
* `src/prism_synthetic_industrial/data/field_weights/synthetic_industrial_flat.yaml`
* `src/synthetic_ecommerce_data/picture_styles.json` (each type's picture style, [picture-styles.md](picture-styles.md); `uv run python -m synthetic_ecommerce_data.picture_styles`, about 40 s)

Shared files, edited by hand:

* `src/synthetic_ecommerce_data/domains/industrial/names.py`: a `NAME_EXCEPTIONS` row for each column name the census lacks. Use a census name and there is no edit.

The whole catalog's measured figures are not edited by hand: the facet rule's band and attribute counts (once `MEASURED_DISPERSION` in `prism/derive.py` and two counts in `tests/test_facet_control_rule.py`), and the type, brand and drawing counts the docs used to quote. The build writes them under `figures` in `golden-catalog/stats.json`, the tests read them there, and `tests/test_measured_figures.py` refuses a doc that restates one (#103). A conflict in them is resolved by the rebuild.

The SKUs and counts the tests pin on the committed catalog (the handle-less lens SKUs and floor, the title-cap counts, the mutation bed's golden anchor) are rule-picked into `tests/data/golden_pins.json` by `uv run python scripts/measure_pins.py`, run after the rebuild; `tests/test_golden_pins_50.py` refuses a typed pin (#50). The same run rewrites every golden slice, and measures the `figures` a type test compares exactly on one build: a test reads the default build's SKU and product counts from `golden-catalog/stats.json` (`pinned.sku_count(KEY)`), and anything else it measured on one build (a count at `LARGE_LINES`, the sizes a defect rewrote) from the fixture with `pinned.figure(__file__, name)`, after its module gains a `measure_pins(config)` and a row in `pinned.MODULES` (`tests/pinned.py`). `tests/test_golden_pins_restated_50.py` refuses such a figure typed. A census band stays a band: it is never a figure. `--golden DIR --seed N --out FILE` measures another catalog into another file; `tests/test_golden_pins_reseed_50.py` runs it on a build with another seed, where every pin moves, and on one with a rule's SKUs taken out.

A pin still typed by hand shows on another seed: `uv run python scripts/reseed_proof.py` moves the default seed in a scratch worktree of HEAD, runs the rebuild `scripts/merge_pr.sh` runs, then the tests that read what it rewrote (`--all`: the whole suite), and prints each red test or `green`. It takes most of an hour (#50). A test that holds a census band or floor on one draw is judged at the default seed only and left out of it: `price.FITTED` is fitted to that seed's one draw, and the default build has too few product lines per type to land in band on every seed. Such a test carries `@pytest.mark.default_seed_band`, which the proof deselects; every other test still has to pass on the moved seed. `DEFAULT_SEED_BANDS` in `tests/test_reseed_proof_50.py` lists the marked tests, so a new mark is a reviewed change there and never a way to quiet a moved seed.

Nothing else is edited. A table type is found from the registry (`tabletype.tables()`), so it is not added to `NOT_MEASURED` in `tests/test_price.py` and has no row in `DISTINCT_SPEC_FLOOR` in `tests/test_catalog_brands_voice.py`. The `table:` rows in `scripts/mutation_check.py` cover the mechanism; a type adds none.

## The rules a deepened type follows

Each rule is what the first deepened type, `lock_nuts_nylon_insert` (#53),
did, with the command that settles it. The commands run from the repository
root.

### Share

Aim for about 1,000 SKUs at `--lines 39000` (maintainer ruling, 2026-10-07,
#53). That is a share of about 0.012 to 0.02, depending on how many SKUs a
line holds: pick one in that range, build at `--lines 39000`, and adjust it
toward 1,000. When the real spec space runs out first, fewer SKUs are fine;
never invent sizes or combinations to reach the figure. The types deepened
before the ruling (the lock nut and the set screw, at 0.1) keep their share,
because changing it moves their output. State the share and the SKU counts at
both sizes in the pull request body.

The share is a ceiling, not a guarantee: a line whose every SKU its brand has
already made builds nothing. The fill is lines built over lines drafted, and
`lines_by_type` in `stats.json` has the lines built (set `SHARE` to the
type's share):

```sh
SHARE=<share> python3 -c "import json, os; s = json.load(open('golden-catalog/stats.json')); print(s['lines_by_type']['<type_key>'], 'of', round(float(os.environ['SHARE']) * s['config']['lines']), 'lines;', s['skus_by_type']['<type_key>'], 'SKUs')"
```

Run the same command on the `--lines 39000` build's `stats.json` for the
large figures. A much lower fill means the module models too little of the
spec space: add series or combinations; never raise the share to hide it.

### Product-constant and variant attributes

A product is what search groups by (a screw of one type, maker and material); its SKUs
are the versions that differ by size. The split is the `scope` of each attribute in the
type's vocabulary (`vocab.py`): `line` is product-constant (brand-level properties:
material, finish, grade, head or point style), `sku` is the variant (the size ladder
and pack quantity). The measurement system, under all three spellings (so `dimension_type`
too), is product-constant in every type: a product is metric or inch, never both.
`product_constant_names(type_key)` and `variant_names(type_key)` read the declaration.
Builders put a `line`-scope attribute on the line, and a draw that makes it per SKU
splits the product: `tests/test_product_constant.py` holds the default build to it,
and `ecom-generate build` refuses a catalog that breaks it or leaves
`variants_per_product` (the report prints the SKUs per product by type).

The two refusals on `variants_per_product`, with the default knob (`core/config.py`):

- A product has at most 5 SKUs, the knob's largest count. This holds for every type but a
  grouped one (`domains/industrial/grouped.py`, #710), whose grouped products draw the type's
  own table and may reach that table's largest count (15).
- A type of 20 or more products has a median of at most 2 SKUs per product: 2 is the
  count where the knob's cumulative weight first reaches 75%. A type of fewer
  products is not checked: a median over so few says nothing about the distribution.

`distribution_problems` in `domains/industrial/product_split.py` derives both from
the knob, so a changed knob moves them; the floor of 20 is the fixed constant
`MEDIAN_MIN_PRODUCTS` in the same file. The refusal names the type and the count
(`<type>: a product has N SKUs, the knob's maximum is M`; `<type>: median N SKUs per
product, the knob allows M`). A product draws its count from the knob
(`domains/industrial/generate.py`), and a pool smaller than the draw lowers it. A grouped
type's median may reach its own table's 75% count (13 on `RUN`): the grouped products are most of
the type.
`tests/test_variant_bounds_doc_252.py` holds these numbers to the code's.

### SKU floor

`DEFAULT_SKU_FLOOR` in the type's gate file is two thirds of the type's
default SKU count, rounded down to a ten: a type at the ruled share builds
only about 60 to 100 SKUs at the default size, so rounding to a hundred would
give it a floor of zero. It catches a collapse back to a breadth row's one or
two SKUs; it is not a target. The count is `skus_by_type` in the command
under [Share](#share). The two existing gate files,
`test_type_lock_nuts_nylon_insert.py` and `test_type_set_screws_hex_socket.py`,
keep their floor of 300, as they keep their share.

### Figure and extent

**Figure.** Reuse the family's figure when it draws the part (the lock nut
uses `hex_nut`). Otherwise compose one from the shared primitives
([Composing a figure from primitives](drawings.md#composing-a-figure-from-primitives)),
in your type module or in `domains/industrial/drawing/figures.py`, following
[Adding a drawing for a new type](drawings.md#adding-a-drawing-for-a-new-type):
the signature is `figure(record: dict[str, str]) -> Drawn`, where `record`
maps each published attribute name of the SKU to its value. A breadth shape
will not do: it draws every SKU `nominal`, and
`test_nominal_geometry_stays_rare` allows a modelled type at most 10%.

**Extent.** The `(width, height)`, in inches, of the largest bounding box
the figure draws for any SKU of the type: the whole drawing, not the part's
own size. `hex_nut` draws the face (its height is the width across corners)
above the side view, with a gap of 0.3 times the corners between them, so a
nut's drawing is `1.3 x corners + height` tall: the M36 ISO 7040 nut is
2.50" across corners and 1.53" high, and its drawing 4.78" tall. Measure it
on the default build and on the `--lines 39000` build, take the larger of
each side, add 0.1" and round to 0.05": the lock nut's 2.50 x 4.78 gives
`extent=(2.6, 4.9)`.

```sh
CAT=golden-catalog KEY=<type_key> uv run python - <<'PY'
import json, os
from pathlib import Path
from synthetic_ecommerce_data.core import bundle
from synthetic_ecommerce_data.domains.industrial.drawing.figures import FIGURES
cat, key = Path(os.environ["CAT"]), os.environ["KEY"]
facets = bundle.flat_facets(cat)
figure, extent = FIGURES[key]
w = h = 0.0
for line in (cat / "nested.jsonl").read_text("utf-8").splitlines():
    parent = json.loads(line)
    if parent["product_type"] == key:
        for record in bundle.records(parent, facets):
            x0, y0, x1, y1 = figure(record).figure.bounds()
            w, h = max(w, x1 - x0), max(h, y1 - y0)
print(f"{key}: largest drawn {w:.2f} x {h:.2f} in; declared extent {extent}")
PY
```

Set `CAT` to the `--lines 39000` build's directory for the second
measurement. Any positive extent builds, so measure with a placeholder such
as `extent=(1.0, 1.0)` first; `test_no_product_exceeds_its_types_extent`
fails until the measured one is set.

### What to keep from the breadth row

| Row field | In the modelled module |
|---|---|
| `key` | The same key: the module's file name and `SPEC`'s first argument. |
| `category` | `category=`, unchanged. |
| `family` | `standards_family=`, unchanged: it picks the type's brands and standards pool. |
| `item` | `LineDraft.item`, the title's noun, unchanged. It is not published as an attribute: an `Item` row repeated the product type (#497). |
| `size_attr` | The SKU's `primary` attribute, same name; it is the type's `key_attributes=` on its `TypeSpec`. |
| `size_values`, `featured_sizes` | Every value must be offered by the spec space and appear at the default size. The row's `reason` names the reference queries they serve. |
| `attributes` | Replaced by the type's own vocabulary. A value may become more specific (`Stainless Steel` became `18-8 Stainless Steel` and `316 Stainless Steel`). |
| `descriptor_attr` | The title descriptor, `LineDraft.descriptors` (the lock nut's is `Material`). |
| `shape` | Replaced by `figure` and `extent`. |
| `price_range` | Not read. A modelled type is priced by its `price=` model ([Price](#price)). |
| `skus`, `reason` | Dropped. |

No test checks the sizes yet. This prints how many SKUs carry each of the
row's `size_values` in the committed slice; every count must be above 0:

```sh
python3 -c "import json, sys, collections; c = collections.Counter(a['value'] for l in open('tests/data/golden_slices/<type_key>.jsonl') for a in json.loads(l)['attributes'] if a['name'] == sys.argv[1]); print({v: c[v] for v in sys.argv[2:]})" '<size_attr>' <size_value> <size_value> ...
```

The lock nut's row asked for `1/4-20 5/16-18 3/8-16 7/16-14 1/2-13 M8x1.25
M10x1.5`; the slice has 8, 11, 9, 7, 9, 15 and 14 SKUs of them.

### Sources and provenance

A size table several types need (a thread series, a key series, a nut width) is a file in the
standards library, `core/standards_library/tables/` (README, "The standards library"): add the
file, never an edit to a shared list, and read the sizes the type stocks with
`library.table(name).select([...])`.

Every published dimension is read from a table a reviewer can open: a
standard's rows extracted into `core/standards_library/tables/fastener_standards.json`, or a table in
the module whose comment names the source file and the commit it was read
from (the lock nut's metric rows: FastenersWB `iso7040def.csv`,
`iso10512def.csv`, `iso10511def.csv` and `nyloc_def.csv`, at the commit that
`core/standards_library/tables/fastener_standards.json` records, and the column each value is, such
as `s_max` or `h_max`). A conventional size ladder with no dimensional table
is allowed (the inch lock nuts), but:

* a dimension no readable source gives is **not published**: the inch lock
  nut publishes no `Height`. Never scale or interpolate it from a neighbour;
* a line claims a dimensional standard (`LineDraft.standard`) only when every
  row it offers was read from that standard's table; otherwise
  `standard=""`.

A row whose dimensions were read from a standard's table publishes
`dimension_provenance` from `newtypes.table_provenance(...)`, which names the
table each dimension was read from (the hex nut and the lock nut do this).
`newtypes.GENERATED_PROVENANCE` is only for rows whose dimensions are
generated. `type_gates.provenance_problems` checks that every published
dimensional claim is named.

### Price

A modelled type is priced by the `PriceModel` it declares as `price=` on its
`TypeSpec` (`core/price.py`; the README's "Price" section under
"Realism" says what the terms are). Which kind of model it declares depends
on whether the price census
(`reference-statistics/P2_price_census.json`, `deep_types`) has the type
with 30 or more priced rows.

**No census rows: `measured=False`.** Declare the model with
`measured=False` and a comment that says where its level comes from and that
it is NOT MEASURED; the ball-pein hammer's is an example. Such a type gets
no price rows, so nothing checks its prices against a census. To give it
census rows, measure them as #69 did for the lock nut and the set screw:
extend `scripts/price_census_collect.py` and `scripts/price_census_parse.py`
(archive.org only, serial) and let the parser write the entry. Once its entry has landed, restate it in
`price.CENSUS` (and `ENDINGS`, `LENGTH_CENSUS`), run
`scripts/fit_price_model.py --write` and leave `measured` at its default, as
the lock nut and the set screw did in #69's second part. A type with no census rows of its own
that prices as a sibling does is listed in `price.BORROWS` instead (the
button, flat and low-head socket screws borrow the socket head's model). A
type module declares that with `borrows="<census type>"` in place of
`price=`; declaring both is refused at registration. A borrower's key is
held to the span its model was fitted over when `price.MEASURED_SPANS`
records one, so a larger part is never priced on the model's run-out slope:
the O-rings borrow the flat washer's model, keyed on the cross-section
(`Width`) and clamped below at the M3 washer's 0.126". Say in the module
that the borrowed price is generated, not measured.

**A type sold as a set of other types' parts: price it from its contents.**
A kit's census key (`Piece Count`) says how many pieces it holds, not
what they are, so its price is keyed on what they cost instead: list it in
`price.CONTENTS_PRICED`, and `price.price_key` reads `price.kit_contents`,
each piece priced on its own type's curve at that type's census per-piece
share (`price.PER_PIECE`). Its slope is then 1.0 and the fit gives it no
group noise. `KIT_PARTS` is read from `newtypes.KITS`, so a new kit kind of
an existing part type needs no price change; a kit of a new part type needs
that part's `PER_PIECE` row, which
`test_each_kit_part_is_priced_at_its_census_per_piece_share` checks against
the census.

**Census rows: restate them, then fit.**

1. Restate the type's census figures in `core/price.py`, copied from the
   census file, never retyped from elsewhere: its `CENSUS` row (n, p10, p50,
   p90, the key-dimension slope and its pair shares), its `ENDINGS` mix, and,
   where the census measures them, its `LENGTH_CENSUS`, `BRAND_CENSUS` and
   `TYPE_TIER_CENSUS` rows. `tests/test_price.py` checks each against the
   file, and `test_every_type_with_30_census_rows_is_restated` fails until
   every type with 30 rows is in `CENSUS`.
2. Fit the anchor and the noise:

   ```sh
   uv run python scripts/fit_price_model.py           # print the fit and every row at both sizes
   uv run python scripts/fit_price_model.py --write   # and write the literals between the fit markers
   ```

   It builds the default catalog and the 100K one (`--lines 39000`) and
   scores every row at both; about 2 minutes. It writes the literals between
   the `# @fit-begin` and `# @fit-end` markers of `core/price.py`'s
   `MODELS` table and of the socket head screw's module. A measured type
   declared in its own module needs the same markers around its fitted
   fields, and a branch in the script's `main` that writes them there and
   leaves it out of the `price.py` table, as it does for `SOCKET_PY`.
3. Rebuild `golden-catalog/` and the slice, then run `tests/test_price.py`.
   Every price row of the type must land in its band at both sizes, or be
   declared below.

**A row that leaves its band is declared, never given a wider band.** The
bands are `price_report`'s (`P50_BAND`, `SPREAD_BAND`, `MONOTONE_BAND`, and
three census standard errors where the census sample is small), one rule for
every type. A p50 or p90/p10 band is also widened by the build's own error,
three bootstrap standard errors over the type's product lines, at most
`BUILD_SE_CAP` (x1.25) either side (#891). That widening comes from the
build's sampling; a row is never given it as a declaration. When the fit says a row cannot reach its band, find the
cause, then declare it in `core/price.py` with that cause and the issue
that fixes it:

* **A pin**, for a row the cause holds on one side of its band: its reason in
  `PINNED_SHORTFALLS`; its figures at both sizes are not typed: run
  `uv run python -m synthetic_ecommerce_data.domains.industrial.measured_builds`
  and they appear in `PINNED_FIGURES`, read from the generated file. At each size the row may then move no further
  out than that size's figure, within `PIN_TOLERANCE`, and must stay on its
  side (the kit p90/p10 was one, #76, until the kit range widened). A size a pin
  records `None` for is one the row lands in band on: the pin holds there
  while the row stays in band
  (`test_a_pin_recorded_none_for_a_build_holds_while_the_row_stays_in_band`
  plants one). A figure a reason quotes is read from `PINNED_FIGURES` in
  an f-string, never typed, so a refit cannot leave it stale. A figure that
  states the cause is held by a test that measures it: the wheel's pin
  (retired by #80) named what its brand tiers alone gave, and
  `test_the_wheel_brand_tiers_alone_leave_the_row_in_band_at_100k` now holds
  that the tiers alone no longer put it out of band.
  There is no looser declaration: a row that lands on either side of its
  band from one build to the other has a model to fix, as the kit p50 did
  (#71: a kit was one group draw per page, so its few pages moved its median
  with the build's size; it is now priced from its contents).
* **Each record is the build's own figure.**
  `test_each_recorded_figure_is_the_figure_its_build_produces` holds every
  `PINNED_FIGURES` entry equal to its row's figure at
  that size (a dollar p50 to the cent, a ratio to three places), so a record
  is never loosened by hand, nor left loose after the row improves. The fit
  flags a stale one "re-record"; the module above rewrites the file.
* **A slope cut**, where the census slope alone (with the pack term, for a
  pack-sold type) spreads the shown price wider than the census p90/p10: its
  reason in `SLOPE_CUTS`. The fit refuses to lower any other type's slope. A
  pack-sold type whose shown price climbs slower than its per-piece slope
  publishes its pack instead: ranked by size (`price.pack_quantity`), as the
  socket screw does, or drawn per group page and priced within a size
  (`price.page_pack`, `price.PACK_ELASTICITY`), as the hex bolt does since
  #86. Where the census's p90/p10 would leave a cut type no size slope, the
  fit aims at `price.SLOPE_CUT_AIMS` instead, inside the row's band, and the
  reason in `SLOPE_CUTS` says so.
* **A size noise**, where one spec's brands must sit close while its size
  pairs invert: its reason in `SIZE_NOISE`.

The fit exits 1, before it writes, on an undeclared row out of band or a pin
that no longer holds. A pin that moves further out is re-recorded by the
module, with its cause re-read. Put
the type's rows (census, default, 100K, band) in the pull request body,
from the fit's output.

### Family tables

`core/noise.py` adds a sentence to a record's description by family
table. A type joins a table when the sentence is true of every SKU it
publishes:

* `THREADED` (type key to its thread-size attribute) writes
  `Not for M10 or M16 threads.`, the neighbouring diameters. A type sold by
  one thread designation joins it, with `threaded=` on its `TypeSpec`.
  `tests/test_compatibility_text.py` reads the specs, and then requires
  every thread to be a real designation that agrees with `Thread Type`, and
  the type to offer Metric Coarse, Metric Fine, UNC and UNF. A pitch that
  test's tables lack is added there from the one table they cite.
* `FASTENERS` writes what the part is not (`Zinc-plated steel (not
  stainless).`). A fastener that publishes `Material` and `Finish` joins it,
  with `fastener=True`.
* `UNIT_PRIMARY` writes a unit equivalent of the type's primary length. A
  type whose primary attribute is a length (a `Size` or a `Diameter`) joins
  it, with `unit_primary=`; a thread designation is not a length.
* `CUTTING` writes the "suitable for" sentence. A cutting tool joins it, with
  `cutting=True`.
* `compat.RELATIONS` writes the cross-reference sentence (`Takes a 5mm hex
  key.`, `Fits M8x1.25 bolts and screws.`) from one published attribute. A
  modelled type declares `compat=(kind, attribute)`, with kind one of
  `hex_key`, `drive`, `tap`, `drill`, `nut` or `washer` and the attribute the
  sentence reads, or `compat=False` when no sentence is true of it. Leaving
  it unset is refused at registration, so a type cannot go without one by
  saying nothing.
* `compat.NEAR_MISS_PERIOD` is for a type whose builder offers a fine-pitch
  near miss of a diameter: `near_miss_period=N` (at least 2) builds every Nth
  line of a diameter to the fine pitch. A hand-kept list of types here meant a
  new type never got one.

Each record's sentences draw from its own stream (`noise.record_rng`), so
joining moves only this type's records. `tests/test_noise_text.py` checks
every sentence against its tables; run it after joining. The lock nut
joins `THREADED` and `FASTENERS`; a type that qualifies should do the same.

### Comparing the other types

Build `main` and the branch at both sizes, and compare each emitted file
type by type. `main` builds in its own checkout, so the branch's working tree
is not touched:

```sh
git fetch origin main
git worktree add --detach /tmp/sip-main origin/main
for size in 2600 39000; do
  uv run --directory /tmp/sip-main ecom-generate build --lines $size --out /tmp/sip-cmp/main-$size
  uv run ecom-generate build --lines $size --out /tmp/sip-cmp/head-$size
  python3 - /tmp/sip-cmp/main-$size /tmp/sip-cmp/head-$size <<'PY'
import hashlib, json, sys
from collections import defaultdict
from pathlib import Path
base, head = Path(sys.argv[1]), Path(sys.argv[2])
moved = set()
for name in ("flat.jsonl", "nested.jsonl", "images.jsonl"):
    sides = []
    for root in (base, head):
        by_type = defaultdict(hashlib.sha256)
        for line in (root / name).read_text("utf-8").splitlines():
            by_type[json.loads(line)["product_type"]].update(line.encode() + b"\n")
        sides.append({k: h.hexdigest() for k, h in by_type.items()})
    for key in sorted(sides[0].keys() | sides[1].keys()):
        if sides[0].get(key) != sides[1].get(key):
            moved.add(key)
            print(f"{name}: {key} differs")
for name in ("mapping.flat.json", "mapping.nested.json"):
    if (base / name).read_bytes() != (head / name).read_bytes():
        print(f"{name}: differs (expected only for a new attribute name)")
print("types that moved:", sorted(moved) or "none")
PY
done
git worktree remove /tmp/sip-main
```

For the lock nut, both sizes print `types that moved:
['lock_nuts_nylon_insert']` and no mapping line. The default size is
`--lines 2600`. The two builds at 39000 take about 45 s each.

### Figures to restate

The default build's figures are not restated: the README and
`docs/drawings.md` point at `skus`, `lines` and `figures` in
`golden-catalog/stats.json`, or at the command that prints a figure the build
does not measure (the lensed SKUs, the archive size), and
`tests/test_measured_figures.py` refuses a doc that quotes one (#103).

The large build's figures are not restated either: its `skus`, `lines` and
`skus_by_type`, and each pinned price row's figure at both sizes, are in
`src/synthetic_ecommerce_data/core/data/measured_builds.json`, which the
build module `domains/industrial/measured_builds.py` writes and
`scripts/merge_pr.sh` rebuilds at merge. The README points at it; a type
that moves them runs the module and commits the file (`tests/test_price.py`
is red until it does), and a conflict in it is never merged by hand.

## Several kinds under one node (the hammers, #305)

A leaf is normally one type's own two-word plural. The exception is a node a shopper
names as one thing and then narrows by kind: `Hand Tools > Hammers` holds seven kinds
(`hammer_ball_pein`, `hammer_claw`, `hammer_framing`, `hammer_club`, `hammer_sledge`,
`hammer_rubber_mallet`, `hammer_dead_blow`), each its own `product_type` with the same
attributes (head weight, handle material, face diameter, overall length). To add a kind:
add a `HammerKind` to `domains/industrial/hammers.py` and a three-line module under
`product_types/hand_tools/` named for the key (`SPEC = hammers.spec(hammers.<KIND>)`).
A node that holds several types is declared in `taxonomy.SHARED_LEAVES`, which relaxes the
one-type-per-leaf and two-word rules for that node alone. A type key, the nested
`product_type`, is a snake_case id (`hammer_claw`), never a display name (`Claw Hammer`); the flat
file's `product_type` is the category leaf (`Hammers`) and the key stays in `image_id` (gen#125);
`tests/test_hammers_305.py` refuses a hammer that is not under the node and a leaf whose
products mix the two formats.

Every kind carries text-match decoys (the standing rule of gen#294): three lines in six
(`hammers.DECOY_PERIOD`) say a misleading word AFTER the item, so a brand's title template
stays one per type, and their attributes stay true. The class names the word:

| Class | Title says | Truth |
|---|---|---|
| category word (special: an `Item`/`product_type` policy, not a category policy) | `Claw Hammer, Sledge Series`: another kind's noun | a claw hammer, not a sledge; all 7 kinds share the one `Hand Tools > Hammers` node, so no category policy can tell them apart |
| material named but absent (generic) | `Claw Hammer, Hickory-Look` | the handle is steel or fiberglass |
| incidental word, short title (generic) | `Claw Hammer, Hickory Creek` (the whole indexed title: 5 words or fewer, no brand, qualifier or size; one SKU, gen#320) | the creek is a place name |

`tests/test_hammers_305.py` pins at least three of each class per kind and that the
handle never is the named material. Only the flat `title` is short: `parent_title` and the nested title keep the brand form. One predicate, `hammers.is_incidental_decoy_title`, tells the class-4 title to the gates that read titles (the voice and the key-dimension gate exempt it). The color classes do not apply: a hammer has no color.

## A decoy for an industrial seed query (#462)

The Combined demo runs a category policy on the industrial half, and a policy has nothing visible to
remove unless a real product merely mentions the queried noun. That product is a decoy: a breadth
type (a module under `domains/industrial/product_types/decoys/`) whose SKU title holds the seed's
words, such as `Hex Nut Driver`, `Roller Chain Breaker Tool` or `Square End Mill Storage Case`, and
whose category path does not name the seed's own category. It is a real accessory, holder, tool,
lubricant or storage item with true attributes, never a wrong product, and its leaf is its own
(one type per leaf, no change to `SHARED_LEAVES`). To serve a seed, add or reuse such a module and
list its key under the query in `domains/industrial/seed_decoys.py`:

- `SEED_TERMS[query] = (terms, forbidden)`: the words one SKU title holds, and the plural-leaf
  phrases the category path must not hold (`"hex nuts"`, not `"nut"`, which a `Nut Drivers` leaf
  holds).
- `SEED_DECOYS[query]` lists the type keys; `SECTIONS` groups the queries for the PR body.

`tests/test_industrial_seed_decoys_462.py` pins at least two decoy lines per seed, that every listed
type serves its seed, and that every module under `decoys/` serves one. A head noun a decoy adds
(`Holder`, `Puller`) is registered in `domains/industrial/names.py` `PRODUCT_NOUNS`.

A decoy for an item noun (`o-rings`, `screws`, `bolts`, `washers`, `nuts`) also declares
`use_lines` on its `TypeSpec` (#951). These are two sentences on what the product does, written as a
catalogue writes them, and each names the noun at least twice the way the product uses it ("Lubricates
O-rings at assembly, so each O-ring seats without twisting or pinching."). They reach the record's
searchable `text`. A plain O-ring holds its noun in the title, the category leaf and the text. A
decoy that says it only in its title ranked 56th and lower on `o-rings` with policies off. The
lines say only what is true of every product of the type, never repeat the noun past what a real
catalogue would write, and name no size or material. `tests/test_item_noun_decoy_copy_951.py`
checks every such type's lines and its SKUs' `text`.

A decoy for a seed whose terms hold a tool noun (`end mill`, `drill bit`, `flap disc`, `hex key`)
declares its use lines the same way (#1062): "Holds a set of hex keys by size, so each hex key is
in its slot." A real end mill holds its noun in its title, its category leaf (`End mills`) and its
text, and a decoy that said it only in its title ranked past 500 on `1/2 endmill` with policies
off. `tests/test_tool_noun_decoy_copy_1062.py` checks every such type's lines and its SKUs' `text`.

## The commands

```sh
uv run ecom-generate block <type_key>                # the block to declare, if any
uv run ecom-generate build --out /tmp/out            # about 8 s
diff -rq golden-catalog /tmp/out                    # empty for a move
uv run python scripts/fit_price_model.py            # a measured type's price fit, both sizes, about 2 min
uv run pytest -q tests/test_type_seam.py tests/test_breadth.py
uv run ruff check . && uv run ruff format --check <your module>
uv run pytest -q                                    # the full suite, about 5 min
scripts/merge_pr.sh --dry-run <PR number>           # the merge check, without merging
scripts/merge_pr.sh <PR number>                     # the only way a type PR merges
scripts/merge_pr.sh --local-ci <PR number>         # same, CI run here (default when GEN_LOCAL_CI=1)
```

`ruff format --check` is scoped to the files you wrote: CI runs only
`ruff check`, and a few existing files are not in `ruff format` style.

## The checks

| What goes wrong | What refuses it |
|---|---|
| The module name is not the key, or the module has no `SPEC` | `discover` raises `TypeModuleError`, naming the module |
| The module fails to import | `TypeModuleError`, naming the dotted path |
| A modelled type leaves `category`, `standards_family`, `vocab`, `figure`, `extent`, `make` or `share` unset | `register` raises, naming the missing fields; an unset `share` would otherwise build one line, and an unset `extent` (either side zero) would draw at no size |
| A breadth type's row has a different key from its `SPEC` | `register` raises `TypeModuleError`, naming both keys |
| The key is declared twice (in a module and a table, or in two modules) | `TypeCollisionError`, naming the key (and both modules, or the YAML table, where it can) |
| Two types derive the same part-number block | The build refuses, names both types and the first free block. Set `part_number_block` on the **new** type: re-blocking a type that has already shipped renumbers every SKU it published. |
| A type's output depends on another type | `test_removing_a_type_leaves_every_other_type_byte_identical` and the resize and YAML-edit variants in `tests/test_type_seam.py` |
| The leaf's head noun is not registered | `test_every_category_leaf_ends_in_its_own_product_noun` |
| A reader cannot see a type in its own module | `test_a_fresh_reader_sees_a_migrated_type_without_registering_it`, and one first-read test per table read method |
| A type module imported first in a process breaks registration | `tests/test_a_type_module_imported_first.py` |
| Two pull requests merge cleanly but leave the merged catalog, field-weights YAML or blocks wrong | `scripts/merge_pr.sh` before the merge; the `main-merged-tree` CI job on every push to `main` after it |

`uv run python scripts/mutation_check.py --only "type seam:"` plants a defect
in each of these hooks and refusals and checks that the named test goes red.

## Minting ids for a second domain (#128)

A domain mints product ids and SKUs through `core/ids.py`, not through a
generator method. It claims its prefix once at import, `ids.claim_prefix("<domain>", "<prefix>")`,
which refuses a prefix another domain holds. It then builds one
`IdMinter("<domain>", type_key, block)` per type (`block` is
`typespec.block_of(type_key)`); the minter reads the prefix the domain claimed,
and refuses to be built for a domain that claimed none. It calls `next_index()`,
`new_sku()` and `product_id(brand_code, series, index)`.

A prefix is empty or one or two capital letters. The industrial domain's is
empty (`ID_PREFIX` in `domains/industrial/generate.py`), so its ids did not
change. A prefixed SKU is the prefix and the ten-digit part number
(`R4127046271`); a prefixed product id is the prefix, a hyphen, then the usual
id (`R-ABC-S1-1234-0007`). Industrial SKUs are all digits and industrial brand
codes are three letters, so no prefixed id equals an industrial one.

## What is still shared

The retail shared files (decoy tables, `scale.py`, `line_grammar.py`, the mutant harness) take a new file, never an
appended line; `scripts/check_no_registry_append.py` refuses the line. The table is in
[new-type-quick-path.md](new-type-quick-path.md#shared-files-add-a-file-never-a-line).

**Breadth types can be built in parallel.** Two breadth-type pull requests
share only these, and each has a mechanical resolution:

* **The feature's own section.** It is a page, `docs/industrial-types/<topic>-<issue>.md`
  (nails and the plain screws are there): this guide gains no heading, and
  `scripts/check_no_registry_append.py` refuses one (gen#513).
* **The committed output**: `golden-catalog/*` (the records, `images.jsonl`
  and the totals in `stats.json`) and the field-weights YAML. Two types whose
  keys sort next to each other conflict in the `.jsonl` files. The totals
  often do NOT conflict: every breadth row adds exactly one line and one or
  two SKUs, so both sides often write the same new totals, and git takes the
  identical hunk once. `stats.json` and the field-weights YAML then merge
  cleanly with totals that count only one of the two types. Rebuilding fixes
  it: `uv run ecom-generate build --out golden-catalog`. Until then the golden
  test and `tests/test_prism_field_map_drift.py` are red, but only on a tree
  that holds both changes. `scripts/merge_pr.sh` runs that rebuild and re-measures
  `tests/data/golden_pins.json`, so a conflict in any of these files goes to no builder. A modelled type built from the per-type gate
  template also commits its own records as a slice under
  `tests/data/golden_slices/`, which no other type's pull request touches.
* **The part-number blocks.** Two pull requests can derive the same block,
  or both be told the same first free block by `ecom-generate block`, which
  sees only its own branch. The build refuses the collision, naming both
  types, again only on the merged tree. Re-block the type that merges second.
* **The head-noun list** in `domains/industrial/names.py`, when both add a new noun at
  the end of the list. This is the only file that reliably conflicts. Keep
  both nouns.

Measured with two toy breadth types on separate branches: only `names.py`
conflicted. The `.jsonl` files merged correctly, and `stats.json` merged with
wrong totals. On the merged tree the golden, field-map drift and `stats.json`
checks were red; after one rebuild they, the title, facet and seam tests
passed with no test edit.

### Merging: every type PR goes through `merge_pr.sh`

This repository has no branch protection (its plan answers 403), so GitHub
has no merge queue and no "require the branch to be up to date". A pull
request's green comes from a CI run against `main` as it was then. When
another type lands after that run, the two can merge without a conflict and
leave `main` red. So every merge, by every builder, is:

```sh
scripts/merge_pr.sh <PR number>
```

Every step and knob is in [merge-pr.md](merge-pr.md). It clones the PR head into a temporary directory and merges current `main`
into it. A conflict in a file the rebuild rewrites (`scripts/merge_pr.sh
--print-generated` lists them) is left for the rebuild; any other
conflict, `names.py` or a file under `golden-catalog/` that the build does not
write, is handed back to you. It then rebuilds `golden-catalog/` and `core/data/measured_builds.json` (about 80 s more) with
`uv run --locked` (a stale `uv.lock` is refused, not re-locked), commits only
the generated files, and runs the drift, golden, seam and README
size tests (`--print-checks` lists them; the README cap is measured on this
merged tree, not only at the PR's merge base), refusing a run in which no test
passed. It
pushes the merged tree to the PR branch if it differs from the head, waits
for every CI check on exactly that commit (`--print-ci`; a failed, missing or
unexpectedly skipped check refuses; the push-only `main-merged-tree` and
`review-verdict-rerun`, which runs only on a verdict comment or review, are
skipped by design, #708), and squash-merges. Before every merge
attempt it re-reads `main` and the PR head, and refuses if either moved; a
read that is not the expected sha is repeated, up to 3 reads 10 s apart
(`MERGE_PR_HEAD_SLEEP`), because `git ls-remote` right after a push can answer
from before it. `--dry-run` does all of it except the push, the CI wait and the merge.

**One merge at a time (#383).** A merge takes a lock before it reads the PR and `main`
and keeps it to the squash merge, so a second `merge_pr.sh` started during the first's
CI run waits instead of landing on `main` underneath it and forcing a full rerun. The
lock is a directory (`MERGE_PR_LOCK`, default `/tmp/merge-pr-<repo>.lock`) whose `owner`
file holds the pid and PR number. A waiting run says so, polls every
`MERGE_PR_LOCK_POLL` seconds (10) and refuses after `MERGE_PR_LOCK_WAIT` (14400, 4 h)
naming the holder. A lock whose holder's pid is gone (a killed run) is taken over. The
lock is per machine: two checkouts on one host share it, two hosts do not.
`--dry-run` pushes and merges nothing, so it takes no lock.

**CI runs locally (`--local-ci`).** GitHub Actions on this repository is
billing-blocked and stays so, so nobody waits for or reads GitHub CI. With
`--local-ci`, step 5 runs on that exact merged-and-rebuilt tree every job of
`.github/workflows/*.yml`, each as the workflow runs it (its `run:` commands,
in a `bash -eo pipefail` shell at the tree's root: lint, the whole suite, the
commit-message check, the `main-merged-tree` checks). The jobs come from
`scripts/local_ci_jobs.py`, which reads the workflow files (`--print-local-ci`
lists them), so a new workflow job is run the day it is added; a job it cannot
reproduce (an unknown action, a matrix, an unknown expression) refuses the
merge rather than being skipped. Every job runs; each prints its verdict, its
duration and its log, `/tmp/<label>-<job>.log` (outside the clone; `--label`
sets the label, default the checkout's directory name; `MERGE_PR_LOG_DIR`
moves the directory). The merge is refused unless every job passed. Step 6
needs no GitHub check. `GEN_LOCAL_CI=1` in the environment makes `--local-ci`
the default; `--dry-run` runs the local jobs too.

**The local CI is held to a memory ceiling and runs one at a time (#366).** The
worker count above is a plan made when the steps are emitted, and on the shared
agent VM (10 to 30 agents starting their own test runs after that) nothing held it
while the run went on. Every command the local CI runs (the step-3 checks, each
job) therefore goes through `scripts/local_ci_guard.py`. It sums the resident
memory of the command's whole process tree every half second and, past
`workers x 4,500 MB`, kills the tree and exits 97: the job is red, the merge is
refused, and the line `local_ci_guard: memory ceiling exceeded` names the figures,
so an overrun fails one merge and not the machine. `LOCAL_CI_MEMORY_MB` replaces
the ceiling. The worker count is the command's own (`LOCAL_CI_WORKERS`, else its
`-n`, else the machine's now, which the guard then hands to the emitted script as
`LOCAL_CI_WORKERS`). Resident memory counts a page two processes share twice, so
the figure errs high; it is a poll, so a spike between two looks is for the kernel.
The guard also takes an `flock` on `LOCAL_CI_LOCK` (default
`<tmp>/gen-local-ci.lock`), so one local CI command runs at a time on the machine:
a second run prints `waiting for another local CI run`, polls every
`LOCAL_CI_LOCK_POLL` seconds (2) and refuses with 98 after `LOCAL_CI_LOCK_WAIT`
(14400, 4 h), naming the holder. The kernel frees the lock when its holder ends,
however it ends. This lock guards the machine's memory, and is not the merge lock
that orders merges into `main` (#383): it is taken by a `--dry-run` too, which
runs the same jobs, and by a run on another checkout.

**A stale golden is regenerated, not handed back (#440).** When `--local-ci`
is red and the only red is a golden freshness test, the script does not send
the PR back for a fixer round. "Only" means: every red job printed pytest
`FAILED`/`ERROR` lines, every one of them names a test of `--print-freshness`
(the golden-catalog, field-map and golden-stats freshness
tests), and no other job is red. It then rebuilds the generated files on that tree (the step-2 build),
commits them as `regenerate golden on main`, runs every job again, and pushes
and merges only if that second run is green. It does this once. Any other red,
a red job with no `FAILED` line (lint, a crash), a freshness red a rebuild does
not change, or a second red stops the merge as before. The first run's log
stays next to the new one as `<label>-<job>.log.before-regenerate`. A test
never writes a source-tree file: `ecom-generate build` writes the field map
by replacement (a reader sees the old file or the new, never a cut-short one),
and `tests/test_catalog_golden.py` sends the build's copy to a temporary path
and compares it with the committed one (#440; the cause of a freshness red that
no rebuild could change was a build in one test worker truncating the file
another worker was reading).

**The suite runs on several workers (#348).** The whole suite took 47 to 54
minutes on one core, and merges are serial (each changes `main` and the
generated files), so that time was the rate pull requests landed. Every
emitted step now runs pytest with `-n <workers> --dist loadgroup`
(`scripts/local_ci_jobs.py --pytest-options` prints it), and a module's tests
share one worker so its module-scoped catalog is built once
(`tests/xdist_groups.py`; a module of independent tests sets
`XDIST_SPREAD = True`). The worker count is one per core, or fewer when the
memory available allows fewer at 4,500 MB a worker, and never below two;
`LOCAL_CI_WORKERS=<n>` sets it (`0` is one process). The count is capped by
memory: measured on the 48-core agent VM, 16 workers had taken 38 GB within three
minutes, and an uncapped `-n auto` run took the host down. The grouping was not
in effect until #442: xdist read the markers before the conftest hook added
them, so a module's tests spread over the workers and its fixtures were built
once per worker; the hook is now `tryfirst`, and
`tests/test_xdist_group_honoured_442.py` runs a real `-n 2 --dist loadgroup`
pytest to check it. The local figures (637 s and 729 s on 12 workers, up to
4.3 GB a worker, 4,500 MB a worker in the cap) were measured before it. On 14
modules with module-scoped fixtures (654 tests, `-n 12`, one run each, load
average about 18) the wall time was 328 s before and 331 s after, the largest
single process 2.0 GB before and 2.7 GB after, and after the change every one
of the 14 modules ran on one worker. The whole suite was re-measured on CI,
whose shards each run `-n 2 --dist loadgroup`. Main's push run on the commit
before #580 (run 39693451146) against the one on #580's merge (run
39693472872), which differ only in the grouping: the shards' pytest time summed
6,243 s before and 5,574 s after (13,778 and 13,780 tests), and the longest
shard took 624 s before and 601 s after, one run each on shared runners. Peak
memory per worker, grouped, from main's push run 41951182159 (af803cf2, 17
shards, 34 workers, 17,663 tests): the largest was 2,704 MB, in
`tests/test_plain_screws_750.py`, and 12 modules went over 1,500 MB, all below
the 4,500 MB budget. Read that from the `module peak memory:` lines: the
`peak worker memory:` line shows only the last module's peak (#869). A CI
worker runs about a 34th of the suite and a local worker a 12th, so a local
worker can hold more; the 12-worker run has not been repeated with the grouping
in effect. Run the merge chain on the agent VM, which has
the cores and the memory, so it does not compete with a laptop's other work.

**A 100K catalog is built once, not once per worker (#140).** A 100K build is
about 1.9 GB resident, and the fixtures that held one were built in every worker
that ran their module, so `-n 2` held two and the swap watchdog killed workers.
`tests/shared_builds.py` now builds it in one process at a time, keeps only what
the tests read (the price rows and kit SKUs; the realistic flat documents) and
writes that to `.pytest_cache/shared_builds/`, named by a digest of `src/`,
`uv.lock` and the code that reduces the build, so a changed generator never reads
an old file. A test that needs a 100K build adds a function there; it does not
name `LARGE_BUILD_LINES` itself (`tests/test_shared_builds_140.py` fails a module
that does, and fails a worker that holds 500 MB or more for the price fixture).
`SHARED_BUILDS_DIR=<dir>` moves the files; deleting the directory only costs one
rebuild. In CI the files are made once per run, before the shards (#790): a new
build that a test reads belongs in `FROM_ONE_BUILD` or `ON_THEIR_OWN` there, so
the `ceiling-catalogue` job makes it too (docs/ci-sharding.md).

That re-read narrows the race with another merge but cannot close it: GitHub
has no compare-and-swap on the base. The `main-merged-tree` CI job runs the
same tests on every push to `main`, so a merge that raced, or skipped the
script, is red within minutes.

**Modelled types can be built in parallel too (#48, #61).** A modelled
type's claims, key dimension, description sentences, claimable standards and
size are on its `TypeSpec`, and each breadth row is a file of its own, so a
type that only uses an existing family builder edits no shared file.
Measured with two toy deepened types (`bar_stock_hex`, `bar_stock_round`,
each a module plus its deleted row file) on separate branches: merged in
either order, they conflicted only in the eight generated files; after one
rebuild the two orders gave the same tree, every other type's records were
byte-identical to the base (207 of 207 file-and-type digests), and the
golden, facts, seam, registration, breadth and thread tests passed with no
test edit. Before this change the same pair conflicted in six hand-kept
files. Each type's `share` is its own: the original types' `type_weights`
in `core/config.py` sum to 1.0, each new or deepened type adds its share
on top, and `test_the_catalog_is_the_size_it_was_asked_for` sums every
modelled share. Never take share from another type: that moves its output.

What a modelled type can still edit in a shared file, and so conflict on:

* `generate.KEY_DIMENSIONS`, for a type whose titles must name a key
  dimension that is not its variant axis (a bearing's number, a wheel's
  diameter).
* `domains/industrial/title_attributes.TITLE_ATTRIBUTES`, the attributes a
  type's title may name and the abbreviation each is written with (#937). A
  type needs a row: its title is `<Type>: <value> <Abbrev>, ...`, and
  `tests/test_title_grammar_937.py` fails a title that names no attribute.
* The family builder in `domains/industrial/generate.py` (see
  [above](#modelled-types-what-the-family-builder-still-needs)), and the
  standards extraction in `core/standards_library/tables/fastener_standards.json`.
* Type-keyed tables a family may need. Find them with
  `grep -rn "'<sibling_key>'\|\"<sibling_key>\"" src scripts tests --include=*.py | grep -v domains/industrial/product_types/`:
  `domains/industrial/drawing/figures.py` (`FIGURES`), `domains/industrial/compat.py`,
  `domains/industrial/muststock.py`, `domains/industrial/newtypes.py` (`_KIT_MATERIAL`,
  `_KIT_FINISH`), `scripts/verify_elasticsearch.py`, and for the socket-screw
  family `test_the_catalog_offers_all_four_socket_screw_styles` in
  `tests/test_catalog_generate.py`.

## Measured costs

Wall-clock times from #48:

| Step | Time | Lines |
|---|---|---|
| One-time wiring: `all_type_keys` and its readers | about 3.5 min | 4 files, +45 / -22 |
| Move 1, `screw_socket_head` (modelled), warm | about 0.6 min | +37 / -10: a 36-line module, a 1-line family `__init__`, and one entry removed from each of 8 tables |
| Move 2, `ball_stock_precision` (breadth), cold | 0.45 min to a byte-identical `diff -rq`, 1.2 min to green seam and breadth tests | +48 / -37: a 47-line module, a 1-line family `__init__`, and a 36-line YAML row removed (today, the row's own file is deleted) |

A cold move also spends 1 to 2 minutes on the `grep -n` step for a modelled
type, whose entries are spread over 8 tables. A breadth type has one row, so
that step is quick. Each build-and-diff takes about 8 s.

As a guide to size, a breadth type takes about 45 lines and a modelled type
about 35, not counting a new builder, figure or vocabulary.
