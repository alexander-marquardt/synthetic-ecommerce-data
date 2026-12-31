"""A label on a round container wraps round it (gen#737): it is not a flat sticker.

On ``tin``, ``bottle``, ``jar`` and ``tub`` (the pot) the label's top and bottom edges are arcs
of the container's rim ellipse; on the tin that is its own ``A88,20`` rim. The pot narrows to its
foot, so its label's sides lean in with it. Flat packs and clothing draw the same bytes as before.
"""

from __future__ import annotations

import dataclasses
import hashlib
import re

import pytest

from synthetic_ecommerce_data.domains.retail import (
    food_jar_looks,
    kit,
    kit_food_jars,
    kit_jar_foods,
    kit_jar_parts,
    sheet_extent,
    textured_looks,
)

FILL = kit.Fill(base="#c0392b")
ROUND = ("tin", "bottle", "jar", "tub")
#: The label panel's outline, as ``kit._panel`` draws it.
LABEL = f'fill="#ffffff" stroke="{kit.INK}" stroke-width="{kit.LW_DETAIL}"'
ARC = re.compile(r"A([\d.]+),([\d.]+) 0 0 ([01]) ([\d.]+),([\d.]+)")


def label(shape: str) -> str:
    return next(e for e in kit.shapes()[shape](FILL.base, FILL, "Soup") if LABEL in e)


def corners(d: str) -> list[tuple[float, float]]:
    """The outline's corners clockwise from top left: a path's move, then each arc's or line's
    end; a flat ``<rect>``'s four corners."""
    if d.startswith("<rect "):
        x, y, w, h = (
            float(re.search(f' {k}="([\\d.]+)"', d).group(1)) for k in ("x", "y", "width", "height")
        )
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    return [
        (float(x), float(y))
        for x, y in re.findall(r"[MLA](?:[\d.]+,[\d.]+ 0 0 [01] )?([\d.]+),([\d.]+)", d)
    ]


@pytest.mark.parametrize("shape", ROUND)
def test_a_round_containers_label_has_arced_top_and_bottom_edges(shape):
    el = label(shape)
    assert el.startswith("<path "), el
    arcs = ARC.findall(el)
    assert len(arcs) == 2, el
    (top_rx, top_ry, top_sweep, *_), (bot_rx, bot_ry, bot_sweep, *_) = arcs
    # both edges sag toward the viewer: left to right on top, right to left below
    assert (top_sweep, bot_sweep) == ("0", "1"), el
    # one rim's perspective: the tin's 20 over 88
    for rx, ry in ((top_rx, top_ry), (bot_rx, bot_ry)):
        assert float(ry) / float(rx) == pytest.approx(20 / 88, abs=0.01), el


def test_the_tins_label_edges_are_its_rim_arc():
    el = label("tin")
    assert [a[:2] for a in ARC.findall(el)] == [("88", "20"), ("88", "20")], el


@pytest.mark.parametrize("shape", ROUND)
def test_the_word_sits_in_the_middle_of_the_band_below_its_top_edge(shape):
    """The word is centered between the top edge's lowest point and the bottom corners."""
    el = label(shape)
    (x0, y0), (x1, _), _, (_, y3) = corners(el)
    rx, ry = (float(v) for v in ARC.findall(el)[0][:2])
    half = (x1 - x0) / 2
    sag = ry * (1 - (1 - (half / rx) ** 2) ** 0.5)
    drawn = "".join(kit.shapes()[shape](FILL.base, FILL, "Soup"))
    text = re.search(r'<text x="[\d.]+" y="([\d.]+)"[^>]*font-size="([\d.]+)"[^>]*>Soup<', drawn)
    middle = float(text.group(1)) - float(text.group(2)) * 0.35
    assert middle == pytest.approx((y0 + sag + y3) / 2, abs=0.1), shape


def test_the_pots_label_stays_inside_the_pot():
    """The tub's sides run from (88,198) to (100,334) (gen#1028); the label leans in with them."""
    (x0, y0), (x1, _), (x2, y2), (x3, y3) = corners(label("tub"))

    def left(y: float) -> float:
        return 88 + (y - 198) * 12 / 136

    for x, y in ((x0, y0), (x3, y3)):
        assert x >= left(y), (x, y)
    for x, y in ((x1, y0), (x2, y2)):
        assert x <= 400 - left(y), (x, y)
    assert x3 - x0 == pytest.approx(x1 - x2) and x3 > x0
    # the bottom edge is the pot's narrower rim: its half width shrinks by the same lean
    (top_rx, *_), (bot_rx, *_) = ARC.findall(label("tub"))
    assert float(bot_rx) == pytest.approx(float(top_rx) - (x3 - x0))


