"""The merge gate keeps a dependency review table rendered on an older base off main (#1268).

The table says whether a dependency is imported, so a main change can make an open PR's committed
table stale without sharing a file with it: a first import does. A call-site count that only moves
does not (#1434). agentops' optimistic merge gate sends back once a PR that changes a render its
repo lists in ``.github/whole-tree-renders.json`` when main changed a ``.py`` file,
``pyproject.toml`` or ``uv.lock`` since that PR's CI ran (agentops#3189, the 2026-12-02 ruling);
main is merged in and the ``dependency-review`` check runs on the tree that lands. These tests hold
this repository's half: the list names the table, and each change that makes the table stale is one
the gate's rule reads. Docs: docs/internals/dependency-review.md.
"""

from __future__ import annotations

import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RENDERS = ROOT / ".github" / "whole-tree-renders.json"
SCRIPT = ROOT / ".github" / "dependency-review" / "scripts" / "dependency_review.py"
TABLE = "docs/internals/appendix/dependency-review-table.md"
#: What agentops' gate counts as an input of a whole-tree render (``RENDER_INPUT`` of its
#: ``coordinator/ghshim/overlap.py``): a main change to one sends back a PR that changes a listed
#: render.
GATE_INPUTS = re.compile(r"(^|/)(pyproject\.toml|uv\.lock)$|\.py$")


def _review(root: Path, mode: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), mode],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )


def test_the_list_names_the_table_in_the_form_the_gate_reads() -> None:
    assert RENDERS.is_file(), f"{RENDERS.relative_to(ROOT)} is absent: the gate sends nothing back"
    globs = json.loads(RENDERS.read_text(encoding="utf-8"))["paths"]
    assert isinstance(globs, list) and globs, "the gate refuses every PR on a list it cannot read"
    assert all(isinstance(glob, str) and glob for glob in globs), globs
    assert any(fnmatch.fnmatchcase(TABLE, glob) for glob in globs), globs
    for glob in globs:
        assert any(ROOT.glob(glob)), f"{glob} names no file, so the gate's rule never fires on it"


def _plant(root: Path, files: dict[str, str]) -> None:
    """A tree that declares pytest and pyyaml, holds ``files`` and has its table written."""
    (root / "pyproject.toml").write_text(
        '[project]\nname = "planted"\nversion = "0"\ndependencies = ["pytest", "pyyaml"]\n',
        encoding="utf-8",
    )
    for directory in ("tests", "scripts"):
        (root / directory).mkdir()
    for path, source in files.items():
        (root / path).write_text(source, encoding="utf-8")
    assert _review(root, "--write").returncode == 0
    assert _review(root, "--check").returncode == 0


NEW_IMPORTS = pytest.mark.parametrize(
    "path, source",
    [
        ("tests/test_retail_card_holder_1114.py", "import pytest\n"),  # #1260 behind #1263
        ("scripts/new_yaml_tool.py", "import yaml\n"),  # a script importing pyyaml
    ],
)


@NEW_IMPORTS
def test_a_first_import_makes_the_table_stale_and_is_one_the_gate_reads(
    tmp_path: Path, path: str, source: str
) -> None:
    _plant(tmp_path, {})
    (tmp_path / path).write_text(source, encoding="utf-8")
    done = _review(tmp_path, "--check")
    assert done.returncode == 1, done.stdout + done.stderr
    assert f"{TABLE} is stale" in done.stdout
    assert GATE_INPUTS.search(path), f"{path} moves the table, but the gate's rule does not read it"


@NEW_IMPORTS
def test_one_more_import_of_an_imported_dependency_leaves_the_table_current(
    tmp_path: Path, path: str, source: str
) -> None:
    _plant(tmp_path, {"tests/test_a.py": "import pytest\n", "scripts/a.py": "import yaml\n"})
    (tmp_path / path).write_text(source, encoding="utf-8")
    done = _review(tmp_path, "--check")
    assert done.returncode == 0, done.stdout + done.stderr
