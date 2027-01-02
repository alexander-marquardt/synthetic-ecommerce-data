"""The bytes of each boxed good's drawing at fixed colors, and the parts they share (#1195).

A drawing is coordinates, and ``test_other_boxes_fill_1195.py`` reads only its cover, its counts and
its words. This holds each drawing of ``kit_boxed_bakes``, ``kit_boxed_car``,
``kit_boxed_chocolate``, ``kit_boxed_drinks``, ``kit_boxed_laundry``, ``kit_boxed_lunch`` and
``kit_boxed_sockets``, with the parts of ``kit_boxed_parts``, to the picture that was looked at. A
drawing changed on purpose: look at its picture, then paste the digest the failure prints."""

from __future__ import annotations

import hashlib

import pytest

from synthetic_ecommerce_data.domains.retail import (
    boxed_looks,
    kit_boxed_bakes,
    kit_boxed_car,
    kit_boxed_chocolate,
    kit_boxed_drinks,
    kit_boxed_laundry,
    kit_boxed_lunch,
    kit_boxed_parts,
    kit_boxed_sockets,
)
from synthetic_ecommerce_data.domains.retail.kit import Fill

PAINT = "#8a2f4a"
DRAWINGS = boxed_looks.drawings()
#: (look, what it is drawn with) -> the digest of its elements.
PICTURES: dict[tuple[str, str], str] = {
    ("battered fish carton", ""): "7c0aaf8f33675bdd",
    ("battered fish carton", "name=Fine Cookies"): "5dc277e695b8cc02",
    ("battered fish carton", "weight=280 g"): "103b018c18a5dd56",
    ("boot organizer", ""): "95c6843f84e5bd2a",
    ("boot organizer", "paint=#f2c230"): "a5bb74147bde0189",
    ("chocolate coin box", ""): "90694651432c580e",
    ("chocolate coin box", "name=Fine Cookies"): "8aedeb61261f5090",
    ("clip lunch box", ""): "81828721bbd771c4",
    ("coffee bean bag", ""): "cc10c6cb882995db",
    (
        "coffee bean bag",
        "origin=Kenyan;roast=Dark Roast Espresso Beans;weight=1 kg;valve=yes",
    ): "d7dc03da69ad5c40",
    ("coffee pod box", ""): "6cf92ff18916044a",
    ("coffee pod box", "origin=Kenyan;roast=Medium Roast;count=30"): "dde7ac0a9d93f201",
    ("compartment lunch box", ""): "cc83ae5c8068d32f",
    ("dark chocolate train", ""): "462eaeddc749055e",
    ("dark chocolate train", "name=Fine Cookies"): "7ef3a1c2b6a992db",
    ("descaler sachets", ""): "ee5a2f89a6c8f20b",
    ("descaler sachets", "name=Fine Cookies"): "499151ac72a32ef6",
    ("glove box organizer", ""): "6dbe93ed917832b1",
    ("ice lunch cooler", ""): "83b0212c7792a83f",
    ("jam cream biscuits", ""): "4236dd64390c0aa8",
    ("jam cream biscuits", "name=Fine Cookies"): "96100ed71e02becc",
    ("laundry powder box", ""): "282144fe966ce34d",
    ("laundry powder box", "scent=Ocean Breeze;washes=50"): "18ce070fbc947d7a",
    ("laundry powder box", "scent=Spring Meadow"): "2915997398d4711f",
    ("laundry sheet sleeve", ""): "7d6ddd0c46a50094",
    ("laundry sheet sleeve", "scent=Cherry Blossom"): "6f2be25fe03ceff3",
    ("laundry sheet sleeve", "scent=Sandalwood"): "505335d18749b751",
    ("lavender shortbread", ""): "2777e840103e54bc",
    ("lavender shortbread", "name=Fine Cookies"): "0176a5af1048bd7d",
    ("lemon ginger shortbread", ""): "e4bf36c86f731ab2",
    ("lemon ginger shortbread", "name=Fine Cookies"): "b31de7027dc49afa",
    ("milk chocolate train", ""): "f50688efe8c04b6e",
    ("milk chocolate train", "name=Fine Cookies"): "de09a4cc1bbdcab2",
    ("mug cake box", ""): "20d9669213868936",
    ("mug cake box", "name=Fine Cookies"): "3bd3b884c291e9e5",
    ("orange cookie carton", ""): "3cdab59b7f2f4cda",
    ("orange cookie carton", "name=Fine Cookies"): "3189473c75507ca3",
    ("orange cookie carton", "weight=200 g"): "d67c5e28f81a73af",
    ("raspberry shortbread", ""): "a7cd2814cf18ac05",
    ("raspberry shortbread", "name=Fine Cookies"): "c0503213e7610fbe",
    ("socket case", ""): "e8e45f9c7690225d",
    ("socket case", "metric=38;ratchets=1;extensions=1"): "e0ec75aaed55d562",
    ("socket case", "metric=44;imperial=44;ratchets=2;extensions=2;adaptors=2"): "01ce0b59b3981b33",
    ("strawberry cream biscuits", ""): "12615bff2d419507",
    ("strawberry cream biscuits", "name=Fine Cookies"): "fcaca5e76f8411ef",
    ("sugar carton", ""): "34cf4e7c3708fa5a",
    ("sugar carton", "kind=Caster;spout=yes;weight=1 kg;paint=#f4f1ea"): "20ee358c7ed846e2",
    ("tablet gift box", ""): "f365f87013f9f99a",
    ("tablet gift box", "name=Fine Cookies"): "43e1cf0ea6bf49ca",
}


