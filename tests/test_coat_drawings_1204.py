"""What each coat's drawing shows, and which coat gets which drawing (#1204).

These draw a garment straight from :mod:`kit_textured_coats` and read its elements: no build, so
each defect planted in the drawing modules is judged in seconds. ``tests/test_coats_fill_1204.py``
measures the built catalog's pictures."""

from __future__ import annotations

import re

import pytest

from synthetic_ecommerce_data.domains.retail import coat_looks, details, kit, textured_looks
from synthetic_ecommerce_data.domains.retail import kit_tailoring as parts
from synthetic_ecommerce_data.domains.retail import kit_textured_coats as coats

CAMEL, BLACK = "#c19a6b", "#2a2a2e"
SQUARE = "M-10,0 L10,0 L10,40 L-10,40 Z"


def _draw(look: str, color: str = CAMEL, **params: str) -> str:
    return "".join(coats.DRAWINGS[look](color, kit.Fill("solid", color), None, **params))


def _marks(svg: str, cls: str) -> int:
    """How many elements carry the class ``cls``."""
    return sum(cls in c.split() for c in re.findall(r'class="([^"]*)"', svg))


def _group(svg: str, cls: str) -> str:
    """The group of the class ``cls``, up to its own end."""
    start = svg.index(f'<g class="{cls}">')
    depth = 0
    for tag in re.finditer(r"<g\b[^>]*>|</g>", svg[start:]):
        depth += -1 if tag.group(0) == "</g>" else 1
        if depth == 0:
            return svg[start : start + tag.end()]
    raise AssertionError(f"the {cls} group never ends")


def _box(svg: str) -> tuple[float, float, float, float]:
    box = details._bbox(details._flat([svg]))
    assert box
    return box


def _columns(svg: str) -> int:
    return len(set(re.findall(r'<circle class="button" cx="([\d.]+)"', svg)))


# --- which product gets which drawing ------------------------------------------------------


@pytest.mark.parametrize(
    ("ptype", "title", "leaf", "want"),
    [
        ("Coat", "Mens Pure Wool Longline Coat", "Wool Coats",
         {"look": "overcoat", "length": "long", "breasted": "single", "weave": "felt"}),
        ("Coat", "Mens Melton Wool Double Breasted Coat", "Wool Coats",
         {"look": "overcoat", "length": "mid", "breasted": "double", "weave": "felt"}),
        ("Coat", "Womens Herringbone Regular Fit Wool Coat", "Wool Coats",
         {"look": "overcoat", "length": "mid", "breasted": "single", "weave": "herringbone"}),
        ("Coat", "Womens Boucle Relaxed Fit Wool Coat", "Wool Coats",
         {"look": "overcoat", "length": "mid", "breasted": "single", "weave": "boucle"}),
        ("Coat", "Mens Classic Belted Trench Coat", "Trench Coats",
         {"look": "trench", "length": "mid", "breasted": "double", "belt": "yes"}),
        ("Coat", "Blue Duffle Coat", "Trench Coats",
         {"look": "trench", "length": "mid", "breasted": "double", "belt": "no"}),
        ("Coat", "White Puffer Coat", "Pea Coats",
         {"look": "pea coat", "length": "short", "hood": "none", "weave": "felt"}),
        ("Coat", "Girls Hooded Wool Blend Pea Coat", "Coats & Jackets",
         {"look": "pea coat", "length": "short", "hood": "fixed", "weave": "felt"}),
        ("Coat", "Boys Longline Coated Cotton Rain Mac", "Coats & Jackets",
         {"look": "rain mac", "length": "long", "hood": "none"}),
        ("Coat", "Boys Hooded Recycled Polyester Parka", "Coats & Jackets",
         {"look": "cotton parka", "length": "mid", "hood": "fixed"}),
        ("Coat", "Boys Quilted Nylon Padded Coat", "Coats & Jackets",
         {"look": "padded coat", "length": "short", "hood": "none"}),
        ("Coat", "Girls Cotton Twill Quilted Jacket", "Coats & Jackets",
         {"look": "quilted jacket", "length": "short", "hood": "none"}),
        ("Coat", "Checked Car Coat", "Car Coats", {"look": "car coat"}),
        ("Jacket", "Mens Hooded Waterproof Jacket", "Waterproof Jackets",
         {"look": "shell", "collar": "hood", "lined": "no"}),
        ("Jacket", "Mens Insulated Waterproof Jacket", "Waterproof Jackets",
         {"look": "shell", "collar": "stand", "lined": "yes"}),
        ("Jacket", "Mens Shirt Collar Jacket", "Waterproof Jackets",
         {"look": "shell", "collar": "point", "lined": "no"}),
        ("Denim Jacket", "Belted Denim Jacket", "Denim Jackets",
         {"look": "trucker", "belt": "yes"}),
        ("Denim Jacket", "Red Plover Denim Jacket", "Denim Jackets",
         {"look": "trucker", "belt": "no"}),
    ],
)  # fmt: skip
def test_a_look_and_its_cut_are_read_from_the_record(ptype, title, leaf, want):
    rec = {
        "product_type": ptype, "title": title, "category_path": ["Womens", leaf],
        "drawing": {"shape": "coat"},
    }  # fmt: skip
    assert textured_looks.params(rec) == want
    assert textured_looks.look(rec) == want["look"]
    assert textured_looks.drawing(want) is coats.DRAWINGS[want["look"]]


