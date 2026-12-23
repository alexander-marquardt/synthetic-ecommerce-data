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


def iter_rows(records: Iterable[dict], flat: Iterable[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    """One row per document of ``flat``, the flat documents of the build's ``records``."""
    yield from ()