def _drawn(look: str, own: str) -> str:
    params = dict(part.split("=") for part in own.split(";") if part)
    paint = params.pop("paint", PAINT)
    return "".join(DRAWINGS[look](paint, Fill("solid", paint, "#c98a2e"), "Name", **params))


@pytest.mark.parametrize(("look", "own"), PICTURES)
def test_a_drawing_is_the_one_that_was_looked_at(look, own):
    drawn = _drawn(look, own)
    assert "None" not in drawn
    assert hashlib.sha256(drawn.encode()).hexdigest()[:16] == PICTURES[look, own]


def test_every_drawing_is_held():
    modules = (
        kit_boxed_bakes,
        kit_boxed_car,
        kit_boxed_chocolate,
        kit_boxed_drinks,
        kit_boxed_laundry,
        kit_boxed_lunch,
        kit_boxed_sockets,
    )
    assert {look for look, _ in PICTURES} == set(DRAWINGS)
    assert sum(len(module.DRAWINGS) for module in modules) == len(DRAWINGS)


@pytest.mark.parametrize(
    ("text", "most", "lines"),
    [
        ("Cream Biscuits", 2, ["Cream Biscuits"]),
        ("All Butter Shortbread", 2, ["All Butter", "Shortbread"]),
        ("Strawberries and Cream Biscuits", 2, ["Strawberries and", "Cream Biscuits"]),
        ("Dark Roast Espresso Beans", 1, ["Dark Roast Espresso Beans"]),
        ("Shortbread-and-Lavender", 2, ["Shortbread-and-Lavender"]),
    ],
)
def test_a_name_is_set_in_lines_with_every_word(text, most, lines):
    got = kit_boxed_parts.lines_of(text, most)
    assert " ".join(got) == text
    assert got == lines


def test_words_are_centered_on_their_band_and_fit_it():
    one = kit_boxed_parts.words("Sugar", 100, 20, 200, 40, "#000000")
    assert one == [kit_boxed_parts._word("Sugar", 100, 40, 200, 32.8, "#000000")]
    assert kit_boxed_parts.words("", 100, 20, 200, 40, "#000000") == []
    two = kit_boxed_parts.words("All Butter Shortbread", 100, 0, 62, 60, "#000000")
    assert len(two) == 2 and all('font-size="10.0"' in line for line in two)


def test_print_is_pale_on_a_dark_pack_and_dark_on_a_pale_one():
    assert kit_boxed_parts.print_on("#2a2a2e") == kit_boxed_parts.CREAM
    assert kit_boxed_parts.print_on("#f2c230") == kit_boxed_parts.DARK
    assert (kit_boxed_parts.is_dark("#8b8b8b"), kit_boxed_parts.is_dark("#8c8c8c")) == (True, False)


def test_sockets_stand_in_rows_the_odd_ones_first():
    assert kit_boxed_sockets._rows(38, 10) == [10, 10, 9, 9]
    assert kit_boxed_sockets._rows(44, 15) == [15, 15, 14]
    assert kit_boxed_sockets._rows(10, 10) == [10]


def test_a_part_drawn_many_times_is_named_by_its_content():
    stamp, other = kit_boxed_parts.Stamp(["<g/>"]), kit_boxed_parts.Stamp(["<b/>"])
    assert stamp.name != other.name
    assert stamp.defs == f'<defs><g id="{stamp.name}"><g/></g></defs>'
    assert f'href="#{stamp.name}"' in stamp.at(1, 2, 3, 4, "coin")


def test_an_item_with_no_class_has_none():
    assert kit_boxed_parts.at(1, 2, ["<b/>"]).startswith("<g transform")
    assert kit_boxed_parts.at(1, 2, ["<b/>"], cls="pod").startswith('<g class="pod" transform')
