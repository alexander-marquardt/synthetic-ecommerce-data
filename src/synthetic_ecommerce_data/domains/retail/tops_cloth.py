"""The cloth of the tops, shirts and knitwear of gen#1189, slice 3: its weave, its light, its seams.

:class:`Cloth` is one garment's material: the record's paint under a weave and under the light of a
T-shirt (:func:`kit_textured._light`), so the whole range is lit alike. The weaves are translucent
black or white lines, so a printed, striped or checked cloth still shows its own pattern.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from dataclasses import dataclass

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
)
from synthetic_ecommerce_data.domains.retail.kit_textured import _light
from synthetic_ecommerce_data.domains.retail.kit_textured_swimwear import (
    _dark_cloth,
    _lining,
    _seam,
)

LIGHT = "top-light"
STITCH = ' stroke-dasharray="4 3"'
#: cloth -> the size of its tile, its lines, and their width and opacity.
WEAVES = {
    "jersey": ('width="4" height="6"', "M0,0 L2,3 L0,6 M4,0 L2,3 L4,6", "0.5", "0.16"),
    "rib": ('width="7" height="7"', "M2,0 L2,7", "1.8", "0.26"),
    "slub": ('width="46" height="22"', "M0,2 L19,2 M27,5 L46,5 M6,9 L34,9 M0,13 L9,13 M17,16 L41,16 M3,20 L25,20", "1.1", "0.24"),
    "satin": ('width="9" height="9"', "M0,9 L9,0", "0.5", "0.1"),
    "crepe": ('width="11" height="11"', "M1,2 L3,4 M6,1 L8,2 M9,6 L10,8 M4,7 L5,9 M1,9 L2,10", "1", "0.24"),
    "crinkle": ('width="14" height="40"', "M3,0 Q7,10 3,20 Q-1,30 3,40 M10,0 Q6,8 10,18 Q14,30 10,40", "1.2", "0.28"),
    "voile": ('width="5" height="12"', "M1,0 L1,12 M3.5,0 L3.5,12", "0.5", "0.2"),
    "cord": ('width="10" height="10"', "M5,0 L5,10", "3.4", "0.24"),
    "waffle": ('width="13" height="13"', "M0,0 L13,0 M0,0 L0,13", "2.2", "0.24"),
    "sequin": ('width="12" height="12"', "M0,6 A6,6 0 0 0 12,6 M-6,0 A6,6 0 0 0 6,0 M6,0 A6,6 0 0 0 18,0", "1.2", "0.5"),
    "pinstripe": ('width="16" height="16"', "M8,0 L8,16", "1.3", "0.55"),
    "breton": ('width="22" height="22"', "M0,12 L22,12", "7", "1"),
    "pique": ('width="8" height="8"', "M0,0 L4,3 L8,0 M0,4 L4,7 L8,4", "0.9", "0.26"),
    "oxford": ('width="6" height="6"', "M0,1 L3,1 M3,4 L6,4 M1,3 L1,6 M4,0 L4,3", "0.9", "0.22"),
    "twill": ('width="7" height="7"', "M0,7 L7,0 M-1,1 L1,-1 M6,8 L8,6", "1.1", "0.26"),
    "herringbone": ('width="20" height="10"', "M0,10 L10,0 L20,10 M0,5 L5,0 M15,0 L20,5 M5,10 L10,5 L15,10", "1", "0.26"),
    "flannel": ('width="17" height="15"', "M1,3 L4,2 M8,1 L11,3 M13,7 L16,6 M3,9 L6,11 M10,12 L13,11", "1.3", "0.26"),
    "poplin": ('width="5" height="5"', "M0,2 L5,2", "0.5", "0.16"),
    "welt": ('width="6" height="6"', "M2,0 L2,6", "2", "0.36"),
    "cable": ('x="184" width="32" height="34"', "M5,0 C5,17 27,17 27,34 M27,0 C27,8 22,12 19,14 M13,20 C8,23 5,27 5,34 M1,0 L1,34 M31,0 L31,34", "2.8", "0.62"),
    "knit": ('width="10" height="8"', "M0.5,0 L5,5.5 L9.5,0 M0.5,8 L5,13.5 L9.5,8 M0.5,-8 L5,-2.5 L9.5,-8", "1.7", "0.3"),
    "fine": ('width="6" height="5"', "M0.5,0 L3,3.4 L5.5,0", "1", "0.28"),
}  # fmt: skip


@dataclass(frozen=True)
class Cloth:
    """One garment's ``paint`` and ``fill``, woven as ``weave``."""

    paint: str
    fill: Fill
    weave: str

    @property
    def thread(self) -> str:
        """The color of the weave's lines: light on a dark cloth, dark on a light one."""
        return "#ffffff" if _dark_cloth(self.fill) else _shade(self.fill.base, 0.5)

    @property
    def seam(self) -> str:
        """The thread of a seam or a fold, seen on a dark cloth and on a light one."""
        return _seam(self.fill)

    @property
    def lining(self) -> str:
        """The inside of the back, seen in an open neck."""
        return _lining(self.fill)

    @property
    def trim(self) -> str:
        """The contrast of a tipped or ringer edge: white on a dark cloth, navy on a light one."""
        return "#ffffff" if _dark_cloth(self.fill) else "#25304d"

    def defs(self, *more: str) -> list[str]:
        """The light, the weave, and any ``more`` weaves (a rib), laid over the paint of a piece."""
        out = [_light(LIGHT)]
        for weave in (self.weave, *more):
            size, lines, width, opacity = WEAVES[weave]
            thread = self.trim if weave == "breton" else self.thread
            out.append(
                f'<pattern id="{self._web(weave)}" {size} patternUnits="userSpaceOnUse">'
                f'<path d="{lines}" fill="none" stroke="{thread}" stroke-width="{width}"'
                f' stroke-opacity="{opacity}"/></pattern>'
            )
        return out

    def _web(self, weave: str) -> str:
        return f"{weave}-{self.thread[1:]}"

    def woven(self, d: str, weave: str = "", part: str = "") -> str:
        """``d`` in the lines of ``weave``, else the cloth's own."""
        over = f' class="part-{part}-over"' if part else ""
        return f'<path d="{d}" fill="url(#{self._web(weave or self.weave)})"{over}/>'

    def piece(self, d: str, part: str = "", width: float = 3.0, weave: str = "") -> list[str]:
        """A piece of the garment: the paint in its ink outline, the weave and the light. A named
        ``part`` is marked, and so is what lies over it, so :mod:`details` can color it."""
        mark, over = (f' class="part-{part}"', f' class="part-{part}-over"') if part else ("", "")
        return [
            _path(d, self.paint, width, mark),
            self.woven(d, weave, part),
            f'<path d="{d}" fill="url(#{LIGHT})"{over}/>',
            # an ink outline is lost on a dark cloth, so a fine light line runs along it
            *([_highlight(d, 1.1, 0.42, over)] if _dark_cloth(self.fill) else []),
        ]

    def stitch(self, d: str, part: str = "") -> str:
        """A row of stitching."""
        over = f' class="part-{part}-over"' if part else ""
        return _line(d, 1.2, f"{STITCH}{over}", self.seam)

    def crease(self, d: str, width: float = 1.4) -> str:
        """A soft line: a gather, a pleat or a seam."""
        return _line(d, width, ' stroke-opacity=".6"', self.seam)


def button(x: float, y: float, r: float, color: str = "#f7f5ef", part: str = "") -> str:
    """A sewn button: its rim, its light and its thread."""
    mark = f' class="part-{part}"' if part else ""
    ring = (
        f"M{x - r:g},{y:g} A{r:g},{r:g} 0 1 1 {x + r:g},{y:g} A{r:g},{r:g} 0 1 1 {x - r:g},{y:g} Z"
    )
    return _path(ring, color, 1.2, mark) + _line(
        f"M{x - 1.4:g},{y:g} L{x + 1.4:g},{y:g}", 1.3, stroke=INK
    )


def lifted(parts: list[str], dy: int) -> list[str]:
    """``parts`` moved ``dy`` down. The kit sets every ``top`` 6 lower than it is drawn."""
    return [f'<g transform="translate(0 {dy})">', *parts, "</g>"]
