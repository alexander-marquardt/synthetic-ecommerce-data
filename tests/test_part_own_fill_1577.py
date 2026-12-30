"""A ``part`` with a fill of its own is painted in that fill (gen#1577).

Nine industrial types hand the record's color to their figure as the fill of a ``part``, and the
painter read a shape's own fill for a handle or a grip only: a red utility knife and a blue one
were the same picture. These tests read the painted SVG, not the figure's shapes, because the
shapes always differed by color and hid the fault.
"""

from __future__ import annotations

import pytest

from synthetic_ecommerce_data.core.drawing import draw_product
from synthetic_ecommerce_data.core.drawing.model import Figure
from synthetic_ecommerce_data.core.drawing.sheet import paint
from synthetic_ecommerce_data.core.drawing.style import house_style, material_hatch, part_fill

BRAND = "Kessingmoor"
RED, BLUE = "#c8322b", "#2f6db5"

#: One committed golden SKU's record per type that fills a ``part`` with its color.
RECORDS = {
    "cabinet_hinges": {"Style": "Butt", "Material": "Steel", "Length": "1-1/2 in."},
    "cabinet_knobs": {"Style": "Round", "Material": "Brass", "Diameter": '3/4"'},
    "levels": {
        "Shape": "Torpedo",
        "Material": "Aluminum",
        "Features": "Magnetic Edge",
        "Length": '9"',
    },
    "shelf_brackets": {"Style": "L-Shaped", "Material": "Steel", "Length": '4"'},
    "stud_finders": {
        "Style": "Edge Finding",
        "Indicator": "Single LED",
        "Application Modes": "Stud Scan, AC Scan",
        "Material": "ABS Plastic",
        "Scan Depth (In.)": '3/4"',
    },
    "tape_measures": {
        "Material": "ABS Plastic",
        "Lock": "Slide Lock",
        "Length": "10 ft",
        "Width": '1/2"',
    },
    "utility_hooks": {"Style": "Cup", "Material": "Steel", "Length": '1.000"'},
    "utility_knives": {
        "Style": "Retractable",
        "Material": "Aluminum",
        "Width": "19mm",
        "Number of Blades": "3",
    },
    "wall_anchors": {"Style": "Ribbed", "Material": "Nylon", "Length": '0.750"'},
}


def _svg(product_type: str, color: str) -> str:
    [(data, _)] = draw_product(product_type, BRAND, [{**RECORDS[product_type], "Color": color}])
    return data.decode("utf-8")


@pytest.mark.parametrize("product_type", sorted(RECORDS))
def test_the_picture_shows_the_color_the_record_states(product_type):
    red, blue = _svg(product_type, "Red"), _svg(product_type, "Blue")
    assert RED in red and BLUE not in red
    assert BLUE in blue and RED not in blue


def test_a_part_with_no_fill_of_its_own_keeps_the_material_color_and_both_keep_its_hatch():
    def painted(fill: str | None) -> str:
        figure = Figure()
        figure.rect(0.0, 0.0, 2.0, 1.0, "part", fill)
        hatch = material_hatch("Steel")
        assert hatch is not None
        return paint(figure, house_style(BRAND), steel, hatch, 100.0).decode("utf-8")

    steel = part_fill(None, "Steel")
    plain, red = painted(None), painted(RED)
    assert f'fill="{steel}"' in plain
    assert f'fill="{RED}"' in red and f'fill="{steel}"' not in red
    assert plain.count('fill="url(#') == red.count('fill="url(#') == 1
