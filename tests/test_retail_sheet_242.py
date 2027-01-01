"""No retail drawing extends past its 400 x 400 sheet (gen#242).

The appliance tests of gen#202 count marks and refuse printed sizes, and a pedestal fan's lower
pole was drawn 148 units tall from y=286, ending at y=434: past its base and off the sheet, in all
four pedestal styles, with every drawing test green. Nothing measured where a drawing ends.

:mod:`sheet_extent` measures the geometry an SVG places (curves at their true extremes, through
every group's transform). The sweep renders every SKU image of every authored retail row on the
plain sheet a shape is drawn on (the house style later scales it into a frame, which would hide an
overrun of up to 28 % behind the shrink), and lists the rows whose drawing leaves it. The unit
tests hold the measure itself, with the pole drawn as the review found it.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

import pytest

from synthetic_ecommerce_data.domains.retail import (
    export,
    ground_shadow,
    image_release,
    scale,
    sheet_extent,
)

SHEET = 400.0
#: The sweep is cut into this many cases, so each one ends well inside the per-test limit.
PARTS = 8


def _svg(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">{body}</svg>'


def overruns(part: int) -> dict[str, tuple[float, str]]:
    """``product_id -> (worst overrun in units, its shape)`` for each row of one part of the
    templates with a SKU image that reaches past the sheet. An image is drawn once in a
    part, as :func:`image_release.image_files` does."""
    seen: set[str] = set()
    out: dict[str, tuple[float, str]] = {}
    for rec in scale.templates()[part::PARTS]:
        for sku in rec["skus"]:
            image = export.drawing_id(rec, sku)
            if image in seen:
                continue
            seen.add(image)
            past = sheet_extent.overrun(image_release.render(rec, sku, styled=False), SHEET)
            if past > out.get(rec["product_id"], (0.0, ""))[0]:
                out[rec["product_id"]] = (past, rec["drawing"]["shape"])
    return out


@pytest.mark.parametrize("part", range(PARTS))
def test_no_retail_drawing_extends_past_its_sheet(part: int) -> None:
    found = overruns(part)
    worst = sorted(found.items(), key=lambda kv: -kv[1][0])
    listing = "; ".join(f"{pid} ({shape}) by {past:.1f}" for pid, (past, shape) in worst)
    assert not found, (
        f"{len(found)} rows draw past the {SHEET:g} x {SHEET:g} sheet: {listing}. "
        "Draw the shape inside the sheet; do not widen the check."
    )


# --------------------------------------------------------------------------
# The measure
# --------------------------------------------------------------------------


def test_the_pedestal_fan_pole_of_the_review_is_off_the_sheet() -> None:
    pole = _svg('<rect x="190" y="286" width="20" height="148"/>')
    assert sheet_extent.reach(pole) == (190, 286, 210, 434)
    assert sheet_extent.overrun(pole) == pytest.approx(34)


def test_a_pole_ending_on_the_sheet_edge_is_inside() -> None:
    assert sheet_extent.overrun(_svg('<rect x="190" y="252" width="20" height="148"/>')) == 0


@pytest.mark.parametrize(
    ("body", "past"),
    [
        ('<rect x="-12" y="10" width="20" height="20"/>', 12),
        ('<rect x="10" y="-7" width="20" height="20"/>', 7),
        ('<rect x="380" y="10" width="30" height="20"/>', 10),
        ('<rect x="10" y="380" width="20" height="45"/>', 25),
    ],
)
def test_every_side_of_the_sheet_counts(body: str, past: float) -> None:
    assert sheet_extent.overrun(_svg(body)) == pytest.approx(past)


def test_rounding_in_the_drawing_numbers_is_not_an_overrun() -> None:
    assert sheet_extent.overrun(_svg('<rect x="390" y="10" width="10.4" height="20"/>')) == 0
    assert sheet_extent.overrun(_svg('<rect x="390" y="10" width="11" height="20"/>')) > 0


def test_reaches_is_reach_of_each_turn_read_once() -> None:
    """``reaches`` (one parse for every lean the ground shadow measures, #1182) gives, at each
    angle, the box ``reach`` gives the same drawing in a group turned by it."""
    body = (
        '<defs><clipPath id="c"><rect x="0" y="0" width="60" height="40"/></clipPath>'
        '<path id="p" d="M10,20 C10,-30 90,-30 90,20 A30,15 20 0 1 40,60 Z"/></defs>'
        '<g transform="translate(30 10) scale(1.5)"><use href="#p"/>'
        '<rect x="5" y="5" width="80" height="30" clip-path="url(#c)"/>'
        '<ellipse cx="50" cy="70" rx="40" ry="6"/></g>'
    )
    angles = [0, 3, -3, 12, -15, 45, -66, 90]
    turned = [sheet_extent.reach(_svg(f'<g transform="rotate({a})">{body}</g>')) for a in angles]
    assert sheet_extent.reaches(_svg(body), angles) == turned
    assert sheet_extent.reaches(_svg("<title>none</title>"), [0, 12]) == [None, None]


def test_a_path_is_measured_through_its_lines_and_relative_moves() -> None:
    assert sheet_extent.reach(_svg('<path d="M10,20 L50,20 l0,30 H5 V60 Z"/>')) == (5, 20, 50, 60)


def test_a_curve_is_measured_at_its_extreme_not_at_its_control_points() -> None:
    # The control points sit at y=-50; the curve itself reaches only y=-12.5.
    bowed = _svg('<path d="M100,100 C100,-50 300,-50 300,100"/>')
    box = sheet_extent.reach(bowed)
    assert box is not None
    assert box[1] == pytest.approx(-12.5)
    # A control point beyond the sheet whose curve stays inside is not an overrun.
    inside = _svg('<path d="M10,200 Q200,420 390,200"/>')
    assert sheet_extent.overrun(inside) == 0
    # A curve whose ends are inside and whose bulge is outside is one.
    assert sheet_extent.overrun(_svg('<path d="M10,300 C10,500 390,500 390,300"/>')) > 0


def test_a_quadratic_and_a_smooth_curve_are_measured() -> None:
    assert sheet_extent.reach(_svg('<path d="M0,0 Q50,100 100,0"/>')) == (0, 0, 100, 50)
    smooth = sheet_extent.reach(_svg('<path d="M0,0 C0,40 40,40 40,0 S80,-40 80,0"/>'))
    assert smooth is not None
    assert smooth[1] == pytest.approx(-30) and smooth[3] == pytest.approx(30)
    chain = sheet_extent.reach(_svg('<path d="M0,0 Q50,100 100,0 T200,0"/>'))
    assert chain is not None
    assert chain[1] == pytest.approx(-50) and chain[3] == pytest.approx(50)


def test_an_arc_is_measured_around_the_circle_it_runs_along() -> None:
    half = sheet_extent.reach(_svg('<path d="M100,200 A100,100 0 0 1 300,200"/>'))
    assert half is not None
    assert half[1] == pytest.approx(100, abs=0.1) and half[3] == pytest.approx(200, abs=0.1)
    assert half[0] == pytest.approx(100) and half[2] == pytest.approx(300)


def test_circles_and_ellipses_are_measured_by_their_radii() -> None:
    assert sheet_extent.reach(_svg('<circle cx="390" cy="50" r="15"/>')) == (375, 35, 405, 65)
    assert sheet_extent.reach(_svg('<ellipse cx="200" cy="200" rx="30" ry="10"/>')) == (
        170, 190, 230, 210)  # fmt: skip


def test_groups_move_and_scale_what_they_hold() -> None:
    moved = _svg('<g transform="translate(300 0)"><rect x="0" y="0" width="150" height="10"/></g>')
    assert sheet_extent.reach(moved) == (300, 0, 450, 10)
    scaled = _svg('<g transform="scale(.5)"><rect x="0" y="0" width="900" height="10"/></g>')
    assert sheet_extent.reach(scaled) == (0, 0, 450, 5)
    nested = _svg('<g transform="translate(100 0)"><g transform="translate(250 0)">'
                  '<rect width="10" height="10"/></g></g>')  # fmt: skip
    assert sheet_extent.reach(nested) == (350, 0, 360, 10)


def test_a_rotated_rect_is_measured_by_its_turned_corners() -> None:
    # A quarter turn clockwise about (200, 200) takes a bar to the right of it to below it.
    turned = _svg(
        '<g transform="rotate(90 200 200)"><rect x="250" y="190" width="100" height="20"/></g>'
    )
    assert sheet_extent.reach(turned) == pytest.approx((190, 250, 210, 350))


def test_an_ellipse_is_measured_through_a_turn() -> None:
    turned = _svg(
        '<g transform="rotate(90 200 200)"><ellipse cx="200" cy="200" rx="30" ry="10"/></g>'
    )
    assert sheet_extent.reach(turned) == pytest.approx((190, 170, 210, 230))
    moved = _svg('<g transform="translate(5 7)"><ellipse cx="50" cy="60" rx="30" ry="10"/></g>')
    assert sheet_extent.reach(moved) == pytest.approx((25, 57, 85, 77))


def test_a_large_arc_is_measured_around_its_own_center() -> None:
    # From (100, 200) to (200, 100) the long way round a circle centered on (100, 100).
    long_way = sheet_extent.reach(_svg('<path d="M100,200 A100,100 0 1 1 200,100"/>'))
    assert long_way == pytest.approx((0, 0, 200, 200), abs=0.1)
    short_way = sheet_extent.reach(_svg('<path d="M100,200 A100,100 0 0 1 200,100"/>'))
    assert short_way == pytest.approx((100, 100, 200, 200), abs=0.1)


def test_a_clipped_path_is_cut_to_its_clip() -> None:
    clipped = _svg('<clipPath id="c"><path d="M80,80 L320,80 L320,320 L80,320 Z"/></clipPath>'
                   '<path d="M-100,100 L500,300" clip-path="url(#c)"/>')  # fmt: skip
    assert sheet_extent.reach(clipped) == (80, 100, 320, 300)
    with pytest.raises(ValueError, match="names no clipPath"):
        sheet_extent.reach(_svg('<path d="M0,0 L9,9" clip-path="url(#nope)"/>'))


def test_a_definition_is_not_a_drawing() -> None:
    tile = _svg('<defs><pattern id="p"><rect width="900" height="900"/></pattern></defs>'
                '<rect width="400" height="400" fill="url(#p)"/>')  # fmt: skip
    assert sheet_extent.reach(tile) == (0, 0, 400, 400)


def test_a_drawing_with_nothing_drawn_reaches_nowhere() -> None:
    assert sheet_extent.reach(_svg("")) is None
    assert sheet_extent.overrun(_svg("")) == 0


@pytest.mark.parametrize(
    "body",
    [
        '<polygon points="0,0 500,0 500,9"/>',
        '<path d="M0,0 R5,5"/>',
        '<g transform="skewX(20)"><rect width="9" height="9"/></g>',
        '<line x1="10" y1="10" x2="450" y2="10"/>',
        '<polyline points="0,0 500,0"/>',
        '<use href="#a"/>',
        '<image href="a.png" width="9" height="9"/>',
        '<svg x="380" y="0" width="100" height="100"><rect width="50" height="50"/></svg>',
        '<rect width="50" height="50" style="fill:red;transform:translate(500px,0)"/>',
        '<clipPath id="c" transform="translate(400 0)"><rect width="400" height="400"/></clipPath>'
        '<rect width="50" height="50" clip-path="url(#c)"/>',
        '<clipPath id="c" clipPathUnits="objectBoundingBox"><rect width="1" height="1"/></clipPath>'
        '<rect width="50" height="50" clip-path="url(#c)"/>',
    ],
)
def test_what_the_measure_cannot_read_is_refused_not_skipped(body: str) -> None:
    with pytest.raises(ValueError, match="not read"):
        sheet_extent.reach(_svg(body))


def test_a_clip_bigger_than_the_sheet_still_flags_what_it_lets_through() -> None:
    wide = _svg('<clipPath id="c"><rect x="-100" y="0" width="900" height="400"/></clipPath>'
                '<rect x="300" y="0" width="300" height="50" clip-path="url(#c)"/>')  # fmt: skip
    assert sheet_extent.overrun(wide) == pytest.approx(200)


def test_text_is_not_measured() -> None:
    # Documented: a label is not geometry a shape places, so it is skipped, not measured.
    assert sheet_extent.reach(_svg('<text x="500" y="20">hi</text>')) is None


def test_a_glow_keeps_the_text_of_every_number_inside_the_sheet() -> None:
    from synthetic_ecommerce_data.domains.retail import kit_lighting

    inside = "M246.0,216.0 L346.0,216.0 L300.5,399.5 Z"
    assert f'd="{inside}"' in kit_lighting._glow(inside)
    held = kit_lighting._glow("M246.0,216.0 L451.5,216.0 L-3,410 Z")
    assert 'd="M246.0,216.0 L400,216.0 L0,400 Z"' in held


# --------------------------------------------------------------------------
# One reading for every lean (gen#1508)
# --------------------------------------------------------------------------

#: The angles :func:`.ground_shadow._footprint` measures one drawing at.
LEANED = [0, *(a for lean in ground_shadow.LEANS for a in (lean, -lean))]
PATH = "M10,20 C10,-30 90,-30 90,20 A30,15 20 0 1 40,60 Z"


def test_a_drawing_measured_at_every_lean_reads_each_transform_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    svg = _svg(
        '<defs><clipPath id="c"><rect x="0" y="0" width="60" height="40"/></clipPath>'
        f'<path id="p" d="{PATH}"/></defs>'
        '<g transform="translate(30 10) scale(1.5)"><use href="#p"/>'
        '<rect x="5" y="5" width="80" height="30" clip-path="url(#c)"/>'
        '<g transform="rotate(12 40 40)"><circle cx="40" cy="40" r="9"/></g>'
        '<ellipse cx="50" cy="70" rx="40" ry="6"/></g>'
    )
    read: list[str | None] = []
    real = sheet_extent._transform

    def counted(text: str | None) -> sheet_extent.Matrix:
        read.append(text)
        return real(text)

    monkeypatch.setattr(sheet_extent, "_transform", counted)
    sheet_extent.reaches(svg, LEANED)
    elements = len(list(ET.fromstring(svg).iter()))
    assert len(read) <= elements + len(LEANED), (
        f"{len(read)} transform reads for {elements} elements"
    )


@pytest.mark.parametrize(
    ("drawn", "same"),
    [
        ('<rect x="5" y="7" width="80" height="30"/>', '<path d="M5,7 H85 V37 H5 Z"/>'),
        (
            f'<path transform="translate(30 10) rotate(20)" d="{PATH}"/>',
            f'<g transform="translate(30 10) rotate(20)"><path d="{PATH}"/></g>',
        ),
        (f'<defs><path id="p" d="{PATH}"/></defs><use href="#p"/>', f'<path d="{PATH}"/>'),
        (
            '<ellipse transform="translate(30 10) rotate(20)" cx="9" cy="7" rx="40" ry="6"/>',
            '<g transform="translate(30 10) rotate(20)">'
            '<ellipse cx="9" cy="7" rx="40" ry="6"/></g>',
        ),
    ],
    ids=[
        "rect-is-its-corners",
        "own-transform-is-a-group's",
        "use-is-what-it-draws",
        "own-transform-of-an-oval",
    ],
)
def test_the_same_drawing_written_two_ways_reaches_the_same_at_every_lean(
    drawn: str, same: str
) -> None:
    assert sheet_extent.reaches(_svg(drawn), LEANED) == sheet_extent.reaches(_svg(same), LEANED)


def test_a_clip_that_draws_nothing_lets_nothing_through() -> None:
    svg = _svg(
        '<defs><clipPath id="e"/></defs>'
        '<rect x="5" y="7" width="80" height="30" clip-path="url(#e)"/>'
    )
    assert sheet_extent.reaches(svg, [0, 12]) == [(0.0, 0.0, 0.0, 0.0)] * 2


def test_a_group_reaches_what_all_the_points_of_its_paths_reach_to_the_last_bit() -> None:
    """Only the outer points of a group are placed at each lean; the box is the one that placing
    every point gives, exactly."""
    paths = [PATH, "M30,10 L50,12 L48,30 Z", "M-20,5 V45 H70", "M5,70 Q50,95 95,70 T120,60"]
    drawn = "".join(f'<path d="{d}"/>' for d in paths)
    svg = _svg(f'<g transform="translate(30 10) scale(1.5)">{drawn}</g>')
    points = [p for d in paths for p in sheet_extent._path_points(d)]
    want = []
    for angle in LEANED:
        turn = sheet_extent._transform(f"rotate({angle})")
        m = sheet_extent._mul(turn, sheet_extent._transform("translate(30 10) scale(1.5)"))
        xs, ys = zip(*(sheet_extent._apply(m, p) for p in points), strict=True)
        want.append((min(xs), min(ys), max(xs), max(ys)))
    assert sheet_extent.reaches(svg, LEANED) == want
    assert len(sheet_extent._outer(points)) < len(points) / 2


def test_a_group_reaches_what_it_draws_beside_its_plain_paths() -> None:
    svg = _svg(
        '<g><rect x="5" y="5" width="10" height="10"/><circle cx="100" cy="50" r="9"/>'
        '<path transform="translate(0 200)" d="M0,0 H9 V9 Z"/></g>'
    )
    assert sheet_extent.reach(svg) == (0, 5, 109, 209)
