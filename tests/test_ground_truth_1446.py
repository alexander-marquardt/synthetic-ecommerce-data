"""A build says what each SKU really is and what was done to its published record (gen#1446)."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from synthetic_ecommerce_data import generate_cli as cli
from synthetic_ecommerce_data.core import ground_truth
from synthetic_ecommerce_data.core.model import (
    Catalog,
    ProductLine,
    Sku,
    keyword_attribute,
    length_attribute,
)

#: Not the default seed, so the build writes no field map into the source tree.
SEED = "7"

MATERIAL = keyword_attribute("Material", "Brass")
FINISH = keyword_attribute("Finish", "Plain")
LENGTH = length_attribute("Overall Length", '2"')
WIDTH = length_attribute("Width", '1/2"')


def _catalog(sku: Sku) -> Catalog:
    line = ProductLine(
        product_id="P1",
        type_key="probe",
        title="Probe",
        brand="B",
        series="S1",
        category=("Tools", "Probes"),
        attributes=(FINISH,),
        children=(sku,),
    )
    return Catalog(lines=(line,))


def _sku() -> Sku:
    """Made of brass and 2" long; published without its material and with its length in mm."""
    return Sku(
        sku="K1",
        title="Probe",
        description="",
        attributes=(length_attribute("Overall Length", "50.8mm"), WIDTH),
        price_usd=1.0,
        stock=1,
        made=(FINISH, MATERIAL, LENGTH, WIDTH),
    )


def _rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines()]


def test_a_dropped_attribute_and_a_restated_unit_are_in_the_row_with_the_original() -> None:
    rows = list(ground_truth.iter_rows(_catalog(_sku())))
    assert len(rows) == 1
    (row,) = rows
    assert (row["sku"], row["product_id"]) == ("K1", "P1")
    assert (row["product_type"], row["type_key"]) == ("Probes", "probe")
    assert {a["key"]: a["values"] for a in row["attributes"]} == {
        "finish": ["Plain"],
        "material": ["Brass"],
        "overall_length": ['2"'],
        "width": ['1/2"'],
    }
    assert sorted(row["changes"], key=lambda c: c["key"]) == [
        {"change": "dropped", "key": "material", "original": ["Brass"], "published": []},
        {
            "change": "restated",
            "key": "overall_length",
            "original": ['2"'],
            "published": ["50.8mm"],
        },
    ]


def test_an_untouched_sku_is_its_published_record_with_no_change() -> None:
    rows = list(ground_truth.iter_rows(_catalog(replace(_sku(), made=None))))
    assert len(rows) == 1
    assert rows[0]["changes"] == []
    truth = {a["key"]: a["values"] for a in rows[0]["attributes"]}
    assert truth["overall_length"] == ["50.8mm"]
    assert "material" not in truth


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("truth") / "catalog"
    assert cli.main(["build", "--lines", "400", "--seed", SEED, "--out", str(out)]) == 0
    return out


def test_the_build_writes_one_row_per_published_sku_and_explains_its_record(built: Path) -> None:
    """The truth with its changes undone is the flat document, so no loss goes unlisted."""
    path = built / ground_truth.FILE
    assert path.is_file(), "the build wrote no ground truth"
    rows, flat = _rows(path), _rows(built / "flat.jsonl")
    assert [r["sku"] for r in rows] == [d["sku"] for d in flat]
    seen = set()
    for row, doc in zip(rows, flat, strict=True):
        assert (row["product_id"], row["product_type"]) == (doc["product_id"], doc["product_type"])
        truth = {a["key"]: a["values"] for a in row["attributes"]}
        facets = dict(truth)
        for change in row["changes"]:
            seen.add(change["change"])
            assert truth[change["key"]] == change["original"]
            if change["published"]:
                facets[change["key"]] = change["published"]
            else:
                del facets[change["key"]]
        assert facets == doc["facets"], row["sku"]
    assert {"dropped", "restated"} <= seen
