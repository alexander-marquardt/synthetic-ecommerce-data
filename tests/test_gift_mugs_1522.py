"""Mugs come as gift mugs, everyday mugs and some that are both (gen#1522).

Every mug was filed at ``Home > Kitchen & dining > Drinkware > Mugs`` and at ``Gifts > Mugs &
drinkware``, so the Gifts node held nothing the Home node did not, and the word ``mugs`` did not
name it. Now a gift mug (a printed slogan, an occasion, a name or an initial) sits only at
``Gifts > Mugs``, an everyday mug only at the Home path, and an everyday mug that is also a good
gift (gift-boxed, handmade) at both. The Gifts node is named ``Mugs``, so the word reaches it.
"""

from __future__ import annotations

import re

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import kit, kit_gifts, scale
from synthetic_ecommerce_data.domains.retail.type_specs import gift_mug

HOME = ("Home", "Kitchen & dining", "Drinkware", "Mugs")
GIFTS = ("Gifts", "Mugs")
KINDS = {frozenset({GIFTS}): "gift", frozenset({HOME}): "plain", frozenset({HOME, GIFTS}): "both"}


@pytest.fixture(scope="module")
def mugs() -> list[dict]:
    return [d for d in scale.documents(ceiling_build()) if d["product_type"] == "Mug"]


def _paths(doc: dict) -> frozenset[tuple[str, ...]]:
    return frozenset(tuple(p) for p in doc.get("category_paths") or [doc["category_path"]])


def _kind(doc: dict) -> str | None:
    return KINDS.get(_paths(doc))


def _description(doc: dict) -> str:
    """A grouped document keeps the description on each variant; one with no variants on itself."""
    texts = [doc.get("description")] + [v.get("description") for v in doc.get("variants") or []]
    return " ".join(t for t in texts if t)


def _skus(docs: list[dict], kind: str) -> int:
    return sum(len(d["variants"]) for d in docs if _kind(d) == kind)


def test_every_mug_is_a_gift_mug_an_everyday_mug_or_both(mugs: list[dict]) -> None:
    assert mugs
    assert {d["product_id"]: sorted(_paths(d)) for d in mugs if _kind(d) is None} == {}


def test_the_three_kinds_hold_about_the_skus_the_issue_asks_for(mugs: list[dict]) -> None:
    """About 80 gift SKUs and about 40 that are both; the everyday mugs keep the rest."""
    assert 70 <= _skus(mugs, "gift") <= 100
    assert 35 <= _skus(mugs, "both") <= 50
    assert _skus(mugs, "plain") >= 150


def test_the_mugs_at_both_paths_are_the_everyday_gift_mugs(mugs: list[dict]) -> None:
    both = {d["product_id"] for d in mugs if _kind(d) == "both"}
    assert both
    assert both == gift_mug.everyday_ids()


def test_a_gift_mug_says_who_or_what_occasion_it_is_for(mugs: list[dict]) -> None:
    gifts = [d for d in mugs if _kind(d) == "gift"]
    assert gifts
    assert [d["product_id"] for d in gifts if not re.search(r"\bfor\b", _description(d))] == []
    assert [d["product_id"] for d in gifts if "gift" not in _description(d).lower()] == []


def test_the_barry_plotter_birthday_mug_is_a_gift_only_mug(mugs: list[dict]) -> None:
    """The mug the maintainer asked for by name."""
    named = [d for d in mugs if d["title"] == "Barry Plotter Birthday Mug"]
    assert [_kind(d) for d in named] == ["gift"]


def _slogan_rows() -> list:
    return [r for r in gift_mug.SPEC.rows if dict(r.params).get("design") == "slogan"]


def test_the_gift_mugs_print_a_dozen_slogans_or_more() -> None:
    rows = _slogan_rows()
    assert len({dict(r.params).get("slogan") for r in rows}) >= 12


@pytest.mark.parametrize("row", _slogan_rows(), ids=lambda r: r.code)
def test_the_slogan_is_printed_as_readable_text_on_the_mug(row) -> None:
    slogan = dict(row.params).get("slogan", "")
    assert slogan, row.code
    svg = kit.render(row.shape, kit.Fill("solid", "#c8312e", "#c8312e"), params=dict(row.params))
    printed = " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", svg))
    assert printed.replace("&#x27;", "'") == slogan
    assert slogan.lower() in f"{row.title} {row.description}".lower()


@pytest.mark.parametrize("row", _slogan_rows(), ids=lambda r: r.code)
def test_a_printed_line_is_short_enough_to_read_unless_it_is_one_word(row) -> None:
    svg = kit.render(row.shape, kit.Fill("solid", "#c8312e", "#c8312e"), params=dict(row.params))
    lines = re.findall(r"<text[^>]*>([^<]*)</text>", svg)
    assert lines, row.code
    long = [s for s in lines if len(s) > kit_gifts.SLOGAN_WRAP and " " in s]
    assert long == [], row.code


@pytest.mark.parametrize("row", _slogan_rows(), ids=lambda r: r.code)
def test_a_slogan_mug_is_not_described_with_a_picture_it_does_not_have(row) -> None:
    """The drawing prints the words alone, so the description names nothing printed beside them."""
    slogan = dict(row.params)["slogan"]
    _, found, after = row.description.partition(slogan)
    assert found, row.code
    assert after.startswith((",", " in big letters,")), f"{row.code}: {slogan}{after}"
