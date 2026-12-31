"""A ground shadow reads its drawing once for all its leans (gen#1508).

:func:`.ground_shadow._footprint` measures one drawing at 21 angles. :func:`.sheet_extent.reaches`
walked the whole drawing again for each angle, reading every element's ``transform`` anew, so a
retail drawing cost 2.9 times the CPU it did before the redraws gave more drawings a shadow and
each more elements. Now the drawing is read once and placed at every angle at once; the boxes are
the same to the last bit (``test_reaches_is_reach_of_each_turn_read_once`` in
``test_retail_sheet_242.py``, and the image release's content digest).
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

import pytest

from synthetic_ecommerce_data.domains.retail import ground_shadow, sheet_extent

BODY = (
    '<defs><clipPath id="c"><rect x="0" y="0" width="60" height="40"/></clipPath>'
    '<path id="p" d="M10,20 C10,-30 90,-30 90,20 A30,15 20 0 1 40,60 Z"/></defs>'
    '<g transform="translate(30 10) scale(1.5)"><use href="#p"/>'
    '<rect x="5" y="5" width="80" height="30" clip-path="url(#c)"/>'
    '<g transform="rotate(12 40 40)"><circle cx="40" cy="40" r="9"/></g>'
    '<ellipse cx="50" cy="70" rx="40" ry="6"/></g>'
)
SVG = f'<svg xmlns="http://www.w3.org/2000/svg">{BODY}</svg>'


def test_a_drawing_measured_at_every_lean_reads_each_transform_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    angles = [0, *(a for lean in ground_shadow.LEANS for a in (lean, -lean))]
    read: list[str | None] = []
    real = sheet_extent._transform

    def counted(text: str | None) -> sheet_extent.Matrix:
        read.append(text)
        return real(text)

    monkeypatch.setattr(sheet_extent, "_transform", counted)
    sheet_extent.reaches(SVG, angles)
    elements = len(list(ET.fromstring(SVG).iter()))
    assert len(read) <= elements + len(angles), (
        f"{len(read)} transform reads for {elements} elements"
    )


ANGLES = [0, *(a for lean in ground_shadow.LEANS for a in (lean, -lean))]
PATH = "M10,20 C10,-30 90,-30 90,20 A30,15 20 0 1 40,60 Z"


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
    svg = '<svg xmlns="http://www.w3.org/2000/svg">{}</svg>'
    assert sheet_extent.reaches(svg.format(drawn), ANGLES) == sheet_extent.reaches(
        svg.format(same), ANGLES
    )


def test_a_clip_that_draws_nothing_lets_nothing_through() -> None:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg"><defs><clipPath id="e"/></defs>'
        '<rect x="5" y="7" width="80" height="30" clip-path="url(#e)"/></svg>'
    )
    assert sheet_extent.reaches(svg, [0, 12]) == [(0.0, 0.0, 0.0, 0.0)] * 2
