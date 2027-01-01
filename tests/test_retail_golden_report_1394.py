"""A retail golden slice that moved names the rows and the deal words that moved it (gen#1394).

A template whose text uses a lead word of :mod:`line_grammar` takes that word out of the deal, so
the derived styles of other types get other titles. The golden tests of those types then failed
with a truncated tuple diff that named neither the titles nor the word. These tests hold the
failure text of :func:`retail_golden.check_golden` to fixed rows and fixed templates.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import retail_golden
from synthetic_ecommerce_data.domains.retail import scale

#: Three rows of the Board Game golden slice (gen#960).
OLD = [
    ("BRD-01970E3FA611", "Thistle & Wren Bounce Farmyard Friends Family Board Game", 3, 15.0),
    ("BRD-01E496529CE6", "Puddlecombe Toys Pretend Wildwood Forest Family Board Game", 3, 16.0),
    ("BRD-02096B1A91DE", "Lanternby Wonder Wizard Academy Family Board Game", 3, 23.0),
]
#: The same slice after "bounce" left the deal: the first two styles have another range word.
NEW = [
    ("BRD-01970E3FA611", "Thistle & Wren Caper Farmyard Friends Family Board Game", 3, 15.0),
    ("BRD-01E496529CE6", "Puddlecombe Toys Imagine Wildwood Forest Family Board Game", 3, 16.0),
    ("BRD-02096B1A91DE", "Lanternby Wonder Wizard Academy Family Board Game", 3, 23.0),
]
RETITLED = [
    f'{old[0]}: "{old[1]}" -> "{new[1]}"' for old, new in zip(OLD[:2], NEW[:2], strict=True)
]
#: Fixed templates: "bounce", "giggle" and "pile" are lead words of the deal, "trampoline" is not.
TEMPLATES = [
    {"title": "Giggle Pile Card Game", "brand": "Pipwick Toys", "attributes": []},
    {"title": "Garden Trampoline", "brand": "Pipwick Toys", "description": "Bounce all day."},
]
#: A line that compares a committed golden slice without the report.
BARE = re.compile(
    r"^\s*assert .*(?:== GOLDEN\[|== _slice_text\(|_slice_text\(.*==|== expected$)", re.MULTILINE
)


def fixed_deal(monkeypatch, tmp_path) -> None:
    """The golden build used "giggle" and "pile"; the templates now also use "bounce"."""
    record = tmp_path / "words.txt"
    record.write_text("giggle\npile\n", encoding="utf-8")
    monkeypatch.setattr(retail_golden, "RECORD", record)
    monkeypatch.setattr(scale, "templates", lambda: TEMPLATES)


def _failure(got, golden) -> str:
    try:
        retail_golden.check_golden(got, golden)
    except AssertionError as caught:
        return str(caught)
    raise RuntimeError("check_golden passed a slice that moved")


def test_a_moved_slice_prints_each_changed_rows_old_and_new_title(monkeypatch, tmp_path) -> None:
    fixed_deal(monkeypatch, tmp_path)
    text = _failure(NEW, OLD)
    assert [line.strip() for line in text.splitlines() if " -> " in line] == RETITLED
    assert OLD[2][0] not in text


def test_a_moved_slice_prints_only_the_deal_words_the_golden_build_did_not_have(
    monkeypatch, tmp_path
) -> None:
    fixed_deal(monkeypatch, tmp_path)
    lines = _failure(NEW, OLD).splitlines()
    assert [line for line in lines if "deal words" in line] == [
        "deal words added to line_grammar text_words since the golden build: bounce"
    ]


def test_a_moved_slice_of_json_lines_prints_the_same_report(monkeypatch, tmp_path) -> None:
    fixed_deal(monkeypatch, tmp_path)

    def text(rows: list[tuple]) -> str:
        return "".join(json.dumps({"product_id": r[0], "title": r[1]}) + "\n" for r in rows)

    lines = _failure(text(NEW), text(OLD)).splitlines()
    assert [line.strip() for line in lines if " -> " in line] == RETITLED


def test_a_row_that_came_or_went_and_a_changed_price_are_named(monkeypatch, tmp_path) -> None:
    fixed_deal(monkeypatch, tmp_path)
    came = ("BRD-00000000AAAA", "Pipwick Toys Imagine Racing Snails Family Board Game", 3, 7.0)
    dearer = (*OLD[0][:3], 18.0)
    lines = [line.strip() for line in _failure([came, dearer, OLD[1]], OLD).splitlines()]
    assert f'{came[0]}: only in this build: "{came[1]}"' in lines
    assert f'{OLD[2][0]}: only in the golden slice: "{OLD[2][1]}"' in lines
    assert f"{OLD[0][0]}: price 15.0 -> 18.0" in lines


def test_the_same_rows_in_another_order_still_fail(monkeypatch, tmp_path) -> None:
    fixed_deal(monkeypatch, tmp_path)
    assert "the rows are the same" in _failure(OLD[::-1], OLD)


def test_the_recorded_deal_words_are_those_of_the_current_templates() -> None:
    """The diff is against the build the slices came from only while the record moves with them."""
    now, then = retail_golden.deal_words(), retail_golden.recorded()
    assert (sorted(now - then), sorted(then - now)) == ([], []), (
        "a template's text took a lead word from the deal, or gave one back (added, removed):"
        " check the golden slices, then run `uv run python tests/retail_golden.py`"
    )


def test_every_retail_golden_test_compares_through_the_report() -> None:
    texts = {p.name: p.read_text(encoding="utf-8")
             for p in sorted(Path(__file__).parent.glob("test_retail_*.py"))}  # fmt: skip
    golden = {n: t for n, t in texts.items() if re.search(r"^GOLDEN\b|_slice_text\(", t, re.M)}
    assert len(golden) > 20, sorted(golden)
    bare = {n: BARE.findall(t) for n, t in golden.items() if BARE.search(t)}
    assert bare == {}