#: sha256 of each kit shape's plain and marked drawing, taken on main before gen#737: the
#: flat packs that carry a ``_panel`` and some clothing. The kit's own functions are drawn, not
#: ``SHAPES``, which another module may override (``kit_garments`` redraws ``jeans_straight``).
#: The dress's value is the one gen#1189 redrew.
#: The loaf left this set when synth#1126 moved it to ``kit_bread`` and drew it per crust and form.
UNCHANGED = {
    "box": "0f69b42a5d696978323706f6e74541e78db964ad3c311e712c8ff340bc76cc22",
    "box_wide": "1b95690ddf781a4350e9a75d519f5d74d30514567d4383d78a7a6926b96ecf55",
    "carton": "cd1690be65e0ea0c3e349cf3a2d8da123fbee3665a997cbfe8368451c13707db",
    "crisps_bag": "35822e795e33386b68adb76cb5a6d506eb2b31f0564e77f260a7eea310b14864",
    "tray": "fe1b5e7b1b307367a8a9ce8b7891456c5d1ae16b33519670351d9c0ad3076278",
    "cake": "36f09290b4cd1c45bd06bc1032164b749ecbf449d2b169ea2c54ae0a7f60c2d6",
    "round_produce": "d7ade352b0a115205aeac829d46b62a13e60589998fba858862153f002015dec",
    "tshirt": "e0a099ceda8617959450ef947ad0991f46351d121c0ab2d7563a8ca0fa5b6140",
    "dress": "f79168d1c3597b788b76df11cfe1dcfe7a602f5c34bd553d31786a3e95fae43f",
    "jeans_straight": "7d85ff1aac925524cd51e37e2399c86ce7252b3f3d6493c5c9bb1db5cdd26052",
    "coat": "c96c32c9397b41c01aaa8aca943342e54ab032ee33fae3185d5349b0317fc176",
}
MARKS = {"line": "Classic", "chips": "#ff0000,#00ff00"}


@pytest.mark.parametrize("shape", UNCHANGED)
def test_flat_packs_and_clothing_draw_the_same_bytes(shape):
    draw = getattr(kit, shape)
    plain = "".join(kit._drawn(draw, FILL.base, FILL, "Soup", None))
    marked = "".join(kit._drawn(draw, FILL.base, FILL, "Soup", MARKS))
    assert hashlib.sha256((plain + marked).encode()).hexdigest() == UNCHANGED[shape]


# The food jars of #1196 stand on the same idea: a label round a round jar, and pieces of its food
# inside the glass. The drawings of the products themselves are measured by
# ``tests/test_retail_pack_looks_748.py``.


def test_every_look_of_a_food_jar_has_a_drawing_and_every_drawing_a_look() -> None:
    named = {look for rows in food_jar_looks.LOOKS.values() for _, look in rows}
    assert named == set(kit_food_jars.DRAWINGS) == set(food_jar_looks.PACK_BOTTOMS)
    # another type sold in a jar has no look, and so keeps the plain jar
    assert food_jar_looks.look({"product_type": "Coffee", "title": "Jam Gift Jar"}) is None


#: A jar with a shoulder, sides that narrow and swell, and a round heel.
ROUND_JAR = kit_jar_parts.Jar(
    neck=80, top=60, collar=80, shoulder=130, half=120, foot=350, low=100, bulge=12
)


def test_a_jars_pieces_lie_inside_its_glass_and_are_the_same_on_every_call() -> None:
    laid = kit_jar_parts.spots(ROUND_JAR, 100, 330, 24, seed=3, margin=15)
    assert len(laid) > 40
    assert laid == kit_jar_parts.spots(ROUND_JAR, 100, 330, 24, seed=3, margin=15)
    assert laid != kit_jar_parts.spots(ROUND_JAR, 100, 330, 24, seed=4, margin=15)
    for x, y, _ in laid:
        assert 100 <= y <= 330
        # a piece is placed by its row, then nudged by up to a fifth of the step
        near = max(ROUND_JAR.width(y + d) for d in (-5, 0, 5))
        assert abs(x - ROUND_JAR.cx) <= near - 15 + 0.1, (x, y)


def test_a_jars_width_follows_its_neck_its_shoulder_its_sides_and_its_heel() -> None:
    assert ROUND_JAR.width(70) == ROUND_JAR.width(80) == 80
    assert 80 < ROUND_JAR.width(105) < ROUND_JAR.width(130) == 120
    assert ROUND_JAR.width(240) == pytest.approx(116)  # halfway: the mean of 120 and 100, swelled
    assert ROUND_JAR.width(350) == pytest.approx(80)  # the foot, less the heel


