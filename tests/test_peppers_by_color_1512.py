"""Fresh peppers by color in a Peppers category (#1512).

A shopper's "green pepper" is the color filter: before #1512 no food carried a color, so the
filter found green clothing. Each single-color pepper now carries the catalog's own color value,
a mixed pack none, and every fresh pepper, VEG's Sweet Peppers too, files under one Peppers node.
"""

from __future__ import annotations

import functools

from synthetic_ecommerce_data.domains.retail import grocery, kit_punnet
from synthetic_ecommerce_data.domains.retail.kit import Fill

PEPPERS = ["Food & drink", "Fruit & vegetables", "Fresh vegetables", "Peppers"]
#: The catalog's color value -> the punnet produce that draws a pepper of it.
DRAWN = {"Green": "green_pepper", "Red": "pepper", "Yellow": "yellow_pepper"}


@functools.cache
def _docs() -> tuple[dict, ...]:
    return tuple(grocery.documents(grocery.build()))


def _values(doc: dict, key: str) -> list[str]:
    return [a["value"] for a in doc["attributes"] if a["key"] == key]


def _peppers() -> list[dict]:
    return [d for d in _docs() if d["category_path"] == PEPPERS]


def test_sweet_peppers_moved_into_the_peppers_category() -> None:
    sweet = [d for d in _docs() if _values(d, "variety") == ["Sweet Peppers"]]
    assert sweet
    assert all(d["category_path"] == PEPPERS for d in sweet)
    # Fresh vegetables keeps its other varieties and no pepper
    loose = [d for d in _docs() if d["category_path"] == PEPPERS[:3]]
    assert loose
    assert not [d["title"] for d in loose if "Pepper" in d["title"]]


def test_each_color_holds_at_least_four_peppers_that_carry_it() -> None:
    for color in DRAWN:
        own = [d for d in _peppers() if _values(d, "color") == [color]]
        assert len(own) >= 4, (color, len(own))
        assert all(f"{color} " in d["title"] for d in own)


def test_a_title_that_names_a_color_carries_that_color_alone() -> None:
    named = [d for d in _peppers() if any(f"{c} " in d["title"] for c in DRAWN)]
    assert named
    for doc in named:
        assert _values(doc, "color") == [c for c in DRAWN if f"{c} " in doc["title"]], doc["title"]


def test_a_mixed_pack_carries_no_color_and_comes_in_packs() -> None:
    mixed = [d for d in _peppers() if _values(d, "variety") == ["Mixed Peppers"]]
    assert mixed
    assert not [d["title"] for d in mixed if _values(d, "color")]
    assert all(_values(d, "pack_size") == ["3 pack", "500g"] for d in mixed)


def test_the_flat_rows_hold_the_color_as_a_facet() -> None:
    rows = grocery.flat([d for d in _peppers() if _values(d, "color") == ["Green"]])
    assert rows
    assert all(r["facets"]["color"] == ["Green"] for r in rows)


def test_only_fresh_peppers_file_under_peppers() -> None:
    assert _peppers()
    assert {d["product_type"] for d in _peppers()} == {"Fresh Vegetables"}
    assert all(_values(d, "variety")[0].endswith("Peppers") for d in _peppers())


def test_each_pepper_is_drawn_in_its_own_color() -> None:
    color = {d["product_id"]: _values(d, "color") for d in _peppers()}
    recs = [r for r in grocery.build() if r["product_id"] in color]
    drawn = [r for r in recs if r["product_id"].startswith("GRC-PEP-")]
    assert drawn
    for rec in drawn:
        own = color[rec["product_id"]]
        want = DRAWN[own[0]] if own else "mixed_pepper"
        assert rec["drawing"]["params"]["produce"] == want, rec["title"]


def _punnet(produce: str) -> str:
    return "".join(kit_punnet.punnet("#ffffff", Fill("solid", "#ffffff", "#ffffff"), None, produce))


def test_a_pepper_punnet_holds_peppers_of_its_color() -> None:
    for produce in DRAWN.values():
        assert produce in kit_punnet.PRODUCE, produce
        body = kit_punnet.PRODUCE[produce][1]
        drawn = [p for p in DRAWN.values() if p in kit_punnet.PRODUCE]
        others = {kit_punnet.PRODUCE[p][1] for p in drawn} - {body}
        svg = _punnet(produce)
        assert f'fill="{body}"' in svg
        assert not [c for c in others if f'fill="{c}"' in svg]


def test_a_mixed_punnet_holds_a_red_a_yellow_and_a_green_pepper() -> None:
    assert "mixed_pepper" in getattr(kit_punnet, "MIXED", {})
    svg = _punnet("mixed_pepper")
    for produce in DRAWN.values():
        assert f'fill="{kit_punnet.PRODUCE[produce][1]}"' in svg, produce