def test_a_type_that_is_no_coat_has_no_look_in_the_shape():
    rec = {"product_type": "Cape", "title": "Wool Trench Coat", "drawing": {"shape": "coat"}}
    assert coat_looks.look(rec) is None
    assert coat_looks.params(rec) == {}
    assert textured_looks.params(rec) == {}


def test_every_look_a_record_can_get_has_a_drawing_and_every_drawing_a_record():
    named = {look for _, look in coat_looks.KINDS} | set(coat_looks.LOOKS.values())
    assert named == set(coat_looks.drawings())
    assert set(coat_looks.CUTS) <= named


# --- what a drawing shows ------------------------------------------------------------------


@pytest.mark.parametrize("look", ["overcoat", "trench", "pea coat"])
def test_a_coat_has_one_or_two_columns_of_buttons(look):
    assert _columns(_draw(look, breasted="single")) == 1
    assert _columns(_draw(look, breasted="double")) == 2


@pytest.mark.parametrize("hood", ["fixed", "none"])
@pytest.mark.parametrize(
    "look", ["pea coat", "rain mac", "padded coat", "quilted jacket", "cotton parka"]
)
def test_a_hood_is_drawn_when_the_cut_has_one(look, hood):
    svg = _draw(look, hood=hood)
    assert _marks(svg, "hood") == (hood == "fixed")
    assert _marks(svg, "fur") == _marks(svg, "hood-pack") == 0


def test_a_hood_stands_above_the_shoulders():
    for look in ("pea coat", "rain mac", "padded coat", "quilted jacket", "cotton parka"):
        svg = _draw(look, hood="fixed", length="short")
        body, hood = _box(_group(svg, "hem-short")), _box(_group(svg, "hood"))
        assert hood[1] < body[1] - 50, look
        assert body[0] < hood[0] and hood[2] < body[2], look


def test_a_fur_trim_and_a_packed_hood_are_drawn_as_such():
    trimmed = _draw("cotton parka", hood="faux_fur")
    assert _marks(trimmed, "fur") == _marks(trimmed, "hood") == 1
    assert "None" not in trimmed, "every tuft and hair has its points"
    ruff = _box(_group(trimmed, "fur"))
    assert ruff[1] < _box(_group(_draw("cotton parka"), "hood"))[1] + 8, "round the hood's edge"
    packed = _draw("rain mac", hood="packaway")
    assert _marks(packed, "hood-pack") == _marks(packed, "hood") == 1
    assert _marks(packed, "collar-stand") == 0
    hood, collar = _box(_group(packed, "hood")), _box(_group(packed, "hood-pack"))
    assert collar[3] - collar[1] < (hood[3] - hood[1]) * 0.6, "the hood stands over its collar"
    assert _box(_group(packed, "hem-mid"))[1] - hood[1] > 50, "a hood, not a high collar"
    assert "hood-pack" not in _draw("rain mac", hood="fixed")


