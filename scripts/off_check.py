"""Check new Food & Drink products against an Open Food Facts dump (gen#1517).

Usage::

    uv run python scripts/off_check.py DUMP.csv.gz --types Soup Dip Sandwich
    uv run python scripts/off_check.py DUMP.csv.gz --brands

DUMP is Open Food Facts' own CSV export (``en.openfoodfacts.org.products.csv.gz``), downloaded by
hand and never committed: its data is under the Open Database License and is read here only to
prove that nothing of it is in the store. The check fails when a product's brand is one of the
dump's brands, when its title holds one of two words or more, or when a sentence of its description
stands in the dump's names, descriptions or ingredient lists. A one-word brand in a title is not
reported: the dump lists plain words such as "Rice" as brands.

``--brands`` checks the brands alone and prints each one the dump holds once (gen#1566). Without
``--types`` every grocery product type is checked.
"""

from __future__ import annotations

import argparse
import functools
import gzip
import itertools
import multiprocessing
import re
from collections import Counter
from collections.abc import Iterable, Iterator
from pathlib import Path

FIELDS = ("product_name", "generic_name", "ingredients_text")
#: A description sentence of fewer words is a stock phrase ("Keep refrigerated."), not a copy.
MIN_WORDS = 5


def _plain(text: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))


def _phrases(text: str) -> frozenset[str]:
    """Every run of two words or more in a title."""
    words = _plain(text).split()
    return frozenset(
        " ".join(words[i:j])
        for i in range(len(words))
        for j in range(i + 2, min(i + 6, len(words)) + 1)
    )


def _sentences(text: str) -> set[str]:
    parts = (_plain(s) for s in re.split(r"[.!?]+(?:\s|$)", text))
    return {s for s in parts if len(s.split()) >= MIN_WORDS}


#: The dump is read in pieces of this many lines, each checked by one of :data:`WORKERS` processes.
PIECE = 50_000
WORKERS = 6


def _pieces(lines: Iterator[str]) -> Iterator[list[str]]:
    while piece := list(itertools.islice(lines, PIECE)):
        yield piece


def _scan(
    at: tuple[int, ...],
    width: int,
    wanted: frozenset[str],
    sentences: frozenset[str],
    lines: list[str],
) -> tuple[Counter[str], Counter[str], set[str]]:
    """One piece of the dump: how often each wanted phrase is a brand, how often it stands in the
    name of another brand's product, and the sentences found. The export quotes nothing, so a tab
    always ends a field."""
    # A text without the longest word of any sentence holds none of them: most stop here.
    keys = sorted({max(s.split(), key=len) for s in sentences})
    uses: Counter[str] = Counter()
    named: Counter[str] = Counter()
    copied: set[str] = set()
    for line in lines:
        row = line.rstrip("\r\n").split("\t")
        if len(row) != width:
            continue
        brands, name, *more = (row[i] for i in at)
        mine = wanted & {_plain(b) for b in brands.split(",")} if brands else frozenset()
        uses.update(mine)
        named.update((_phrases(name) & wanted) - mine)
        told = "\t".join((name, *more)).casefold()
        if any(key in told for key in keys):
            for text in told.split("\t"):
                copied |= sentences & _sentences(text)
    return uses, named, copied


def findings(records: Iterable[dict], dump: Path) -> list[tuple[str, str, str]]:
    """Each hit as (where it stands, the product's title, the dump's words), in record order.

    Shoppers type the dump's brands, so product words stand there too ("Smoked Salmon", once). A
    phrase of a title counts as a brand unless more products of other brands hold it in their name.
    """
    records = list(records)
    held = {r["title"]: _phrases(r["title"]) for r in records}
    own = {_plain(r["brand"]) for r in records}
    wanted = own.union(*held.values())
    sentences = frozenset(s for r in records for s in _sentences(r["description"]))
    uses: Counter[str] = Counter()
    named: Counter[str] = Counter()
    copied: set[str] = set()
    with gzip.open(dump, "rt", encoding="utf-8", errors="replace", newline="\n") as lines:
        head = next(lines).rstrip("\r\n").split("\t")
        at = tuple(head.index(k) for k in ("brands", *FIELDS))
        scan = functools.partial(_scan, at, len(head), frozenset(wanted), sentences)
        with multiprocessing.get_context("spawn").Pool(WORKERS) as pool:
            for brand_uses, name_uses, found in pool.imap_unordered(scan, _pieces(lines)):
                uses += brand_uses
                named += name_uses
                copied |= found
    real = {b for b, n in uses.items() if n >= named[b]}
    out = []
    for r in records:
        title = r["title"]
        out += [("brand", title, b) for b in sorted({_plain(r["brand"])} & uses.keys())]
        out += [("title", title, b) for b in sorted(held[title] & real)]
        out += [("description", title, s) for s in sorted(_sentences(r["description"]) & copied)]
    return out


def held_brands(records: Iterable[dict], dump: Path) -> list[tuple[str, int, int]]:
    """Each brand of the records the dump holds, as (brand, our products, the dump's products)."""
    ours = Counter(r["brand"] for r in records)
    wanted = frozenset(map(_plain, ours))

    @functools.lru_cache(maxsize=1 << 16)
    def held(brands: str) -> frozenset[str]:
        return wanted & {_plain(b) for b in brands.split(",")}

    uses: Counter[str] = Counter()
    with gzip.open(dump, "rt", encoding="utf-8", errors="replace", newline="\n") as lines:
        head = next(lines).rstrip("\r\n").split("\t")
        at = head.index("brands")
        for line in lines:
            if line.count("\t") == len(head) - 1 and (brands := line.split("\t", at + 1)[at]):
                uses.update(held(brands))
    return [(b, n, uses[_plain(b)]) for b, n in sorted(ours.items()) if uses[_plain(b)]]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dump", type=Path)
    parser.add_argument(
        "--types", nargs="+", help="the product types to check (default: every one)"
    )
    parser.add_argument("--brands", action="store_true", help="check the brands alone")
    args = parser.parse_args()
    from synthetic_ecommerce_data.domains.retail import grocery

    records = [
        r for skus in (grocery.TARGET, 50_000) for r in grocery.build(skus)
        if not args.types or r["product_type"] in args.types
    ]  # fmt: skip
    if not records:
        parser.error(f"no product of {', '.join(args.types)}")
    if args.brands:
        held = held_brands(records, args.dump)
        for brand, ours, theirs in held:
            print(f"brand: {brand!r}: {ours} products here, {theirs} in the dump")
        print(f"{len({r['brand'] for r in records})} brands checked, {len(held)} held by the dump")
        return 1 if held else 0
    hits = findings(records, args.dump)
    for where, title, words in hits:
        print(f"{where}: {title!r} holds {words!r}")
    print(f"{len(records)} products checked, {len(hits)} findings")
    return 1 if hits else 0


if __name__ == "__main__":
    raise SystemExit(main())
