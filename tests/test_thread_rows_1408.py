"""The export writes a thread's designation and its diameter under two keys (gen#1408).

``1/4-20`` is published as ``thread_designation``, and ``thread_size`` holds the diameter
alone, with the unit it is written in. No document carries ``dia_thread_size``. The patterns
here are this file's own, never the generator's.
"""

from __future__ import annotations

import json
import re
from functools import cache
from pathlib import Path

import pytest

from synthetic_ecommerce_data.core import standard, thread_rows
from synthetic_ecommerce_data.core.model import keyword_attribute, length_attribute

GOLDEN = Path(__file__).resolve().parents[1] / "golden-catalog"

#: ``1/4-20``, ``#10-24``, ``M12x1.75``: a diameter and a pitch.
FULL = re.compile(r"(?:\d+(?:/\d+)?|\d+-\d+/\d+|#\d+)-\d+|M\d+(?:\.\d+)?x\d+(?:\.\d+)?")
#: ``1/4``, ``1-1/2``, ``7.94``, ``#10``, ``M12``: a diameter alone.
DIAMETER = re.compile(r"\d+(?:/\d+|-\d+/\d+|\.\d+)?|#\d+|M\d+(?:\.\d+)?")
THREAD_KEYS = ("dia_thread_size", "thread_designation", "thread_size")


@cache
def _thread_rows() -> dict[str, dict[str, dict]]:
    """``{sku: {key: entry}}`` of the committed industrial build's thread rows, which
    ``test_catalog_golden.py`` holds to a fresh build byte for byte."""
    out = {}
    with (GOLDEN / "flat.jsonl").open(encoding="utf-8") as lines:
        for line in lines:
            doc = json.loads(line)
            rows = {e["key"]: e for e in doc["attributes"] if e["key"] in THREAD_KEYS}
            if rows:
                out[doc["sku"]] = rows
    return out


def test_no_industrial_product_carries_dia_thread_size() -> None:
    carrying = [sku for sku, rows in _thread_rows().items() if "dia_thread_size" in rows]
    assert not carrying, f"{len(carrying)} SKUs, first {carrying[:5]}"


def test_every_full_designation_is_published_as_thread_designation() -> None:
    designated = 0
    for sku, rows in _thread_rows().items():
        if "thread_designation" in rows:
            designated += 1
            entry = rows["thread_designation"]
            assert FULL.fullmatch(entry["value"]), (sku, entry)
            assert entry["name"] == "Thread designation", (sku, entry)
            assert set(entry) == {"key", "name", "value"}, (sku, entry)
        for key in ("dia_thread_size", "thread_size"):
            value = rows.get(key, {}).get("value", "")
            assert not FULL.fullmatch(value), f"{sku}: {value} under {key}"
    assert designated > 4000, designated


def test_thread_size_is_the_designations_diameter_with_its_unit() -> None:
    for sku, rows in _thread_rows().items():
        entry = rows.get("thread_size")
        assert entry is not None, f"{sku}: a thread and no diameter"
        assert DIAMETER.fullmatch(entry["value"]), (sku, entry)
        assert entry.get("unit_code") in {"INH", "MMT"}, (sku, entry)
        if designation := rows.get("thread_designation"):
            text = designation["value"]
            cut = "x" if text.startswith("M") else "-"
            assert entry["value"] == text.rpartition(cut)[0], (sku, text, entry)
            assert entry["unit_code"] == ("MMT" if text.startswith("M") else "INH"), (sku, entry)


@pytest.mark.parametrize("name", ["Dia./Thread Size", "Thread Size"])
@pytest.mark.parametrize(
    ("designation", "diameter", "unit", "millimetres"),
    [
        ("1/4-20", "1/4", "INH", 6.35),
        ("1-8", "1", "INH", 25.4),
        ("1-1/4-7", "1-1/4", "INH", 31.75),
        ("#10-24", "#10", "INH", 4.826),
        ("#0-80", "#0", "INH", 1.524),
        ("M12x1.75", "M12", "MMT", 12.0),
        ("M1.6x0.35", "M1.6", "MMT", 1.6),
    ],
)
def test_a_designation_becomes_two_rows(
    name: str, designation: str, diameter: str, unit: str, millimetres: float
) -> None:
    rows = thread_rows.published_rows((keyword_attribute(name, designation),))
    assert [e for row in rows for e in row.as_entries()] == [
        {"key": "thread_designation", "name": "Thread Designation", "value": designation},
        {
            "key": "thread_size",
            "name": "Thread Size",
            "value": diameter,
            "unit_code": unit,
            "value_canonical": millimetres,
        },
    ]
    assert rows[1].value_num == pytest.approx(millimetres / 25.4)


def test_a_bare_metric_size_takes_its_unit() -> None:
    (row,) = thread_rows.published_rows((keyword_attribute("Thread Size", "M10"),))
    assert row.as_entries() == (
        {
            "key": "thread_size",
            "name": "Thread Size",
            "value": "M10",
            "unit_code": "MMT",
            "value_canonical": 10.0,
        },
    )
    assert row.value_num == pytest.approx(10 / 25.4)


def test_every_other_row_is_published_as_it_was() -> None:
    rows = (
        length_attribute("Thread Size", '1/2"'),
        length_attribute("Length", '1-1/4"'),
        keyword_attribute("Size", "M10"),
        keyword_attribute("Material", "Steel"),
    )
    assert thread_rows.published_rows(rows) == rows


def test_a_dia_thread_size_that_names_no_pitch_is_refused() -> None:
    refused = False
    try:
        thread_rows.published_rows((keyword_attribute("Dia./Thread Size", "M10"),))
    except ValueError as error:
        refused = "Dia./Thread Size" in str(error) and "M10" in str(error)
    assert refused


@pytest.mark.parametrize(
    ("value", "unit", "canonical", "number"),
    [("M3", "MMT", 3.0, 3.0), ("#10", "INH", 4.826, 0.19), ("1/4", "INH", 6.35, 0.25)],
)
def test_the_standard_reads_a_thread_size_that_is_a_name(
    value: str, unit: str, canonical: float, number: float
) -> None:
    """The stress build flattens documents through ``core/standard.py``, which read ``M3`` as a
    bare number and crashed."""
    entry = {
        "key": "thread_size",
        "name": "Thread size",
        "value": value,
        "unit_code": unit,
        "value_canonical": canonical,
    }
    assert standard.check_entry("plant", entry) == []
    assert standard._number(entry, frozenset()) == pytest.approx(number)
    wrong = standard.check_entry("plant", entry | {"value_canonical": canonical + 1})
    assert len(wrong) == 1 and "canonical" in wrong[0], wrong


def test_the_standard_refuses_a_thread_name_under_another_key() -> None:
    entry = {
        "key": "length",
        "name": "Length",
        "value": "M3",
        "unit_code": "MMT",
        "value_canonical": 3.0,
    }
    assert standard.check_entry("plant", entry) == [
        "plant: entry 'length' value 'M3' is not a bare number"
    ]