def test_a_trench_has_a_belt_only_when_it_is_belted():
    belted, plain = _draw("trench", belt="yes"), _draw("trench", belt="no")
    assert (_marks(belted, "belt"), _marks(plain, "belt")) == (1, 0)
    for svg in (belted, plain):
        assert _marks(svg, "epaulette") == _marks(svg, "cuff-strap") == 2
        assert _marks(svg, "storm-flap") == 1
    waist = _box(_group(belted, "belt"))
    body = _box(_group(belted, "hem-mid"))
    assert 0.3 < (waist[1] - body[1]) / (body[3] - body[1]) < 0.55, "at the waist"


def test_a_denim_jacket_is_stitched_in_gold_and_belted_only_when_its_title_says():
    plain, belted = _draw("trucker"), _draw("trucker", belt="yes")
    assert (_marks(plain, "belt"), _marks(belted, "belt")) == (0, 1)
    assert plain.count(f'stroke="{coats.GOLD}"') >= 9
    assert "url(#weave-denim)" in plain
    assert _marks(plain, "stud") == 10, "six down the front, two on its pockets, two on its cuffs"
    assert _marks(plain, "pocket") == 2


@pytest.mark.parametrize("look", ["overcoat", "trench", "pea coat", "rain mac", "cotton parka"])
def test_a_longer_coat_hangs_further_below_its_cuffs(look):
    below = []
    for length in ("short", "mid", "long"):
        svg = _draw(look, length=length)
        assert _marks(svg, f"hem-{length}") == 1
        assert [c for c in re.findall(r'class="(hem-\w+)"', svg)] == [f"hem-{length}"]
        body = _box(_group(svg, f"hem-{length}"))
        k = coats.LENGTHS[length][0]
        cuff = max(
            _box(f'<path d="{d}"/>')[3]
            for d in re.findall(r'<path d="([^"]*)" fill="url\(#arm-light\)"/>', svg)
        )
        below.append((body[3] - cuff) / k)
    assert below[0] + 30 < below[1] < below[2] - 20, below


@pytest.mark.parametrize("look", ["overcoat", "trench", "pea coat", "rain mac", "cotton parka"])
@pytest.mark.parametrize("length", ["short", "mid", "long"])
def test_a_coat_keeps_a_coats_proportions(look, length):
    """A long coat is about twice as long as its shoulders are wide: none is squashed to fill."""
    body = re.findall(r'<path d="([^"]*)"', _group(_draw(look, length=length), f"hem-{length}"))[0]
    x0, y0, x1, y1 = _box(f'<path d="{body}"/>')
    left, right = parts.span(body, y0 + (y1 - y0) * 0.12)
    low, high = {"short": (1.3, 1.75), "mid": (1.65, 2.1), "long": (1.95, 2.6)}[length]
    assert low < (y1 - y0) / (right - left) < high


@pytest.mark.parametrize(
    "look", ["pea coat", "rain mac", "padded coat", "quilted jacket", "cotton parka"]
)
@pytest.mark.parametrize("length", ["short", "mid", "long"])
def test_a_coat_starts_near_the_sheets_top_with_a_hood_or_without(look, length):
    for hood in ("fixed", "none"):
        svg = _draw(look, length=length, hood=hood)
        pieces = [_box(f'<path d="{d}"/>') for d in re.findall(r'<path d="(M[^"]*Z)"', svg)]
        top = min(b[1] for b in pieces if b[3] > 24)
        assert 18 < top < 38, (hood, top)


def test_the_belt_of_a_trench_hides_none_of_its_buttons():
    svg = _draw("trench", belt="yes")
    paths = re.findall(r'<path d="([^"]*)"', _group(svg, "belt"))
    x0, y0, x1, y1 = _box(f'<path d="{paths[0]}"/>')
    rows = {float(y) for y in re.findall(r'class="button" cx="[^"]*" cy="([^"]*)"', svg)}
    assert len(rows) == 3
    assert all(y + 6 < y0 or y - 6 > y1 for y in rows), (rows, y0, y1)
    plain = _draw("trench", belt="no")
    assert len(set(re.findall(r'class="button" cx="[^"]*" cy="([^"]*)"', plain))) == 4


