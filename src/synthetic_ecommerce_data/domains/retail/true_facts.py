"""What each retail SKU really is, and what its published record leaves out (gen#1446).

The rows of :mod:`..core.ground_truth`, for the retail build: ``{sku, product_id, product_type,
type_key, attributes, changes}``, one per flat document and in their order.

The retail build has no sparsity and no defect pass, so a row's ``attributes`` are the flat
document's ``facets`` and one more kind of fact: a yes/no attribute whose value is No. The
record never states one (:mod:`attribute_cleanup`), so it is here with a change of its own,
``withheld``: a rule of the catalogue, not damage. A fact published under another key or in
another spelling is the same fact, and one that only repeats the product type is
``product_type``: neither is a change. A fact left out for any other reason stops the build.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Any

from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.domains.retail import attribute_cleanup, export

#: How a withheld yes/no is written: the record writes every true one as ``Yes``.
NO = "No"


def _withheld(entries: list[dict[str, Any]], rec: dict) -> dict[str, str]:
    """The key and display name of each yes/no in ``entries`` that is No, as they would be
    published. Raises on any other fact the clean-up leaves out."""
    out: dict[str, str] = {}
    product_type = rec["product_type"]
    for e in attribute_cleanup.unpublished(entries, product_type):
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
            of_style[style] = _withheld(export.product_entries(rec), rec)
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
