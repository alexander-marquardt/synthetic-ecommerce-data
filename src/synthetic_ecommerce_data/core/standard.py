"""The one output standard every domain's documents meet (gen#125), in two shapes.

Who reads each shape:

- **flat**, one document per SKU (:func:`flat_documents`; industrial writes it as
  ``golden-catalog/flat.jsonl`` with ``emit.flat_documents``): the shape
  elastic/prism-industrial-products loads, as its ``catalog.ndjson``. A loader of
  the industrial file reads the retail one: same keys and types, both stating ``price`` in
  ``currency`` and ``in_stock``; industrial alone adds the ``stock`` count beside them
  (the exact list: ``tests/test_output_standard.py``, ``INDUSTRIAL_ONLY_FLAT``).
- **nested**, one document per product, below: no loader reads it yet.

A domain emits one nested document per product, its SKUs nested in ``variants``, and
every fact a shopper can narrow on as a nested ``{key, name, value[, unit_code,
value_canonical]}`` attribute entry, at product or variant level. ``unit_code`` and
``value_canonical`` come together, except on a score (:data:`SCORE_KEYS`, a rating), which
carries its number with no unit. The fields are
:data:`PRODUCT_FIELDS` and :data:`VARIANT_FIELDS`; :data:`.emit.NESTED_MAPPING`
declares exactly these, so a field outside them is a field no query can see.

Price is ``price`` in ``currency`` (ISO 4217), never converted: the industrial
catalog prices in USD, the retail one
in GBP. Availability is the ``in_stock`` yes/no; ``stock`` is the count, emitted
only by a domain that models one.

The top level of every ``category_path`` (and of each ``category_paths`` entry) is a department
on core's closed list (:mod:`.departments`): the department is the path's top level, never a
field of its own.

A size in a core chart is ``size_uk``, ``size_eu`` and ``size_us`` together, read from one row
(:mod:`.size_charts`); a variant that states ``size_eu`` or ``size_us`` without the other two, or
a triple that is no chart's row, breaks the standard. A lone ``size_uk`` (a dress's ``12``) is a
size in one system and passes; a size of another system has its own key (``size_letter``, ...).

:func:`check_catalog` is the validator: every way a catalog breaks the standard,
empty when it holds. ``tests/test_output_standard.py`` runs it over each domain.
"""

from __future__ import annotations

import re
from collections.abc import Collection, Iterable, Mapping
from functools import lru_cache
from typing import Any

from synthetic_ecommerce_data.core import departments, size_charts
from synthetic_ecommerce_data.core.entry import (
    CANONICAL_PER_UNIT,
    RECIPROCAL_PER_UNIT,
    THREAD_DIAMETER,
    canonical,
)

_STR, _INT, _NUM, _BOOL, _LIST = "str", "int", "number", "bool", "list"

#: Product-level fields: name -> (type, required). A new field is also added to emit.py's
#: NESTED_MAPPING and FLAT_MAPPING and to the flat tuples below (_FLAT_PRODUCT_FIELDS).
PRODUCT_FIELDS: dict[str, tuple[str, bool]] = {
    "product_id": (_STR, True),
    "product_type": (_STR, True),
    "product_type_label": (_STR, True),
    "title": (_STR, True),
    "brand": (_STR, True),
    "series": (_STR, False),
    "category_path": (_LIST, True),
    #: Every path the product is filed at, ``category_path`` first (a mug sits in Home and in
    #: Gifts, gen#602). Absent for the product that has one path.
    "category_paths": (_LIST, False),
    "category_leaf": (_STR, True),
    "category_depth": (_INT, True),
    "dimension_provenance": (_STR, False),
    "spec_quality": (_STR, False),
    "image_id": (_STR, True),
    "image_url": (_STR, True),
    "image_detail_url": (_STR, True),
    "ingredients": (_LIST, False),
    #: The exact blend or grade ("98% Cotton, 2% Elastane"): a detail, never a facet.
    "fibre_content": (_STR, False),
    #: The retailer's own 0-100 ranking preference (:mod:`.merchandising`).
    "merchandising_score": (_INT, False),
    #: The attribute keys a shopper selects on the product page, coarsest first
    #: (:mod:`.variant_axes`); ``[]`` for a single SKU.
    "variant_axes": (_LIST, False),
    "attributes": (_LIST, True),
    "variant_count": (_INT, True),
    "variants": (_LIST, True),
}