def test_a_hooded_parka_has_cords_at_its_hood_and_every_parka_at_its_waist():
    drawn = {h: _draw("cotton parka", hood=h) for h in ("fixed", "faux_fur", "none")}
    assert {h: _marks(svg, "toggle") for h, svg in drawn.items()} == {
        "fixed": 4, "faux_fur": 4, "none": 2,
    }  # fmt: skip


def test_a_shell_with_a_shirt_collar_has_its_two_points():
    cut = coats._cut("short", "none", 24)
    points = "".join(parts.point_collar(cut, CAMEL, None, 50))
    assert points in _draw("shell", collar="point")
    assert points not in _draw("shell", collar="stand")


@pytest.mark.parametrize("length", ["short", "long"])
@pytest.mark.parametrize(("look", "cls"), [("padded coat", "quilt"), ("quilted jacket", "diamond")])
def test_each_quilted_seam_and_its_light_end_inside_the_piece_they_are_sewn_on(look, cls, length):
    svg = _draw(look, length=length)
    lit = re.findall(r'<path d="(M[^"]*Z)" fill="url\(#(?:cloth|arm)-light\)"/>', svg)
    arms, trunk = lit[:2], re.findall(r'<path d="([^"]*)"', _group(svg, f"hem-{length}"))[0]
    strokes = [
        parts.outline(d.strip())
        for path in re.findall(r'<path d="([^"]*)" fill="none"', _group(svg, cls))
        for d in re.findall(r"M[^M]*", path)
    ]
    assert len(strokes) > 40
    sewn = {"arm": 0, "trunk": 0}
    for stroke in strokes:
        (x0, y0), (x1, y1) = stroke[0], stroke[-1]
        ends = [parts.span(trunk, y) for y in (y0, y1)]
        inside = [a - 1 <= x <= b + 1 for x, (a, b) in zip((x0, x1), ends, strict=True)]
        if all(inside):
            sewn["trunk"] += 1
            continue
        side = arms[0] if x0 + x1 < 400 else arms[1]
        for x, y, (left, right) in zip((x0, x1), (y0, y1), ends, strict=True):
            a, b = parts.span(side, y)
            assert a - 1 <= x <= b + 1, (look, stroke)
            assert x <= left + 1 or x >= right - 1, "under the body, where no seam shows"
        sewn["arm"] += 1
    assert min(sewn.values()) >= 12, sewn


def test_the_lights_of_a_quilted_jacket_lie_between_its_side_seams():
    svg = _draw("quilted jacket")
    lit = re.findall(r'<path d="([^"]*)" fill="none" stroke="#ffffff"', _group(svg, "diamond"))[0]
    assert len(re.findall("M", lit)) >= 40


def test_a_shell_jacket_has_the_collar_and_the_lining_of_its_cut():
    hooded, stand, shirt = (_draw("shell", collar=c) for c in ("hood", "stand", "point"))
    assert [_marks(s, "hood") for s in (hooded, stand, shirt)] == [1, 0, 0]
    tops = [_box(_group(s, "hem-short"))[1] for s in (hooded, stand, shirt)]
    assert tops[0] > tops[1] + 30 and tops[1] == tops[2], tops
    assert len({hooded, stand, shirt}) == 3
    assert (_marks(stand, "quilt"), _marks(_draw("shell", lined="yes"), "quilt")) == (0, 1)
    for svg in (hooded, stand, shirt):
        assert _marks(svg, "pocket") == _marks(svg, "cuff-tab") == 2


