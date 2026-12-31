"""Orange dresses for the "orange" disambiguation demo (gen#1510).

``orange dress`` filters to the Dresses of Womens and of Kids > Girls with a Color of Orange, and
the catalogue held one orange dress, so a demo of "orange" the color beside "orange" the fruit had
nothing to show. The ceiling build now holds at least ten orange dress products, at least four in
each section, each in its sizes. A dress whose title names an orange shade is that shade in every
SKU and in its picture, so neither the color filter nor the shopper's eye is misled.
"""

from __future__ import annotations

import colorsys

import pytest

from retail_ceiling import ceiling_build

#: The orange values the catalogue already uses; the demo filters on the first.
ORANGE = "Orange"
ORANGES = (ORANGE, "Burnt Orange", "Bright Orange")
#: The two sections of ``orange dress`` and the word their titles lead with.
SECTIONS = {("Womens", "Dresses"): "Womens", ("Kids", "Girls", "Dresses"): "Girls"}


def _section(doc: dict) -> tuple[str, ...] | None:
    path = tuple(doc["category_path"])
    return next((s for s in SECTIONS if path[: len(s)] == s), None)


def _colors(doc: dict) -> set[str]:
    return {s["color"] for s in doc["skus"]}


@pytest.fixture(scope="module")
def dresses() -> list[dict]:
    """Every product in the two sections of ``orange dress``."""
    return [d for d in ceiling_build().records if _section(d)]


@pytest.fixture(scope="module")
def named(dresses: list[dict]) -> list[tuple[dict, str]]:
    """Each dress whose title leads with an orange shade after its section word, and the shade."""
    out = []
    for d in dresses:
        section = _section(d)
        assert section, d["product_id"]
        lead = SECTIONS[section]
        shade = next((c for c in ORANGES if d["title"].startswith(f"{lead} {c} ")), None)
        if shade:
            out.append((d, shade))
    return out


def test_at_least_ten_orange_dress_products_four_in_each_section(dresses: list[dict]) -> None:
    orange = [d for d in dresses if ORANGE in _colors(d)]
    by_section = {s: sum(_section(d) == s for d in orange) for s in SECTIONS}
    assert len(orange) >= 10, len(orange)
    assert by_section, "SECTIONS names no dress section"
    assert all(n >= 4 for n in by_section.values()), by_section


def test_a_dress_titled_orange_comes_in_its_sizes(named: list[tuple[dict, str]]) -> None:
    assert named, "no dress title names an orange shade"
    for d, _shade in named:
        sizes = {s["size"] for s in d["skus"]}
        assert len(sizes) >= 4, (d["title"], sorted(sizes))


def test_a_dress_titled_orange_is_that_shade_in_every_sku(named: list[tuple[dict, str]]) -> None:
    assert named, "no dress title names an orange shade"
    for d, shade in named:
        assert d["product_type"] == "Dress", d["title"]
        assert _colors(d) == {shade}, (d["title"], sorted(_colors(d)))


def test_a_dress_titled_orange_is_drawn_orange(named: list[tuple[dict, str]]) -> None:
    assert named, "no dress title names an orange shade"
    for d, _shade in named:
        base = d["drawing"]["base"].lstrip("#")
        r, g, b = (int(base[i : i + 2], 16) / 255 for i in (0, 2, 4))
        hue, _light, sat = colorsys.rgb_to_hls(r, g, b)
        assert 15 <= hue * 360 <= 40 and sat >= 0.5, (d["title"], d["drawing"]["base"])


def test_the_orange_dresses_include_a_shade_beside_plain_orange(
    named: list[tuple[dict, str]],
) -> None:
    shades = {shade for _d, shade in named}
    assert ORANGE in shades and shades - {ORANGE}, shades


def test_a_dress_titled_orange_says_its_shade_fit_and_sleeves(
    named: list[tuple[dict, str]],
) -> None:
    """The description agrees with the record: it names the shade of the title, says "close to the
    body" only for a Fitted dress, and "no sleeves" only for a Sleeveless one."""
    assert named
    for d, shade in named:
        attrs = {a["key"]: a["value"] for a in d["attributes"]}
        desc = d["description"].lower()
        assert f" in {shade.lower()}," in desc, (d["product_id"], desc)
        fitted = attrs["fit"] == "Fitted"
        assert ("close to the body" in desc) == fitted, (d["product_id"], desc)
        assert (f"{attrs['fit'].lower()} fit" in desc) != fitted, (d["product_id"], desc)
        sleeves = attrs["sleeve_length"].lower()
        word = "no sleeves" if sleeves == "sleeveless" else f"{sleeves} sleeves"
        assert word in desc, (d["product_id"], word, desc)
        assert ("no sleeves" in desc) == (sleeves == "sleeveless"), (d["product_id"], desc)
