"""The retail domain in the one output standard (gen#125, :mod:`..core.standard`).

:func:`documents` turns each record of the 328-style build
(:func:`build_preview4.samples`) into the nested document the industrial domain
emits, and :func:`synthetic_ecommerce_data.core.standard.check_catalog` passes it
(``tests/test_output_standard.py``):

- ``skus`` become ``variants``; each SKU option (color, sizes, leg length, ...)
  becomes a variant-level attribute entry (:data:`OPTIONS`), a measurement split
  into magnitude, ``unit_code`` and ``value_canonical`` by the core's own
  :func:`~synthetic_ecommerce_data.core.entry.split`;
- ``price`` stays the GBP amount, ``currency`` says GBP; ``in_stock`` stays the
  yes/no (the build models no stock count, so no ``stock`` is written);
- the retail-only top-level facts (color and size options, the ``promotion`` and other
  flags, rating, ...) become product-level attribute entries (:data:`FACTS`);
- ``image_id`` is ``<product type>/<product id>/<drawing spec digest>``: one
  image per distinct drawing (a SKU's drawing is its product's with the SKU's
  color swatch), stable for a given spec. The SVGs are rendered later.

Fields the standard derives itself (``price_min``/``price_max``, ``sku_count``)
or carries nowhere (``drawing``) are dropped (:data:`DROPPED`). A field this
module does not name is a KeyError, never a silent skip.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from synthetic_ecommerce_data.core import letter_case, standard
from synthetic_ecommerce_data.core.emit import write_jsonl
from synthetic_ecommerce_data.core.entry import split
from synthetic_ecommerce_data.core.merchandising import SEED as MERCHANDISING_SEED
from synthetic_ecommerce_data.core.merchandising import blend, log_signal, merchandising_score
from synthetic_ecommerce_data.core.variant_axes import profile, variant_axes
from synthetic_ecommerce_data.domains.retail import (
    attribute_cleanup,
    chocolate_brands,
    christmas_garden_looks,
    colorwords,
    facet_leaves,
    lipstick_looks,
    multi_path,
    pack_copies,
    pack_looks,
    pack_scale,
    shades,
    size_ladder,
    size_systems,
    snack_packs,
    textured_looks,
    type_registry,
)
from synthetic_ecommerce_data.domains.retail.audience import audience_of
from synthetic_ecommerce_data.domains.retail.build_preview4 import samples
from synthetic_ecommerce_data.domains.retail.promotion import (
    CAMPAIGN,  # noqa: F401 -- the seeded campaign, read through this module
)

#: The image package's top-level folder (:mod:`image_release`), served beside the
#: industrial bundle's under one images mount, so a URL is ``/images/<root>/<path>``.
IMAGE_ROOT = "retail"
IMAGE_BASE_URL = f"/images/{IMAGE_ROOT}"

#: The one casing of a key's values whatever the authored row spelled ("plain" and "Plain"
#: were two buckets of one facet, gen#255): the casing the catalogue repo reads, ``pattern``
#: lower case and ``rise`` High/Mid/Low.
VALUE_CASE = {"pattern": str.lower, "rise": str.title}

#: Authored product types that are one concept with another, written as the second: "Tee" is a
#: "T-Shirt", the name of its category node. Only the document's ``product_type`` is folded;
#: the image id keeps the authored type, so the 561 tees keep their ``tee/...`` image ids.
PRODUCT_TYPE_FOLDS = {"Tee": "T-Shirt"}

#: SKU option -> (key, name, unit): one variant-level entry each; a unit splits it. Only the
#: options a row of a shared row module carries (a row no spec owns). An option that only spec
#: rows carry is declared by those specs (``TypeSpec.options``), so a new quantity edits no line
#: here, and a test fails while one stays (gen#413); a key has one name, and a unit may split it
#: (a hose's ``item_length`` is in metres, a knife's in centimetres).
SHARED_OPTIONS: dict[str, tuple[str, str, str | None]] = {
    "color": ("color", "Color", None),
    # A complexion product's shade, sold instead of a color (shades.py, gen#345).
    "shade": ("shade", "Shade", None),
    "shade_depth": ("shade_depth", "Shade depth", None),
    "undertone": ("undertone", "Undertone", None),
    "size": ("size", "Size", None),
    # A large appliance's model number differs by color letter (large_appliance_rows.py,
    # gen#622): each SKU states its own, the base model joins the colors.
    "model_number": ("model_number", "Model number", None),
    "size_uk": ("size_uk", "Size (UK)", None),
    "size_eu": ("size_eu", "Size (EU)", None),
    "size_us": ("size_us", "Size (US)", None),
    # A ring's UK letter and US number are not the garment and footwear sizes, which are
    # numbers of their own scales: a key is shared only when its values are one kind (gen#249).
    "ring_size_uk": ("ring_size_uk", "Ring size (UK)", None),
    "ring_size_us": ("ring_size_us", "Ring size (US)", None),
    "length": ("length", "Length", None),
    "inside_leg": ("inside_leg", "Inside leg", None),
    # A skirt's Petite/Regular/Long fit; not ``length``, which the Combined projection renames to
    # the style's ``garment_length`` (gen#279).
    "fit_length": ("fit_length", "Fit length", None),
    "inside_leg_in": ("inside_leg_length", "Inside leg length", "INH"),
    "waist": ("waist", "Waist", None),
    "bed_size": ("bed_size", "Bed size", None),
    # A shoe's fit (Standard, Wide, a kids' F/G/H), never industrial's measured ``width``: the
    # Combined projection's ``fit_width`` (gen#125, #286).
    "width": ("fit_width", "Fit width", None),
    # A tree's height in feet (``5 ft``, which the core reads as a length) is the one key every
    # measured height has, ``item_height`` (key_guard.py, gen#227).
    "height": ("item_height", "Item height", None),
    "upper_material": ("upper_material", "Upper material", None),
    "finish": ("finish", "Finish", None),
    "dimensions": ("dimensions", "Dimensions", None),
    "length_cm": ("item_length", "Item length", "CMT"),
    "width_cm": ("item_width", "Item width", "CMT"),
    # A pan's diameter and a bin's or a box's capacity (household_rows.py, gen#200).
    "diameter_cm": ("diameter", "Diameter", "CMT"),
    "capacity_l": ("capacity", "Capacity", "LTR"),
    # A travel cup's or a tumbler's capacity, a size of one product (class_rows.py, #851).
    "capacity_ml": ("capacity", "Capacity", "MLT"),
    # A mirror's glass and a bookcase's height (furniture_rows.py, gen#199).
    "height_cm": ("item_height", "Item height", "CMT"),
    "blade_length_cm": ("blade_length", "Blade length", "CMT"),
    # Bags, umbrellas and jewelry (accessory_rows.py, gen#207): a backpack's capacity, an
    # umbrella's canopy, a necklace's length (item_length), a jewelry SKU's metal.
    "canopy_cm": ("canopy_diameter", "Canopy diameter", "CMT"),
    "metal": ("metal", "Metal", None),
    # A building set's sizes, a board game's editions and a craft kit's themes
    # (toys_rows.py, gen#201).
    "piece_count": ("piece_count", "Piece count", "C62"),
    "edition": ("edition", "Edition", None),
    "theme": ("theme", "Theme", None),
    # The grocery build's flavor x pack SKUs (grocery.py, gen#154); a list option
    # (an allergen list, the dietary labels) is one entry per value.
    "flavor": ("flavor", "Flavor", None),
    "scent": ("scent", "Scent", None),
    "variety": ("variety", "Variety", None),
    "skin_concern": ("skin_concern", "Skin concern", None),
    "pack_size": ("pack_size", "Pack size", None),
    # A table lamp's shade color; a lampshade's diameter is the household pan's (gen#197).
    "shade_color": ("shade_color", "Shade color", None),
    # A recliner sofa's manual or power recline (sofa_rows.py, gen#196).
    "recline": ("recline", "Recline", None),
    # A swimsuit's cup, beside its size (type_specs/swimsuit.py, gen#212).
    "cup_size": ("cup_size", "Cup size", None),
    "units_per_pack": ("units_per_pack", "Units per pack", "C62"),
    "net_weight_g": ("net_weight", "Net weight", "GRM"),
    "net_volume_ml": ("net_volume", "Net volume", "MLT"),
    "contains": ("contains", "Contains", None),
    "may_contain": ("may_contain", "May contain", None),
    "dietary": ("dietary", "Dietary", None),
    # A fan's blade size or span, a kettle's capacity, a heater's wattage and fins, a toaster's
    # slots (appliance_rows.py, gen#202). A wattage is a plain number named in watts.
    "blade_size_in": ("blade_size", "Blade size", "INH"),
    "blade_span_cm": ("blade_span", "Blade span", "CMT"),
    "wattage": ("wattage", "Wattage (W)", None),
    "fin_count": ("fin_count", "Fin count", "C62"),
    "slots": ("slots", "Slots", "C62"),
    # A balance bike's and a trike's wheel size (toys_rows.py, gen#271): its own attribute,
    # never the garment ``size``, whose S/M/L is another kind of value.
    "wheel_size_in": ("wheel_size", "Wheel size", "INH"),
    # A mower's or trimmer's cutting width and a robot mower's lawn area (garden_rows.py,
    # gen#203); the area is a plain number named in square metres, as a wattage is in watts.
    "cutting_width_cm": ("cutting_width", "Cutting width", "CMT"),
    "lawn_area_m2": ("lawn_area", "Lawn area (sq m)", None),
}
#: Every SKU option: the shared ones above and the ones a type spec declares (``TypeSpec.options``,
#: gen#413). A key declared with two meanings stops the build here and fails the registry's test.
OPTIONS = type_registry.checked_options(SHARED_OPTIONS)
#: The SKU fields that are columns of the variant, not options.
SKU_COLUMNS = frozenset({"sku", "price", "in_stock", "ingredients"})

#: Top-level retail fact -> (key, name, unit): product-level entries, one per value.
FACTS: dict[str, tuple[str, str, str | None]] = {
    "collections": ("collection", "Collection", None),
    "sub_collection": ("sub_collection", "Sub-collection", None),
    "audience": ("age_group", "Age group", None),
    "brand_owner": ("brand_owner", "Brand owner", None),
    "size_range": ("size_range", "Size range", None),
    "neckline": ("neckline", "Neckline", None),
    "leg_style": ("leg_style", "Leg style", None),
    "rise": ("rise", "Rise", None),
    "pattern": ("pattern", "Pattern", None),
    "units_per_pack": ("units_per_pack", "Units per pack", "C62"),
    # Every reduced product: "On sale", plus a campaign name (promotion.py, gen#189).
    "promotion": ("promotion", "Sale", None),
    "online_only": ("online_only", "Online only", None),
    "trending": ("trending", "Trending", None),
    "badges": ("badge", "Badge", None),
    "rating": ("rating", "Rating", None),
    "review_count": ("review_count", "Review count", "C62"),
    "sold_last_5_days": ("sold_last_5_days", "Sold in the last 5 days", "C62"),
    "bestseller_rank": ("bestseller_rank", "Bestseller rank", None),
    "was_price": ("was_price", "Was price", None),
    # A percent is a plain number with "(%)" in its name: prism spells no percent
    # unit (the build record names ABV the same way, class_model.py).
    "discount_pct": ("discount", "Discount (%)", None),
}
#: The unitless facts that are numbers: the flat document's ``facets_num`` holds
#: them, so "4 stars and up" or a was-price range is a range filter.
NUMERIC_FACTS = frozenset({"rating", "bestseller_rank", "was_price", "abv", "discount"})
#: ``unit_size`` in ``unit_measure``: a pack's net content, keyed by its kind.
NET_CONTENT = {"ml": ("net_volume", "Net volume", "MLT"), "g": ("net_weight", "Net weight", "GRM")}
#: Top-level fields that become standard columns rather than entries.
COLUMNS = frozenset({"product_id", "product_type", "product_type_label", "title", "brand",
                     "category_path", "category_leaf", "description", "attributes", "currency",
                     "skus", "product_line", "color_options", "size_options", "unit_size",
                     "unit_measure", "ingredients"})  # fmt: skip
#: Fields left out: the standard derives them from the variants, (the drawing)
#: they are the render's input, reached through ``image_id``, or (``abv``) the
#: record's own ``attributes`` already carry them as an entry, or (``department``, gen#281) the
#: store's department is the top level of ``category_path``, which the downstream reads.
DROPPED = frozenset(
    {"price", "price_min", "price_max", "sku_count", "drawing", "abv", "department",
     "color_copy"}  # gen#935: each variant's own title, read by _variant
)


def _spelling(value: Any) -> str:
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


def _entry(key: str, name: str, unit: str | None, value: Any) -> dict[str, Any]:
    out = {"key": key, "name": name, **split(name, _spelling(value), bare_unit=unit)}
    if key in standard.SCORE_KEYS:
        out["value_canonical"] = float(out["value"])
    return out


def _entries(spec: tuple[str, str, str | None], value: Any) -> list[dict[str, Any]]:
    values = value if isinstance(value, list) else [value]
    return [_entry(*spec, v) for v in values]


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def drawing_spec(rec: dict, sku: dict) -> dict:
    """What one SKU's image draws: its product's drawing in the SKU's color swatch, and the
    SKU's own value of each drawing param it carries (a lamp's ``finish``, a lampshade's
    ``diameter_cm``: gen#197), the factor its pack is drawn at within its line when it is
    not the line's largest size (``pack_scale``, gen#543), the items its pack draws or the
    count printed on a piece set (``pack_copies``, gen#728), its line's look where a kind has
    one (``lipstick_looks``, gen#738, ``pack_looks``, gen#748), a chocolate pack's brand
    (``chocolate_brands``, gen#1125), and, for a SKU on its type's size ladder, its
    ``size_scale`` (gen#339, gen#719), so each size has its own image. A decoration's finish, a
    tree's variety and a tulip's form are the SKU's too (``christmas_garden_looks``, gen#1197).
    A SKU that carries none of these adds nothing, so its image id is what it was."""
    swatch = next((c for c in rec.get("color_options", ()) if c["color"] == sku.get("color")), None)
    spec = {"drawing": rec["drawing"], "swatch": swatch}
    own = {k: str(sku[k]) for k in rec["drawing"].get("params") or {} if k in sku}
    own |= pack_copies.pile_count(rec, sku)
    own |= lipstick_looks.params(rec) | pack_looks.params(rec) | chocolate_brands.params(rec)
    own |= snack_packs.params(rec) | textured_looks.params(rec)
    own |= christmas_garden_looks.params(rec, sku)
    if own:
        spec["params"] = own
    shrink = pack_scale.factor(rec, sku)  # the pack's size within its line (gen#543)
    spec = spec | {"pack_scale": shrink} if shrink else spec
    return spec | pack_copies.spec(rec, sku) | size_ladder.spec(rec, sku)


#: The drawing keys only a ``print`` fill carries (``kit.Fill``). Not ``detail``: a named part
#: (an apparel decoy's blue hem) is drawn on a solid garment too (gen#311).
MOTIF_KEYS = ("motif", "placement", "scale", "spacing", "count")


def colorway_drawing(rec: dict, sku: dict) -> dict:
    """The product's drawing in the SKU's color: the swatch's base and pattern, the color's accent.

    The product's own drawing is drawn in its first color, so its first
    colorway's image is that drawing unchanged. A color whose accent differs
    is in the drawing's ``accents`` (``variants.product`` puts it there, off
    ``color_options``). A SKU with no color draws the drawing as is. A SKU's
    own value of a drawing param (a lamp's ``finish``) replaces the product's.
    """
    drawing = {k: v for k, v in rec["drawing"].items() if k != "accents"}
    spec = drawing_spec(rec, sku)
    if "params" in spec:  # the SKU's own finish, shade color or diameter (gen#197)
        drawing["params"] = drawing.get("params", {}) | spec["params"]
    if "size_scale" in spec:  # the SKU's rung on its size ladder (gen#339)
        drawing["size_scale"] = spec["size_scale"]
    if "pack_scale" in spec:  # a smaller size of the line draws a smaller pack (gen#543)
        drawing["pack_scale"] = spec["pack_scale"]
    if "pack_count" in spec:  # a pack of N draws N items (gen#728)
        drawing["pack_count"] = spec["pack_count"]
    if "printed_count" in spec:  # a piece set not drawn item by item prints its count (gen#728)
        drawing["printed_count"] = spec["printed_count"]
    swatch = spec["swatch"]
    if swatch is None:
        return drawing
    accent = rec["drawing"].get("accents", {}).get(swatch["color"], drawing["accent"])
    if swatch["pattern"] != "print":  # a solid fill carries no motif (kit.Fill refuses one)
        drawing = {k: v for k, v in drawing.items() if k not in MOTIF_KEYS}
    return drawing | {"base": swatch["hex"], "pattern": swatch["pattern"], "accent": accent}


def drawing_id(rec: dict, sku: dict) -> str:
    """``<product type>/<product id>/<digest of the drawing spec>``: equal specs, one drawing.

    What a SKU's image DRAWS, not the file it is: SKUs of one colorway, pack factor and size
    rung draw the same picture, and each still has its own file (:func:`image_id`)."""
    blob = json.dumps(drawing_spec(rec, sku), sort_keys=True, ensure_ascii=False)
    digest = hashlib.sha256(blob.encode()).hexdigest()[:12]
    return f"{_slug(rec['product_type'])}/{rec['product_id']}/{digest}"


def image_id(rec: dict, sku: dict) -> str:
    """``<product type>/<product id>/<sku>``: the SKU's own image file, as industrial's is
    (gen#706). Two SKUs that draw the same picture get two files, so one SKU's color, size or
    shape can change later without moving another's image."""
    return f"{_slug(rec['product_type'])}/{rec['product_id']}/{sku['sku']}"


def _url(image: str) -> str:
    return f"{IMAGE_BASE_URL}/{image}.svg"


def _color_entries(authored: str) -> list[dict[str, Any]]:
    """The ``color`` entry of an authored shade, and its ``pattern`` entry when it has one.

    "Navy Stripe" is color Navy and pattern Stripe (gen#188): the color facet holds colors only,
    so a "navy" filter finds the striped shirt and a "stripe" filter finds it too."""
    color, pattern = colorwords.split(authored)
    out = [_entry("color", "Color", None, color)]
    if pattern is not None:
        out.append(_entry(*FACTS["pattern"], pattern))
    return out


def _shade_entries(authored: str) -> list[dict[str, Any]]:
    """The ``shade``, ``shade_depth`` and ``undertone`` entries of a complexion shade (gen#345).

    A foundation is asked for by the skin it matches, never by a color, so the authored swatch
    key is written here and not to ``color``, which clothing queries read."""
    depth, undertone = shades.classify(authored)
    return [
        _entry("shade", "Shade", None, authored),
        _entry("shade_depth", "Shade depth", None, depth),
        _entry("undertone", "Undertone", None, undertone),
    ]


def _swatch_entries(rec: dict, authored: str) -> list[dict[str, Any]]:
    """An authored swatch key as entries: a shade for a complexion type, else a color."""
    if rec["product_type"] in shades.SOLD_BY_SHADE:
        return _shade_entries(authored)
    return _color_entries(authored)


def product_entries(rec: dict) -> list[dict[str, Any]]:
    """The style's facts as entries, before :func:`attribute_cleanup.clean`."""
    out = list(rec["attributes"])
    have = {(e["key"], e["value"]) for e in out}
    for field in rec:
        if field not in FACTS and field not in COLUMNS and field not in DROPPED:
            raise KeyError(f"{rec['product_id']}: no standard home for {field!r}")
    facts = [e for f, spec in FACTS.items() if f in rec for e in _entries(spec, rec[f])]
    for c in rec.get("color_options", ()):
        facts += _swatch_entries(rec, c["color"])
    for option, values in rec.get("size_options", {}).items():
        facts += _entries(OPTIONS[option], values)
    if "unit_size" in rec:
        facts.append(_entry(*NET_CONTENT[rec["unit_measure"]], rec["unit_size"]))
    who = audience_of(rec)
    if who is not None:
        facts.append(_entry("audience", "Audience", None, who))
    for e in facts:
        if (e["key"], e["value"]) not in have:
            have.add((e["key"], e["value"]))
            out.append(e)
    return _one_case(out)


def _product_attributes(rec: dict) -> list[dict[str, Any]]:
    return attribute_cleanup.clean(
        product_entries(rec), rec["product_type"], rec["title"], on_product=True
    )


def _one_case(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """``entries`` with each :data:`VALUE_CASE` key's value in its one casing, a repeat dropped.

    The authored rows spell ``pattern`` and ``rise`` both ways ("plain", "Plain"), which split
    one facet's bucket in two; every other facet already has one spelling
    (``tests/test_retail_audience.py`` checks them all)."""
    out: list[dict[str, Any]] = []
    seen: set[tuple[str, Any]] = set()
    for e in entries:
        if e["key"] in VALUE_CASE and isinstance(e["value"], str):
            e = e | {"value": VALUE_CASE[e["key"]](e["value"])}
        if (e["key"], e["value"]) not in seen:
            seen.add((e["key"], e["value"]))
            out.append(e)
    return out


def _splits(rec: dict) -> bool:
    """Whether any SKU of the style has a pattern split out of its authored color."""
    return any(colorwords.split(s["color"])[1] for s in rec["skus"] if "color" in s)


def _own_pattern(rec: dict, sku: dict) -> list[dict[str, Any]]:
    """A SKU's pattern entry in a style where any SKU splits: its split pattern, else the
    style's drawn pattern, else Plain. Every variant states its own, so a SKU never reads a
    sibling's pattern off the style's list, and pattern joins ``variant_axes`` where it varies."""
    pattern = colorwords.split(sku["color"])[1] if "color" in sku else None
    if pattern is not None:
        return [_entry(*FACTS["pattern"], pattern)]
    drawn = rec.get("pattern", "Plain")
    return _entries(FACTS["pattern"], drawn)


def _option(rec: dict, key: str) -> tuple[str, str, str | None]:
    """A SKU option's entry: :data:`OPTIONS`', or, for a value folded in from another style of
    the range (``fold_variants``, gen#1023), the product attribute's own key and name."""
    if key in OPTIONS:
        return OPTIONS[key]
    return key, next(a["name"] for a in rec["attributes"] if a["key"] == key), None


def sku_entries(rec: dict, sku: dict) -> list[dict[str, Any]]:
    """The SKU's own facts as entries, before :func:`attribute_cleanup.clean`."""
    options = [k for k in sku if k not in SKU_COLUMNS]
    own = _own_pattern(rec, sku) if _splits(rec) else []
    return [
        e
        for k in options
        for e in (
            _swatch_entries(rec, sku[k]) if k == "color" else _entries(_option(rec, k), sku[k])
        )
        if not (own and e["key"] == "pattern")
    ] + _one_case(own)


def _variant(rec: dict, sku: dict) -> dict[str, Any]:
    image = image_id(rec, sku)
    return {
        "sku": sku["sku"],
        # gen#935: a SKU in a color the title does not name carries its own title.
        **{"title": rec["title"], "description": rec["description"]}
        | rec.get("color_copy", {}).get(sku.get("color"), {}),  # shoe_grid.COLOR_COPY
        "price": float(sku["price"]),
        "currency": rec["currency"],
        "in_stock": sku["in_stock"],
        "image_id": image,
        "image_url": _url(image),
        "image_detail_url": _url(image),
        **({"ingredients": sku["ingredients"]} if "ingredients" in sku else {}),
        "attributes": attribute_cleanup.clean(sku_entries(rec, sku), rec["product_type"]),
    }


#: The sales (``sold_last_5_days``) at which the volume signal reaches 1.0 (past the p95).
SALES_CEILING = 250


def merchandising(rec: dict) -> int:
    """The record's 0-100 ``merchandising_score`` (:mod:`..core.merchandising`).

    Its signal blends what the record states of its popularity: sales (weight 6), the rating
    (1) and the discount (2). A record that states none (round 4's) has no signal."""
    sold, rating, off = (rec.get(k) for k in ("sold_last_5_days", "rating", "discount_pct"))
    signal = blend(
        [
            (6.0, None if sold is None else log_signal(sold, SALES_CEILING)),
            (1.0, None if rating is None else min(1.0, max(0.0, (rating - 3.0) / 2.0))),
            (2.0, None if off is None else min(off / 50.0, 1.0)),
        ]
    )
    return merchandising_score(MERCHANDISING_SEED, rec["product_id"], signal)


def _variant_axes(attributes: list[dict[str, Any]], variants: list[dict[str, Any]]) -> list[str]:
    """The style's ordered ``variant_axes`` (:mod:`..core.variant_axes`): over each SKU's
    attributes as its flat document states them (the style's, less what the SKU restates)."""
    profiles = []
    for variant in variants:
        own = {e["key"] for e in variant["attributes"]}
        kept = [e for e in attributes if e["key"] not in own]
        profiles.append(profile(kept + variant["attributes"]))
    return variant_axes(profiles)


def _sized(
    attributes: list[dict[str, Any]], variants: list[dict[str, Any]], department: str
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The style's and each SKU's entries with every bare ``size`` under its size system's key
    (:mod:`.size_systems`, gen#125). A SKU's size is read against the SKU's own row; a size the
    style lists is read against the row of the SKU that states it, else the style's."""
    product = size_systems.siblings_of(attributes)
    stated: dict[str, dict[str, str]] = {}
    sized = []
    for variant in variants:
        row = product | size_systems.siblings_of(variant["attributes"])
        for e in variant["attributes"]:
            if e["key"] == size_systems.SIZE:
                stated.setdefault(str(e["value"]), row)
        own = size_systems.renamed(variant["attributes"], department, lambda _, row=row: row)
        sized.append(variant | {"attributes": own})
    return size_systems.renamed(attributes, department, lambda v: stated.get(v, product)), sized


def standard_document(rec: dict) -> dict[str, Any]:
    """One build record as the standard's nested product document.

    A jean's fit and a bra's style leaf collapse into facets (:mod:`facet_leaves`); the record
    keeps its leaf, so its drawing and image id do not move."""
    variants = [_variant(rec, sku) for sku in rec["skus"]]
    path = list(rec["category_path"])
    attributes = _product_attributes(rec)
    if _splits(rec) and all(colorwords.split(s["color"])[1] for s in rec["skus"]):
        # Every SKU states its own split pattern: the style lists the union of those, and a
        # drawn pattern no SKU states (the "Plain" default, a "Striped" drawing) describes none.
        stated = {e["value"] for v in variants for e in v["attributes"] if e["key"] == "pattern"}
        attributes = [
            e for e in attributes if e["key"] != "pattern" or e["value"] in stated
        ]
    blend = facet_leaves.fibre_content(attributes, rec["product_type"])
    added, replaced = facet_leaves.leaf_facets(rec, attributes)
    if replaced or added:
        path = facet_leaves.collapsed_path(path, rec["product_type"])
        attributes = [e for e in attributes if e["key"] not in replaced]
        attributes += [_entry(key, name, None, value) for key, name, value in added]
    attributes, variants = _sized(attributes, variants, path[0])
    product_type = PRODUCT_TYPE_FOLDS.get(rec["product_type"], rec["product_type"])
    doc: dict[str, Any] = {
        "product_id": rec["product_id"],
        "product_type": product_type,
        # A retail type is already a display name, so its label is that name (gen#331).
        "product_type_label": product_type,
        "title": rec["title"],
        "brand": rec["brand"],
    }
    if "product_line" in rec:
        doc["series"] = rec["product_line"]
    if blend:
        doc["fibre_content"] = blend
    also = multi_path.other_paths(rec)
    return letter_case.apply(doc | {
        "category_path": path,
        # Filed at more than one path (gen#602): the primary leads, then each other path.
        **({"category_paths": [path, *map(list, also)]} if also else {}),
        "category_leaf": path[-1],
        "category_depth": len(path),
        "image_id": variants[0]["image_id"],
        "image_url": variants[0]["image_url"],
        "image_detail_url": variants[0]["image_detail_url"],
        **({"ingredients": rec["ingredients"]} if "ingredients" in rec else {}),
        "merchandising_score": merchandising(rec),
        "variant_axes": _variant_axes(attributes, variants),
        "attributes": attributes,
        "variant_count": len(variants),
        "variants": variants,
    })


def documents() -> list[dict[str, Any]]:
    """The whole retail build, one standard document per style, in build order."""
    return [standard_document(rec) for recs in samples().values() for rec in recs]


def flat_documents() -> list[dict[str, Any]]:
    """The whole retail build, one flat document per SKU: the shape industrial's
    loader reads (:func:`synthetic_ecommerce_data.core.standard.flat_documents`)."""
    return [row for doc in documents() for row in standard.flat_documents(doc, NUMERIC_FACTS)]


def main(argv: list[str] | None = None) -> int:
    """``python -m synthetic_ecommerce_data.domains.retail.export OUTDIR``: write ``nested.jsonl``
    and ``flat.jsonl`` (the file a loader takes as ``catalog.ndjson``) into OUTDIR."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("outdir", type=Path)
    args = ap.parse_args(argv)
    args.outdir.mkdir(parents=True, exist_ok=True)
    nested = write_jsonl(iter(documents()), args.outdir / "nested.jsonl")
    flat = write_jsonl(iter(flat_documents()), args.outdir / "flat.jsonl")
    print(f"wrote {nested} nested and {flat} flat documents to {args.outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