@pytest.mark.parametrize(("look", "cls"), [("padded coat", "quilt"), ("quilted jacket", "diamond")])
@pytest.mark.parametrize("length", ["short", "long"])
def test_the_quilting_stays_on_the_garment(look, cls, length):
    svg = _draw(look, length=length)
    seams = _box(_group(svg, cls))
    pieces = [
        _box(f'<path d="{d}"/>')
        for d in re.findall(r'<path d="([^"]*)" fill="url\(#(?:arm|cloth)-light\)"/>', svg)
    ]
    assert len(pieces) >= 6
    x0, x1 = min(b[0] for b in pieces), max(b[2] for b in pieces)
    assert x0 <= seams[0] and seams[2] <= x1, (seams, x0, x1)
    assert seams[2] - seams[0] > (x1 - x0) * 0.8, "on the sleeves too"
    assert seams[3] <= max(b[3] for b in pieces) and seams[1] >= min(b[1] for b in pieces)
    body = _box(_group(svg, f"hem-{length}"))
    assert seams[3] - seams[1] > (body[3] - body[1]) * 0.65, "from the chest to the hem"


def test_a_checked_car_coat_has_a_contrast_collar_and_a_plain_one_its_own():
    check = kit.Fill("gingham", CAMEL, "#2c477e")
    checked = "".join(coats.car_coat("url(#fill-p)", check, None))
    assert checked.count('fill="#2c477e"') == 2, "the two leaves of the collar"
    assert 'fill="#2c477e"' not in "".join(
        coats.car_coat(CAMEL, kit.Fill("solid", CAMEL, "#2c477e"), None)
    )
    assert _columns(checked) == 1 and _marks(checked, "button") == 4


@pytest.mark.parametrize("look", sorted(coats.DRAWINGS))
@pytest.mark.parametrize("color", [CAMEL, BLACK, "#ffffff"])
def test_a_garments_pieces_are_outlined_in_the_kits_ink(look, color):
    """A house style redraws ink strokes in its brand's color and leaves every other one (#849)."""
    svg = _draw(look, color)
    assert "None" not in svg
    pieces = re.findall(rf'<path d="[^"]*" fill="{color}" stroke="([^"]*)"', svg)
    assert len(pieces) >= 6
    assert set(pieces) == {kit.INK}
    for name in set(re.findall(r"url\(#([^)]+)\)", svg)):
        assert f'id="{name}"' in svg, f"{look} paints with {name} and never defines it"


@pytest.mark.parametrize("look", sorted(coats.DRAWINGS))
def test_every_coat_marks_its_own_hem_band(look):
    band = re.findall(r'<path d="([^"]*)"[^>]* class="part-hem"/>', _draw(look))
    assert len(band) == 1
    x0, y0, x1, y1 = _box(f'<path d="{band[0]}"/>')
    assert x0 < 200 < x1 and x1 - x0 < 260 and y0 > 260, (x0, y0, x1, y1)
    whole = [_box(f'<path d="{d}"/>') for d in re.findall(r'<path d="([^"]*)"', _draw(look))]
    assert y1 >= max(b[3] for b in whole if b[0] <= 200 <= b[2]) - 6, "at the very bottom"


# --- the shared parts ----------------------------------------------------------------------


def test_a_dark_cloth_gets_light_seams_and_a_light_line_along_its_outline():
    assert parts.is_dark("#4f5050") and not parts.is_dark("#505050")
    assert kit._mix(BLACK, "#ffffff", 0.42 * 0.8) == parts.seam(BLACK)
    assert kit._mix(CAMEL, "#000000", 0.42) == parts.seam(CAMEL)
    dark, pale = parts.cloth("M0,0 L9,9", BLACK), parts.cloth("M0,0 L9,9", CAMEL)
    assert (len(dark), len(pale)) == (3, 2)
    assert f'stroke="{parts.seam(BLACK)}"' in dark[-1]
    assert len(parts.cloth("M0,0 L9,9", "url(#check)")) == 2


def test_a_weave_lies_between_the_color_and_the_light():
    color, weave, light = parts.cloth("M0,0 L9,9", CAMEL, "twill", "arm-light", "part-hem")
    assert f'fill="{CAMEL}"' in color and 'class="part-hem"' in color
    assert 'fill="url(#weave-twill)"' in weave
    assert 'fill="url(#arm-light)"' in light
    assert set(parts.WEAVES) == {"felt", "herringbone", "boucle", "twill", "denim"}
    for kind, (edge, strokes) in parts.WEAVES.items():
        pattern = parts.weave(kind)
        assert f'id="weave-{kind}"' in pattern and f'width="{edge}"' in pattern
        assert pattern.count("<path ") == len(strokes)