#: Variant-level fields: name -> (type, required).
VARIANT_FIELDS: dict[str, tuple[str, bool]] = {
    "sku": (_STR, True),
    "title": (_STR, True),
    "description": (_STR, False),
    #: The manufacturer's part number (#937): an industrial SKU's own, never its ``sku``.
    "mfr_part_number": (_STR, False),
    "price": (_NUM, True),
    "currency": (_STR, True),
    "in_stock": (_BOOL, True),
    "stock": (_INT, False),
    #: How the shown price is quoted and the multiple it is ordered in (gen#14): two plain
    #: fields on every industrial SKU, never variants.
    "pricing_unit": (_STR, False),
    "order_multiple": (_INT, False),
    "image_id": (_STR, True),
    "image_url": (_STR, True),
    "image_detail_url": (_STR, True),
    "ingredients": (_LIST, False),
    "attributes": (_LIST, True),
}

ENTRY_FIELDS = frozenset({"key", "name", "value", "unit_code", "value_canonical"})
#: Keys whose value is a SCORE: a number a shopper compares ("4 and over"), neither a count nor
#: a measurement (ind#333). Its entry carries ``value_canonical``, the value itself, and NO
#: ``unit_code``: a unit would file a score under a count's (``C62``). Every other entry has
#: both or neither.
SCORE_KEYS = frozenset({"rating"})
KEY_PATTERN = re.compile(r"^[a-z0-9][a-z0-9_]*$")
CURRENCY_PATTERN = re.compile(r"^[A-Z]{3}$")
#: ``<type>/<product>/<drawing>``: the bundle path of the drawing, less ``.svg``.
IMAGE_ID_PATTERN = re.compile(r"^[a-z0-9_]+/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
#: A bare magnitude, the only spelling a measured ``value`` takes.
MAGNITUDE = re.compile(r"^(?:[0-9]+-[0-9]+/[0-9]+|[0-9]+/[0-9]+|[0-9]+(?:\.[0-9]+)?|\.[0-9]+)$")


def _typed(value: Any, kind: str) -> bool:
    if kind == _BOOL:
        return isinstance(value, bool)
    if isinstance(value, bool):
        return False
    return {
        _STR: lambda v: isinstance(v, str) and bool(v),
        _INT: lambda v: isinstance(v, int),
        _NUM: lambda v: isinstance(v, int | float),
        _LIST: lambda v: isinstance(v, list),
    }[kind](value)


def _fields(where: str, row: Mapping[str, Any], spec: Mapping[str, tuple[str, bool]]) -> list[str]:
    out = [f"{where}: {k!r} is not a field of the standard" for k in row if k not in spec]
    for name, (kind, required) in spec.items():
        if name not in row:
            if required:
                out.append(f"{where}: lacks {name!r}")
        elif not _typed(row[name], kind):
            out.append(f"{where}: {name!r} is not a {kind}: {row[name]!r}")
    return out


def check_entry(where: str, entry: Any) -> list[str]:
    """Every way one attribute entry breaks the entry shape (elastic/prism#9935)."""
    if not isinstance(entry, dict):
        return [f"{where}: an entry that is not an object: {entry!r}"]
    out = [f"{where}: entry field {k!r} is not standard" for k in entry if k not in ENTRY_FIELDS]
    if not KEY_PATTERN.fullmatch(str(entry.get("key") or "")):
        out.append(f"{where}: entry key {entry.get('key')!r} is not ^[a-z0-9][a-z0-9_]*$")
    for part in ("name", "value"):
        if not _typed(entry.get(part), _STR):
            out.append(f"{where}: entry {entry.get('key')!r} has no {part} string")
    unit, canon = entry.get("unit_code"), entry.get("value_canonical")
    if unit is None and canon is not None and entry.get("key") in SCORE_KEYS:
        if not (_DECIMAL.fullmatch(str(entry.get("value"))) and canon == float(entry["value"])):
            key = entry.get("key")
            out.append(f"{where}: score {key!r} value_canonical {canon!r} is not its value")
    elif (unit is None) != (canon is None):
        out.append(f"{where}: entry {entry.get('key')!r} has unit_code or value_canonical alone")
    elif unit is not None:
        value = str(entry.get("value"))
        if unit not in CANONICAL_PER_UNIT and unit not in RECIPROCAL_PER_UNIT:
            out.append(f"{where}: entry {entry.get('key')!r} unit {unit!r} is not a known code")
        elif not (
            MAGNITUDE.fullmatch(value)
            or (entry.get("key") == "thread_size" and THREAD_DIAMETER.fullmatch(value))
        ):
            out.append(f"{where}: entry {entry.get('key')!r} value {value!r} is not a bare number")
        elif canon != canonical(value, unit):
            out.append(
                f"{where}: entry {entry.get('key')!r} canonical {canon!r} is not {value} {unit}"
            )
    return out


def _image(where: str, row: Mapping[str, Any]) -> list[str]:
    image_id = row.get("image_id")
    if not isinstance(image_id, str) or not IMAGE_ID_PATTERN.fullmatch(image_id):
        return [f"{where}: image_id {image_id!r} is not <type>/<product>/<drawing>"]
    # absent or not a string is _fields' one problem, not a second one here
    problems = []
    url = row.get("image_url")
    if isinstance(url, str) and not url.endswith(f"/{image_id}.svg"):
        problems.append(f"{where}: image_url {url!r} is not {image_id}.svg")
    # A pack's detail is its single unit's drawing, so of the product, not the SKU (gen#14).
    product = image_id.rsplit("/", 1)[0]
    detail = row.get("image_detail_url")
    if isinstance(detail, str) and f"/{product}/" not in detail:
        problems.append(f"{where}: image_detail_url {detail!r} is not a drawing of {product}")
    return problems


def _category_paths(where: str, primary: list[Any], paths: Any) -> list[str]:
    """The findings about ``category_paths``: a non-empty list of node-name lists, the product's
    ``category_path`` first, no path twice. Absent is fine; a wrong type is _fields' finding."""
    if not isinstance(paths, list):
        return []
    bad = [
        p for p in paths
        if not isinstance(p, list) or not p or not all(_typed(seg, _STR) and seg for seg in p)
    ]  # fmt: skip
    if not paths or bad:
        return [f"{where}: category_paths {paths!r} is not a non-empty list of node-name lists"]
    out = []
    if paths[0] != primary:
        out.append(f"{where}: category_paths {paths!r} does not lead with category_path")
    if len({tuple(p) for p in paths}) != len(paths):
        out.append(f"{where}: category_paths {paths!r} names a path twice")
    # the first is category_path, whose top level check_document has already judged
    return out + [e for p in paths[1:] for e in _department(where, "category_paths", p)]


def _department(where: str, field: str, path: list[Any]) -> list[str]:
    """The finding when ``path``'s top level is not on core's closed department list."""
    if path[0] in departments.DEPARTMENTS:
        return []
    return [f"{where}: {field} top level {path[0]!r} is not a department"]


def check_document(doc: Mapping[str, Any]) -> list[str]:
    """Every way one nested product document breaks the standard; empty when it holds."""
    where = str(doc.get("product_id"))
    out = _fields(where, doc, PRODUCT_FIELDS)
    path = doc.get("category_path")
    if isinstance(path, list):
        if not path or not all(_typed(seg, _STR) for seg in path):
            out.append(f"{where}: category_path {path!r} is not a list of node names")
        else:
            if doc.get("category_leaf") != path[-1] or doc.get("category_depth") != len(path):
                out.append(f"{where}: category_leaf/category_depth do not match {path!r}")
            out += _department(where, "category_path", path)
        out += _category_paths(where, path, doc.get("category_paths"))
    out += _image(where, doc)
    score = doc.get("merchandising_score")
    if _typed(score, _INT) and not 0 <= score <= 100:
        out.append(f"{where}: merchandising_score {score!r} is outside 0-100")
    out += [e for entry in doc.get("attributes") or () for e in check_entry(where, entry)]
    variants = doc.get("variants")
    if not isinstance(variants, list) or not variants:
        return [*out, f"{where}: no variants"]
    if doc.get("variant_count") != len(variants):
        out.append(f"{where}: variant_count {doc.get('variant_count')!r} is not {len(variants)}")
    if doc.get("image_id") != variants[0].get("image_id"):
        out.append(f"{where}: image_id is not its first variant's")
    for variant in variants:
        at = f"{where}/{variant.get('sku')}"
        out += _fields(at, variant, VARIANT_FIELDS)
        out += _image(at, variant)
        if _typed(variant.get("price"), _NUM) and variant["price"] <= 0:
            out.append(f"{at}: price {variant['price']!r} is not positive")
        currency = variant.get("currency")
        # absent or not a string is _fields' one problem, not a second one here
        if isinstance(currency, str) and not CURRENCY_PATTERN.fullmatch(currency):
            out.append(f"{at}: currency {currency!r} is not an ISO 4217 code")
        out += [e for entry in variant.get("attributes") or () for e in check_entry(at, entry)]
        out += size_charts.problems(at, variant.get("attributes") or ())
    return out


@lru_cache(maxsize=1 << 16)
def words(text: str) -> str:
    """``text`` as space-padded lower-case words, ``&`` read as "and": " hook and loop ".

    Kept per text (#790): the text check asks it for each pool value once per document, 76
    million calls over the retail ceiling for a few thousand distinct values."""
    return " " + re.sub(r"[^a-z0-9]+", " ", text.lower().replace("&", " and ")).strip() + " "


def _names(padded: str, value: str) -> bool:
    phrase = words(value).strip()
    return bool(phrase) and f" {phrase} " in padded


#: Ends a pattern that finds a value a text claims: a value before a hyphen says what a product
#: is not made of or is only like ("Linen-Look", "Wool-Free", "fleece-back"), so it is no claim.
#: One rule for the standard's text check and for ``facet_leaves.stated_fabrics`` (gen#187).
UNHYPHENATED = r"(?!-)"


def claims(text: str, value: str) -> bool:
    """Whether ``text`` names ``value`` at least once not before a hyphen."""
    phrase = r"[^a-z0-9]+".join(re.escape(w) for w in words(value).split())
    pattern = rf"(?<![a-z0-9]){phrase}(?![a-z0-9]){UNHYPHENATED}"
    return bool(phrase) and re.search(pattern, text.lower().replace("&", " and ")) is not None


#: A phrase that names a value without claiming it: a comparison ("Higher strength than Grade
#: 5."), an equivalence ("Equivalent to DIN 912 / ISO 4762.") and a tolerance class in
#: parentheses ("(ISO 492 Normal class)"). A comparison or an equivalence runs to the end of its
#: sentence (a full stop before a digit is a decimal point: "Class 8.8").
_REFERENCE = re.compile(
    r"\b(?:than|equivalent to)\b(?:[^.;]|\.(?=\d))*|\([^()]*\bclass\)", re.IGNORECASE
)


def value_pools(docs: Iterable[Mapping[str, Any]]) -> dict[tuple[str, str], set[str]]:
    """(leaf, key) -> the worded values the leaf's product attributes carry: the values a
    title or description can contradict. A number or a measured value is never one."""
    pools: dict[tuple[str, str], set[str]] = {}
    for doc in docs:
        for entry in doc.get("attributes") or ():
            value = str(entry.get("value"))
            if "unit_code" not in entry and re.search(r"[A-Za-z]", value):
                pools.setdefault((str(doc.get("category_leaf")), str(entry.get("key"))), set()).add(
                    value
                )
    return pools


def text_contradictions(
    doc: Mapping[str, Any], pools: Mapping[tuple[str, str], set[str]]
) -> list[str]:
    """Each attribute the title or a description contradicts: the text names another value
    of the key's leaf pool and none of the document's own. A word inside another of the
    document's values ("Leather" on a rubber-soled leather loafer) contradicts nothing, and
    neither does a pool value whose words sit inside one of the document's own values
    ("Steel" on 18-8 Stainless Steel, "Grinding" on Cutting & Grinding), nor a value the text
    only compares or refers to (:data:`_REFERENCE`), nor one before a hyphen
    (:data:`UNHYPHENATED`). A variant's description may also name that variant's own values
    ("Blue Mirror" lenses on a black frame, gen#834)."""
    attrs = [e for e in doc.get("attributes") or () if isinstance(e, dict)]
    own: dict[str, set[str]] = {}
    for e in attrs:
        own.setdefault(str(e.get("key")), set()).add(str(e.get("value")))
    # The brand is the document's own value too: "Black Curlew" names a brand, not a color.
    values = {v for vs in own.values() for v in vs}
    if doc.get("brand"):
        values.add(str(doc["brand"]))
    texts = {str(doc.get("title") or ""): frozenset[str]()}
    for variant in doc.get("variants") or ():
        if variant.get("description"):
            entries = [e for e in variant.get("attributes") or () if isinstance(e, dict)]
            theirs = frozenset(str(e.get("value")) for e in entries)
            texts.setdefault(str(variant["description"]), theirs)
    # Every own value's words in one string: words() never writes "|", so a padded phrase found
    # in it lies inside one value, and each pool value is looked up once, not once per value (#790).
    own_texts = {}
    for theirs in set(texts.values()):
        both = values | theirs
        own_texts[theirs] = (sorted(both, key=len, reverse=True), "|".join(words(v) for v in both))
    out = []
    for key, mine in own.items():
        leaf_pool = pools.get((str(doc.get("category_leaf")), key), set()) - mine
        for text, theirs in texts.items():
            every, own_text = own_texts[theirs]
            pool = {v for v in leaf_pool if not _names(own_text, v)}
            claimed = _REFERENCE.sub(" | ", text)
            padded = words(claimed)
            if not pool or any(_names(padded, v) for v in mine):
                continue
            for v in every:
                padded = padded.replace(words(v), " | ") if re.search(r"[A-Za-z]", v) else padded
            named = sorted(v for v in pool if _names(padded, v) and claims(claimed, v))
            if named:
                out.append(f"{doc.get('product_id')}: its text names {named[0]!r} but {key} is "
                           f"{sorted(mine)}: {text[:80]!r}")  # fmt: skip
                break
    return out


def mixed_class_keys(docs: Iterable[Mapping[str, Any]]) -> list[str]:
    """One problem per key that carries a ``unit_code`` on some entries and none on others,
    across every document and variant. The Engine refuses to start on such a key
    (``AmbiguousClassKeyError``): one attribute key has one class."""
    counts: dict[str, list[int]] = {}
    for doc in docs:
        for row in (doc, *(doc.get("variants") or ())):
            for entry in row.get("attributes") or ():
                if isinstance(entry, dict):
                    classed = entry.get("unit_code") is not None
                    counts.setdefault(str(entry.get("key")), [0, 0])[classed] += 1
    return [
        f"key {k!r} has a unit_code on {c[1]} entries and none on {c[0]}"
        for k, c in sorted(counts.items())
        if all(c)
    ]


def check_catalog(
    docs: Iterable[Mapping[str, Any]],
    *,
    text_agrees: bool = True,
    one_class_per_key: bool = False,
    text_exempt: Collection[str] = (),
) -> list[str]:
    """Every way a catalog breaks the standard: each document's problems, then the ids
    that repeat and the keys that name two attributes or shadow a top-level field, and,
    with ``text_agrees``, every title or description that contradicts an attribute
    (:func:`text_contradictions`, against the catalog's own :func:`value_pools`), and,
    with ``one_class_per_key``, every key that mixes classed and unclassed entries
    (:func:`mixed_class_keys`). ``text_exempt`` holds the ``product_id`` of documents whose
    text may name a value their attributes do not hold: a text-match decoy, whose purpose is to
    mislead a plain text search. The exemption is by id, never a looser rule."""
    docs = list(docs)
    out: list[str] = []
    ids: dict[str, int] = {}
    names_by_key: dict[str, set[str]] = {}
    for doc in docs:
        out += check_document(doc)
        rows = [doc, *(doc.get("variants") or ())]
        for field, row in (("product_id", doc), *(("sku", v) for v in rows[1:])):
            ids[f"{field} {row.get(field)}"] = ids.get(f"{field} {row.get(field)}", 0) + 1
        for row in rows:
            for entry in row.get("attributes") or ():
                if isinstance(entry, dict):
                    names_by_key.setdefault(str(entry.get("key")), set()).add(
                        str(entry.get("name"))
                    )
    out += [f"{ident} is not unique ({n} times)" for ident, n in ids.items() if n > 1]
    out += [f"key {k!r} names {sorted(v)}" for k, v in sorted(names_by_key.items()) if len(v) > 1]
    shadow = set(names_by_key) & (set(PRODUCT_FIELDS) | set(VARIANT_FIELDS))
    out += [f"key {k!r} shadows a top-level field" for k in sorted(shadow)]
    if one_class_per_key:
        out += mixed_class_keys(docs)
    if text_agrees:
        pools = value_pools(docs)
        out += [
            p
            for doc in docs
            if doc.get("product_id") not in text_exempt
            for p in text_contradictions(doc, pools)
        ]
    return out


#: A plain decimal, the only value a unitless entry in ``numeric_keys`` reads as a number.
_DECIMAL = re.compile(r"^[0-9]+(?:\.[0-9]+)?$")


def _number(entry: Mapping[str, Any], numeric_keys: frozenset[str]) -> float | None:
    """The entry's value as a number in its own unit: a measured entry's magnitude
    (``28`` inches, as industrial's ``facets_num`` holds it; a thread size ``M12`` is 12 and
    ``#10`` is 0.19), or a unitless one the
    domain names numeric (a rating). ``None`` for anything else (a UK size "4")."""
    value = str(entry.get("value"))
    if entry.get("unit_code") is not None:
        return float(canonical(value, "C62"))  # C62 is one: the magnitude itself
    if entry.get("key") in numeric_keys and _DECIMAL.fullmatch(value):
        return float(value)
    return None


def flat_documents(
    doc: Mapping[str, Any],
    numeric_keys: frozenset[str] = frozenset(),
    text_skip: frozenset[str] = frozenset(),
    *,
    leaf_type: bool = False,
) -> list[dict[str, Any]]:
    """The flat one-document-per-SKU shape of one nested document, the shape
    industrial's ``emit.flat_documents`` writes and prism-industrial-products loads.

    A SKU's document is its variant's columns under its product's, its attributes
    the product's entries less the keys the variant states for itself (the style's
    list of colors gives way to the SKU's one color), then the variant's. From those
    entries: ``attribute_names``, ``facets`` (key -> values), ``facets_num`` (key ->
    the first value that is a number, :func:`_number`) and the searchable ``text``.
    Product fields the document lacks (``series``) stay absent, never null. A key in
    ``text_skip`` is still a facet and an attribute, but its values stay out of ``text``.
    A product filed at several paths (``category_paths``) is searchable by each: ``text``
    holds the primary path, then the nodes each further path adds, each once.
    With ``leaf_type`` the flat ``product_type`` is the category leaf, as industrial's flat file
    writes it (gen#125): its nested ``product_type`` is the type key the drawing reads.
    """
    product = {k: doc[k] for k in _FLAT_PRODUCT_FIELDS if k in doc}
    nodes = dict.fromkeys(
        node
        for path in doc.get("category_paths", ())
        for node in path
        if node not in doc["category_path"]
    )
    out: list[dict[str, Any]] = []
    for variant in doc["variants"]:
        own = {e["key"] for e in variant["attributes"]}
        entries = [e for e in doc["attributes"] if e["key"] not in own] + variant["attributes"]
        facets: dict[str, list[str]] = {}
        numeric: dict[str, float] = {}
        for entry in entries:
            facets.setdefault(entry["key"], []).append(entry["value"])
            number = _number(entry, numeric_keys)
            if number is not None:
                numeric.setdefault(entry["key"], number)
        if "merchandising_score" in doc:
            numeric["merchandising_score"] = float(doc["merchandising_score"])
        words = [variant["title"], doc["brand"], doc.get("series"), *doc["category_path"], *nodes]
        words.append(doc.get("fibre_content"))
        out.append(
            {"sku": variant["sku"], "product_id": doc["product_id"]}
            | {"product_type": doc["category_path"][-1] if leaf_type else doc["product_type"]}
            | {"product_type_label": doc["product_type_label"], "title": variant["title"]}
            | {k: variant[k] for k in ("description", "mfr_part_number") if k in variant}
            | {"parent_title": doc["title"]}
            | product
            | {k: variant[k] for k in _FLAT_VARIANT_FIELDS if k in variant}
            | {
                "attributes": entries,
                "attribute_names": sorted({e["name"] for e in entries}),
                "facets": facets,
                "facets_num": numeric,
                "text": " ".join(
                    w
                    for w in [*words, *(e["value"] for e in entries if e["key"] not in text_skip)]
                    if w
                ),
            }
        )
    return out


#: The product columns a flat document repeats, in industrial's order.
_FLAT_PRODUCT_FIELDS = (
    "brand",
    "series",
    "category_path",
    "category_paths",
    "category_leaf",
    "dimension_provenance",
    "spec_quality",
    "variant_axes",
    "ingredients",
    "fibre_content",
)
#: The variant columns a flat document carries, in industrial's order.
_FLAT_VARIANT_FIELDS = (
    "price",
    "currency",
    "in_stock",
    "stock",
    "pricing_unit",
    "order_multiple",
    "image_id",
    "image_url",
    "image_detail_url",
    "ingredients",
)
