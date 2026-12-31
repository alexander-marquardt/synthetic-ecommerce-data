"""One stored result for the base side of a diff-only gate (#20576).

A gate that refuses only what the merge base lacked computes the base's set on
every run. That set is a function of the base tree and the judging code, so
:class:`BaseSets` keeps it under ``--base-set-cache DIR``, keyed by the merge
base's tree id, the bytes of the script and of each repository module it
imports, and the inputs the caller names. Without the option nothing is read
or written. A failed computation raises and is never stored; an entry that is
damaged, or that would not read back equal, is computed again.

What it cannot see: a module a script loads by path, not by an import
(``agent_hazards.py`` loads ``agent_hazards_docker.py`` so), is not in the key.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import hashlib
import json
import os
import sys
import tempfile
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, TypeVar

from git_at_merge_base import CouldNotJudge, git, holds

T = TypeVar("T")
#: What a file (path, source) imports: the repository's files, then the outside modules.
Followed = dict[tuple[str, str], tuple[list[str], set[str]]]
REPO_ROOT = Path(__file__).resolve().parent.parent
#: Where a gate's imports of repository modules resolve.
IMPORT_ROOTS = ("scripts", ".github/scripts", "packages/prism-engine/src")
#: Entries kept per script and set; the least recently used go first.
KEEP = 8


def add_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--base-set-cache",
        metavar="DIR",
        type=lambda text: Path(text) if text else None,
        help="keep the merge base's side in DIR and read it back (empty: off)",
    )


def _local(dotted: str) -> list[str]:
    """The repository files importing ``dotted`` runs: each package's __init__, then the module."""
    parts = dotted.split(".")
    found = []
    for top in IMPORT_ROOTS:
        for n in range(1, len(parts) + 1):
            stem = "/".join([top, *parts[:n]])
            found += [
                r
                for r in (f"{stem}.py", f"{stem}/__init__.py")
                if (REPO_ROOT / r).is_file()
            ]
    return found


def _imports(source: str, rel: str) -> set[str]:
    package = Path(rel).parent
    package_parts = next(
        (
            package.relative_to(top).parts
            for top in IMPORT_ROOTS
            if package.is_relative_to(top)
        ),
        (),
    )
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            up = (
                package_parts[: len(package_parts) - node.level + 1]
                if node.level
                else ()
            )
            stem = ".".join([*up, *([node.module] if node.module else [])])
            names |= {stem} | {f"{stem}.{alias.name}" for alias in node.names}
    return names - {""}


def code_digests(
    script: str,
    extra: Sequence[tuple[str, str]] = (),
    followed: Followed | None = None,
) -> dict[str, str]:
    """The sha256 of ``script`` and of each repository module it, or an ``extra``
    (path, source) such as the merge base's own copy, reaches by an import; a
    module from outside the repository gives its version. A caller that asks about many
    scripts of one unchanging tree hands each call the same ``followed``, so a file they
    share is searched once."""
    digests: dict[str, str] = {}
    memo: Followed = {} if followed is None else followed

    def follow(rel: str, source: str) -> list[str]:
        """The repository files ``source`` imports; an outside module is noted."""
        if (rel, source) not in memo:
            files: list[str] = []
            modules: set[str] = set()
            for name in _imports(source, rel):
                local = _local(name)
                files += local
                top = name.split(".")[0]
                if not local and top not in sys.stdlib_module_names:
                    modules.add(top)
            memo[rel, source] = (files, modules)
        found, outside = memo[rel, source]
        for top in outside:
            digests[f"module {top}"] = str(
                getattr(sys.modules.get(top), "__version__", None)
            )
        return found

    todo = [script, *(found for rel, text in extra for found in follow(rel, text))]
    while todo:
        rel = todo.pop()
        if rel in digests:
            continue
        data = (REPO_ROOT / rel).read_bytes()
        digests[rel] = hashlib.sha256(data).hexdigest()
        todo += follow(rel, data.decode("utf-8"))
    return digests


class BaseSets:
    """The stored base side of one script; ``BaseSets()`` stores nothing."""

    def __init__(self) -> None:
        self._folder: Path | None = None
        self._key: list[Any] = []

    @classmethod
    def at(
        cls,
        folder: Path | None,
        root: Path,
        rev: str,
        script: str,
        base_copies: Sequence[str] = (),
    ) -> BaseSets:
        """The sets of ``script`` at ``rev`` kept under ``folder``. ``base_copies``
        are the files of ``rev`` the gate also runs, whose imports count too."""
        sets = cls()
        if folder is None:
            return sets
        try:
            tree = git(root, "rev-parse", "--verify", f"{rev}^{{tree}}")
            extra = [
                (rel, git(root, "show", f"{rev}:{rel}").decode("utf-8"))
                for rel in base_copies
                if holds(root, rev, rel)
            ]
            code = code_digests(script, extra)
        except (CouldNotJudge, OSError, SyntaxError, ValueError):
            return sets  # no key can be made: compute, as without the option
        sets._key = [sys.version, tree.decode().strip(), code]
        sets._folder = folder / Path(script).stem
        return sets

    def get(
        self,
        name: str,
        compute: Callable[[], T],
        *,
        inputs: Any = None,
        encode: Callable[[T], Any] = lambda v: v,
        decode: Callable[[Any], T] = lambda v: v,
    ) -> T:
        if self._folder is None:
            return compute()
        key = hashlib.sha256(
            json.dumps([name, self._key, inputs], sort_keys=True).encode()
        ).hexdigest()
        path = self._folder / name / f"{key}.json"
        with contextlib.suppress(Exception):  # absent or damaged: computed again
            digest, body = path.read_text(encoding="utf-8").split("\n", 1)
            if digest == hashlib.sha256(body.encode()).hexdigest():
                value = decode(json.loads(body))
                with contextlib.suppress(OSError):
                    os.utime(path)
                return value
        value = compute()
        # A set that cannot be stored is only slower.
        with contextlib.suppress(Exception):
            body = json.dumps(encode(value))
            if decode(json.loads(body)) == value:
                self._store(path, body)
        return value

    @staticmethod
    def _store(path: Path, body: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            out.write(hashlib.sha256(body.encode()).hexdigest() + "\n" + body)
        Path(tmp).replace(path)
        for old in sorted(
            path.parent.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True
        )[KEEP:]:
            old.unlink(missing_ok=True)
