"""The ``system_of_measurement`` row an industrial SKU publishes (gen#1408).

A SKU publishes ``System of Measurement``, ``Inch`` or ``Metric``. The value comes from
its thread diameter's unit (``thread_size`` in ``INH`` or ``MMT``), else from its
``measurement_system`` (``Fractional Inch``, ``Decimal Inch`` and ``Inch`` give ``Inch``).
A SKU with neither gets no row. ``measurement_system`` itself is left as the type wrote it.

The rule reads a SKU's merged rows as :func:`.thread_rows.published_rows` gives them, so a
line's ``measurement_system`` and its child's ``thread_size`` both count. In the nested
shape the row goes on the variant, never on the parent, so every variant joins its flat
SKU one for one. No type authors the row, so no drawing reads it: :func:`.thread_rows.
authored_rows` drops it on the way back.
"""

from __future__ import annotations

from synthetic_ecommerce_data.core.model import Attribute, keyword_attribute

#: The name the row is published under (sentence-cased on the way out).
SYSTEM_NAME = "System of Measurement"
SYSTEM_KEY = "system_of_measurement"

_BY_UNIT = {"INH": "Inch", "MMT": "Metric"}
_BY_SYSTEM = {
    "Fractional Inch": "Inch",
    "Decimal Inch": "Inch",
    "Inch": "Inch",
    "Metric": "Metric",
}


def _system(rows: tuple[Attribute, ...]) -> str | None:
    by_key = {a.facet_key: a for a in rows}
    stated = by_key.get("measurement_system")
    if stated is not None and stated.value not in _BY_SYSTEM:
        raise ValueError(f"measurement_system {stated.value!r} names no system of measurement")
    size = by_key.get("thread_size")
    if size is not None and (unit := size.as_entries()[0].get("unit_code")) in _BY_UNIT:
        return _BY_UNIT[unit]
    return _BY_SYSTEM[stated.value] if stated is not None else None


def system_rows(rows: tuple[Attribute, ...]) -> tuple[Attribute, ...]:
    """The ``system_of_measurement`` row a SKU with these published rows carries, or none."""
    value = _system(rows)
    return (keyword_attribute(SYSTEM_NAME, value),) if value is not None else ()


def sku_rows(rows: tuple[Attribute, ...]) -> tuple[Attribute, ...]:
    """A SKU's published rows with its ``system_of_measurement`` row after them."""
    return (*rows, *system_rows(rows))
