"""Where the generator keeps its traps, read live, and which products carry each (gen#1622).

A *register* is one place the code sets one kind of trap: a class of a decoy table, a kind of copy
noise, a defect rate. Its id is ``<table>:<class>``. :func:`authored` reads the registers that name
their products; :func:`measured` names the ones only a build can count; :func:`retail_marks` and
:func:`industrial_marks` say which registers one built product falls under, and on which SKUs.
``traps.py`` groups the registers into the rows of ``docs/traps.md``.

Both domains are read, so this module is above ``domains/``, like :mod:`clash_queries` (#125).
"""

from __future__ import annotations

import functools
import re
from collections import defaultdict
from collections.abc import Iterable, Mapping

from synthetic_ecommerce_data import clash_queries
from synthetic_ecommerce_data.core import noise
from synthetic_ecommerce_data.core.model import Catalog, ProductLine, Sku
from synthetic_ecommerce_data.domains.industrial import (
    compat,
    hammers,
    measure,
    seed_decoys,
    standards,
)
from synthetic_ecommerce_data.domains.retail import (
    barry_plotter,
    class_rows,
    collision_words,
    color_word_brand_rows,
    decor_rows,
    decoy_apparel,
    decoy_plural_nonfood_rows,
    decoy_product_words,
    decoy_rows,
    distractors,
    garden_rows,
    kids_films,
    knacks_rows,
    knitwear_rows,
    mens_depth_rows,
    misspelled_brands,
    neckline_rows,
    needs_rows,
    shades,
    type_registry,
    without_word_rows,
)
from synthetic_ecommerce_data.domains.retail.colorwords import COLOR_WORDS
from synthetic_ecommerce_data.domains.retail.type_specs import video_game

Marks = dict[str, set[str]]
"""Register id -> the SKUs of one product that carry it."""

#: Brands whose name is made of ordinary words, and that no other table lists.
ORDINARY_BRANDS = (
    "Amish Oats", "Silver Chef", "Cotton", "Grape Computer", "Carrot Computer",
    "Iron Heron", "Stone Wicket", "Tin Kestrel", "Lark & Lathe", "Quillon Carbide", "Wendlow Tool",
)  # fmt: skip
#: Shades a shopper may call white and no shop files under White.
NEAR_WHITE = frozenset({"Cream", "Ivory", "Off White", "Ecru"})
#: A leaf category with fewer products than this is thin: half a page of results.
THIN = 10

#: How each kind of copy noise (``core/noise.py``) reads.
NOISE = {
    "negative": r"Not for .* threads\.|Will not fit ",
    "also_available": r"Also available in ",
    "unit_equivalent": r"\(approx\. ",
    "fit_or_pairing": r"Pair with |Bore [\d.]+-",
    "material_contrast": r"\((?:not plated|not steel|not stainless)\)|Note: not alloy steel",
    "work_material": r"Suitable for ",
    "standards": r"Equivalent to |Higher strength than ",
    "application": r"For use with ",
}
#: What the published record may differ by (``core/ground_truth.py``).
CHANGES = ("dropped", "restated", "shortened", "repeated")
#: The registers of a build that no table of the generator lists by class.
RETAIL_MEASURED = (
    "brand:color", "brand:fruit", "brand:without", "brand:misspelled", "brand:ordinary",
    "line:color", "line:without", "collision_words", "video_game:titles", "compatible_with",
    "color:shade-code", "color:near-white", "category:thin",
)  # fmt: skip
INDUSTRIAL_MEASURED = (
    "seed_decoys", "near_miss_thread", "feed_style", "title:two-sizes", "title:no-size", "kits",
)  # fmt: skip

_FINE = frozenset(
    [f for size in compat.METRIC_FINE_PITCHES for f in compat.fine_threads(size, True)]
    + [f for size in standards.UNF_THREADS_PER_INCH for f in compat.fine_threads(size, False)]
)
_SPACED_UNIT = re.compile(r"\d (?:in\.?|mm)$")
_LENGTH = re.compile(r"\d ?(?:\"|mm|in\.?)$")
_BRANDS = {
    "brand:color": frozenset(color_word_brand_rows.BRANDS),
    "brand:fruit": frozenset(decoy_plural_nonfood_rows.BRANDS),
    "brand:without": frozenset(without_word_rows.BRANDS),
    "brand:misspelled": frozenset(misspelled_brands.BRANDS),
    "brand:ordinary": frozenset(ORDINARY_BRANDS),
}
_LINES = {
    "line:color": frozenset(color_word_brand_rows.LINES),
    "line:without": frozenset(without_word_rows.LINES),
}


