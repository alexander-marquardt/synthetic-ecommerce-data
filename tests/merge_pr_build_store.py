"""A store of ``ecom-generate build`` runs for the stand-in ``uv`` of tests/test_merge_pr.py (#790).

Usage: ``python -I merge_pr_build_store.py STORE -- REAL_UV run ... --directory TREE ... build ...``

Each world of test_merge_pr.py runs the real build on its merged tree, about 18 s, and most worlds
hold the same inputs: this checkout's ``src/``, ``pyproject.toml`` and ``uv.lock``, which are all
the build reads of the tree (a PR's planted test file, a README line or a conflicted golden file
are not). The generator is deterministic (tests/test_catalog_golden.py), so two trees with the
same inputs get the same bytes from it.

The first run of an input is real. It is stored under the inputs' digest: every file of the tree
it wrote (any file whose inode, mtime or size moved, which is the golden files and the field map
today), and what it printed. A later run with the same inputs writes those files and prints that
output, and builds nothing. A run that fails, or that deletes a file, is never stored, and any
other input runs the real build. The store is the pytest worker's own (its basetemp).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

#: What the build reads of the tree it runs on (``--directory``).
INPUTS = ("src", "pyproject.toml", "uv.lock")

#: Never an input or an output: git's and uv's own state, and Python's bytecode.
_SKIPPED = frozenset({".git", ".venv", "__pycache__"})

USAGE = "usage: merge_pr_build_store.py STORE -- COMMAND..."


def _files(tree: Path, tops: tuple[str, ...] | None = None):
    """Each file under ``tree`` (or under its ``tops``), as a path relative to it."""
    starts = [tree / top for top in tops] if tops is not None else [tree]
    for start in starts:
        if start.is_file():
            yield start.relative_to(tree).as_posix()
            continue
        for root, dirs, names in os.walk(start):
            dirs[:] = sorted(d for d in dirs if d not in _SKIPPED)
            for name in names:
                if not name.endswith(".pyc"):
                    yield (Path(root) / name).relative_to(tree).as_posix()


def input_key(tree: Path) -> str:
    """A digest of every path and byte of the build's inputs in ``tree``."""
    digest = hashlib.sha256()
    for rel in sorted(_files(tree, INPUTS)):
        digest.update(rel.encode() + b"\0" + hashlib.sha256((tree / rel).read_bytes()).digest())
    return digest.hexdigest()


def _identities(tree: Path) -> dict[str, tuple[int, int, int]]:
    out = {}
    for rel in _files(tree):
        st = (tree / rel).stat()
        out[rel] = (st.st_ino, st.st_mtime_ns, st.st_size)
    return out


def _directory(command: list[str]) -> Path:
    for flag, value in zip(command, command[1:], strict=False):
        if flag == "--directory":
            return Path(value)
    return Path.cwd()


def _replay(entry: Path, tree: Path) -> int:
    manifest = json.loads((entry / "manifest.json").read_text(encoding="utf-8"))
    for rel in manifest["written"]:
        target = tree / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        staged = target.with_name(f".{target.name}.{os.getpid()}.stored")
        shutil.copyfile(entry / "files" / rel, staged)
        os.replace(staged, target)
    sys.stdout.buffer.write((entry / "stdout").read_bytes())
    sys.stderr.buffer.write((entry / "stderr").read_bytes())
    return 0


def _store(store: Path, key: str, tree: Path, written: list[str], out: bytes, err: bytes) -> None:
    store.mkdir(parents=True, exist_ok=True)
    staged = Path(tempfile.mkdtemp(prefix=".storing.", dir=store))
    for rel in written:
        (staged / "files" / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tree / rel, staged / "files" / rel)
    (staged / "stdout").write_bytes(out)
    (staged / "stderr").write_bytes(err)
    (staged / "manifest.json").write_text(json.dumps({"written": written}), encoding="utf-8")
    try:
        staged.rename(store / key)
    except OSError:  # another run stored the same inputs first: theirs is the same build
        shutil.rmtree(staged, ignore_errors=True)


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] != "--":
        raise SystemExit(USAGE)
    store, command = Path(argv[0]), argv[2:]
    tree = _directory(command)
    key = input_key(tree)
    if (store / key / "manifest.json").is_file():
        return _replay(store / key, tree)
    before = _identities(tree)
    run = subprocess.run(command, capture_output=True, check=False)
    sys.stdout.buffer.write(run.stdout)
    sys.stderr.buffer.write(run.stderr)
    if run.returncode != 0:
        return run.returncode
    after = _identities(tree)
    if before.keys() - after.keys():
        return 0
    written = sorted(rel for rel, identity in after.items() if before.get(rel) != identity)
    _store(store, key, tree, written, run.stdout, run.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
