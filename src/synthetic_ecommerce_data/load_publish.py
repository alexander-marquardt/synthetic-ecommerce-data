"""Pack, check and publish the assets of a load release (gen#1575).

    uv run python -m synthetic_ecommerce_data.load_publish pack \\
        --flat out/flat.jsonl --archive out/flat.jsonl.gz
    uv run python -m synthetic_ecommerce_data.load_publish pack \\
        --flat out/ground_truth.jsonl --archive out/ground_truth.jsonl.gz
    uv run python -m synthetic_ecommerce_data.load_publish publish --assets out --commit <sha>

``.github/workflows/load-release.yaml`` runs them. ``pack`` gzips one file of the flat export,
the documents or the ``ground_truth.jsonl`` written beside them (what each SKU really is), and
writes ``<archive>.content-sha256``: the sha256 and line count of the decompressed file. The two
image halves come with theirs (``image_release``, ``load_release``): the content digest and
file count of their members.

``publish`` makes the release ``load-<sha>`` of :data:`ASSETS`, their sidecars and
``release.json`` (this commit, and the commit, lines and seed of the industrial rows). The
release is a draft until the copy GitHub holds has been downloaded and checked, and it is never
the repository's latest release. A commit already published is left as it is. Drafts an
interrupted run left are deleted, and so is every published ``load-*`` release past the newest
:data:`KEEP`. Only one run may publish at a time: the workflow's concurrency group sees to that.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from collections.abc import Sequence
from pathlib import Path

from synthetic_ecommerce_data.core import bundle
from synthetic_ecommerce_data.load_release import industrial_rows

ASSETS = ("flat.jsonl.gz", "ground_truth.jsonl.gz", "retail.tar.gz", "industrial.tar.gz")
#: How many published ``load-*`` releases stay; docs/releasing.md states it.
KEEP = 20
#: The tags this module may delete: nothing but its own.
TAG = re.compile(r"load-[0-9a-f]{40}")


def _sidecar(asset: Path) -> Path:
    return asset.with_name(asset.name + ".content-sha256")


def content(asset: Path) -> str:
    """``<digest>  <count>`` of what ``asset`` holds: an archive's members, or a file's lines."""
    if asset.name.endswith(".tar.gz"):
        members = []
        with tarfile.open(asset, "r|gz") as tar:
            for member in tar:
                handle = tar.extractfile(member)
                if handle is None:
                    raise ValueError(f"{member.name} is not a file")
                members.append((member.name, hashlib.sha256(handle.read()).hexdigest()))
        return f"{bundle.content_digest(members)}  {len(members)}"
    digest, lines = hashlib.sha256(), 0
    with gzip.open(asset, "rb") as unpacked:
        while chunk := unpacked.read1():
            digest.update(chunk)
            lines += chunk.count(b"\n")
    return f"{digest.hexdigest()}  {lines}"


def problems(directory: Path) -> list[str]:
    """What is wrong with the assets in ``directory``: each is there and is its sidecar's."""
    found = []
    for name in ASSETS:
        asset = directory / name
        try:
            want, got = _sidecar(asset).read_text("utf-8").strip(), content(asset)
        except (OSError, EOFError, ValueError, tarfile.TarError) as exc:
            found.append(f"{name}: {exc}")
            continue
        if want != got:
            found.append(f"{name}: holds {got}, its sidecar says {want}")
    return found


def pack(flat: Path, archive: Path) -> str:
    """Gzip ``flat`` into ``archive``, the same bytes each time, and write its sidecar."""
    with (
        flat.open("rb") as source,
        archive.open("wb") as raw,
        gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=6) as gz,
    ):
        shutil.copyfileobj(source, gz)
    held = content(archive)
    _sidecar(archive).write_text(held + "\n", "utf-8")
    return held


def _gh(*args: str) -> str:
    done = subprocess.run(["gh", "release", *args], check=True, stdout=subprocess.PIPE, text=True)
    return done.stdout


def _load_releases() -> list[dict]:
    """The ``load-*`` releases, drafts too, the newest published first."""
    listed = json.loads(_gh("list", "--limit", "1000", "--json", "tagName,isDraft,publishedAt"))
    held = [row for row in listed if TAG.fullmatch(row["tagName"])]
    return sorted(held, key=lambda row: row["publishedAt"] or "", reverse=True)


def prune() -> list[str]:
    """Delete every published ``load-*`` release past the newest :data:`KEEP`, tags too."""
    old = [row["tagName"] for row in _load_releases() if not row["isDraft"]][KEEP:]
    for tag in old:
        _gh("delete", tag, "--yes", "--cleanup-tag")
    return old


def publish(directory: Path, commit: str) -> list[str]:
    """Publish ``directory`` as ``load-<commit>``; what stopped it, empty when it is published."""
    tag = f"load-{commit}"
    if not TAG.fullmatch(tag):
        return [f"{commit!r} is not a full sha"]
    held = _load_releases()
    if any(row["tagName"] == tag and not row["isDraft"] for row in held):
        print(f"{tag} is already published and stays as it is")
        return []
    if found := problems(directory):
        return found
    manifest = directory / "release.json"
    manifest.write_text(
        json.dumps({"commit": commit, "industrial": industrial_rows()._asdict()}, indent=2) + "\n",
        "utf-8",
    )
    for row in held:
        if row["isDraft"]:  # a draft has no tag to clean up
            _gh("delete", row["tagName"], "--yes")
    assets = [directory / name for name in ASSETS]
    files = [manifest, *assets, *map(_sidecar, assets)]
    notes = f"What a catalogue load needs from commit {commit}: docs/releasing.md, load releases."
    _gh("create", tag, "--draft", "--target", commit, "--title", tag, "--notes", notes,
        *map(str, files))  # fmt: skip
    with tempfile.TemporaryDirectory(dir=directory) as copy:
        _gh("download", tag, "--dir", copy)
        for path in files:
            fetched = Path(copy) / path.name
            if not fetched.is_file():
                return [f"{path.name}: the draft {tag} does not hold it"]
        for path in (manifest, *map(_sidecar, assets)):
            if (Path(copy) / path.name).read_bytes() != path.read_bytes():
                return [f"{path.name}: the draft {tag} holds another one"]
        if found := problems(Path(copy)):
            return found
    _gh("edit", tag, "--draft=false", "--latest=false")
    print(f"{tag} is published")
    return []


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pack and publish a load release.")
    commands = parser.add_subparsers(dest="command", required=True)
    packing = commands.add_parser("pack", help="gzip a file of the flat export, write its sidecar")
    packing.add_argument("--flat", type=Path, required=True)
    packing.add_argument("--archive", type=Path, required=True)
    publishing = commands.add_parser("publish", help="publish the assets as load-<commit>")
    publishing.add_argument("--assets", type=Path, required=True)
    publishing.add_argument("--commit", required=True, help="the full sha they were built at")
    args = parser.parse_args(argv)
    if args.command == "pack":
        print(f"{args.archive}  {pack(args.flat, args.archive)}")
        return 0
    if found := publish(args.assets, args.commit):
        print(f"load release NOT PUBLISHED: {'; '.join(found)}", file=sys.stderr)
        return 1
    for tag in prune():
        print(f"{tag} is pruned")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