def _words(text: str) -> set[str]:
    return {re.sub(r"s$", "", w) for w in re.findall(r"[a-z0-9]+", text.lower())}


def spec_register(decoy: type_registry.Decoy) -> str:
    """The register of one type spec decoy.

    Two of the specs' classes hold two kinds. Class 4 is a color the title gives to a part, or a
    feature the product lacks. Class 7 is a brand made of the query's words, or words (another
    maker's name among them) that only the description holds.
    """
    asked = _words(decoy.query)
    if decoy.cls == 4:
        colors = {c.lower() for c in COLOR_WORDS}
        return "type_spec:4:color" if asked & colors & _words(decoy.row.title) else "type_spec:4"
    if decoy.cls == 7:
        if decoy.policy.startswith("brand"):
            return "type_spec:7:maker"
        named = _words(f"{decoy.row.brand} {decoy.row.title}")
        return "type_spec:7" if asked <= named else "type_spec:7:text"
    return f"type_spec:{decoy.cls}"


@functools.cache
def authored() -> Mapping[str, frozenset[str]]:
    """Register id -> the product ids its table writes, for every table that names its products."""
    out: dict[str, set[str]] = defaultdict(set)
    for row in decoy_rows.TABLE:
        out[f"decoy_rows:{row.cls}"].add(f"PLT-D{row.code}")
    for plan in decoy_apparel.types():
        for cls, n in plan.classes.items():
            for i in range(n):
                out[f"apparel:{cls}"].add(f"PLT-D{plan.prefix}{cls}{i:02d}")
    for spec in type_registry.specs().values():
        for decoy in spec.decoys:
            out[spec_register(decoy)].add(decoy.row.product_id)
    for word in decoy_product_words.ROWS:
        if word.query:
            out[f"product_words:{word.policy.split(':')[0]}"].add(f"PLT-{word.code}")
    for code, (kind, *_) in garden_rows.DECOY_TABLE.items():
        out[f"garden:{kind}"].add(f"BRD-{code}")
    for name, rows in (
        ("knitwear", knitwear_rows.TABLE),
        ("mens_depth", mens_depth_rows.TABLE),
        ("needs", needs_rows.TABLE),
    ):
        for d in rows:
            out[f"{name}:{d.klass}"].add(f"BRD-{d.code}")
    out["decor"] |= decor_rows.decoy_ids()
    out["neckline"] |= neckline_rows.decoy_ids()
    out["knacks"] |= knacks_rows.decoy_ids()
    for shape in class_rows.ROWS:
        out[f"class_rows:{shape.n}"] |= {s.doc()["product_id"] for s, _ in shape.distractors}
    for planted in distractors.TABLE:
        out[f"distractors:{planted.cls}"] |= {x.doc["product_id"] for x in planted.distractors}
    out["franchise:films"] |= kids_films.ids()
    out["franchise:barry-plotter"] |= barry_plotter.ids()
    return {register: frozenset(ids) for register, ids in out.items()}


def measured() -> tuple[str, ...]:
    """The registers that name no product: a kind of noise, a defect, a word two departments use."""
    return (
        *RETAIL_MEASURED,
        *INDUSTRIAL_MEASURED,
        *(f"clash:{c.query}" for c in clash_queries.CLASHES if len(c.families) > 1),
        *(f"hammers:{cls}" for cls in hammers.DECOY_CLASSES),
        *(f"noise:{kind}" for kind in noise.RATES),
        *(f"compat:{kind}" for kind in compat.KINDS),
        *(f"change:{kind}" for kind in CHANGES),
        *(
            f"stats:{c.name}"
            for c in measure.measure(Catalog((), {}))["comparisons"]
            if not c.name.startswith("price ")
        ),
    )


@functools.cache
def registers() -> frozenset[str]:
    """Every register the generator holds today."""
    return frozenset(authored()) | frozenset(measured())


# --- which registers one built product falls under -------------------------------------------


def _clash_marks(record: dict) -> Iterable[str]:
    """The ambiguous queries whose families hold ``record``; never by being industrial alone."""
    for clash in clash_queries.CLASHES:
        if len(clash.families) > 1 and any(
            clash_queries.meets(record, where)
            for where in clash.families.values()
            if where != clash_queries.ANY_INDUSTRIAL
        ):
            yield f"clash:{clash.query}"


