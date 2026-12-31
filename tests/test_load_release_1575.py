"""The industrial half of a load release: older rows drawn by this checkout (gen#1575)."""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

from synthetic_ecommerce_data import load_publish, load_release
from synthetic_ecommerce_data.core import bundle

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "golden-catalog"
FILES = ("nested.jsonl", "flat.jsonl", "images.jsonl", "authored_names.json")


def _older_rows(tmp_path: Path, parents: int = 5) -> tuple[Path, list[dict]]:
    """The first golden products, their recorded sha256s those of an older drawing code."""
    rows = tmp_path / "rows"
    rows.mkdir()
    for name in FILES:
        shutil.copy(GOLDEN / name, rows / name)
    nested = (GOLDEN / "nested.jsonl").read_text("utf-8").splitlines()[:parents]
    held = {v["image_id"] for line in nested for v in json.loads(line)["variants"]}
    manifest = [
        json.loads(line) | {"sha256": "0" * 64}
        for line in (GOLDEN / "images.jsonl").read_text("utf-8").splitlines()
        if json.loads(line)["image_id"] in held
    ]
    (rows / "nested.jsonl").write_text("\n".join(nested) + "\n", "utf-8")
    _write_manifest(rows, manifest)
    return rows, manifest


def _write_manifest(rows: Path, manifest: list[dict]) -> None:
    text = "".join(json.dumps(row) + "\n" for row in manifest)
    (rows / "images.jsonl").write_text(text, "utf-8")


def test_rows_an_older_commit_recorded_are_drawn_by_this_one(tmp_path) -> None:
    rows, manifest = _older_rows(tmp_path)
    with pytest.raises(bundle.BundleMismatchError):
        bundle.rebuild(rows)  # the catalog's own check still refuses them
    refused = ""
    try:
        digest, count = load_release.draw(rows, tmp_path / "industrial.tar.gz")
    except bundle.BundleMismatchError as exc:
        refused = str(exc)
    assert refused == ""
    with tarfile.open(tmp_path / "industrial.tar.gz") as tar:
        files = []
        members = tar.getmembers()
        assert members, "the draw archives one drawing per manifest row"
        for member in members:
            handle = tar.extractfile(member)
            assert handle is not None, member.name
            files.append((member.name, handle.read()))
    assert {name for name, _ in files} == {f"industrial/{row['path']}" for row in manifest}
    assert (digest, count) == (bundle.files_digest(files), len(manifest))
    sidecar = (tmp_path / "industrial.tar.gz.content-sha256").read_text("utf-8")
    assert sidecar == f"{digest}  {count}\n"


@pytest.mark.parametrize("fault", ["row without a SKU", "SKU without a row"])
def test_a_drawn_set_that_is_not_the_recorded_one_is_refused(tmp_path, fault) -> None:
    rows, manifest = _older_rows(tmp_path)
    extra = manifest[0] | {"image_id": "x/y/z", "path": "x/y/z.svg"}
    _write_manifest(rows, [*manifest, extra] if fault == "row without a SKU" else manifest[1:])
    with pytest.raises(bundle.BundleMismatchError, match="x/y/z|not in images.jsonl"):
        load_release.draw(rows, tmp_path / "industrial.tar.gz")
    assert not (tmp_path / "industrial.tar.gz").exists()


def test_the_pin_names_a_full_commit_lines_and_seed(tmp_path) -> None:
    pin = load_release.industrial_rows()
    assert len(pin.commit) == 40 and pin.lines > 0
    path = tmp_path / "pin.json"
    path.write_text(json.dumps(pin._asdict() | {"lines": 1}), "utf-8")
    assert load_release.industrial_rows(path).lines == 1
    good = pin._asdict()
    bad = [good | {"commit": pin.commit[:12]}, good | {"lines": "39000"}, good | {"seed": None},
           good | {"lines": 0},
           {"commit": pin.commit}]  # fmt: skip
    for held in bad:
        path.write_text(json.dumps(held), "utf-8")
        with pytest.raises(ValueError, match="pin.json"):
            load_release.industrial_rows(path)


def _git(cwd: Path, *args: str) -> str:
    config = ("user.name=t", "user.email=t@example.com", "core.hooksPath=/dev/null")
    flags = [word for value in config for word in ("-c", value)]
    return subprocess.check_output(["git", *flags, *args], cwd=cwd, text=True).strip()


def test_the_rows_are_built_at_the_pinned_commit_and_no_worktree_is_left(
    tmp_path, monkeypatch
) -> None:
    repo, bin_dir = tmp_path / "repo", tmp_path / "bin"
    repo.mkdir()
    bin_dir.mkdir()
    _git(repo, "init", "-q")
    for text in ("old", "new"):
        (repo / "code").write_text(text, "utf-8")
        _git(repo, "add", "code")
        _git(repo, "commit", "-q", "-m", text)
    old = _git(repo, "rev-parse", "HEAD~1")
    uv = bin_dir / "uv"  # records the code it ran beside, and its arguments
    uv.write_text(
        "#!/usr/bin/env bash\nargs=$*\n"
        'while [ $# -gt 0 ]; do if [ "$1" = --out ]; then out=$2; fi; shift; done\n'
        'mkdir -p "$out"; cat code > "$out/code"; echo "$args" > "$out/args"\n',
        "utf-8",
    )
    uv.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir), prepend=":")
    monkeypatch.setattr(load_release, "ROOT", repo)
    work = tmp_path / "work"
    work.mkdir()
    pin = load_release.IndustrialRows(old, 70, 9)
    for _ in range(2):  # a rerun on the same --work builds again
        rows = load_release.build_rows(pin, work)
        assert (rows / "code").read_text("utf-8") == "old"
        ran = (rows / "args").read_text("utf-8")
        assert ran == f"run --locked ecom-generate build --lines 70 --seed 9 --out {rows}\n"
        assert not (work / "rows-source").exists()
        assert len(_git(repo, "worktree", "list").splitlines()) == 1


