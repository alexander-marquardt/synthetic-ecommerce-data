"""The files a public release of the WANDS drawings adds to their archive (gen#1291).

The drawings of the WANDS products were drawn by this repository's renderer for the WANDS
persona (elastic/prism-wands), and its archive names each file by a random image id
(``wands/<image id>.svg``, the ruling of gen#1022). The map from WANDS ``product_id`` to that
image id is committed on the persona side and never in this repository. A public release needs
the archive and one more file, the index a reader joins to WANDS ``product.csv``::

    uv run python scripts/wands_drawings_release.py \\
        --archive images.tar.gz --map wands_pictures.json --out build/wands-drawings

writes ``index.csv`` (``product_id,file``) and ``RELEASE_NOTES.md`` into ``--out`` and prints the
``gh release create`` command. It publishes nothing itself. Both inputs are read by path: the
archive only for its member names and its sha256, the map only for each product's ``image_id``
and for whether the entry names a ``type`` (counted, never copied). A map and an archive that do
not match one to one are refused whole, with one line a problem, and nothing is written.

How the release is made: ``docs/wands-drawings-release.md``.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import shlex
import sys
import tarfile
from pathlib import Path

REPOSITORY = "alexander-marquardt/synthetic-ecommerce-data"
INDEX = "index.csv"
NOTES = "RELEASE_NOTES.md"
#: Where the archive keeps a drawing; the index names the member path as it is.
MEMBER = "wands/{image_id}.svg"

_PRODUCT_ID = re.compile(r"[0-9]+")
_IMAGE_ID = re.compile(r"[0-9a-f]+")


def tag_for(count: int, date: str) -> str:
    """``wands-drawings-<count>-<YYYYMMDD>``: neither a ``v*`` generator release nor the
    ``images-*`` one the demo catalog pins."""
    return f"wands-drawings-{count}-{date}"


def archive_members(archive: Path) -> list[str]:
    with tarfile.open(archive) as tar:
        return [member.name for member in tar if member.isfile()]


def _order(product_id: str) -> tuple[int, int | str]:
    """Numeric ids in numeric order; anything else after them (it is refused anyway)."""
    return (0, int(product_id)) if _PRODUCT_ID.fullmatch(product_id) else (1, product_id)


def _name(product_id: str) -> str:
    return product_id if _PRODUCT_ID.fullmatch(product_id) else repr(product_id)


def index_rows(id_map: dict) -> tuple[list[tuple[str, str]], list[str]]:
    """``(product_id, file)`` in product-id order, and what stops a product having a row."""
    rows: list[tuple[str, str]] = []
    found: list[str] = []
    owner: dict[str, str] = {}
    for product_id in sorted(id_map, key=_order):
        entry = id_map[product_id]
        image_id = entry.get("image_id") if isinstance(entry, dict) else None
        if not _PRODUCT_ID.fullmatch(product_id):
            found.append(f"product {_name(product_id)}: a WANDS product_id is digits only")
        elif image_id is None:
            found.append(f"product {product_id}: no image_id")
        elif not isinstance(image_id, str) or not _IMAGE_ID.fullmatch(image_id):
            found.append(f"product {product_id}: image id {image_id!r} is not lowercase hex")
        else:
            file = MEMBER.format(image_id=image_id)
            if file in owner:
                found.append(f"product {product_id}: {file} is also product {owner[file]}'s")
            else:
                owner[file] = product_id
                rows.append((product_id, file))
    return rows, found


def problems(id_map: dict, members: list[str]) -> list[str]:
    """Why the map and the archive are not one product to one file; empty when they are."""
    rows, found = index_rows(id_map)
    in_archive = set(members)
    named = {file for _, file in rows}
    found += [
        f"product {product_id}: {file} is not in the archive"
        for product_id, file in rows
        if file not in in_archive
    ]
    found += [
        f"{member}: no product of the map names it" for member in members if member not in named
    ]
    return found


def index_csv(rows: list[tuple[str, str]]) -> str:
    """Two columns of identifiers that need no quoting: a ``product_id`` and a member path."""
    return "".join(f"{a},{b}\n" for a, b in [("product_id", "file"), *rows])


def own_type_count(id_map: dict) -> int:
    """The drawings of a product's own type; the others draw its department."""
    return sum(1 for entry in id_map.values() if "type" in entry)


