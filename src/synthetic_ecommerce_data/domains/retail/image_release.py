"""The image release: every SKU's own image file, retail and industrial, in one archive (gen#706).

Usage::

    uv run python -m synthetic_ecommerce_data.domains.retail.image_release \\
        --out out/images --archive out/images.tar.gz [--skus 20000] \\
        [--industrial-catalog out/catalog-100k] [--jobs 32]
    uv run python -m synthetic_ecommerce_data.domains.retail.image_release \\
        --lookup <image_url | product id | sku> --drawings out/drawings.jsonl.gz

Without ``--skus`` it releases the 360 authored styles; with it, the scaled
build that reaches that SKU count (:func:`scale.build`, the 20K catalog's input),
whose derived styles each name their own images. ``--industrial-catalog`` adds
the drawings of an industrial catalog directory (``ecom-generate build``'s
output), rebuilt and checked by :func:`..core.bundle.rebuild`, so the combined
catalog ships ONE image set under ONE pin rather than a retail and an industrial
release side by side.

- ONE FILE PER SKU, never one shared by two. A SKU's ``image_id``
  (:func:`export.image_id`) is ``<type>/<product>/<sku>``, as industrial's is.
  What the file draws is its product's drawing in the SKU's color swatch, pack
  factor (:mod:`pack_scale`, gen#543), pack count (:mod:`pack_copies`, gen#728)
  and size rung (``size_ladder.py``): SKUs of one colorway, factor, count and
  rung draw the same picture (one
  :func:`export.drawing_id`), drawn once and written to each SKU's own file, so
  one SKU's parameters can change later without touching another's.
- LAYOUT. Every member is ``retail/<image_id>.svg`` (``retail`` is
  :data:`export.IMAGE_ROOT`) or ``industrial/<image_id>.svg``, and every
  ``image_url`` is ``/images/`` plus that member, so the demo serving the
  unpacked folder at ``/images`` resolves both halves from one folder.
- THE GUARD. The release is refused, and nothing written, unless every SKU of
  both halves names exactly one member, no member is named twice, and every
  member is named (:func:`..core.bundle.sku_file_problems`).
- THE PIN is the content digest (:func:`..core.bundle.files_digest`), printed
  and written beside the archive as ``<archive>.content-sha256`` with the file
  count; the archive's own sha256 goes in ``<archive>.sha256``. The archive is
  :func:`..core.bundle.write_archive`'s: sorted members, zeroed times and owners.
- THE POOL (gen#1375). The retail drawings render in ``--jobs`` worker processes (default:
  the machine's CPU count), one task per record; the files, digest and archive are the bytes
  a one-process run (``--jobs 1``) writes.

Unlike the industrial bundle there is no committed ``images.jsonl`` to check
the retail render against: the retail build is this folder's code, not a
committed catalog, so the render is the source. What is checked instead is that
one ``drawing_id`` never names two different drawings (:func:`image_files`).

THE DRAWINGS FILE (gen#924). Beside the archive, and in ``--out``, ``drawings.jsonl.gz`` holds
one row per image file, sorted by ``image_url``: the SKU, its product and title, and the
``drawing`` that rendered it (retail: the colorway drawing, ``shape``, fill as ``base``,
``pattern`` and ``accent``, ``params``; industrial: :func:`..core.drawing.drawing_spec`). A
title/image mismatch is traced by looking the image up (``--lookup``), with no cluster and no
re-derivation from the templates. It is not an archive member: the archive holds one file per
SKU, and its count names the images release.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

from synthetic_ecommerce_data.core import bundle
from synthetic_ecommerce_data.domains.retail import (
    export,
    scale,
)
from synthetic_ecommerce_data.domains.retail.build_preview import drawing_svg
from synthetic_ecommerce_data.domains.retail.build_preview4 import samples
from synthetic_ecommerce_data.domains.retail.export import colorway_drawing

HERE = Path(__file__).resolve().parent


def member_path(image_id: str) -> str:
    """``retail/<type>/<product>/<sku>.svg``: the file an ``image_url`` names."""
    return f"{export.IMAGE_ROOT}/{image_id}.svg"


def render(rec: dict, sku: dict, styled: bool = True) -> bytes:
    """The SVG bytes of one SKU's image: its colorway's drawing, in its brand's house style
    (``styled=False``: on the plain sheet the shape is drawn on, as ``build_preview`` has it)."""
    return drawing_svg(rec | {"drawing": colorway_drawing(rec, sku)}, styled).encode()


def records(skus: int | None = None) -> list[dict]:
    """Every build record, in the export's order: the 360 authored styles, or with ``skus``
    the scaled build that reaches that SKU count (:func:`scale.build`, e.g. the 20K catalog)."""
    if skus is not None:
        return scale.build(skus).records
    return [rec for recs in samples().values() for rec in recs]


#: The file beside the image release naming what each image was drawn from (gen#924).
DRAWINGS_FILE = "drawings.jsonl.gz"


def drawing_rows(recs: list[dict]) -> list[dict]:
    """One row per retail SKU image: its ``image_url``, ``image_id``, ``product_id``, ``sku``,
    ``title``, ``drawing_id`` and the colorway ``drawing`` :func:`render` draws it from."""
    return [
        {
            "image_url": f"{export.IMAGE_BASE_URL}/{export.image_id(rec, sku)}.svg",
            "image_id": export.image_id(rec, sku),
            "product_id": rec["product_id"],
            "sku": sku["sku"],
            "title": rec["title"],
            "drawing_id": export.drawing_id(rec, sku),
            "drawing": colorway_drawing(rec, sku),
        }
        for rec in recs
        for sku in rec["skus"]
    ]


def write_drawings(rows: list[dict], path: Path) -> None:
    """Write ``rows`` to ``path`` as gzipped JSON lines, sorted by ``image_url``, with no
    timestamp in the gzip header: the same rows write the same bytes."""
    lines = [
        json.dumps(row, sort_keys=True, ensure_ascii=False)
        for row in sorted(rows, key=lambda row: row["image_url"])
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as gz:
        gz.write("".join(f"{line}\n" for line in lines).encode("utf-8"))


def read_drawings(path: Path) -> list[dict]:
    """The rows of a drawings file (:func:`write_drawings`)."""
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def drawing_for(path: Path, key: str) -> list[dict]:
    """The rows of the drawings file at ``path`` whose ``image_url``, ``product_id`` or ``sku``
    is ``key``. An absolute URL (``https://<demo>/images/...``) is matched on its path."""
    wanted = {key, urlsplit(key).path}
    return [
        row
        for row in read_drawings(path)
        if wanted & {row["image_url"], row["product_id"], row["sku"]}
    ]


def image_files(recs: list[dict] | None = None, jobs: int = 1) -> list[tuple[str, bytes]]:
    """``(member path, svg bytes)`` for every SKU's own image file, sorted.

    Each drawing is rendered once, from its first SKU, and written to the file
    of every SKU that draws it. Raises ``ValueError`` when a ``drawing_id`` names
    two different colorway drawings: the id would then show one color's image
    on another color's SKU. ``jobs`` above 1 renders in a pool of that many
    worker processes (gen#1375); the files are the same bytes either way.
    """
    recs = records() if recs is None else recs
    drawings: dict[str, dict] = {}
    firsts: dict[int, list[int]] = {}
    keyed: list[tuple[str, str]] = []
    for at, rec in enumerate(recs):
        for index, sku in enumerate(rec["skus"]):
            key = export.drawing_id(rec, sku)
            drawing = colorway_drawing(rec, sku)
            if key not in drawings:
                drawings[key] = drawing
                firsts.setdefault(at, []).append(index)
            elif drawings[key] != drawing:
                raise ValueError(f"{key} names 2 different drawings ({sku['sku']})")
            keyed.append((member_path(export.image_id(rec, sku)), key))
    tasks = [(recs[at], indexes) for at, indexes in firsts.items()]
    svgs = dict(row for rows in _render_all(tasks, jobs) for row in rows)
    return sorted((path, svgs[key]) for path, key in keyed)


#: One pool task: a record and the indexes of the SKUs that draw its drawings first.
_Task = tuple[dict, list[int]]


def _render_firsts(task: _Task) -> list[tuple[str, bytes]]:
    """``(drawing_id, svg bytes)`` of the SKUs at ``indexes`` in one record: one pool task."""
    rec, indexes = task
    return [(export.drawing_id(rec, rec["skus"][i]), render(rec, rec["skus"][i])) for i in indexes]


def _render_all(tasks: list[_Task], jobs: int) -> Iterator[list[tuple[str, bytes]]]:
    """:func:`_render_firsts` of every task, in this process or in ``jobs`` workers. A task is
    one record, so each record is sent to a worker once, with the SKUs it draws first."""
    if jobs <= 1:
        yield from map(_render_firsts, tasks)
        return
    chunk = max(1, len(tasks) // (jobs * 8))
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        yield from pool.map(_render_firsts, tasks, chunksize=chunk)


def sku_urls(recs: list[dict]) -> list[tuple[str, str]]:
    """``(sku, image_url)`` of every SKU, as the export's documents carry them."""
    return [
        (variant["sku"], variant["image_url"])
        for doc in (export.standard_document(rec) for rec in recs)
        for variant in doc["variants"]
    ]


def industrial(catalog: Path) -> tuple[list[tuple[str, bytes]], list[tuple[str, str]]]:
    """An industrial catalog directory's drawings (checked against its ``images.jsonl``) and
    the ``(sku, image_url)`` of every one of its flat documents."""
    rows = (json.loads(line) for line in (catalog / "flat.jsonl").read_text("utf-8").splitlines()
            if line)  # fmt: skip
    return bundle.rebuild(catalog), [(row["sku"], row["image_url"]) for row in rows]


def _jobs(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("--jobs must be at least 1")
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="image_release.py", description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=Path("out/images"))
    parser.add_argument("--archive", type=Path, default=None)
    parser.add_argument("--skus", type=scale._target, default=None)
    parser.add_argument(
        "--jobs",
        type=_jobs,
        default=os.cpu_count() or 1,
        help="worker processes that render the drawings (default: the machine's CPU count)",
    )
    parser.add_argument(
        "--industrial-catalog",
        type=Path,
        default=None,
        help="an `ecom-generate build` directory whose drawings ship in the same archive",
    )
    parser.add_argument(
        "--lookup",
        default=None,
        help="print the drawing rows of this image_url, product id or sku, and build nothing",
    )
    parser.add_argument(
        "--drawings",
        type=Path,
        default=None,
        help=f"the {DRAWINGS_FILE} --lookup reads (default: the one in --out)",
    )
    args = parser.parse_args(argv)
    if args.lookup is not None:
        found = drawing_for(args.drawings or args.out / DRAWINGS_FILE, args.lookup)
        for row in found:
            print(json.dumps(row, sort_keys=True, ensure_ascii=False))
        if not found:
            print(f"no image row names {args.lookup!r}", file=sys.stderr)
        return 0 if found else 1
    recs = records(args.skus)
    files = image_files(recs, args.jobs)
    skus = sku_urls(recs)
    drawings = drawing_rows(recs)
    try:
        if args.industrial_catalog is not None:
            drawn, named = industrial(args.industrial_catalog)
            files, skus = sorted(files + drawn), skus + named
            drawings += bundle.drawing_rows(args.industrial_catalog)
    except bundle.BundleMismatchError as exc:
        print(f"image release REFUSED: {exc}", file=sys.stderr)
        return 1
    problems = bundle.sku_file_problems(skus, [path for path, _ in files])
    if problems:
        print(f"image release REFUSED: {'; '.join(problems)}", file=sys.stderr)
        return 1
    bundle.write_files(files, args.out, root=export.IMAGE_ROOT)
    total = sum(len(data) for _, data in files)
    print(f"{args.out}  {len(files)} files for {len(skus)} SKUs, {total:,} bytes")
    write_drawings(drawings, args.out / DRAWINGS_FILE)
    print(f"{args.out / DRAWINGS_FILE}  {len(drawings)} drawing rows, one per image")
    content = bundle.files_digest(files)
    print(f"content digest (pin this) {content}  over {len(files)} files")
    if args.archive is not None:
        digest = bundle.write_archive(files, args.archive)
        args.archive.with_name(args.archive.name + ".sha256").write_text(
            f"{digest}  {args.archive.name}\n", encoding="utf-8"
        )
        args.archive.with_name(args.archive.name + ".content-sha256").write_text(
            f"{content}  {len(files)}\n", encoding="utf-8"
        )
        write_drawings(drawings, args.archive.with_name(DRAWINGS_FILE))
        print(f"{args.archive}  {args.archive.stat().st_size:,} bytes  archive sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
