"""tests/merge_pr_build_store.py hands test_merge_pr.py's worlds a stored build only when it is the
build they would have made (#790).

The command stood in for here is a small Python script that plays ``ecom-generate build``: it
reads ``src/``, writes the golden files and the field map, prints a line to each stream, and
counts its runs in a file outside the tree. Each case below compares the tree a stored run leaves
with the tree a real run leaves.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

import merge_pr_build_store as store

#: The stand-in build: what it writes depends on every byte of ``src/``, as the real build's does.
_BUILD = r"""
import hashlib, os, pathlib, sys
tree = pathlib.Path(sys.argv[sys.argv.index("--directory") + 1])
with open(os.environ["RUNS"], "a") as runs:
    runs.write("run\n")
if (tree / "src" / "refuse").exists():
    print("the build refuses this tree", file=sys.stderr)
    raise SystemExit(3)
digest = hashlib.sha256()
for path in sorted((tree / "src").rglob("*")):
    if path.is_file():
        digest.update(path.read_bytes())
out = tree / "golden-catalog"
out.mkdir(exist_ok=True)
for name in ("flat.jsonl", "stats.json"):
    staged = tree / f".{name}.building"
    staged.write_text(f"{name} {digest.hexdigest()}\n")
    os.replace(staged, out / name)
field_map = tree / "src" / "field_map.yaml"
staged = field_map.with_name("field_map.yaml.tmp")
staged.write_text(f"map {digest.hexdigest()}\n")
os.replace(staged, field_map)
print("built")
print("a warning", file=sys.stderr)
"""


def _tree(root: Path, source: str = "x = 1\n") -> Path:
    tree = root
    (tree / "src").mkdir(parents=True)
    (tree / "src" / "gen.py").write_text(source)
    (tree / "src" / "field_map.yaml").write_text("map stale\n")
    (tree / "golden-catalog").mkdir()
    (tree / "golden-catalog" / "flat.jsonl").write_text("stale\n")
    (tree / "golden-catalog" / "stats.json").write_text("stale\n")
    (tree / "golden-catalog" / "notes.txt").write_text("not the build's\n")
    (tree / "pyproject.toml").write_text("[project]\nname = 'x'\n")
    (tree / "uv.lock").write_text("version = 1\n")
    (tree / "README.md").write_text("readme\n")
    return tree


def _run(store_dir: Path, tree: Path, runs: Path) -> subprocess.CompletedProcess[str]:
    script = tree.parent / f"{tree.name}-build.py"
    script.write_text(_BUILD)
    command = [sys.executable, str(script), "--directory", str(tree)]
    return subprocess.run(
        [sys.executable, "-I", store.__file__, str(store_dir), "--", *command],
        capture_output=True,
        text=True,
        env={**os.environ, "RUNS": str(runs)},
        check=False,
    )


def _snapshot(tree: Path) -> dict[str, bytes]:
    return {
        path.relative_to(tree).as_posix(): path.read_bytes()
        for path in sorted(tree.rglob("*"))
        if path.is_file()
    }


def _runs(runs: Path) -> int:
    return len(runs.read_text().splitlines()) if runs.exists() else 0


def test_a_second_tree_with_the_same_inputs_gets_the_real_runs_files_and_output(
    tmp_path: Path,
) -> None:
    stored, runs = tmp_path / "store", tmp_path / "runs"
    real = _run(stored, _tree(tmp_path / "one"), runs)
    assert real.returncode == 0, real.stderr
    assert _runs(runs) == 1
    replayed = _run(stored, _tree(tmp_path / "two"), runs)
    assert replayed.returncode == 0, replayed.stderr
    assert _runs(runs) == 1, "the second tree ran the build again"
    assert (replayed.stdout, replayed.stderr) == (real.stdout, real.stderr)
    assert _snapshot(tmp_path / "two") == _snapshot(tmp_path / "one")
    assert (tmp_path / "two" / "golden-catalog" / "notes.txt").read_text() == "not the build's\n"


def test_a_tree_whose_inputs_differ_runs_the_real_build(tmp_path: Path) -> None:
    stored, runs = tmp_path / "store", tmp_path / "runs"
    assert _run(stored, _tree(tmp_path / "one"), runs).returncode == 0
    changes = {
        "src": lambda tree: (tree / "src" / "gen.py").write_text("x = 2\n"),
        "added-src": lambda tree: (tree / "src" / "new.py").write_text("y = 1\n"),
        "field-map": lambda tree: (tree / "src" / "field_map.yaml").write_text("map hand-edit\n"),
        "pyproject": lambda tree: (tree / "pyproject.toml").write_text("[project]\nname = 'y'\n"),
        "lock": lambda tree: (tree / "uv.lock").write_text("version = 2\n"),
    }
    for n, (name, change) in enumerate(changes.items(), start=2):
        tree = _tree(tmp_path / name)
        change(tree)
        assert _run(stored, tree, runs).returncode == 0
        assert _runs(runs) == n, f"a change to {name} was answered from the store"


def test_what_the_build_does_not_read_shares_the_stored_build(tmp_path: Path) -> None:
    stored, runs = tmp_path / "store", tmp_path / "runs"
    assert _run(stored, _tree(tmp_path / "one"), runs).returncode == 0
    tree = _tree(tmp_path / "two")
    (tree / "README.md").write_text("main moved on\n")
    (tree / "golden-catalog" / "flat.jsonl").write_text("<<<<<<< conflicted\n")
    (tree / "src" / "__pycache__").mkdir()
    (tree / "src" / "__pycache__" / "gen.cpython.pyc").write_bytes(b"\0")
    assert _run(stored, tree, runs).returncode == 0
    assert _runs(runs) == 1
    assert (tree / "golden-catalog" / "flat.jsonl").read_text() == (
        tmp_path / "one" / "golden-catalog" / "flat.jsonl"
    ).read_text()


def test_a_failed_build_is_never_stored(tmp_path: Path) -> None:
    stored, runs = tmp_path / "store", tmp_path / "runs"
    for n, name in enumerate(("one", "two"), start=1):
        tree = _tree(tmp_path / name)
        (tree / "src" / "refuse").write_text("")
        failed = _run(stored, tree, runs)
        assert failed.returncode == 3
        assert "the build refuses this tree" in failed.stderr
        assert (tree / "golden-catalog" / "flat.jsonl").read_text() == "stale\n"
        assert _runs(runs) == n, "a failed build was answered from the store"


@pytest.mark.parametrize("argv", [[], ["store"], ["store", "uv", "run"], ["store", "--"]])
def test_a_call_without_the_store_and_a_command_is_refused(argv: list[str]) -> None:
    with pytest.raises(SystemExit, match="usage"):
        store.main(argv)