def test_a_jar_two_drawings_share_cannot_be_changed_by_one_of_them() -> None:
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(ROUND_JAR, "half", 10)  # noqa: B010


def test_a_jar_is_drawn_as_wide_as_it_says_and_its_contents_stay_inside_the_wall() -> None:
    def reach(d: str) -> tuple[float, float, float, float]:
        path = f'<path d="{d}" fill="#111111"/>'
        sheet = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{path}</svg>'
        box = sheet_extent.reach(sheet)
        assert box is not None
        return box

    outer = reach(ROUND_JAR.outline(ROUND_JAR.top))
    inner = reach(ROUND_JAR.outline(76, wall=6, floor=11))
    assert outer[0] + outer[2] == pytest.approx(400, abs=0.5)
    assert outer[2] - outer[0] == pytest.approx(240, abs=8)
    assert inner[0] >= outer[0] + 5 and inner[2] <= outer[2] - 5
    assert outer[1] == pytest.approx(60, abs=0.5) and inner[1] == pytest.approx(76, abs=0.5)
    assert inner[3] <= outer[3] - 10


def test_a_ribbed_lid_has_a_grip_and_a_rolled_one_an_edge() -> None:
    plain = kit_jar_parts.lid(200, 100, 50, 40, "#c0c0c0", rolled=False)
    assert (
        len(kit_jar_parts.lid(200, 100, 50, 40, "#c0c0c0", ribs=30, rolled=False)) == len(plain) + 1
    )
    assert len(kit_jar_parts.lid(200, 100, 50, 40, "#c0c0c0")) == len(plain) + 2


def test_a_food_is_drawn_in_its_color_where_it_is_put() -> None:
    drawn = kit_jar_foods.put(kit_jar_foods.berry, "#aa2244", 120, 80, 0.5, 30)
    assert drawn.startswith('<g transform="translate(120.0 80.0) rotate(30) scale(0.5)">')
    assert 'fill="#aa2244"' in drawn
    assert drawn != kit_jar_foods.put(kit_jar_foods.lemon, "#aa2244", 120, 80, 0.5, 30)


def _jar(look: str, paint: str = "#b8322f", accent: str = "#ffffff") -> str:
    fill = kit.Fill(base=paint, accent=accent)
    return kit.render("jar", fill, "Word", params={"look": look})


def test_only_a_food_sold_in_the_jar_shape_is_drawn_with_a_look_of_its_own() -> None:
    honey = {"product_type": "Honey", "title": "Clear Blossom Honey", "drawing": {"shape": "jar"}}
    assert textured_looks.look(honey) == "clear honey"
    assert textured_looks.look(honey | {"drawing": {"shape": "bottle"}}) is None
    assert textured_looks.look(honey | {"product_type": "Coffee"}) is None
    foundation = {"product_type": "Foundation", "title": "", "drawing": {"shape": "bottle"}}
    assert textured_looks.look(foundation) == "glass"


def test_a_pale_lid_is_printed_in_gingham_and_a_dark_one_is_plain() -> None:
    check = "stroke-linecap:butt"
    assert check in _jar("strawberry jam", accent="#ffffff")
    assert check not in _jar("strawberry jam", accent="#333333")


def test_cherries_lie_darker_than_their_jam_and_strawberries_paler() -> None:
    assert f'fill="{kit._shade("#b8322f", 0.14)}"' in _jar("cherry jam")
    assert f'fill="{kit._mix("#b8322f", "#ffffff", 0.1)}"' in _jar("strawberry jam")


def test_pickled_onions_stand_on_their_roots_and_strawberries_lie_every_way() -> None:
    def turns(look: str) -> list[int]:
        return [int(t) for t in re.findall(r"translate\([\d. ]+\) rotate\((-?\d+)\)", _jar(look))]

    onions, strawberries = turns("pickled onions"), turns("strawberry jam")
    assert max(onions[:20]) <= 9 and min(onions[:20]) >= -9
    assert max(strawberries) > 180


#: The digest of every food jar's drawing, in the order of the looks' names: a slice that changes
#: a part these jars share changes their pictures, and is to say so by a new digest here.
DRAWN = "32ddaa1ae6b470e731fdc75180d5a2d52e3a330e21382edd7d2d37db4183df0f"


def test_the_food_jars_change_only_on_purpose() -> None:
    digest = hashlib.sha256()
    for look in sorted(kit_food_jars.DRAWINGS):
        for label in ("Word", None):
            fill = kit.Fill(base="#b8322f", accent="#efe8d8")
            digest.update(kit.render("jar", fill, label, params={"look": look}).encode())
    assert digest.hexdigest() == DRAWN
