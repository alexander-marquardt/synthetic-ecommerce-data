"""The industrial half of a load release: older rows drawn by this checkout (gen#1575)."""

from __future__ import annotations

import json
import shutil
import subprocess
import tarfile
from pathlib import Path

import pytest

from synthetic_ecommerce_data import load_release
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
        files = [(m.name, tar.extractfile(m).read()) for m in tar]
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
    good = pin._asdict()
    bad = [good | {"commit": pin.commit[:12]}, good | {"lines": "39000"}, good | {"seed": None},
           {"commit": pin.commit}]  # fmt: skip
    for held in bad:
        path = tmp_path / "pin.json"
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
