"""Printers and ink for the retail drawing kit (gen#956, slice 3b).

=============  =========================================  =========================================
shape          draws                                      params
=============  =========================================  =========================================
printer        a printer body with a paper tray and a     printer_type (inkjet, laser),
               sheet coming out; ``laser`` is a deep      printer_function (photo, multifunction)
               box with a toner door, ``inkjet`` a low
               wide one; ``multifunction`` adds a
               scanner lid, ``photo`` a photo on the
               sheet
ink_cartridge  a cartridge whose ink window shows the     ink_yield (standard, xl),
               SKU's color; ``xl`` is a taller body with  ink_formula (dye, pigment)
               a long window; a drop on the label for
               ``dye``, a hatched band for ``pigment``
=============  =========================================  =========================================

Each param's values are the lower-cased attribute values of the spec rows. A derived style that
changes any of these params draws what it states (gen#512).

Each is drawn large, lit and shaded (gen#1210): a box seen from a little above and to its left, on
a ground shadow, so each covers half of the product area
(docs/retail-prototype/electronics-fill-1210.md).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_appliances import _shadow
from synthetic_ecommerce_data.domains.retail.kit_audio import _box, _face, _poly
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

#: The paper's white, the output slot's and the nozzle's dark plastic, a photo's sky and hill.
PAPER = "#fbfbf7"
SLOT = "#3a3b40"
SKY = "#7cc4e8"
HILL = "#5aa65a"
#: The cartridge's grey shell and the label's white.
SHELL = "#c9ccd2"
LABEL = "#f4f4f1"
#: A cartridge's contacts.
CONTACT = "#d9b45a"


def printer(paint: str, fill: Fill, label: str | None, printer_type: str = "inkjet",
            printer_function: str = "multifunction") -> list[str]:  # fmt: skip
    """A printer by ``printer_type``, with a scanner lid or a photo on its sheet."""
    laser = printer_type == "laser"
    x, y, w, h = (50.0, 136.0, 268.0, 172.0) if laser else (32.0, 168.0, 304.0, 138.0)
    dx, dy = 32.0, 36.0
    foot = y + h
    sheet = _poly((x + 46, foot - 24), (x + w - 46, foot - 24), (x + w - 22, foot + 40),
                  (x + 22, foot + 40))  # fmt: skip
    feed = _poly((x + 60, y - dy - 70), (x + w - 14, y - dy - 70), (x + w - 22, y - 16),
                 (x + 52, y - 16))  # fmt: skip
    out = [_shadow(200, 354, 160), *_face(feed, PAPER), *_box(x, y, w, h, dx, dy, paint, fill)]
    if printer_function == "multifunction":
        # the scanner's lid, over the whole top
        out += _face(_poly((x + 6, y - 4), (x + dx, y - dy), (x + w + dx - 6, y - dy),
                           (x + w - 4, y - 4)), _shade(fill.base, 0.4))  # fmt: skip
    if laser:
        out += _face(_poly((x + 20, y + 34), (x + w - 20, y + 34), (x + w - 20, y + 100),
                           (x + 20, y + 100)), _shade(fill.base, 0.3))  # fmt: skip
    else:
        out.append(_line(f"M{x + 16},{y + 48} L{x + w - 16},{y + 48}", 3.0))
    out += [
        _rect(x + 28, foot - 40, w - 56, 20, SLOT, 5, LW_DETAIL),
        _path(sheet, PAPER, LW_DETAIL),
    ]
    if printer_function != "multifunction":
        px, py = x + w / 2 - 62, foot - 8
        hill = (f"M{px},{py + 42} L{px + 42},{py + 16} L{px + 74},{py + 30} L{px + 124},{py + 10} "
                f"L{px + 124},{py + 42} Z")  # fmt: skip
        out += [_rect(px, py, 124, 42, SKY, 2, 1.0), _path(hill, HILL, 1.0)]
    out += [_ell(x + w - 24 - 20 * i, y + 18, 6, 6, _shade(fill.base, 0.5), 1.0) for i in range(3)]
    gloss = f"M{x + 12},{y + 40} C{x + 12},{y + 22} {x + 20},{y + 12} {x + 40},{y + 11}"
    out.append(_highlight(gloss, 5, 0.55))
    return _label(out, label)


def ink_cartridge(paint: str, fill: Fill, label: str | None, ink_yield: str = "standard",
                  ink_formula: str = "dye") -> list[str]:  # fmt: skip
    """An ink cartridge by ``ink_yield``, its window in the ink's color, marked by
    ``ink_formula``."""
    xl = ink_yield == "xl"
    x, y, w, h = (56.0, 58.0, 236.0, 276.0) if xl else (56.0, 106.0, 236.0, 228.0)
    shell = Fill("solid", SHELL, SLOT)
    out = [
        _shadow(200, 356, 140),
        _rect(x + 74, y + h - 4, 88, 22, SLOT, 4, LW_DETAIL),
        *_box(x, y, w, h, 46, 26, SHELL, shell),
        *_face(_poly((x + 20, y + 20), (x + w - 20, y + 20), (x + w - 20, y + 20 + h * 0.42),
                     (x + 20, y + 20 + h * 0.42)), paint),
        _rect(x + 20, y + 34 + h * 0.42, w - 40, h * 0.42, LABEL, 6, LW_DETAIL),
        *(_rect(x + w + 10, y + h * 0.3 + 16 * i, 24, 10, CONTACT, 2, 1.0) for i in range(4)),
    ]  # fmt: skip
    cx, cy = x + w / 2, y + 34 + h * 0.63
    if ink_formula == "pigment":
        out += [_line(f"M{cx - 64 + 22 * i},{cy + 26} L{cx - 42 + 22 * i},{cy - 26}", 4.0)
                for i in range(6)]  # fmt: skip
    else:
        out.append(_path(f"M{cx},{cy - 36} C{cx - 14},{cy - 14} {cx - 22},{cy} {cx - 22},{cy + 10} "
                         f"A22,22 0 1 0 {cx + 22},{cy + 10} "
                         f"C{cx + 22},{cy} {cx + 14},{cy - 14} {cx},{cy - 36} Z",
                         paint, LW_DETAIL))  # fmt: skip
    gloss = f"M{x + 34},{y + 70} C{x + 34},{y + 48} {x + 42},{y + 36} {x + 62},{y + 34}"
    out.append(_highlight(gloss, 5, 0.6))
    return _label(out, label)


SHAPES = {"printer": printer, "ink_cartridge": ink_cartridge}
register(SHAPES)
