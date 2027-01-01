"""Every Sports & Outdoors type carries text-match decoys (gen#368; the rule of #294, #311).

A sports decoy is a product of another department whose title holds the shopper's word for a
sports product: a block-heel shoe for "yoga block", a lantern-sleeve blouse for "camping lantern",
a tennis bracelet for "tennis racket". The structured fields tell the truth (department, category
path, product type, drawing), so a department or category policy drops it. The rows live in the
class-8 table of :mod:`decoy_product_words` (gen#326) and carry the sports type they mislead in
``target``. This file walks the live catalog's Sports & Outdoors types, so a new type reds here
until it carries at least two decoys or is exempted with a reason.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import baseline_rank as br
from synthetic_ecommerce_data.domains.retail import decoy_product_words as dpw
from synthetic_ecommerce_data.domains.retail.distractors import tokens

ROOT = Path(__file__).resolve().parents[1]


ROOT_NAME = "Sports & Outdoors"
#: The seventeen types of the second increment (gen#368) and the picnic blanket (gen#217), each
#: with its decoys in the PR that added it.
SECOND_INCREMENT = (
    "Yoga Block", "Yoga Strap", "Resistance Band", "Camping Lantern", "Roll Mat", "Bike Pump",
    "Baseball Bat", "Baseball Glove", "Baseball", "Batting Helmet", "Swim Goggles", "Swim Cap",
    "Kickboard", "Swim Armbands", "Football", "Tennis Racket", "Badminton Set",
    "Picnic Blanket",
)  # fmt: skip
#: The seven first-increment types (gen#265), whose decoys gen#375 adds.
FIRST_INCREMENT = (
    "Tent", "Sleeping Bag", "Camping Chair", "Yoga Mat", "Dumbbell", "Kettlebell", "Foam Roller",
)  # fmt: skip
#: The Fishing and Golf types of gen#959 (decoys in ``feature_decoys/fishing_golf_959.py``).
FISHING_GOLF = ("Fishing Rod", "Fishing Reel", "Tackle Box", "Golf Club", "Golf Ball", "Golf Glove")
#: The fitness, team and racket types of gen#959 slice 2 (decoys in
#: ``feature_decoys/fitness_team_959.py``).
FITNESS_TEAM = (
    "Exercise Bike", "Weight Plate", "Weight Bench", "Basketball", "Volleyball", "Shin Guard",
    "Hockey Stick", "Pickleball Paddle", "Table Tennis Bat",
)  # fmt: skip
#: The outdoors and winter-sports types of gen#959 slice 3 (decoys in
#: ``feature_decoys/outdoor_winter_959.py``).
OUTDOOR_WINTER = (
    "Hiking Backpack", "Cooler", "Insulated Water Bottle", "Bike Light", "Bike Lock", "Sled",
    "Snowboard", "Ski Goggles",
)  # fmt: skip
#: The basic clothing group's sports type of gen#1450 (decoys in
#: ``feature_decoys/basic_clothing_1450.py``).
BASIC_CLOTHING = ("Snow Trousers",)
#: Every type this file holds to the two-decoy floor.
SPORTS_TYPES = (
    *FIRST_INCREMENT, *SECOND_INCREMENT, *FISHING_GOLF, *FITNESS_TEAM, *OUTDOOR_WINTER,
    *BASIC_CLOTHING,
)  # fmt: skip
COLOR_WORDS = {c.lower() for c in dpw.COLORS} - {"clear"}  # glass is clear, not a color


@pytest.fixture(scope="module")
def ceiling() -> list[dict]:
    return ceiling_build().records


@pytest.fixture(scope="module")
def by_id(ceiling: list[dict]) -> dict[str, dict]:
    return {r["product_id"]: r for r in ceiling}


@pytest.fixture(scope="module")
def index(ceiling: list[dict]) -> br.Index:
    return br.Index(ceiling)


def _rows(ptype: str) -> list[dpw.Row]:
    return [r for r in dpw.TABLE if r.target == ptype]


def test_every_sports_type_is_planned_or_exempt(ceiling: list[dict]) -> None:
    """A census over the live catalog, not over a list: a new Sports & Outdoors type reds here
    until it carries decoys (or is exempted with a reason that names its follow-up issue)."""
    live = {r["product_type"] for r in ceiling if r["category_path"][0] == ROOT_NAME}
    planned = {r.target for r in dpw.TABLE if r.target}
    assert set(SPORTS_TYPES) <= live, set(SPORTS_TYPES) - live
    assert planned, "no sports type is planned"
    assert live - set(dpw.SPORTS_EXEMPT) == planned, (live - set(dpw.SPORTS_EXEMPT)) ^ planned
    assert set(dpw.SPORTS_EXEMPT) <= live
    assert all("#" in reason for reason in dpw.SPORTS_EXEMPT.values())


def test_the_exempt_set_is_empty() -> None:
    """The hatch is pinned shut (gen#375 emptied it): a later type cannot delete its decoys and
    add its name to the exempt dict. Adding a name reds here, so its author edits this test on
    purpose and names the issue that adds the decoys."""
    assert dpw.SPORTS_EXEMPT == {}, set(dpw.SPORTS_EXEMPT)


def test_every_live_non_exempt_sports_type_has_at_least_two_decoys(ceiling: list[dict]) -> None:
    """The two-decoy floor comes from the live catalog, not from the hand-written tuple."""
    live = {r["product_type"] for r in ceiling if r["category_path"][0] == ROOT_NAME}
    short = {t: len(_rows(t)) for t in live - set(dpw.SPORTS_EXEMPT) if len(_rows(t)) < 2}
    assert not short, short


@pytest.mark.parametrize("ptype", SPORTS_TYPES)
def test_a_sports_type_has_at_least_two_decoys(ptype: str) -> None:
    rows = _rows(ptype)
    assert len(rows) >= 2, (ptype, len(rows))
    assert all(r.decoy and r.policy and r.query for r in rows), ptype


@pytest.mark.parametrize("ptype", SPORTS_TYPES)
def test_each_decoy_holds_the_shoppers_word_and_is_another_product(
    by_id: dict[str, dict], ptype: str
) -> None:
    rows = _rows(ptype)
    assert rows, ptype
    own = set(tokens(ptype))
    for row in rows:
        doc = by_id[f"PLT-{row.code}"]
        assert row.noun in tokens(doc["title"]), (row.code, doc["title"])
        assert row.noun in own, (row.code, row.noun, ptype)
        assert set(tokens(row.query)) <= set(tokens(doc["title"] + " " + doc["description"]))
        assert doc["category_path"][0] != ROOT_NAME, row.code
        assert doc["product_type"] != ptype, row.code
        assert ptype not in doc["category_path"], row.code
        assert len(doc["title"].split()) <= 5, doc["title"]


@pytest.mark.parametrize("ptype", SPORTS_TYPES)
def test_a_decoy_names_no_color_word_the_drawing_does_not_show(
    by_id: dict[str, dict], ptype: str
) -> None:
    """A sports decoy names no misleading color: its title and description carry none at all,
    so the title and the drawing cannot disagree (the rule of the #311 color test)."""
    rows = _rows(ptype)
    assert rows, ptype
    for row in rows:
        doc = by_id[f"PLT-{row.code}"]
        words = set(re.findall(r"[a-z]+", f"{doc['title']} {doc['description']}".lower()))
        assert not words & COLOR_WORDS, (row.code, words & COLOR_WORDS)


def test_every_sports_decoy_can_be_found_by_its_query_word(
    index: br.Index, by_id: dict[str, dict]
) -> None:
    """Text match is the point: the plain text search meets each decoy on the word it holds."""
    rows = [r for r in dpw.TABLE if r.target]
    assert len(rows) >= 2 * len(SPORTS_TYPES)
    missing = []
    for row in rows:
        found = {d["product_id"] for d in br.rank(index, row.query, 1000)}
        if f"PLT-{row.code}" not in found:
            missing.append((row.code, row.query))
    assert not missing, missing
