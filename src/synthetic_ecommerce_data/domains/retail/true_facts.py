"""What each retail SKU really is, and what its published record leaves out (gen#1446).

The rows of :mod:`..core.ground_truth`, for the retail build: ``{sku, product_id, product_type,
type_key, attributes, changes}``, one per flat document and in their order.

The retail build has no sparsity and no defect pass, so a row's ``attributes`` are the flat
document's ``facets`` and one more kind of fact: a yes/no attribute whose value is No. The
record never states one (:mod:`attribute_cleanup`), so it is here with a change of its own,
``withheld``: a rule of the catalogue, not damage. A fact published under another key or in
another spelling is the same fact, and one that only repeats the product type is
``product_type``: neither is a change. A value that gives way to the one its style authors (a
polo's ``knit_style`` Crew Neck beside its ``neckline`` Collared) is not true of the product, so
it is in no row (:func:`attribute_cleanup.unpublished`). Any other value the clean-up leaves out
stops the build, also where its key keeps another value.

The check covers the clean-up, not the passes after it. A fabric's blend and its recycled fibre
are in the flat document's ``fibre_content``, not in a row: a reader who needs them reads both.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Any

from synthetic_ecommerce_data.core.emit import write_jsonl
from synthetic_ecommerce_data.core.ground_truth import FILE
from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.domains.retail import attribute_cleanup, export

#: How a withheld yes/no is written: the record writes every true one as ``Yes``.
NO = "No"


def _withheld(
    entries: list[dict[str, Any]], rec: dict, title: str = "", *, on_product: bool = False
) -> dict[str, str]:
    """The key and display name of each yes/no in ``entries`` that is No, as they would be
    published. Raises on any other fact the clean-up, given the same arguments, leaves out."""
    out: dict[str, str] = {}
    product_type = rec["product_type"]
    for e in attribute_cleanup.unpublished(entries, product_type, title, on_product=on_product):
        key, name = attribute_cleanup.published_as(e["key"], e["name"], product_type)
        if str(e["value"]).casefold() not in attribute_cleanup.FALSE:
            raise ValueError(f"{rec['product_id']} publishes no {key}, made as {e['value']!r}")
        out[key] = sentence_case(name)
    return out


def iter_rows(records: Iterable[dict], flat: Iterable[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    """One row per document of ``flat``, the flat documents of the build's ``records``."""
    made = {sku["sku"]: (rec, sku) for rec in records for sku in rec["skus"]}
    of_style: dict[str, dict[str, str]] = {}
    for doc in flat:
        rec, sku = made[doc["sku"]]
        style = rec["product_id"]
        if style not in of_style:
            of_style[style] = _withheld(
                export.product_entries(rec), rec, rec["title"], on_product=True
            )
        names = {e["key"]: e["name"] for e in doc["attributes"]}
        # A SKU that states the key itself is not held to its style's No.
        withheld = {
            key: name
            for key, name in (
                of_style[style] | _withheld(export.sku_entries(rec, sku), rec)
            ).items()
            if key not in doc["facets"]
        }
        # An allergen or an ingredient is a facet only, so the document has no name for it.
        attributes = [
            {
                "key": key,
                "name": names.get(key) or key.replace("_", " ").capitalize(),
                "values": values,
            }
            for key, values in doc["facets"].items()
        ]
        yield {
            "sku": doc["sku"],
            "product_id": doc["product_id"],
            "product_type": doc["product_type"],
            "type_key": rec["product_type"],
            "attributes": attributes
            + [{"key": key, "name": name, "values": [NO]} for key, name in withheld.items()],
            "changes": [
                {"change": "withheld", "key": key, "original": [NO], "published": []}
                for key in withheld
            ],
        }


def write_flat(records: Iterable[dict], flat: list[dict[str, Any]], path: Path) -> None:
    """Write the ``flat`` documents to ``path`` and, beside it, :data:`FILE`: their rows."""
    with path.open("w", encoding="utf-8") as handle:
        for doc in flat:
            handle.write(json.dumps(doc, ensure_ascii=False, sort_keys=True) + "\n")
    write_jsonl(iter_rows(records, flat), path.with_name(FILE))