def test_an_arm_is_lit_a_third_of_the_way_across_and_a_body_from_its_corner():
    arm, trunk = parts.light("a", 0.3, 0.4, across=True), parts.light("b", 0.3, 0.4)
    white = [re.findall(r'offset="([^"]*)" stop-color="#ffffff"', g)[0] for g in (arm, trunk)]
    assert white == ["0.3", "0"]
    body, sleeve = parts.cloth_light().split("</linearGradient>")[:2]
    assert ('id="cloth-light"' in body, 'id="arm-light"' in sleeve) == (True, True)
    assert 'offset="0.3"' in sleeve and 'offset="0.3"' not in body


def test_a_cut_places_the_garments_units_on_the_sheet_and_mirrors_them():
    cut = parts.Cut(0.5, 40, 340)
    assert cut.length == 600
    assert cut.xy(-100, 20) == (150, 50)
    assert cut.d("M-100,20 Q0,30 100,20 Z") == "M150.0,50.0 Q200.0,55.0 250.0,50.0 Z"
    own, other = cut.both("M-100,20 L-80,40")
    assert own == "M150.0,50.0 L160.0,60.0"
    assert other == "M250,50.0 L240,60.0"


def test_a_seam_ends_at_the_edges_of_its_piece():
    assert parts.span(SQUARE, 20) == (-10, 10)
    assert parts.span(SQUARE, 0) == (-10, 10)
    wide = parts.span("M-10,0 L10,0 Q30,20 10,40 L-10,40 Z", 20)
    assert wide[0] == -10 and wide[1] == pytest.approx(20)
    with pytest.raises(ValueError, match="lies at 41"):
        parts.span(SQUARE, 41)


def test_a_yoke_is_the_top_of_its_piece():
    for path in (SQUARE, "M10,0 L-10,0 L-10,40 L10,40 Z", "M-10,40 L-10,0 L10,0 L10,40 Z"):
        ring = parts.outline(parts.above(path, 15))
        assert {(x, y) for x, y in ring} == {(-10, 0), (10, 0), (-10, 15), (10, 15)}, path
        area = sum(
            a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1], strict=True)
        )
        assert abs(area) / 2 == 300, "the ring crosses itself"
    yoke = [(-10, 15), (-10, 0), (0, 0), (10, 0), (10, 15)]
    from_its_top = parts.outline(parts.above("M0,0 L10,0 L10,40 L-10,40 L-10,0 Z", 15))
    assert from_its_top in (yoke, yoke[::-1]), from_its_top


def test_the_open_neck_of_a_tailored_coat_shows_a_label_and_a_shirt_collars_does_not():
    cut, fill = parts.Cut(1, 40, 340), kit.Fill("solid", CAMEL)
    assert (len(parts.lining(cut, fill, 54)), len(parts.lining(cut, fill, 28))) == (4, 3)
    inside = [parts.lining(cut, kit.Fill("solid", c))[0] for c in (CAMEL, BLACK)]
    assert f'fill="{kit._shade(CAMEL, 0.4)}"' in inside[0]
    assert f'fill="{kit._tint(BLACK, 0.2)}"' in inside[1], "a darker one would not be seen"


def test_buttons_stand_out_from_a_dark_and_a_pale_cloth():
    assert parts.horn(BLACK) == kit._tint(BLACK, 0.24)
    assert parts.horn(CAMEL) == kit._shade(CAMEL, 0.55)


def test_a_patch_pocket_has_a_bag_under_its_flap_and_a_set_in_one_has_none():
    cut, fill = parts.Cut(1, 40, 340), kit.Fill("solid", CAMEL)
    flap, patch = (parts.flap_pocket(cut, CAMEL, None, fill, (-80, 180, 44), b) for b in (0, 60))
    assert len(flap) == len(patch) == 2
    deep = [_box(p[0])[3] - _box(p[0])[1] for p in (flap, patch)]
    assert deep[0] < 35 and deep[1] > 55, deep
