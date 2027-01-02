"""``test_merge_pr.py``'s store of builds gives a tree what the real build would (#790).

The store (:mod:`merge_pr_build_store`) runs in front of the real ``uv run ... ecom-generate
build``. Here the real command is a small stand-in that does what the build does to a tree: it
reads ``src/``, writes the golden files under ``--out`` and a field map under ``src/``, prints
the field map's resolved path, and counts its runs, so each case reads whether the real command
ran.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

import merge_pr_build_store as build_store
import test_merge_pr
from synthetic_ecommerce_data import generate_cli

STORE_SCRIPT = Path(build_store.__file__)

#: The real command's stand-in: ``<it> run -q --locked --directory <tree> ecom-generate build
#: --out <out>``. It fails when ``src/input.txt`` says ``fail``, before writing anything.
_REAL = r"""
import sys
from pathlib import Path
words = sys.argv[1:]
tree = Path(words[words.index("--directory") + 1])
out = tree / words[words.index("--out") + 1]
with open(sys.argv[0] + ".runs", "a") as runs:
    runs.write("run\n")
text = (tree / "src" / "input.txt").read_text()
if "fail" in text:
    print("the build refuses this tree", file=sys.stderr)
    raise SystemExit(1)
out.mkdir(exist_ok=True)
(out / "flat.jsonl").write_text(text.upper())
(out / "stats.json").write_text('{"lines": %d}\n' % len(text))
field_map = tree / "src" / "field_map.yaml"
field_map.write_text("fields: " + text)
print(f"{out.name}  built")
print(f"{field_map.resolve()}  field map regenerated")
print("a warning", file=sys.stderr)
"""


def _tree(root: Path, name: str, text: str = "abc") -> Path:
    tree = root / name
    (tree / "src").mkdir(parents=True)
    (tree / "src" / "input.txt").write_text(text)
    (tree / "pyproject.toml").write_text("[project]\nname = 'x'\n")
    (tree / "uv.lock").write_text("version = 1\n")
    (tree / "golden-catalog").mkdir()
    (tree / "golden-catalog" / "flat.jsonl").write_text("stale\n")
    (tree / "golden-catalog" / "README").write_text("not the build's\n")
    return tree


def _real(root: Path) -> Path:
    real = root / "real.py"
    real.write_text(_REAL)
    return real


def _runs(real: Path) -> int:
    runs = Path(f"{real}.runs")
    return len(runs.read_text().splitlines()) if runs.exists() else 0


def _build(
    store: Path, real: Path, tree: Path, out: str = "golden-catalog", *, through_store: bool = True
) -> subprocess.CompletedProcess[bytes]:
    words = ["run", "-q", "--locked", "--directory", str(tree), "ecom-generate", "build"]
    command = [sys.executable, str(real), *words, "--out", out]
    if through_store:
        command = [sys.executable, "-I", str(STORE_SCRIPT), str(store), *command]
    return subprocess.run(command, capture_output=True, check=False)


def _contents(tree: Path) -> dict[str, bytes]:
    return {
        path.relative_to(tree).as_posix(): path.read_bytes()
        for path in sorted(tree.rglob("*"))
        if path.is_file()
    }


def test_a_hit_writes_the_same_files_and_output_as_a_real_run(tmp_path: Path) -> None:
    store, real = tmp_path / "store", _real(tmp_path)
    first = _build(store, real, _tree(tmp_path, "first"))
    assert first.returncode == 0, first.stderr
    assert _runs(real) == 1
    hit_tree, real_tree = _tree(tmp_path, "hit"), _tree(tmp_path, "real")
    hit = _build(store, real, hit_tree)
    assert _runs(real) == 1, "a tree with the same inputs ran the real build again"
    direct = _build(store, real, real_tree, through_store=False)
    assert _runs(real) == 2
    assert (hit.returncode, hit.stdout, hit.stderr) == (0, *(
        blob.replace(os.fsencode(real_tree.resolve()), os.fsencode(hit_tree.resolve()))
        for blob in (direct.stdout, direct.stderr)
    )), "the hit printed something other than what the real build prints in its tree"  # fmt: skip
    assert os.fsencode(hit_tree.resolve()) in hit.stdout, "the hit names another tree's path"
    assert _contents(hit_tree) == _contents(real_tree)
    assert _contents(hit_tree)["golden-catalog/flat.jsonl"] == b"ABC"


def test_a_changed_input_or_command_runs_the_real_build(tmp_path: Path) -> None:
    store, real = tmp_path / "store", _real(tmp_path)
    assert _build(store, real, _tree(tmp_path, "first")).returncode == 0
    changed = _tree(tmp_path, "changed", text="abd")
    assert _build(store, real, changed).returncode == 0
    assert _runs(real) == 2, "a tree whose src/ differs got another tree's build"
    assert (changed / "golden-catalog" / "flat.jsonl").read_text() == "ABD"
    lock = _tree(tmp_path, "lock")
    (lock / "uv.lock").write_text("version = 2\n")
    assert _build(store, real, lock).returncode == 0
    assert _runs(real) == 3, "a tree whose uv.lock differs got another tree's build"
    assert _build(store, real, _tree(tmp_path, "other-out"), out="elsewhere").returncode == 0
    assert _runs(real) == 4, "another --out got the build of the first"


def test_a_failed_build_is_not_stored_and_runs_the_real_build_again(tmp_path: Path) -> None:
    store, real = tmp_path / "store", _real(tmp_path)
    for n, name in enumerate(("one", "two"), start=1):
        tree = _tree(tmp_path, name, text="fail")
        failed = _build(store, real, tree)
        assert failed.returncode == 1
        assert b"the build refuses this tree" in failed.stderr
        assert _runs(real) == n, "a failed build was replayed"
        assert (tree / "golden-catalog" / "flat.jsonl").read_text() == "stale\n"
    assert not [p for p in store.iterdir() if not p.name.startswith(".")], "a red build was kept"


def test_the_key_leaves_out_the_trees_path_and_python_bytecode(tmp_path: Path) -> None:
    one, two = _tree(tmp_path, "one"), _tree(tmp_path, "two")
    (two / "src" / "__pycache__").mkdir()
    (two / "src" / "__pycache__" / "input.cpython-312.pyc").write_bytes(b"\0")
    words = ["run", "--directory", "<tree>", "ecom-generate", "build"]
    assert build_store.key(one, [*words[:2], str(one), *words[3:]]) == build_store.key(
        two, [*words[:2], str(two), *words[3:]]
    )
    shutil.rmtree(two / "src" / "__pycache__")
    (two / "src" / "new.py").write_text("")
    assert build_store.key(one, words) != build_store.key(two, words)


def test_a_tree_that_holds_its_own_field_map_is_a_hit_and_gets_the_build_s(tmp_path: Path) -> None:
    """A pushed type PR carries the field map its build wrote; the build writes it and reads it
    never, so it cannot change what the build makes. A hand edit of it is still overwritten."""
    (field_map,) = build_store.WRITTEN_ONLY
    store, real = tmp_path / "store", _real(tmp_path)
    real.write_text(_REAL.replace('tree / "src" / "field_map.yaml"', f"tree / {field_map!r}"))
    trees = [_tree(tmp_path, name) for name in ("first", "edited", "without")]
    for tree, text in zip(trees[:2], ("fields: old", "a hand edit"), strict=True):
        (tree / field_map).parent.mkdir(parents=True)
        (tree / field_map).write_text(text)
    with_map = trees[:2]
    assert with_map, "no tree holds a field map"
    for tree in with_map:
        assert _build(store, real, tree).returncode == 0
        assert (tree / field_map).read_text() == "fields: abc"
    assert _runs(real) == 1, "a tree that differs only in the field map ran the real build"
    words = ["run", "--directory", str(tmp_path), "ecom-generate", "build"]
    assert build_store.key(trees[2], words) != build_store.key(trees[0], words), (
        "a tree without the file has the key of one with it, and the real build writes none there"
    )


def test_the_written_only_file_is_the_field_map_the_build_writes_and_no_source_reads() -> None:
    repo = STORE_SCRIPT.parents[1]
    target = generate_cli.field_map_target()
    assert {target.relative_to(repo).as_posix()} == build_store.WRITTEN_ONLY
    assert target.is_file()
    readers = [
        path.relative_to(repo).as_posix()
        for path in sorted((repo / "src" / "synthetic_ecommerce_data").rglob("*.py"))
        if "FIELD_MAP_PATH" in path.read_text() or target.stem in path.read_text()
    ]
    assert readers == ["src/synthetic_ecommerce_data/generate_cli.py"], (
        "a module of the build names the field map: if the build reads it, its content is an input"
    )


def test_two_workers_that_need_one_build_make_it_once(tmp_path: Path) -> None:
    store, real = tmp_path / "store", _real(tmp_path)
    # The real build takes long enough that the second asks while the first is building.
    real.write_text("import time\ntime.sleep(1)\n" + _REAL)
    trees = [_tree(tmp_path, name) for name in ("one", "two")]
    with ThreadPoolExecutor(2) as pool:
        done = list(pool.map(lambda tree: _build(store, real, tree), trees))
    assert [d.returncode for d in done] == [0, 0], [d.stderr for d in done]
    assert _runs(real) == 1, "each worker ran the real build"
    assert trees, "no tree was built"
    for tree in trees:
        assert (tree / "golden-catalog" / "flat.jsonl").read_text() == "ABC"


def test_the_workers_of_a_run_share_one_store(
    tmp_path: Path, tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(tmp_path_factory, "getbasetemp", lambda: tmp_path / "popen-gw1")
    monkeypatch.setenv("PYTEST_XDIST_WORKER", "gw1")
    assert test_merge_pr._run_temp(tmp_path_factory) == tmp_path
    monkeypatch.delenv("PYTEST_XDIST_WORKER")
    assert test_merge_pr._run_temp(tmp_path_factory) == tmp_path / "popen-gw1"
