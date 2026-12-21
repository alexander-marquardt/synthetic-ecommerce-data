"""The export writes ``system_of_measurement``, ``Inch`` or ``Metric``, itself (gen#1408).

The value comes from the thread diameter's unit (``thread_size`` in ``INH`` or ``MMT``), else
from ``measurement_system`` (``Fractional Inch``, ``Decimal Inch`` and ``Inch`` give ``Inch``),
and a product with neither gets no row. ``measurement_system`` is left as it is. The rule here
is this file's own, never the generator's.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path

import pytest

GOLDEN = Path(__file__).resolve().parents[1] / "golden-catalog"
KEY = "system_of_measurement"
BY_UNIT = {"INH": "Inch", "MMT": "Metric"}
BY_SYSTEM = {"Fractional Inch": "Inch", "Decimal Inch": "Inch", "Inch": "Inch", "Metric": "Metric"}


def _expected(entries: list[dict]) -> str | None:
    rows = {e["key"]: e for e in entries}
    if (unit := rows.get("thread_size", {}).get("unit_code")) in BY_UNIT:
        return BY_UNIT[unit]
    if "measurement_system" in rows:
        return BY_SYSTEM[rows["measurement_system"]["value"]]
    return None


@cache
def _flat() -> list[dict]:
    """The committed industrial build, which ``test_catalog_golden.py`` holds to a fresh build
    byte for byte."""
    with (GOLDEN / "flat.jsonl").open(encoding="utf-8") as lines:
        return [json.loads(line) for line in lines]


def test_every_product_with_a_source_carries_the_rules_system_and_no_other_does() -> None:
    counts = {"Inch": 0, "Metric": 0, None: 0}
    for doc in _flat():
        entries = doc["attributes"]
        expected = _expected(entries)
        carried = [e for e in entries if e["key"] == KEY]
        counts[expected] += 1
        if expected is None:
            assert not carried, (doc["sku"], carried)
            continue
        assert carried == [{"key": KEY, "name": "System of measurement", "value": expected}], (
            doc["sku"],
            carried,
        )
        assert doc["facets"][KEY] == [expected], doc["sku"]
    assert counts["Inch"] > 3000 and counts["Metric"] > 2000 and counts[None] > 1000, counts


def test_measurement_system_keeps_its_four_values() -> None:
    values = {
        e["value"] for doc in _flat() for e in doc["attributes"] if e["key"] == "measurement_system"
    }
    assert values == set(BY_SYSTEM)


def test_a_nested_variant_carries_its_skus_system() -> None:
    flat = {doc["sku"]: _expected(doc["attributes"]) for doc in _flat()}
    seen = 0
    with (GOLDEN / "nested.jsonl").open(encoding="utf-8") as lines:
        for line in lines:
            parent = json.loads(line)
            assert all(e["key"] != KEY for e in parent["attributes"]), parent["product_id"]
            for variant in parent["variants"]:
                carried = [e["value"] for e in variant["attributes"] if e["key"] == KEY]
                expected = flat[variant["sku"]]
                assert carried == ([expected] if expected else []), (variant["sku"], carried)
                seen += 1
    assert seen == len(flat)


def _rows(*pairs: tuple[str, str]):
    from synthetic_ecommerce_data.core.model import keyword_attribute, length_attribute

    return tuple(
        length_attribute(name, value) if name == "Thread Size" else keyword_attribute(name, value)
        for name, value in pairs
    )


@pytest.mark.parametrize(
    ("pairs", "expected"),
    [
        ((("Thread Size", "M10"), ("Measurement System", "Metric")), "Metric"),
        ((("Thread Size", "#10"),), "Inch"),
        ((("Thread Size", '1/2"'), ("Measurement System", "Fractional Inch")), "Inch"),
        ((("Measurement System", "Decimal Inch"),), "Inch"),
        ((("Measurement System", "Metric"), ("Material", "Steel")), "Metric"),
        ((("Material", "Steel"),), None),
    ],
)
def test_the_rule_reads_the_diameters_unit_then_the_measurement_system(pairs, expected) -> None:
    from synthetic_ecommerce_data.core import system_of_measurement

    rows = system_of_measurement.system_rows(_rows(*pairs))
    assert [e for row in rows for e in row.as_entries()] == (
        [{"key": KEY, "name": "System of Measurement", "value": expected}] if expected else []
    )


def test_a_thread_unit_wins_over_the_measurement_system() -> None:
    from synthetic_ecommerce_data.core import system_of_measurement

    pairs = (("Thread Size", "M10"), ("Measurement System", "Fractional Inch"))
    (row,) = system_of_measurement.system_rows(_rows(*pairs))
    assert row.value == "Metric"


def test_an_unknown_measurement_system_is_refused() -> None:
    from synthetic_ecommerce_data.core import system_of_measurement

    with pytest.raises(ValueError, match="Imperial"):
        system_of_measurement.system_rows(_rows(("Measurement System", "Imperial")))


def test_authored_rows_drop_the_system_row_no_type_authors_and_keep_the_rest() -> None:
    from synthetic_ecommerce_data.core.thread_rows import authored_rows

    pairs = [("Material", "Steel"), ("System of measurement", "Inch"), ("Finish", "Zinc")]
    assert authored_rows(pairs) == [("Material", "Steel"), ("Finish", "Zinc")]