def test_a_directory_an_interrupted_run_left_is_dropped(tmp_path, monkeypatch) -> None:
    repo, left = tmp_path / "repo", tmp_path / "rows-source"
    for directory in (repo, left):
        directory.mkdir()
    (left / "half").write_text("x", "utf-8")
    _git(repo, "init", "-q")
    monkeypatch.setattr(load_release, "ROOT", repo)
    load_release._drop_worktree(left)  # a directory git does not list as a worktree
    assert not left.exists()
    monkeypatch.setattr(load_release, "ROOT", tmp_path / "no-repository")
    with pytest.raises(subprocess.CalledProcessError):
        load_release._drop_worktree(left)


@pytest.mark.parametrize("step", ["worktree", "build"])
def test_a_step_that_fails_stops_the_build(tmp_path, monkeypatch, step) -> None:
    """Each command's own failure is the one raised, not a later step's."""
    asked: list[tuple[str, bool]] = []

    def run(argv, check=False, **_kwargs) -> None:
        name = "build" if argv[0] == "uv" else argv[4]  # git -C <root> worktree add|prune
        asked.append((name, check))
        if name == {"worktree": "add", "build": "build"}[step] and check:
            raise subprocess.CalledProcessError(7, argv)

    monkeypatch.setattr(load_release.subprocess, "run", run)
    failed = False
    try:
        load_release.build_rows(load_release.IndustrialRows("0" * 40, 1, 1), tmp_path)
    except subprocess.CalledProcessError:
        failed = True
    assert failed, asked


def test_the_command_exits_0_with_the_archive_and_1_with_the_reason(
    tmp_path, monkeypatch, capsys
) -> None:
    assert (load_release.ROOT / "golden-catalog").is_dir()
    rows, manifest = _older_rows(tmp_path)
    monkeypatch.setattr(load_release, "build_rows", lambda pin, work: rows)
    archive = tmp_path / "industrial.tar.gz"
    argv = ["--work", str(tmp_path / "new" / "work"), "--archive", str(archive)]
    for _ in range(2):  # --work is made with its parents, and may be there already
        code, failure = None, ""
        try:
            code = load_release.main(argv)
        except OSError as exc:
            failure = str(exc)
        assert (code, failure) == (0, "")
    assert f"{len(manifest)} files, content digest" in capsys.readouterr().out

    _write_manifest(rows, manifest[1:])
    assert load_release.main(argv) == 1
    assert "industrial half REFUSED" in capsys.readouterr().err

    def not_built(pin, work) -> Path:
        raise subprocess.CalledProcessError(7, ["uv"])

    monkeypatch.setattr(load_release, "build_rows", not_built)
    assert load_release.main(argv) == 1
    assert "NOT BUILT" in capsys.readouterr().err


@pytest.mark.parametrize("missing", ["--work", "--archive"])
def test_the_command_needs_both_paths(tmp_path, monkeypatch, capsys, missing) -> None:
    monkeypatch.setattr(load_release, "build_rows", lambda pin, work: tmp_path)
    monkeypatch.setattr(load_release, "draw", lambda rows, archive: ("0" * 64, 0))
    argv = [w for f in ("--work", "--archive") if f != missing for w in (f, str(tmp_path / f[2:]))]
    refused = ""
    try:
        load_release.main(argv)
    except SystemExit:
        refused = capsys.readouterr().err
    except (AttributeError, TypeError) as exc:
        refused = repr(exc)
    assert f"the following arguments are required: {missing}" in refused


def _assets(directory: Path) -> Path:
    """The three assets of a load release, small, each with the sidecar its build writes."""
    directory.mkdir()
    flat = b'{"sku": "a"}\n{"sku": "b"}\n'
    (directory / "flat.jsonl.gz").write_bytes(gzip.compress(flat))
    held = {"flat.jsonl.gz": f"{hashlib.sha256(flat).hexdigest()}  2\n"}
    for half in ("retail", "industrial"):
        files = [(f"{half}/{name}.svg", f"<svg>{name}</svg>".encode()) for name in "abc"]
        bundle.write_archive(files, directory / f"{half}.tar.gz")
        held[f"{half}.tar.gz"] = f"{bundle.files_digest(files)}  3\n"
    for name, text in held.items():
        (directory / f"{name}.content-sha256").write_text(text, "utf-8")
    return directory


@pytest.mark.parametrize("name", ["flat.jsonl.gz", "retail.tar.gz", "industrial.tar.gz"])
def test_an_asset_that_is_not_its_sidecars_is_named(tmp_path, name) -> None:
    out = _assets(tmp_path / "out")
    assert load_publish.problems(out) == []
    sidecar = out / f"{name}.content-sha256"
    sidecar.write_text(f"{'0' * 64}  2\n", "utf-8")
    assert [line.split(":")[0] for line in load_publish.problems(out)] == [name]
    sidecar.unlink()
    assert [line.split(":")[0] for line in load_publish.problems(out)] == [name]
