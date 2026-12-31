"""The bytes of each treat, tool, plant and mushroom drawing at fixed colors (#1197).

A drawing is coordinates, and ``test_treats_tools_plants_fill_1197.py`` reads only its cover and its
counts. This holds each drawing of ``kit_treats``, ``kit_tool_cases``, ``kit_berry_plants`` and
``kit_mushroom_kits``, with the parts of ``kit_treat_parts``, to the picture that was looked at. A
drawing changed on purpose: look at its picture, then paste the digest the failure prints."""

from __future__ import annotations

import hashlib
from collections.abc import Callable

import pytest

from synthetic_ecommerce_data.domains.retail import (
    kit_berry_plants,
    kit_mushroom_kits,
    kit_tool_cases,
    kit_treat_parts,
    kit_treats,
)
from synthetic_ecommerce_data.domains.retail.kit import Fill

PAINT = "#c8312e"
DRAWINGS: dict[str, Callable[..., list[str]]] = (
    kit_treats.DRAWINGS
    | kit_tool_cases.DRAWINGS
    | kit_berry_plants.DRAWINGS
    | kit_mushroom_kits.DRAWINGS
)
#: (look, the count, variety or weight it is drawn with) -> the digest of its elements.
PICTURES: dict[tuple[str, str], str] = {
    ("berry basket", ""): "9632a27bf4dcc5e3",
    ("berry plugs", ""): "a5e3d9a0cb679513",
    ("berry pots", ""): "9a268b567c958266",
    ("berry pots", "count=8"): "cd5462b94427ee0a",
    ("berry pots", "variety=Elsanta"): "e47cf2ea79ae5b6f",
    ("berry punnet", ""): "07e94fd4f359523d",
    ("berry punnet", "weight=800 g"): "1a6212444b983084",
    ("berry runners", ""): "38381c055aac0fd6",
    ("berry tower", ""): "2a941165256b2c21",
    ("bit case", ""): "32f23cfbda271067",
    ("bit case", "count=100"): "f00aaa7d78f67ab7",
    ("cherry cupcakes", ""): "06a69ea810de8999",
    ("driver roll", ""): "69bf7db25a6209d7",
    ("driver roll", "count=6"): "55a18705279ae6e4",
    ("foil cases", ""): "277dc555f3dfc48f",
    ("mushroom bag", ""): "3b14d338c08773cc",
    ("mushroom bag", "variety=Shiitake"): "e8c362849b234433",
    ("mushroom block", ""): "862e9dc8a9b83198",
    ("mushroom box", ""): "c8109a4b8f1bbc23",
    ("mushroom box", "variety=King Oyster"): "22f6ae4f6f0ee82c",
    ("mushroom box", "variety=Lion's Mane"): "94274c70180f9be0",
    ("mushroom log", ""): "0b93aef5855156ac",
    ("mushroom log", "variety=Lion's Mane"): "7ec260272f7128e7",
    ("mushroom starter", ""): "a406e18c7da3a9d0",
    ("mushroom starter", "variety=Pearl Oyster"): "8424420e305769fc",
    ("spawn dowels", ""): "38fc14ec46de4d02",
    ("spawn dowels", "variety=Chestnut"): "8a060936c10f1fad",
    ("spawn dowels", "variety=Lion's Mane"): "0b711e2341cd83a5",
    ("sugar rings", ""): "d2fd3c9311a81332",
    ("swirl cupcakes", ""): "c045854aef710007",
}


def _drawn(look: str, own: str) -> str:
    params = dict([own.split("=")]) if own else {}
    return "".join(DRAWINGS[look](PAINT, Fill("solid", PAINT, "#2a2a2e"), "Name", **params))


@pytest.mark.parametrize(("look", "own"), PICTURES)
def test_a_drawing_is_the_one_that_was_looked_at(look, own):
    drawn = _drawn(look, own)
    assert hashlib.sha256(drawn.encode()).hexdigest()[:16] == PICTURES[look, own]


def test_every_drawing_is_held():
    assert {look for look, _ in PICTURES} == set(DRAWINGS)


def test_a_stamp_keeps_its_proportions_unless_told():
    stamp = kit_treat_parts.Stamp(["<g/>"])
    assert "scale(2)" in stamp.at(0, 0, 2)
    assert "scale(2 1)" in stamp.at(0, 0, 2, tall=0.5)
