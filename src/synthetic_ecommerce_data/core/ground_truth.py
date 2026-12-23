"""What each SKU really is, and what was done to its published record (gen#1446)."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from synthetic_ecommerce_data.core.model import Catalog

#: Build output beside ``flat.jsonl``. Never committed, indexed or put in an image: it holds
#: the answers the judged queries are scored on.
FILE = "ground_truth.jsonl"


def iter_rows(catalog: Catalog) -> Iterator[dict[str, Any]]:
    """One row per SKU, in the order of the flat documents."""
    del catalog
    return iter(())
