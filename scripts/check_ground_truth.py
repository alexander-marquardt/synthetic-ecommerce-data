#!/usr/bin/env python3
"""Check that ground-truth rows describe a published catalogue, SKU by SKU (gen#1446).

    uv run python scripts/check_ground_truth.py --published PUBLISHED.jsonl ground_truth.jsonl...

``PUBLISHED.jsonl`` holds one JSON object per published SKU with its ``sku`` and ``product_id``:
a build's ``flat.jsonl``, or an export of those two fields from a loaded index. Give the
ground-truth file of every part that index holds (industrial and retail), so together they cover
it. A file whose name ends ``.gz`` is read compressed.

Exit 0: every published SKU has exactly one row, no row is of another SKU, and each row's product
id is the published one. Exit 1: the count of each problem and its first SKUs.
"""

from __future__ import annotations

import argparse
import gzip
import json
from collections.abc import Iterable, Iterator
from pathlib import Path

#: How many SKUs of one problem are printed.
SHOWN = 10


def identities(path: Path) -> Iterator[tuple[str, str]]:
    """The ``(sku, product_id)`` of each line of ``path``."""
    opened = gzip.open if path.suffix == ".gz" else open
    with opened(path, "rt", encoding="utf-8") as lines:
        for line in lines:
            doc = json.loads(line)
            yield doc["sku"], doc["product_id"]


def problems(
    published: Iterable[tuple[str, str]], rows: Iterable[tuple[str, str]]
) -> dict[str, list[str]]:
    """The SKUs of each problem between the catalogue and its rows; empty when they agree."""
    found: dict[str, list[str]] = {
        "published twice": [],
        "missing a row": [],
        "not published": [],
        "more than one row": [],
        "wrong product id": [],
    }
    expected: dict[str, str] = {}
    for sku, product_id in published:
        if sku in expected:
            found["published twice"].append(sku)
        expected[sku] = product_id
    seen: set[str] = set()
    for sku, product_id in rows:
        if sku in seen:
            found["more than one row"].append(sku)
        elif sku not in expected:
            found["not published"].append(sku)
        elif product_id != expected[sku]:
            found["wrong product id"].append(sku)
        seen.add(sku)
    found["missing a row"] = [sku for sku in expected if sku not in seen]
    return {problem: skus for problem, skus in found.items() if skus}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--published", type=Path, required=True)
    parser.add_argument("ground_truth", type=Path, nargs="+")
    args = parser.parse_args(argv)
    published = list(identities(args.published))
    rows = [identity for path in args.ground_truth for identity in identities(path)]
    print(f"ground truth: {len(published)} published SKUs, {len(rows)} rows")
    if not published:
        print(f"  {args.published} holds no SKU, so nothing was checked")
        return 1
    found = problems(published, rows)
    for problem, skus in found.items():
        more = ", ..." if len(skus) > SHOWN else ""
        print(f"  {problem}: {len(skus)} ({', '.join(skus[:SHOWN])}{more})")
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main())
