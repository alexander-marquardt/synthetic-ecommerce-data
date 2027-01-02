"""One store a pytest run of ``ecom-generate build`` runs, for ``test_merge_pr.py``'s uv (#790).

Every ``test_merge_pr.py`` world runs ``scripts/merge_pr.sh``, which rebuilds the generated files
on the merged tree with a real ``uv run --directory <tree> ecom-generate build --out
golden-catalog``: about 18 s of a 25 s case, and most worlds build the same inputs. The build
reads only ``src/``, ``pyproject.toml`` and ``uv.lock`` of the tree (an ``strace`` of a build
opens no other file of it), so a build is keyed by their content and by the command's other
words. The first world with a key runs the real build; a later one gets what it wrote and
printed, byte for byte. A key never seen, or a build that failed, runs the real command.

The xdist workers of a run share the store: a world that asks for a key another worker is building
waits for that build, under a lock the kernel frees when its holder dies. The field map under
``src/`` is written by the build and never read (the same ``strace``), so it is in the key by its
path alone: a tree that holds its own build's field map, as a pushed type PR does, is a hit.

    python3 merge_pr_build_store.py <store> <real uv> <uv's words ...>

What a build wrote is every file under the tree, but ``.git``, ``.venv`` and ``__pycache__``,
whose modification time is at or after a marker touched just before it ran: the golden files
and the field map. The build prints the field map's path, so the tree's path in its output is
stored as a placeholder and a hit prints its own tree's there. A run whose files name the tree's
path is not stored.
"""

from __future__ import annotations

import fcntl
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Sequence
from pathlib import Path

#: What ``ecom-generate build`` reads of the tree it runs in.
INPUTS = ("src", "pyproject.toml", "uv.lock")

#: What the build writes under :data:`INPUTS` and never reads (``generate_cli.field_map_target``).
#: It writes it only where its directory is.
WRITTEN_ONLY = frozenset(
    {"src/prism_synthetic_industrial/data/field_weights/synthetic_industrial_flat.yaml"}
)

#: Never part of what a build wrote: git's, uv's and Python's own.
NOT_OUTPUT = frozenset({".git", ".venv", "__pycache__"})

#: The tree's path in a stored output, resolved and as given, put back as the new tree's on a hit.
_REAL, _GIVEN = b"\0tree-resolved\0", b"\0tree-given\0"


def directory_of(words: Sequence[str]) -> Path:
    """The ``--directory`` uv was given, or the working directory."""
    for i, word in enumerate(words[:-1]):
        if word == "--directory":
            return Path(words[i + 1])
    return Path.cwd()


def _files(root: Path, skip: frozenset[str] = frozenset({"__pycache__"})) -> Iterator[Path]:
    for path in sorted(root.rglob("*")) if root.is_dir() else [root]:
        if path.is_file() and not skip.intersection(path.relative_to(root.parent).parts):
            yield path


def key(tree: Path, words: Sequence[str]) -> str:
    """The digest of the command's words (``--directory``'s value left out) and of each input
    file's path and content (its path alone for :data:`WRITTEN_ONLY`)."""
    digest = hashlib.sha256()
    after_directory = False
    for word in words:
        digest.update(b"<tree>" if after_directory else word.encode())
        digest.update(b"\0")
        after_directory = word == "--directory"
    for name in INPUTS:
        for path in _files(tree / name):
            relative = path.relative_to(tree).as_posix()
            digest.update(relative.encode() + b"\0")
            if relative in WRITTEN_ONLY:  # its path only: a tree without it gets none written
                continue
            digest.update(hashlib.sha256(path.read_bytes()).digest())
        digest.update(b"\1")
    return digest.hexdigest()


def _written(tree: Path, since: int) -> list[Path]:
    """Each file under ``tree`` modified at or after ``since`` (ns), outside :data:`NOT_OUTPUT`."""
    found = []
    for top, dirs, names in os.walk(tree):
        dirs[:] = sorted(d for d in dirs if d not in NOT_OUTPUT)
        for name in sorted(names):
            path = Path(top) / name
            if path.lstat().st_mtime_ns >= since:
                found.append(path)
    return found


def _paths_of(tree: Path) -> list[tuple[bytes, bytes]]:
    """The tree's path, resolved and as given, each with its placeholder, the longer first
    (``/private/var/x`` holds ``/var/x``); one pair when the two are the same."""
    real, given = os.fsencode(tree.resolve()), os.fsencode(tree.absolute())
    pairs = [(real, _REAL)] + ([(given, _GIVEN)] if given != real else [])
    return sorted(pairs, key=lambda pair: len(pair[0]), reverse=True)


def _swap(blob: bytes, pairs: list[tuple[bytes, bytes]]) -> bytes:
    for old, new in pairs:
        blob = blob.replace(old, new)
    return blob


def _store(entry: Path, tree: Path, wrote: list[Path], out: bytes, err: bytes) -> bool:
    """Keep one green run at ``entry``; ``False`` when a file it wrote names the tree, and
    nothing is kept."""
    paths = _paths_of(tree)
    staging = Path(tempfile.mkdtemp(prefix=f".{entry.name}.", dir=entry.parent))
    for path in wrote:
        body = path.read_bytes()
        if any(p in body for p, _ in paths):
            shutil.rmtree(staging)
            return False
        copy = staging / "files" / path.relative_to(tree)
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(body)
    (staging / "stdout").write_bytes(_swap(out, paths))
    (staging / "stderr").write_bytes(_swap(err, paths))
    try:
        staging.rename(entry)
    except OSError:  # another run of the same key got there first; both are the same build
        shutil.rmtree(staging)
    return True


def _replay(entry: Path, tree: Path) -> int:
    """Write what the stored build wrote into ``tree``, each file renamed into place as the
    build does, and print what it printed."""
    files = entry / "files"
    for path in _files(files, frozenset()):
        target = tree / path.relative_to(files)
        target.parent.mkdir(parents=True, exist_ok=True)
        staged = target.with_name(f".{target.name}.{os.getpid()}.replay")
        shutil.copyfile(path, staged)
        os.replace(staged, target)
    back = [(placeholder, path) for path, placeholder in _paths_of(tree)]
    if len(back) == 1:  # stored from a tree whose two paths differed: both are this one's
        back.append((_GIVEN, back[0][1]))
    sys.stdout.buffer.write(_swap((entry / "stdout").read_bytes(), back))
    sys.stderr.buffer.write(_swap((entry / "stderr").read_bytes(), back))
    return 0


def run(store: Path, real: Sequence[str]) -> int:
    """Run ``real`` (the real uv and its words) or replay its stored build; its exit code."""
    tree = directory_of(real)
    store.mkdir(parents=True, exist_ok=True)
    entry = store / key(tree, real[1:])
    with (store / f".{entry.name}.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not entry.is_dir():
            return _run_real(store, entry, tree, real)
    return _replay(entry, tree)


def _run_real(store: Path, entry: Path, tree: Path, real: Sequence[str]) -> int:
    """Run ``real`` and, when it is green, keep what it wrote at ``entry``."""
    marker = store / f".marker.{os.getpid()}"
    marker.write_bytes(b"")
    since = marker.stat().st_mtime_ns
    try:
        done = subprocess.run(list(real), capture_output=True, check=False)
    finally:
        marker.unlink()
    if done.returncode == 0:
        _store(entry, tree, _written(tree, since), done.stdout, done.stderr)
    sys.stdout.buffer.write(done.stdout)
    sys.stderr.buffer.write(done.stderr)
    return done.returncode


if __name__ == "__main__":
    raise SystemExit(run(Path(sys.argv[1]), sys.argv[2:]))
