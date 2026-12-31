"""Every retail product type fills half its product area, or is a named exception (gen#1373).

Each in-scope retail (product type, shape) of the built templates is drawn at its most common
pack as the plain sheet and measured with #1111's method (``picture_fill_1129.measure`` over
``house_styles.TURN_AREA``), as #1129's sweep does. A row under 50% passes only when
``tests/data/picture_fill_exceptions_1373.json`` lists it: under ``redraw`` with its measured
area and the open issue that owns its redraw, or under ``named_floor`` with the fill test that
names its own measured floor, or under ``technical`` when the type is bought on its specification
and so gets no redraw (gen#1516). A new type drawn small and unlisted fails here.

A listed row may not fall below its listed area. When its measured product reaches 50%, the row
counts the smallest fill among all its products at that pack, and leaves the file only when all
of them reach 50%, so the list only shrinks: docs/retail-prototype/fill-floor-1373.md.
"""

from __future__ import annotations

import collections
import functools
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import picture_fill_1129 as pf  # noqa: E402

from synthetic_ecommerce_data import picture_styles  # noqa: E402
from synthetic_ecommerce_data.domains.retail import scale  # noqa: E402

EXCEPTIONS = ROOT / "tests" / "data" / "picture_fill_exceptions_1373.json"
FLOOR = pf.FLOOR
#: A listed row may measure this much under its listed area before the test calls it a drop,
#: so a shared helper's rounding does not red a type nobody redrew.
SLACK = 0.01

PARTS = ("redraw", "named_floor", "technical")

Unit = tuple[str, str]


def load(path: Path = EXCEPTIONS) -> dict[str, dict[Unit, dict]]:
    """The exceptions file's lists, each keyed by ``(type, shape)``."""
    data = json.loads(path.read_text())
    return {part: {(e["type"], e["shape"]): e for e in data.get(part, [])} for part in PARTS}


def problems(measured: dict[Unit, dict], listed: dict[str, dict[Unit, dict]]) -> list[str]:
    """What the build and the exceptions file disagree on, one line each."""
    out = []
    every = {unit: e for part in PARTS for unit, e in listed[part].items()}
    held = collections.Counter(unit for part in PARTS for unit in listed[part])
    for unit in sorted(u for u, n in held.items() if n > 1):
        out.append(f"{unit}: listed under more than one of {', '.join(PARTS)}")
    for unit, row in sorted(measured.items()):
        entry = every.get(unit)
        if row["area"] >= FLOOR:
            if entry:
                out.append(f"{unit}: fills {row['area']:.0%} now, so it leaves the exceptions file")
        elif entry is None:
            out.append(
                f"{unit} ({row['kit']}, {row['sku']}): fills {row['area']:.0%} of the product area,"
                f" under {FLOOR:.0%}; draw it larger, or list it in {EXCEPTIONS.name} with its"
                " area and the open issue that owns its redraw"
            )
        elif row["area"] < entry["area"] - SLACK:
            out.append(f"{unit}: fills {row['area']:.0%}, under its listed {entry['area']:.0%}")
    for unit in sorted(set(every) - set(measured)):
        out.append(f"{unit}: listed, but the build draws no such (type, shape)")
    return out


@functools.cache
def _measured() -> dict[Unit, dict]:
    listed = frozenset(unit for part in load().values() for unit in part)
    return pf.common_rows(scale.templates(), listed)


def test_every_type_fills_half_its_area_or_is_a_listed_exception():
    got = problems(_measured(), load())
    assert got == [], f"{len(got)} rows:\n" + "\n".join(got[:40])


def test_the_build_still_draws_hundreds_of_types():
    """An emptied build (no templates, no renders) cannot pass the test above unseen."""
    assert len(_measured()) >= 700


def test_a_new_type_drawn_small_and_unlisted_fails():
    listed = load()
    new = {"kit": "kit_test", "sku": "T-1", "area": 0.2}
    measured = {**_measured(), ("Test Gadget", "test_gadget"): new}
    got = problems(measured, listed)
    assert len(got) == 1 and got[0].startswith("('Test Gadget', 'test_gadget')"), got


def test_a_listed_type_that_drops_or_reaches_half_fails():
    listed = load()
    unit, entry = next(iter(listed["redraw"].items()))
    row = {"kit": entry["kit"], "sku": "T-1"}
    dropped = problems({unit: {**row, "area": entry["area"] - 0.05}}, listed)
    reached = problems({unit: {**row, "area": FLOOR}}, listed)
    assert any("under its listed" in p for p in dropped), dropped
    assert any("leaves the exceptions file" in p for p in reached), reached


def test_a_listed_row_leaves_only_when_every_product_reaches_half(monkeypatch):
    unit = ("Fresh Vegetables", "punnet")
    rec = next(
        r for r in scale.templates() if (r["product_type"], r["drawing"]["shape"]) == unit
    )
    sku = rec["skus"][0]
    two = {**rec, "skus": [{**sku, "sku": "OVER"}, {**sku, "sku": "UNDER"}]}
    fills = {"OVER": 0.6, "UNDER": 0.3}
    monkeypatch.setattr(pf.ir, "render", lambda r, s, styled: s["sku"])
    monkeypatch.setattr(pf, "measure", lambda drawn, area: SimpleNamespace(cover=fills[drawn]))
    got = pf.common_rows([two], frozenset({unit}))[unit]
    assert (got["sku"], got["area"]) == ("UNDER", 0.3)
    assert pf.common_rows([two])[unit]["area"] == 0.6, "an unlisted row is read from one product"
    fills["UNDER"] = 0.55
    assert pf.common_rows([two], frozenset({unit}))[unit]["area"] == 0.55


def test_every_redraw_entry_names_an_issue_and_its_measured_area():
    for unit, e in load()["redraw"].items():
        assert isinstance(e.get("issue"), int) and e["issue"] > 1129, unit
        assert 0 <= e["area"] < FLOOR, unit


def test_a_technical_type_has_no_redraw_issue_and_a_realistic_one_is_not_excused():
    styles = picture_styles.stored()
    listed = load()
    assert [u for u in listed["redraw"] if styles[u[0]].style == "technical"] == []
    assert [u for u in listed["technical"] if styles[u[0]].style != "technical"] == []
    assert [u for u, e in listed["technical"].items() if "issue" in e] == []


@pytest.mark.parametrize("unit", sorted(load()["named_floor"]), ids=lambda u: f"{u[0]}-{u[1]}")
def test_a_named_floor_is_named_in_its_fill_test(unit):
    e = load()["named_floor"][unit]
    test = ROOT / e["test"]
    assert test.name.startswith("test_") and "fill" in test.name, e["test"]
    assert f'"{unit[1]}"' in test.read_text(), f"{e['test']} names no floor for {unit}"