@functools.cache
def _registers_of() -> Mapping[str, tuple[str, ...]]:
    """Product id -> the authored registers that name it."""
    out: dict[str, list[str]] = defaultdict(list)
    for register, ids in authored().items():
        for product_id in ids:
            out[product_id].append(register)
    return {product_id: tuple(found) for product_id, found in out.items()}


def retail_marks(record: dict, thin: frozenset[tuple[str, ...]] = frozenset()) -> Marks:
    """The registers one authored retail record falls under; ``thin`` is the thin categories."""
    every = {s["sku"] for s in record["skus"]}
    found = [*_registers_of().get(record["product_id"], ()), *_clash_marks(record)]
    found += [r for r, names in _BRANDS.items() if record["brand"] in names]
    found += [r for r, names in _LINES.items() if any(n in record["title"] for n in names)]
    if any(n["scent"] for n in collision_words.count([record]).values()):
        found.append("collision_words")
    if record["product_type"] == "Video Game" and any(
        c.title in record["title"] for c in video_game.COLLISIONS
    ):
        found.append("video_game:titles")
    if any(a["key"] == "compatible_with" for a in record["attributes"]):
        found.append("compatible_with")
    if record["product_type"] in shades.SOLD_BY_SHADE:
        found.append("color:shade-code")
    if tuple(record["category_path"]) in thin:
        found.append("category:thin")
    marks = {register: every for register in found}
    near = {s["sku"] for s in record["skus"] if s.get("color") in NEAR_WHITE}
    return {**marks, "color:near-white": near} if near else marks


def _names_two_sizes(title: str, values: set[str]) -> bool:
    lengths = [v for v in values if _LENGTH.search(v)]
    parts = (title.partition(": ")[2] or title).split(", ")
    return sum(any(part.startswith(f"{v} ") for v in lengths) for part in parts) > 1


def _sku_marks(line: ProductLine, child: Sku, varying: set[str]) -> Iterable[str]:
    attributes = (*line.attributes, *child.attributes)
    values = {a.value for a in attributes}
    by_name = {a.name: a for a in attributes}
    for cls, pattern in (
        (0, hammers._CATEGORY_WORD), (2, hammers._MATERIAL_LOOK), (4, hammers.INCIDENTAL_PHRASE),
    ):  # fmt: skip
        if pattern.search(child.title):
            yield f"hammers:{cls}"
    for kind in noise.RATES:
        if re.search(NOISE[kind], child.noise or ""):
            yield f"noise:{kind}"
    if child.compatibility:
        yield f"compat:{compat.RELATIONS[line.type_key][0]}"
    if values & _FINE:
        yield "near_miss_thread"
    if any(_SPACED_UNIT.search(v) for v in values):
        yield "feed_style"
    if _names_two_sizes(child.title, values):
        yield "title:two-sizes"
    own = {a.value for a in child.attributes if a.name in varying}
    if own and not any(value in child.title for value in own):
        yield "title:no-size"
    cutting, shank = by_name.get("Milling Dia."), by_name.get("Shank Dia.")
    if (
        cutting is not None
        and shank is not None
        and cutting.value_num is not None
        and shank.value_num is not None
        and abs(cutting.value_num - shank.value_num) < 1e-4
    ):
        yield "stats:shank == cutting diameter"
    units = {measure._unit_of(a.value) for a in attributes if a.value_num is not None}
    if {"in", "mm"} <= units:
        yield "stats:unit mixing within one record"


def industrial_marks(line: ProductLine, changes: Mapping[str, Iterable[str]]) -> Marks:
    """The registers one industrial product falls under; ``changes`` is SKU -> how its published
    record differs from the true one (``core/ground_truth.py``)."""
    marks: Marks = defaultdict(set)
    every = {child.sku for child in line.children}
    record = {"product_type": line.type_key, "attributes": ()}
    whole = list(_clash_marks(record))
    if any(line.type_key in keys for keys in seed_decoys.SEED_DECOYS.values()):
        whole.append("seed_decoys")
    if line.type_key == "kit_assortment":
        whole.append("kits")
    if line.brand in ORDINARY_BRANDS:
        whole.append("brand:ordinary")
    for register in whole:
        marks[register] |= every
    values: dict[str, set[str]] = defaultdict(set)
    for child in line.children:
        for a in child.attributes:
            values[a.name].add(a.value)
    varying = {name for name, held in values.items() if len(held) > 1}
    for child in line.children:
        for register in _sku_marks(line, child, varying):
            marks[register].add(child.sku)
        for kind in changes.get(child.sku, ()):
            marks[f"change:{kind}"].add(child.sku)
    return dict(marks)
