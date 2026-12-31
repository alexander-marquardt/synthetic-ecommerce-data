"""Underwear and nightwear shapes for the retail drawing kit (gen#208), and the marks they share.

Each type of :mod:`underwear_rows` has its own drawing: the kit's ink outline, the record's fill
(color and pattern) on the garment, so a shopper tells knickers from tights, a camisole from a
thermal vest and a dressing gown from a slip at thumbnail size. The drawings are in
:mod:`kit_textured_underwear` (gen#1200); this module lists what they show and holds the helpers
:mod:`kit_swimwear` and men's pants draw with too.

==============  ====================================================  ========================
shape           draws                                                 params
==============  ====================================================  ========================
knickers        full brief, high-waisted, high-leg, bikini, thong or  cut, trim
                shorts, with a waistband and two leg openings
tights          two legs joined at a waistband, sheer to opaque       denier, finish, control
vest            strappy, camisole, crop, sleeveless or thermal        style, trim
slip            a slim dress on thin straps, mini to full length      length, trim
shapewear       bodysuit, bra-friendly bodysuit, shorts or            type, seamless, control
                high-waisted brief
dressing_gown   an open wrap gown with sleeves, optionally belted     length, hood, belt, fabric
                and hooded
boxers          trunks, boxer shorts or Y-front briefs with a fly     fit
==============  ====================================================  ========================

A drawing never prints a size or a pack count: a style's sizes and packs share one image per
colorway, so a number on it would be wrong for all but one. Every param is a string with a
default, so each shape also draws bare. What a row states and the drawing can count is drawn
as that many marked groups, which ``tests/test_retail_underwear_208.py`` counts per record:
``waistband`` and ``leg-opening`` (knickers), ``leg`` and ``control-panel`` (tights),
``strap`` and ``sleeve`` (vests), ``strap`` and ``lace-trim`` (slips), ``strap``,
``seam-panel`` and ``control-band`` (shapewear), ``sleeve``, ``hood`` and ``belt``
(dressing gowns), ``leg`` and ``fly`` (boxers).

What a param changes in the outline or the opacity rather than a count (a knicker cut, a vest
style, a slip or gown length, a denier, a boxer fit) is held by
``tests/test_retail_underwear_drawn_values_245.py``: each distinct value of the attribute must
draw differently, and a longer garment must hang lower.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import INK, LW_DETAIL, Fill, _line, _path
from synthetic_ecommerce_data.domains.retail.kit_garments import _dark


def _g(cls: str, parts: list[str]) -> str:
    return f'<g class="{cls}">' + "".join(parts) + "</g>"


def _f(v: float) -> str:
    return f"{v:.1f}"


def _band(x0: float, x1: float, y0: float, y1: float, paint: str, dip: float = 0) -> list[str]:
    """An elastic waistband: a strip with its stitch line, one ``waistband`` mark."""
    d = f"M{_f(x0)},{_f(y0)} Q200,{_f(y0 + dip)} {_f(x1)},{_f(y0)} L{_f(x1)},{_f(y1)} Q200,{_f(y1 + dip)} {_f(x0)},{_f(y1)} Z"
    mid = (y0 + y1) / 2
    return [_g("waistband", [
        _path(d, paint, LW_DETAIL + 0.4), _dark(d, 0.1),
        _line(f"M{_f(x0 + 5)},{_f(mid)} Q200,{_f(mid + dip)} {_f(x1 - 5)},{_f(mid)}", 1.1, ' stroke-dasharray="4 3"'),
    ])]  # fmt: skip


def _hi(fill: Fill) -> str:
    """A detail stroke that shows on the fill: the ink on a light one, white on a dark one."""
    if not fill.base.startswith("#"):
        return INK
    r, g, b = (int(fill.base[i : i + 2], 16) for i in (1, 3, 5))
    return INK if (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.4 else "#ffffff"


def _shadow(cy: float = 366, rx: float = 100) -> str:
    return ground_shadow.ellipse(200, cy, rx, 7)


SHAPES = ("knickers", "tights", "vest", "slip", "shapewear", "dressing_gown", "boxers")
