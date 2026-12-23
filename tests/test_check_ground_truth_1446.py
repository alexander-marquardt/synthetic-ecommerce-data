"""The check that ground-truth rows describe a loaded catalogue (gen#1446).

Each test plants one disagreement between the published SKUs and the rows, and reads what
``scripts/check_ground_truth.py`` prints and returns.
"""

from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_ground_truth as check  # noqa: E402

PUBLISHED = [("A-1", "A"), ("A-2", "A"), ("B-1", "B")]


def _write(path: Path, identities: list[tuple[str, str]]) -> Path:
    text = "".join(
        json.dumps({"sku": sku, "product_id": product, "changes": []}) + "\n"
        for sku, product in identities
    )
    if path.suffix == ".gz":
        path.write_bytes(gzip.compress(text.encode()))
    else:
        path.write_text(text, encoding="utf-8")
    return path


def _run(tmp_path: Path, published: list, *parts: list) -> int:
    catalogue = _write(tmp_path / "published.jsonl", published)
    files = [_write(tmp_path / f"part{i}.jsonl.gz", part) for i, part in enumerate(parts)]
    return check.main(["--published", str(catalogue), *map(str, files)])


def test_the_rows_of_both_parts_together_cover_the_catalogue(tmp_path, capsys) -> None:
    assert _run(tmp_path, PUBLISHED, PUBLISHED[2:], PUBLISHED[:2]) == 0
    assert capsys.readouterr().out == "ground truth: 3 published SKUs, 3 rows\n"


@pytest.mark.parametrize(
    ("published", "rows", "line"),
    [
        (PUBLISHED, PUBLISHED[:2], "missing a row: 1 (B-1)"),
        (PUBLISHED, [*PUBLISHED, ("C-1", "C")], "not published: 1 (C-1)"),
        (PUBLISHED, [*PUBLISHED[:2], ("B-1", "A")], "wrong product id: 1 (B-1)"),
        (PUBLISHED, [*PUBLISHED, PUBLISHED[0]], "more than one row: 1 (A-1)"),
        ([*PUBLISHED, PUBLISHED[1]], PUBLISHED, "published twice: 1 (A-2)"),
    ],
    ids=["missing", "extra", "wrong-product-id", "two-rows", "published-twice"],
)
def test_a_planted_disagreement_is_reported(tmp_path, capsys, published, rows, line) -> None:
    assert _run(tmp_path, published, rows) == 1
    assert capsys.readouterr().out.splitlines()[1:] == [f"  {line}"]


def test_a_long_list_is_counted_in_full_and_cut_when_printed(tmp_path, capsys) -> None:
    many = [(f"S-{n:02}", "S") for n in range(check.SHOWN + 1)]
    assert _run(tmp_path, PUBLISHED, [*PUBLISHED, *many]) == 1
    assert "not published: 11 (S-00, " in (out := capsys.readouterr().out)
    assert "S-09, ...)" in out and "S-10" not in out


def test_an_empty_export_is_not_a_pass(tmp_path, capsys) -> None:
    assert _run(tmp_path, [], []) == 1
    assert "holds no SKU, so nothing was checked" in capsys.readouterr().out


def test_help_says_what_is_checked_and_that_the_export_is_required(capsys) -> None:
    with pytest.raises(SystemExit):
        check.main(["--help"])
    out = " ".join(capsys.readouterr().out.split())
    assert "Check that ground-truth rows describe a published catalogue" in out
    assert "Exit 0" not in out and "[--published" not in out
