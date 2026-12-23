"""What each SKU really is, and what was done to its published record (gen#1446).

One row per SKU: ``{sku, product_id, product_type, type_key, attributes, changes}``.
``attributes`` is every fact the SKU was made with, ``[{key, name, values}]``, spelled and keyed
as the flat document's ``facets`` are. ``changes`` is each place the published record differs,
``[{change, key, original, published}]``, where ``change`` is one of:

* ``dropped``: the record does not state the attribute (``published`` is empty);
* ``restated``: a length is published in the other unit, or with an inch mark its type leaves
  off. A thread size restated in millimetres moves ``system_of_measurement`` with it;
* ``shortened``: some of the values are published, not all;
* ``repeated``: a value is published twice. A record that is shortened too has both rows.

The retail build writes the same rows with one kind of its own, ``withheld``
(:mod:`..domains.retail.true_facts`).

The changes are read by comparing the two records, not reported by the code that makes them, so
no loss can go unlisted: a difference of any other kind stops the build.
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Iterator
from typing import Any

from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.core.model import Attribute, Catalog
from synthetic_ecommerce_data.core.system_of_measurement import SYSTEM_KEY, sku_rows
from synthetic_ecommerce_data.core.thread_rows import published_rows

#: Build output beside ``flat.jsonl``. Never committed, indexed or put in an image: it holds
#: the answers the judged queries are scored on.
FILE = "ground_truth.jsonl"

#: How far apart one length's two spellings may read: each is rounded to its own unit's digits.
ROUNDING_INCHES = 0.001


def _by_key(attributes: tuple[Attribute, ...]) -> dict[str, list[Attribute]]:
    """The rows a flat document writes for ``attributes``, by facet key."""
    rows: dict[str, list[Attribute]] = {}
    for row in sku_rows(published_rows(attributes)):
        rows.setdefault(row.facet_key, []).append(row)
    return rows


def _values(rows: list[Attribute]) -> list[str]:
    return [value for row in rows for value in (row.values or (row.value,))]


def _restated(true: list[Attribute], published: list[Attribute]) -> bool:
    """Whether both are one value for the same length, or the system word read off one."""
    if len(_values(true)) != 1 or len(_values(published)) != 1:
        return False
    was, now = true[0].value_num, published[0].value_num
    if was is None or now is None:
        return true[0].facet_key == SYSTEM_KEY
    return math.isclose(was, now, abs_tol=ROUNDING_INCHES)


def _kinds(true: list[Attribute], published: list[Attribute]) -> list[str]:
    """What was done to one attribute, or ``[]`` when its values are all there, once each."""
    if not published:
        return ["dropped"]
    original, stated = _values(true), _values(published)
    if set(stated) <= set(original):
        kinds = ["shortened"] if set(stated) < set(original) else []
        repeated = any(n > original.count(value) for value, n in Counter(stated).items())
        return [*kinds, "repeated"] if repeated else kinds
    if _restated(true, published):
        return ["restated"]
    raise ValueError(f"{original} is published as {stated}, which is no known change")


def iter_rows(catalog: Catalog) -> Iterator[dict[str, Any]]:
    """One row per SKU, in the order of the flat documents."""
    for line, child in catalog.all_skus():
        published = _by_key(catalog.merged_attributes(line, child))
        true = published if child.made is None else _by_key(child.made)
        invented = sorted(published.keys() - true.keys())
        if invented:
            raise ValueError(f"{child.sku} publishes {invented}, which it was not made with")
        attributes, changes = [], []
        for key, rows in true.items():
            stated = published.get(key, [])
            try:
                kinds = _kinds(rows, stated)
            except ValueError as error:
                raise ValueError(f"{child.sku} {key}: {error}") from None
            # Unchanged, it is written in the order it is published in.
            original = _values(rows if kinds else stated)
            attributes.append(
                {
                    "key": key,
                    "name": sentence_case(rows[0].name),
                    "values": original,
                }
            )
            changes += [
                {"change": kind, "key": key, "original": original, "published": _values(stated)}
                for kind in kinds
            ]
        yield {
            "sku": child.sku,
            "product_id": line.product_id,
            "product_type": sentence_case(line.category[-1]),
            "type_key": line.type_key,
            "attributes": attributes,
            "changes": changes,
        }
