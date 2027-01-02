"""Racket sports eyewear: squash, racquetball and pickleball glasses (gen#1520, slice 2).

The catalogue sold no glasses for a racket sport, so ``squash glasses`` found nothing of the kind.
About 60 pairs now sit at ``Sports & outdoors > Team & racket sports > Racket sports eyewear``,
and each is filed under ``Eyewear > Sports eyewear`` too, beside the ski and swimming goggles. A
pair rated for work as well as for its sport (ANSI Z87.1 beside ASTM F803) is a pair of protective
glasses, so it is also filed at both protective places: ``Eyewear > Protective glasses`` and
``Workshop & safety > Safety > Eye protection > Protective glasses``. A pair rated for its sport
alone stays out of them, so the three nodes overlap a lot but not fully. One document, every path,
the primary first (``multi_path.py``, the mug mechanism of gen#602).
"""

from __future__ import annotations

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.core import standard
from synthetic_ecommerce_data.domains.retail import export, kit, real_classes, scale
from synthetic_ecommerce_data.prism import index

RACKET = ("Sports & outdoors", "Team & racket sports", "Racket sports eyewear")
SPORTS_EYEWEAR = ("Eyewear", "Sports eyewear", "Racket sports eyewear")
PROTECTIVE_EYEWEAR = ("Eyewear", "Protective glasses")
PROTECTIVE = ("Workshop & safety", "Safety", "Eye protection", "Protective glasses")
WORK_STANDARD = "ANSI Z87.1"
SHAPE = "racket_glasses"
#: Words a description may use only on a pair with the attribute value they describe.
CLAIMS = {
    "darken": ("lens_coating", "Photochromic"),
    "stays clear": ("lens_coating", "Anti-Fog"),
    "vent": ("lens_coating", "Anti-Fog"),
    "round to the side": ("frame_style", "Wraparound"),
    "stay put": ("frame_style", "Strap"),
    "workshop": ("safety_rating", "ASTM F803 and ANSI Z87.1"),
    WORK_STANDARD.lower(): ("safety_rating", "ASTM F803 and ANSI Z87.1"),
}


def _paths(doc: dict) -> list[tuple[str, ...]]:
    return [tuple(p) for p in doc.get("category_paths", [doc["category_path"]])]


def _rating(doc: dict) -> str:
    return str(next((e["value"] for e in doc["attributes"] if e["key"] == "safety_rating"), ""))


def _work_rated(doc: dict) -> bool:
    return WORK_STANDARD in _rating(doc)


@pytest.fixture(scope="module")
def racket() -> list[dict]:
    return [d for d in scale.documents(ceiling_build()) if tuple(d["category_path"]) == RACKET]


def test_the_racket_sports_node_holds_about_sixty_pairs(racket: list[dict]) -> None:
    assert 50 <= len(racket) <= 75, len(racket)


def test_squash_racquetball_and_pickleball_glasses_are_sold(racket: list[dict]) -> None:
    titles = " ".join(d["title"] for d in racket)
    assert all(f"{sport} Glasses" in titles for sport in ("Squash", "Racquetball", "Pickleball"))


def test_every_pair_states_its_sport_rating(racket: list[dict]) -> None:
    assert racket
    assert all(_rating(d).startswith("ASTM F803") for d in racket)


def test_a_description_agrees_with_the_attributes_of_its_pair() -> None:
    """A derived pair draws its own coating, frame style, sport and rating: its text follows."""
    pairs = [r for r in ceiling_build().records if r["product_type"] == "Racket Sports Glasses"]
    assert len(pairs) >= 50, len(pairs)
    bad = []
    for d in pairs:
        text = d["description"].lower()
        stated = {e["key"]: str(e["value"]) for e in d["attributes"]}
        bad += [
            f"{d['product_id']} leaves out {stated[key]}"
            for key in ("lens_coating", "frame_style", "racket_sport", "safety_rating")
            if stated[key].lower() not in text
        ]
        bad += [
            f"{d['product_id']} says {words!r} but is {stated[key]}"
            for words, (key, value) in CLAIMS.items()
            if words in text and stated[key] != value
        ]
    assert bad == [], f"{len(bad)}, e.g. {bad[:5]}"


def test_every_pair_is_filed_under_sports_eyewear_too(racket: list[dict]) -> None:
    assert racket
    bad = [d["product_id"] for d in racket if _paths(d)[:2] != [RACKET, SPORTS_EYEWEAR]]
    assert bad == [], f"{len(bad)} of {len(racket)}, e.g. {bad[:3]}"


def test_a_pair_rated_for_work_sits_in_all_three_protective_places(racket: list[dict]) -> None:
    rated = [d for d in racket if _work_rated(d)]
    assert rated
    want = [RACKET, SPORTS_EYEWEAR, PROTECTIVE_EYEWEAR, PROTECTIVE]
    bad = [d["product_id"] for d in rated if _paths(d) != want]
    assert bad == [], f"{len(bad)} of {len(rated)}, e.g. {bad[:3]}"


def test_a_pair_rated_for_its_sport_alone_stays_out_of_the_protective_places(
    racket: list[dict],
) -> None:
    sport_only = [d for d in racket if not _work_rated(d)]
    assert sport_only
    bad = [d["product_id"] for d in sport_only if _paths(d) != [RACKET, SPORTS_EYEWEAR]]
    assert bad == [], f"{len(bad)} of {len(sport_only)}, e.g. {bad[:3]}"


def test_the_nodes_overlap_a_lot_but_not_fully(racket: list[dict]) -> None:
    assert racket
    share = sum(_work_rated(d) for d in racket) / len(racket)
    assert 0.3 <= share <= 0.7, share


def test_a_filter_on_the_workshop_path_finds_a_work_rated_pair(racket: list[dict]) -> None:
    rated = [d for d in racket if _work_rated(d)]
    assert rated
    sep = index.PATH_SEPARATOR
    want = {sep.join(RACKET), sep.join(PROTECTIVE), sep.join(PROTECTIVE_EYEWEAR)}
    flat = [r for d in rated for r in standard.flat_documents(d, export.NUMERIC_FACTS)]
    rows = [index.project(r) for r in flat]
    assert rows
    for row in rows:
        joined = row[index.CATEGORY_PATH_FIELD]
        assert len(joined) == len(set(joined)), row["sku"]
        assert want <= set(joined), row["sku"]


def test_the_pairs_pass_the_standard_and_the_tree_rules(racket: list[dict]) -> None:
    assert racket
    assert [e for d in racket for e in standard.check_document(d)] == []
    # The shared industrial node is two levels deep; a retail pair joins it rather than split it.
    found = real_classes.check_category_paths(racket)
    assert found, "no pair joins the two-level industrial node"
    assert all("Eyewear > Protective glasses has fewer than 3 levels" in f for f in found), found


def test_the_style_changes_the_drawing() -> None:
    assert SHAPE in kit.shapes()
    fill = kit.Fill("solid", "#3f6fb5")
    assert kit.render(SHAPE, fill, params={"style": "wraparound"}) != kit.render(
        SHAPE, fill, params={"style": "strap"}
    )
