"""A build says what each SKU really is and what was done to its published record (gen#1446)."""

from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

import pytest

from synthetic_ecommerce_data import generate_cli as cli
from synthetic_ecommerce_data.core import ground_truth
from synthetic_ecommerce_data.core.model import (
    Attribute,
    Catalog,
    ProductLine,
    Sku,
    keyword_attribute,
    length_attribute,
    multi_attribute,
)
from synthetic_ecommerce_data.domains.industrial import pack

#: Not the default seed, so the build writes no field map into the source tree.
SEED = "7"
PACK = "units_per_pack"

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


def _changes(true: tuple[Attribute, ...], published: tuple[Attribute, ...]) -> list[tuple]:
    sku = replace(_sku(), attributes=published, made=(FINISH, *true))
    (row,) = ground_truth.iter_rows(_catalog(sku))
    return [(c["change"], c["key"], c["original"], c["published"]) for c in row["changes"]]


def test_a_list_published_short_and_with_a_value_twice_has_a_row_for_each() -> None:
    true = multi_attribute("Standards", ("A", "B", "C"))
    key, original = "standards", ["A", "B", "C"]
    assert _changes((true,), (true,)) == []
    short = multi_attribute("Standards", ("C", "A"))
    assert _changes((true,), (short,)) == [("shortened", key, original, ["C", "A"])]
    twice = multi_attribute("Standards", ("A", "B", "C", "A"))
    assert _changes((true,), (twice,)) == [("repeated", key, original, ["A", "B", "C", "A"])]
    both = multi_attribute("Standards", ("A", "A"))
    assert _changes((true,), (both,)) == [
        ("shortened", key, original, ["A", "A"]),
        ("repeated", key, original, ["A", "A"]),
    ]


def test_the_system_word_that_moved_with_a_restated_thread_is_listed() -> None:
    inch = keyword_attribute("System of Measurement", "Inch")
    metric = keyword_attribute("System of Measurement", "Metric")
    assert _changes((inch,), (metric,)) == [
        ("restated", "system_of_measurement", ["Inch"], ["Metric"])
    ]


@pytest.mark.parametrize(
    "published",
    [
        length_attribute("Overall Length", '3"'),
        length_attribute("Overall Length", "50.9mm"),
        keyword_attribute("Overall Length", "long"),
    ],
    ids=["another length", "a length past the rounding", "a word"],
)
def test_a_difference_of_no_known_kind_stops_the_build(published: Attribute) -> None:
    with pytest.raises(ValueError, match="K1 overall_length: .* which is no known change"):
        _changes((LENGTH,), (published,))


def test_one_length_published_for_two_is_no_restatement() -> None:
    longer = length_attribute("Overall Length", '3"')
    with pytest.raises(ValueError, match="which is no known change"):
        _changes((LENGTH, longer), (length_attribute("Overall Length", "50.8mm"),))


def test_a_published_attribute_the_sku_was_not_made_with_stops_the_build() -> None:
    with pytest.raises(ValueError, match=r"K1 publishes \['width'\], which it was not made with"):
        _changes((LENGTH,), (LENGTH, WIDTH))


def test_a_pack_sku_was_made_with_its_own_quantity(built: Path) -> None:
    """A type sold in packs states each SKU's own quantity, as its truth and on its record."""
    quantities = defaultdict(set)
    flat = _rows(built / "flat.jsonl")
    for row, doc in zip(_rows(built / ground_truth.FILE), flat, strict=True):
        if row["type_key"] not in pack.AXES:
            continue
        truth = {a["key"]: a["values"] for a in row["attributes"]}
        assert truth.get(PACK) == doc["facets"].get(PACK), row["sku"]
        assert PACK not in {c["key"] for c in row["changes"]}
        quantities[row["product_id"]].add(tuple(truth.get(PACK, ())))
    assert any(("1",) in q and len(q) > 1 for q in quantities.values())


def test_an_attribute_dropped_from_a_whole_line_is_listed_on_each_of_its_skus(built: Path) -> None:
    dropped = defaultdict(list)
    for row in _rows(built / ground_truth.FILE):
        keys = {c["key"] for c in row["changes"] if c["change"] == "dropped"}
        dropped[row["product_id"]].append(keys)
    whole = [p for p, skus in dropped.items() if len(skus) > 1 and set.intersection(*skus)]
    assert whole


def test_a_stress_build_writes_no_ground_truth(tmp_path: Path) -> None:
    """Its documents carry copied attributes no SKU was made with."""
    out = tmp_path / "stress"
    flags = ["--stress-keys", "2000", "--stress-copies", "2"]
    argv = ["build", "--lines", "400", "--seed", SEED, "--out", str(out), *flags]
    assert cli.main(argv) == 0
    assert (out / "flat.jsonl").is_file()
    assert not (out / ground_truth.FILE).exists()
