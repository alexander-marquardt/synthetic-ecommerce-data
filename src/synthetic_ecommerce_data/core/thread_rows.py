"""The thread rows an industrial document publishes (gen#1408).

A type authors its thread under one name, ``Dia./Thread Size`` or ``Thread Size``, and the
titles, copy, drawings and prices read it there as one designation (``1/4-20``). A document
publishes it as two rows: the whole designation under ``thread_designation``, a name with no
unit, and its diameter under ``thread_size``, in the unit it is written in. A type's bare
diameter (a turnbuckle's ``1/2"``, a sems bolt's ``M10``) is published under ``thread_size``.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import replace

from synthetic_ecommerce_data.core.dimensions import (
    _INCH_THREAD,
    _METRIC_THREAD,
    _NUMBER_THREAD,
    MM_PER_INCH,
    parse_thread,
)
from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.core.model import Attribute, keyword_attribute
from synthetic_ecommerce_data.core.system_of_measurement import SYSTEM_NAME

#: The names a type authors a thread under.
FUSED_NAME = "Dia./Thread Size"
SIZE_NAME = "Thread Size"
#: The name a full designation is published under.
DESIGNATION_NAME = "Thread Designation"

_BARE_METRIC = re.compile(r"M(\d+(?:\.\d+)?)")


def _diameter(designation: str) -> str | None:
    """The diameter a full designation names, as published, or ``None`` when it names no pitch."""
    if m := _METRIC_THREAD.match(designation):
        return f"M{m['dia']}"
    if m := _NUMBER_THREAD.match(designation):
        return f"#{m['size']}"
    if m := _INCH_THREAD.match(designation):
        return m["dia"].strip().rstrip('"') + '"'
    return None


def is_designation(attribute: Attribute) -> bool:
    """Whether ``attribute`` is a thread a type authored with its pitch (``1/4-20``)."""
    return (
        attribute.name in (FUSED_NAME, SIZE_NAME) and _diameter(attribute.value.strip()) is not None
    )


def _published(attribute: Attribute) -> tuple[Attribute, ...]:
    if is_designation(attribute):
        designation = attribute.value.strip()
        diameter = str(_diameter(designation))
        inches = parse_thread(designation).major.inches
        return (
            keyword_attribute(DESIGNATION_NAME, designation),
            Attribute(name=SIZE_NAME, value=diameter, value_num=inches),
        )
    if attribute.name == FUSED_NAME:
        raise ValueError(f"{FUSED_NAME} {attribute.value!r} is no thread designation")
    if attribute.name == SIZE_NAME and (m := _BARE_METRIC.fullmatch(attribute.value)):
        return (replace(attribute, value_num=float(m[1]) / MM_PER_INCH),)
    return (attribute,)


def published_rows(attributes: tuple[Attribute, ...]) -> tuple[Attribute, ...]:
    """``attributes`` as a document writes them: each designation as two rows, the rest as is."""
    return tuple(row for attribute in attributes for row in _published(attribute))


def authored_rows(pairs: Iterable[tuple[str, str]]) -> list[tuple[str, str]]:
    """A document's ``(published name, value)`` pairs less the diameter a designation gave it.

    The way back from :func:`published_rows`: the drawing code reads the one row the type
    authored, whose name the build's authored-name map gives for ``Thread designation``. The
    ``System of measurement`` row no type authors is dropped too
    (:mod:`.system_of_measurement`)."""
    rows = [row for row in pairs if row[0] != sentence_case(SYSTEM_NAME)]
    if not any(name == sentence_case(DESIGNATION_NAME) for name, _ in rows):
        return rows
    return [row for row in rows if row[0] != sentence_case(SIZE_NAME)]