def release_notes(
    *, tag: str, repository: str, count: int, own_type: int, archive: str, sha256: dict[str, str]
) -> str:
    base = f"https://github.com/{repository}/releases/download/{tag}"
    return f"""\
{count:,} synthetic drawings, one for each product of the WANDS product search dataset, and an
index from WANDS `product_id` to each file.

## What they are

They are synthetic drawings of each product's type and attributes, drawn by this repository's
code. They are not pictures of the real products, and no photograph or listing image was used to
make them. {own_type:,} of the {count:,} drawings show the product's own type (a bed, a
rug); the other {count - own_type:,} show only its department, where the generator has no
figure for the type yet.

The release holds only our SVGs and the index. The index has two columns, the WANDS `product_id`
and the file's path in the archive, and no WANDS title, description or other WANDS text.

## The assets

- `{archive}`: the {count:,} SVGs, each at `wands/<image id>.svg`. The image id is random and
  says nothing about the product.
- `{INDEX}`: `product_id,file`, one row for each product.

sha256:

- `{archive}`: {sha256[archive]}
- `{INDEX}`: {sha256[INDEX]}

Both download without an account:

```sh
curl -fLO {base}/{archive}
curl -fLO {base}/{INDEX}
tar -xzf {archive}
```

## Joining the index to WANDS

WANDS `product.csv` is tab separated and has a `product_id` column. Join on it:

```python
import pandas as pd

products = pd.read_csv("product.csv", sep="\\t")
drawings = pd.read_csv("{INDEX}")
with_drawing = products.merge(drawings, on="product_id")  # adds `file`
```

## License and credit

The drawings are under the MIT license of this repository
([LICENSE](https://github.com/{repository}/blob/main/LICENSE)).

WANDS is the Wayfair ANnotation DataSet: Chen et al., "WANDS: Dataset for Product Search
Relevance Assessment", ECIR 2022, <https://github.com/wayfair/WANDS>, MIT licensed. This release
is not affiliated with Wayfair, nor endorsed by Wayfair or the authors of WANDS.
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--archive", type=Path, required=True, help="the drawings' images.tar.gz")
    parser.add_argument("--map", type=Path, required=True, help="product_id -> {image_id, ...}")
    parser.add_argument("--out", type=Path, required=True, help="where the two files are written")
    parser.add_argument("--repository", default=REPOSITORY)
    parser.add_argument("--date", help="YYYYMMDD of the tag (default: today, UTC)")
    parser.add_argument("--tag", help="the release's tag (default: wands-drawings-<count>-<date>)")
    args = parser.parse_args(argv)

    id_map = json.loads(args.map.read_text("utf-8"))
    found = problems(id_map, archive_members(args.archive))
    if found:
        for line in found[:50]:
            print(line, file=sys.stderr)
        print(f"refused: {len(found)} problem(s); nothing written", file=sys.stderr)
        return 1

    rows, _ = index_rows(id_map)
    date = args.date or dt.datetime.now(dt.UTC).strftime("%Y%m%d")
    tag = args.tag or tag_for(len(rows), date)
    index = index_csv(rows).encode("utf-8")
    notes = release_notes(
        tag=tag,
        repository=args.repository,
        count=len(rows),
        own_type=own_type_count(id_map),
        archive=args.archive.name,
        sha256={
            args.archive.name: hashlib.sha256(args.archive.read_bytes()).hexdigest(),
            INDEX: hashlib.sha256(index).hexdigest(),
        },
    )
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / INDEX).write_bytes(index)
    (args.out / NOTES).write_text(notes, encoding="utf-8")
    print(f"wrote {args.out / INDEX} ({len(rows)} rows) and {args.out / NOTES}")
    print("publish with:")
    print(
        "  "
        + shlex.join(
            [
                *("gh", "release", "create", tag, "-R", args.repository),
                *("--title", f"WANDS drawings: {len(rows):,} synthetic SVGs keyed by product_id"),
                *("--notes-file", str(args.out / NOTES)),
                str(args.archive),
                str(args.out / INDEX),
            ]
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
