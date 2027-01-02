"""The parts ``kit_snack_gaps.py`` draws the snack packs of gen#1517 from, each held to its form.

``test_snack_gaps_1517.py`` holds the whole pictures. A mango strip drawn as a berry still fills
and shades its picture, so the forms are checked here, by the outline each one has alone.
"""

from __future__ import annotations

import random
import re

import pytest

from synthetic_ecommerce_data.domains.retail import kit, kit_snack_gaps

#: A form of dried fruit -> the path commands of its outline, and of the marks that tell it.
FRUIT = {
    "strip": ("MCCCCZ", "MQ"),
    "dimple": ("MAAZ", "ML" * 9),
    "berry": ("M" + "L" * 10 + "Z", "MQMQML"),
    "ring": ("MAAZMAAZ", "ML" * 10),
    "coin": ("MAAZ", "ML" * 3),
    "chunk": ("MLLLLLZ", "MLLLZ"),
    "heart": ("MCQQCZ", "MQQZ"),
}


def _outlines(svg: str) -> list[str]:
    """The commands of each path, in drawing order."""
    paths = [re.sub(r"[^A-Za-z]", "", d) for d in re.findall(r' d="([^"]*)"', svg)]
    assert paths
    return paths


@pytest.mark.parametrize("form", FRUIT)
def test_each_dried_fruit_has_its_own_outline_and_marks(form):
    draw = kit_snack_gaps._fruit(((form, "#e8862c"),))
    paths = _outlines(draw(random.Random(1), 0, 0.0, 0.0, 20.0))
    outline, mark = FRUIT[form]
    assert paths[0] == outline
    assert mark in paths[1:]


def test_every_fruit_pouch_names_a_form_these_checks_hold():
    looks = kit_snack_gaps.LOOKS["fruit_pouch"].values()
    assert {form for look in looks for form, _ in look} == set(FRUIT)


@pytest.mark.parametrize(("form", "corners"), [("round", 44), ("square", 36), ("finger", 28)])
def test_each_cracker_has_its_own_crimped_edge(form, corners):
    """The browned middle of a round cracker is round, of the two others a rectangle."""
    svg = kit_snack_gaps._cracker(0, 0, 40, form, "#e8bd72", ("#ffffff", "#2e2a28"), "x")
    paths = _outlines(svg)
    edge = "M" + "L" * (corners - 1) + "Z"
    assert paths[0] == edge
    toast = re.search(r'<path d="([^"]*)"[^>]*transform="scale\(\.84\)"', svg)
    assert toast
    assert (re.sub(r"[^A-Za-z]", "", toast[1]) == edge) == (form == "round")


@pytest.mark.parametrize(("seam", "edge"), [(20.0, 10.0), (190.0, 200.0)])
def test_the_teeth_of_a_bag_seal_point_away_from_the_bag(seam, edge):
    seal = kit_snack_gaps._crimp(0, 100, seam, edge, "#e8862c")[0]
    ys = {float(y) for y in re.findall(r"[ML][\d.]+,([\d.]+)", seal)}
    assert ys == {seam, edge, edge + (5 if edge > seam else -5)}


def test_a_heap_covers_its_window_from_edge_to_edge():
    spots = kit_snack_gaps._rows_of(0, 90, 0, 60, 20)
    rows = sorted({y for _, y in spots})
    assert rows == pytest.approx([0, 21, 42, 63])
    for y in rows:
        xs = [x for x, row in spots if row == y]
        assert xs[0] <= 15 and 90 - 30 < xs[-1] <= 98


def test_a_pack_title_has_its_flavor_band_unless_it_is_told_not_to(monkeypatch):
    monkeypatch.setattr(kit, "_MARKS", {"chips": "#123456,#abcdef"})
    with_band = "".join(kit_snack_gaps._title(0, 0, 200, 80, "Jerky"))
    without = "".join(kit_snack_gaps._title(0, 0, 200, 80, "Jerky", band=False))
    assert "#123456" in with_band and "#abcdef" in with_band
    assert "#123456" not in without and "Jerky" in without
