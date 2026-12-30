"""The industrial half of a load release: the pinned rows, drawn by this checkout (gen#1575).

    uv run python -m synthetic_ecommerce_data.load_release \\
        --work out/load --archive out/industrial.tar.gz

The catalogue load serves the industrial rows its own repository pins, cut at an older commit
of this one, with the newest drawings. That repository is private, so the commit, lines and
seed of those rows are repeated here, in ``core/data/load_industrial_rows.json``. The load
refuses a release whose values differ from its pin: a stale file stops a load and never loads
wrong drawings.

The rows are rebuilt by ``ecom-generate build`` in a worktree at that commit, with that
commit's own locked environment. This checkout then draws them
(``bundle.rebuild(..., recorded_bytes=False)``): the image ids must be the ones the build
recorded, the drawn bytes may differ. The archive is ``bundle.write_archive``'s, and
``<archive>.content-sha256`` holds ``<content digest>  <file count>``, as ``image_release``
writes it.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from synthetic_ecommerce_data.core import bundle

ROOT = Path(__file__).resolve().parents[2]
PIN = Path(__file__).resolve().parent / "core" / "data" / "load_industrial_rows.json"


class IndustrialRows(NamedTuple):
    """What the pinned industrial rows were cut from."""

    commit: str
    lines: int
    seed: int


def industrial_rows(path: Path = PIN) -> IndustrialRows:
    """The pin in ``path``; ``ValueError`` when it does not name a full commit, lines and seed."""
    held = json.loads(path.read_text("utf-8"))
    if set(held) != set(IndustrialRows._fields):
        raise ValueError(f"{path}: holds {sorted(held)}, not {sorted(IndustrialRows._fields)}")
    pin = IndustrialRows(**held)
    if not re.fullmatch(r"[0-9a-f]{40}", str(pin.commit)):
        raise ValueError(f"{path}: commit {pin.commit!r} is not a full sha")
    if type(pin.lines) is not int or type(pin.seed) is not int or pin.lines <= 0:
        raise ValueError(f"{path}: lines {pin.lines!r} and seed {pin.seed!r} are not whole numbers")
    return pin


def _drop_worktree(source: Path) -> None:
    """Remove the worktree at ``source``, also one an interrupted run left behind."""
    git = ["git", "-C", str(ROOT), "worktree"]
    if source.exists():
        subprocess.run([*git, "remove", "--force", str(source)], check=False)
    subprocess.run([*git, "prune"], check=False)


def build_rows(pin: IndustrialRows, work: Path) -> Path:
    """``ecom-generate build`` at the pinned commit; the directory it wrote."""
    source, rows = work / "rows-source", work / "rows"
    shutil.rmtree(rows, ignore_errors=True)
    _drop_worktree(source)
    subprocess.run(
        ["git", "-C", str(ROOT), "worktree", "add", "-q", "--detach", str(source), pin.commit],
        check=True,
    )
    try:
        # with the dev group: the pinned commit declares PyYAML, which the build imports, only there
        subprocess.run(
            ["uv", "run", "--locked", "ecom-generate", "build"]
            + ["--lines", str(pin.lines), "--seed", str(pin.seed), "--out", str(rows)],
            cwd=source,
            check=True,
        )
    finally:
        _drop_worktree(source)
    return rows


def draw(rows: Path, archive: Path) -> tuple[str, int]:
    """Draw ``rows`` with this checkout into ``archive``; the content digest and file count."""
    files = bundle.rebuild(rows, recorded_bytes=False)
    digest = bundle.files_digest(files)
    bundle.write_archive(files, archive)
    archive.with_name(archive.name + ".content-sha256").write_text(
        f"{digest}  {len(files)}\n", encoding="utf-8"
    )
    return digest, len(files)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--work", type=Path, required=True, help="a directory for the rows")
    parser.add_argument("--archive", type=Path, required=True, help="the `.tar.gz` to write")
    args = parser.parse_args(argv)
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    pin = industrial_rows()
    try:
        digest, count = draw(build_rows(pin, work), args.archive)
    except subprocess.CalledProcessError as exc:
        print(f"industrial rows at {pin.commit} NOT BUILT: {exc}", file=sys.stderr)
        return 1
    except bundle.BundleMismatchError as exc:
        print(f"industrial half REFUSED: {exc}", file=sys.stderr)
        return 1
    print(f"{args.archive}  {count} files, content digest {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
