"""The tubs, pots and wrappers of the chilled and frozen shelf (gen#1195).

:mod:`tub_looks` says which product is drawn with which: a spread in a low oval tub, a butter in
its wrapper with one end turned back, an ice cream in a round carton with its scoops on the front, a
yogurt in foil-lidded pots or a large lidded tub. Each prints the SKU's own flavor, its range and
its size, and wears its brand's color. Each fills at least half of the product area at every size
and pack sold (``tests/test_tubs_fill_1195.py``).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_tub_parts as tub
from synthetic_ecommerce_data.domains.retail import tub_looks
from synthetic_ecommerce_data.domains.retail.kit import (
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    _tint,
    _word,
)
from synthetic_ecommerce_data.domains.retail.kit_dairy import YOGHURTS

BUTTER = "#f7e08c"
FOIL = "#ccd2d9"
WHITE = "#fafaf6"

#: An ice cream's flavor -> (its carton's color, the ice cream's, what lies beside its scoops, the
#: sauce rippled through it). The carton's color is the flavor's in the record.
ICES = {
    "Vanilla": ("#f2e6c8", "#fbf1d3", tub.vanilla, None),
    "Mint Choc Chip": ("#9bd3b0", "#bfe8cd", tub.mint, None),
    "Honeycomb": ("#d9a441", "#f8e3ae", tub.comb, None),
    "Lemon Sorbet": ("#f2d14b", "#fbf3b4", tub.lemon, None),
    "Coconut Dairy Free": ("#efe8d8", "#ffffff", tub.coconut, None),
    "Salted Caramel": ("#c48a3a", "#efcb92", tub.caramel, "#a5611b"),
    "Strawberries & Cream": ("#e8b9b3", "#fdf0e4", tub.strawberry, "#d2404f"),
}
#: The pieces in a scoop of these flavors.
PIECES = {"Mint Choc Chip": "#3c2114", "Honeycomb": "#c27d14"}


def _pieces(x: float, y: float, r: float, color: str) -> list[str]:
    spots = ((-0.5, -0.1), (-0.12, -0.55), (0.3, -0.3), (0.05, 0.05), (0.55, 0.12), (-0.38, 0.38), (0.22, 0.46), (-0.72, 0.2))
    return [
        _path(f"M{x + r * a:.1f},{y + r * b:.1f} l{r * 0.13:.1f},{-r * 0.07:.1f} l{r * 0.08:.1f},{r * 0.12:.1f} l{-r * 0.15:.1f},{r * 0.06:.1f} Z", color, 0.8, ' class="piece"')
        for a, b in spots
    ]  # fmt: skip


def ice_cream(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A round carton under a press-on lid: the flavor's color, its scoops and what is in it."""
    carton, ice, beside, sauce = ICES[flavor]
    rim, foot = (143.0, 30.0, 100.0), (119.0, 25.0, 330.0)
    body = tub.side(200, rim, foot)
    skirt = tub.side(200, (152, 32, 66), (152, 32, 98))
    scoops: list[str] = []
    for x, y, r in ((150, 292, 36), (206, 268, 38)):
        scoops += tub.scoop(x, y, r, ice)
        if sauce:
            scoops.append(tub.ripple(x, y, r, sauce))
        if flavor in PIECES:
            scoops += _pieces(x, y, r, PIECES[flavor])
    ink = tub.on(carton)
    return [
        *tub.stage(350, 132),
        *tub.lit(body, carton, extra=' class="carton"'),
        _path(tub.side(200, tub.across(rim, foot, 312), foot), trim, 1.6, ' class="trim"'),
        tub.over(tub.side(200, tub.across(rim, foot, 312), foot), "tub-round"),
        *scoops,
        tub.moved(beside(), 252, 294, 1.02),
        tub.over(tub.side(200, tub.across(rim, foot, 312), foot), "tub-round"),
        tub.shade(tub.side(200, (143, 30, 100), (142, 30, 109)), 0.2),
        *tub.panel_text(
            [
                (label or "Ice Cream", 151, 200, 32, ink),
                (flavor, 180, 206, 22, ink),
            ],
            200,
        ),
        *tub.line_name(200, 209, 180, ink, 13),
        *tub.chips(200, 346, 90),
        *tub.lit(skirt, trim, extra=' class="rim"'),
        _line(" ".join(tub.arc(200, (152, 32, y)) for y in (90, 94)), 1.4, ' stroke-opacity=".45"'),
        *tub.lit(tub.oval(200, 66, 152, 32), _tint(trim, 0.16), "tub-lid", extra=' class="lid"'),
        _line(tub.oval(200, 67, 138, 26.5), 1.6, ' stroke-opacity=".5"'),
        *([_word(pack_size, 200, 66, 120, 24, "#ffffff")] if pack_size else []),
        _highlight("M66,60 Q86,42 140,37", 4, 0.8),
        _highlight("M74,140 L92,300", 7, 0.5),
    ]  # fmt: skip


def spread(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A low oval tub of spread seen over its lid: a curl of butter, or the sunflower and leaves of a
    plant spread."""
    lid = tub.oval(200, 130, 166, 86)
    rim = tub.side(200, (166, 86, 130), (166, 86, 150))
    wall = tub.side(200, (156, 80, 146), (138, 70, 262))
    plant = flavor == "Plant Spread"
    ink = tub.on(fill.base)
    return [
        *tub.stage(332, 142),
        *tub.lit(wall, WHITE, extra=' class="tub"'),
        *tub.lit(tub.side(200, (152, 78, 178), (141, 72, 246)), paint, extra=' class="band"'),
        _path(tub.side(200, (152, 78, 178), (151, 77.5, 184)), trim, 1),
        _path(tub.side(200, (142, 72.5, 240), (141, 72, 246)), trim, 1),
        tub.shade(tub.side(200, (156, 80, 150), (155, 80, 162)), 0.2),
        *tub.panel_text([(flavor, 277, 200, 25, ink)], 200),
        *([_word(pack_size, 200, 300, 80, 17, ink)] if pack_size else []),
        *tub.lit(rim, trim, extra=' class="rim"'),
        *tub.lit(lid, paint, "tub-lid", extra=' class="lid"'),
        _path(tub.oval(200, 131, 150, 75), _tint(fill.base, 0.72), 1.8),
        tub.over(tub.oval(200, 131, 150, 75), "tub-lid"),
        _line(tub.oval(200, 131, 144, 71), 2.2, stroke=trim),
        _word(label or flavor, 200, 94, 200, 38),
        *tub.line_name(200, 125, 190, tub.GREY_TEXT, 13),
        tub.moved(_sunflower() if plant else _curl(), 200, 167, 1.05, 0.84),
        _highlight("M50,112 Q74,68 148,53", 5, 0.8),
        _highlight("M62,200 L70,246", 6, 0.65),
    ]


def _curl() -> list[str]:
    """Butter curls on a sprig, about the origin."""
    out: list[str] = []
    for x, y in ((-34, 4), (30, 6), (-2, -4)):
        d = f"M{x - 30},{y + 14} Q{x - 36},{y - 14} {x - 6},{y - 16} Q{x + 26},{y - 18} {x + 30},{y + 6} Q{x + 30},{y + 20} {x + 12},{y + 20} L{x - 18},{y + 20} Q{x - 28},{y + 20} {x - 30},{y + 14} Z"
        out += tub.lit(d, BUTTER, "tub-ball", 1.8, ' class="butter"')
        out.append(_line(f"M{x + 18},{y + 14} Q{x + 22},{y - 6} {x + 4},{y - 6} Q{x - 10},{y - 5} {x - 6},{y + 6} Q{x - 2},{y + 12} {x + 6},{y + 6} M{x - 24},{y + 10} Q{x - 26},{y - 8} {x - 6},{y - 11}", 1.8, ' stroke-opacity=".6"', "#a07a1c"))
    return out


def _sunflower() -> list[str]:
    """A sunflower between two leaves, about the origin: the oil a plant spread is made of."""
    petal = "M0,-9 Q-8,-22 0,-34 Q8,-22 0,-9 Z"
    leaf = "M12,6 Q36,-16 66,-4 Q48,22 12,6 Z"
    return [
        *tub.lit(leaf, "#4f8f3a", "tub-flat", 1.6),
        '<g transform="scale(-1 1)">', *tub.lit(leaf, "#4f8f3a", "tub-flat", 1.6), "</g>",
        *(f'<g transform="rotate({30 * k})">{"".join(tub.lit(petal, "#f4bd28", "tub-flat", 1.2))}</g>' for k in range(12)),
        *tub.lit(tub.oval(0, 0, 13, 13), "#5a3517", "tub-ball", 1.6, ' class="sunflower"'),
    ]  # fmt: skip


def butter(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A block of butter in its printed wrapper, the wrapper turned back at one end."""
    # the block: its front's corner and size, and the step to its back edge
    x0, y0, long, high, dx, dy = 28.0, 214.0, 258.0, 106.0, 84.0, -120.0
    x1, y1 = x0 + long, y0 + high

    def top(at: float, back: float) -> str:
        """The point ``at`` along the block and ``back`` across its top (0 front, 1 back)."""
        return f"{at + dx * back:.1f},{y0 + dy * back:.1f}"

    cut = 214.0  # where the wrapper ends
    face = f"M{x0},{y0} L{x1},{y0} L{x1},{y1} L{x0},{y1} Z"
    end = f"M{x1},{y0} L{top(x1, 1)} L{x1 + dx},{y1 + dy} L{x1},{y1} Z"
    upper = f"M{top(x0, 0)} L{top(x1, 0)} L{top(x1, 1)} L{top(x0, 1)} Z"
    wrap_face = f"M{x0 - 3},{y0} L{cut},{y0} L{cut - 7},{y0 + 26} L{cut + 5},{y0 + 52} L{cut - 5},{y0 + 80} L{cut + 3},{y1 + 3} L{x0 - 3},{y1 + 3} Z"
    wrap_top = f"M{x0 - 3},{y0} L{top(x0, 1)} L{top(cut, 1)} L{top(cut - 8, 0.75)} L{top(cut + 5, 0.5)} L{top(cut - 6, 0.24)} L{cut},{y0} Z"
    # the wrapper's lining, turned back over the pack and lying out on the table
    fold_top = f"M{top(cut, 1)} L{top(cut - 8, 0.75)} L{top(cut + 5, 0.5)} L{top(cut - 6, 0.24)} L{cut},{y0} L{cut - 27},{y0 - 12} L{top(cut - 34, 0.38)} L{top(cut - 22, 0.62)} L{top(cut - 34, 0.86)} Z"
    fold_face = f"M{cut},{y0} L{cut - 7},{y0 + 26} L{cut + 5},{y0 + 52} L{cut - 5},{y0 + 80} L{cut + 3},{y1 + 3} L{cut - 24},{y1 - 8} L{cut - 31},{y0 + 70} L{cut - 22},{y0 + 42} L{cut - 27},{y0 - 12} Z"
    spread_out = f"M{cut},{y1 - 4} L{x1 + 2},{y1 - 4} L{x1 + dx - 4},{y1 + dy + 4} L{x1 + dx + 6},{y1 + dy + 34} L{x1 + 58},{y1 - 10} L{x1 + 34},{y1 + 22} L{x1 - 22},{y1 + 14} L{cut + 22},{y1 + 24} Z"
    ink = tub.on(fill.base)
    portions = tub_looks.fifties(pack_size)
    marks = [x0 + long * k / portions for k in range(1, portions)]
    ticks = " ".join(f"M{x:.1f},{y1 - 13} L{x:.1f},{y1}" for x in marks if x < cut - 34)
    skew = f'<g transform="matrix(1 0 {dx / dy:.3f} 1 {x0 + dx:.1f} {y0 + dy:.1f})">'
    return [
        *tub.stage(y1 + 8, 160),
        *tub.lit(spread_out, FOIL, "tub-flat", 2, ' class="lining"'),
        _line(f"M{x1 + 34},{y1 + 22} L{x1 + 8},{y1 - 6} M{x1 + 58},{y1 - 10} L{x1 + 30},{y1 - 34} M{cut + 40},{y1 + 20} L{cut + 52},{y1 - 2}", 1.3, ' stroke-opacity=".5"'),
        *tub.lit(face, BUTTER, "tub-fall", extra=' class="butter"'),
        *tub.lit(end, _shade(BUTTER, 0.13), "tub-fall"),
        *tub.lit(upper, _tint(BUTTER, 0.35), "tub-flat"),
        _line(f"M{cut + 34},{y0 + 8} L{cut + 34},{y1 - 6} M{top(x1 - 12, 0.1)} L{top(x1 - 12, 0.9)}", 2, ' stroke-opacity=".5"', "#c9a63c"),
        *tub.lit(wrap_face, paint, "tub-fall", extra=' class="wrapper"'),
        *tub.lit(wrap_top, _tint(fill.base, 0.3), "tub-flat", extra=' class="wrapper-top"'),
        _path(f"M{x0 - 3},{y0 + 8} L{cut - 30},{y0 + 8} L{cut - 30},{y0 + 15} L{x0 - 3},{y0 + 15} Z", trim, 0.8),
        *([_line(ticks, 1.8, ' class="grams"', ink)] if ticks else []),
        # the print on the top, laid back with it
        skew,
        _path(tub.box(14, 12, 142, 96, 8), tub.PAPER, 1.4),
        _line(tub.box(19, 17, 132, 86, 5), 2, stroke=trim),
        *_stacked(label or "Butter", 85, 56, 122),
        "</g>",
        *tub.line_name(x0 + 80, y0 + 33, 140, ink, 13),
        *tub.panel_text([("" if flavor == label else flavor, y0 + 57, 134, 15, ink), (pack_size, y0 + 77, 90, 19, ink)], x0 + 80),
        tub.shade(f"M{cut - 27},{y0 - 12} L{cut - 22},{y0 + 42} L{cut - 31},{y0 + 70} L{cut - 24},{y1 - 8} L{cut - 34},{y1 - 6} L{cut - 40},{y0 + 68} L{cut - 32},{y0 + 40} L{cut - 36},{y0 - 6} Z", 0.18),
        *tub.lit(fold_top, _tint(FOIL, 0.35), "tub-flat", 2, ' class="lining"'),
        *tub.lit(fold_face, FOIL, "tub-flat", 2, ' class="lining"'),
        _highlight(f"M{top(x0 + 14, 0.06)} L{top(x0 + 14, 0.94)}", 4, 0.7),
        _highlight(f"M{cut - 18},{y0 + 6} L{cut - 14},{y0 + 40}", 2.6, 0.9),
    ]  # fmt: skip


def _stacked(text: str, cx: float, cy: float, width: float) -> list[str]:
    """``text`` with each word on a row of its own, centered on (cx, cy)."""
    words = text.split()
    size = 34.0
    return [
        _word(word, cx, cy + (i - (len(words) - 1) / 2) * size, width, size)
        for i, word in enumerate(words)
    ]


#: A yogurt's flavor -> what its pack shows beside the yogurt; a plain one shows the yogurt alone.
BESIDE = {
    "Strawberry": tub.strawberry,
    "Lemon Curd": tub.lemon,
    "Coconut": tub.coconut,
    "Honey": tub.honey,
    "Vanilla": tub.vanilla,
}


def _shown(flavor: str, x: float, y: float, size: float) -> list[str]:
    """The yogurt in its own color and what flavors it, about (x, y)."""
    out = [tub.moved(tub.swirl(YOGHURTS[flavor][0]), x, y, size)]
    if flavor in BESIDE:
        out.append(tub.moved(BESIDE[flavor](), x + 30 * size, y + 24 * size, size * 0.82))
    return out


def _foil_pot(cx: float, top: float, foot: float, a: float, b: float, pack: str) -> list[str]:
    """One white pot ``a`` half wide at its rim, its foil lid printed in the flavor's color."""
    ry = round(a * 0.34, 1)
    wall, base = (a - 3, ry, top + 4), (b, round(b * 0.3, 1), foot - 14)
    ribs = " ".join(tub.arc(cx, tub.across(wall, base, y)) for y in (top + 22, top + 30))
    tab = f"M{cx + a - 8:g},{top - 6:g} L{cx + a + 9:g},{top - 13:g} L{cx + a + 7:g},{top + 5:g} L{cx + a - 6:g},{top + 7:g} Z"
    return [
        *tub.lit(tub.side(cx, wall, base), WHITE, extra=' class="pot"'),
        _line(ribs, 1.4, ' stroke-opacity=".35"'),
        *tub.lit(tab, FOIL, "tub-flat", 1.6),
        *tub.lit(tub.side(cx, (a, ry, top), (a, ry, top + 6)), "#e6e9e8", width=2),
        *tub.lit(tub.oval(cx, top, a, ry), FOIL, "tub-lid", 2.4, ' class="foil"'),
        *tub.lit(tub.oval(cx, top, a * 0.84, ry * 0.82), pack, "tub-lid", 1.4),
        _highlight(f"M{cx - a * 0.8:.1f},{top - ry * 0.3:.1f} Q{cx - a * 0.6:.1f},{top - ry * 0.75:.1f} {cx - a * 0.1:.1f},{top - ry * 0.88:.1f}", 3, 0.9),
    ]


def yogurt(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A yogurt of ``flavor`` as the pack it is sold in: four pots in a card sleeve, or one tub."""
    drawn = {"4 x 125g": _four_pots, "500g": _large_tub}[pack_size]
    return ['<g class="dairy">', *drawn(label or "Yogurt", flavor, pack_size, trim), "</g>"]


def _four_pots(label: str, flavor: str, pack_size: str, trim: str) -> list[str]:
    """Two foil-lidded pots behind two, the front two held by the printed sleeve."""
    _, pack, _ = YOGHURTS[flavor]
    out = tub.stage(350, 150)
    for top, foot in ((104.0, 280.0), (166.0, 352.0)):
        for cx in (124.0, 276.0):
            out += _foil_pot(cx, top, foot, 72, 58, pack)
    sleeve = "M50,206 Q124,226 200,212 Q276,226 350,206 L340,322 Q276,342 200,328 Q124,342 60,322 Z"
    band = "M59,306 Q124,326 200,312 Q276,326 341,306 L340,322 Q276,342 200,328 Q124,342 60,322 Z"
    ink = tub.on(pack)
    return [
        *out,
        *tub.lit(sleeve, pack, "tub-flat", extra=' class="sleeve"'),
        *tub.lit(band, trim, "tub-flat", 1.4),
        _line("M200,212 L200,328", 1.6, ' stroke-opacity=".4"'),
        *tub.panel_text([(label, 236, 176, 32, ink), (flavor, 262, 170, 21, ink)], 148),
        *tub.line_name(148, 290, 176, ink, 13),
        *_shown(flavor, 282, 258, 0.96),
        _word(pack_size, 262, 317, 90, 13, tub.on(trim)),
        *tub.chips(118, 317, 74),
        '<path class="gloss" d="M66,222 L72,300" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" stroke-opacity=".5"/>',
    ]  # fmt: skip


def _large_tub(label: str, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A large round tub under a snap-on lid, the label printed round it."""
    _, pack, _ = YOGHURTS[flavor]
    rim, foot = (142.0, 38.0, 112.0), (118.0, 31.0, 314.0)
    skirt = tub.side(200, (150, 41, 86), (150, 41, 112))
    ink = tub.on(pack)
    return [
        *tub.stage(343, 130),
        *tub.lit(tub.side(200, rim, foot), WHITE, extra=' class="tub"'),
        *tub.lit(tub.side(200, tub.across(rim, foot, 128), tub.across(rim, foot, 298)), pack, extra=' class="band"'),
        *tub.lit(tub.side(200, tub.across(rim, foot, 284), tub.across(rim, foot, 298)), trim, width=1.4),
        tub.shade(tub.side(200, (142, 38, 112), (141, 38, 124)), 0.2),
        *tub.panel_text([(label, 184, 180, 32, ink), (flavor, 210, 180, 21, ink)], 200),
        *tub.line_name(200, 240, 200, ink, 12),
        *_shown(flavor, 208, 290, 0.84),
        *tub.chips(136, 319, 64),
        *tub.lit(skirt, pack, extra=' class="rim"'),
        _line(tub.arc(200, (150, 41, 107)), 1.4, ' stroke-opacity=".45"'),
        *tub.lit(tub.oval(200, 86, 150, 41), _tint(pack, 0.14), "tub-lid", extra=' class="lid"'),
        _line(tub.oval(200, 87, 134, 34), 1.6, ' stroke-opacity=".45"'),
        _word(pack_size, 200, 87, 150, 30, ink),
        '<path class="gloss" d="M66,78 Q92,54 150,49" fill="none" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" stroke-opacity=".85"/>',
        _highlight("M74,158 L88,282", 7, 0.5),
    ]


def _single_pot(paint: str, shown: list[str], size: float = 1) -> list[str]:
    """One pot of a multipack, a foil lid printed with its fruit: the pack lays four of them out."""
    wall, base = (112.0, 32.0, 116.0), (90.0, 26.0, 312.0)
    label = tub.side(200, tub.across(wall, base, 146), tub.across(wall, base, 294))
    return [
        *tub.stage(338, 100),
        *tub.lit(tub.side(200, wall, base), WHITE, extra=' class="pot"'),
        *tub.lit(label, paint, extra=' class="label"'),
        *shown,
        *tub.lit("M306,96 L338,84 L336,112 L308,116 Z", FOIL, "tub-flat", 2),
        *tub.lit(tub.side(200, (120, 36, 104), (120, 36, 114)), FOIL),
        *tub.lit(tub.oval(200, 104, 120, 36), FOIL, "tub-lid", extra=' class="foil"'),
        *tub.lit(tub.oval(200, 104, 104, 30), paint, "tub-lid", 1.6),
        _highlight("M94,96 Q116,78 166,72", 4.5, 0.9),
        _highlight("M102,158 L114,284", 6, 0.6),
    ]


def fruit_pot(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A fruit yogurt pot: whole strawberries on its label and its lid."""
    berries = [
        tub.moved(tub.strawberry(), x, y, s, turn=t)
        for x, y, s, t in ((158, 252, 1.05, -14), (242, 250, 1.05, 16), (200, 278, 1.3, 0))
    ]
    pot = _single_pot(paint, [*berries, _word(label or "Yogurt", 200, 197, 170, 38)])
    return [*pot, tub.moved(tub.strawberry(), 200, 100, 0.95, 0.62)]


def cream_pot(paint: str, fill: Fill, label: str | None, flavor: str, pack_size: str, trim: str) -> list[str]:
    """A strawberries and cream yogurt pot: a swirl of cream with a strawberry in it."""
    swirled = [
        tub.moved(tub.swirl("#fff8ec"), 194, 276, 1.3),
        tub.moved(tub.strawberry(), 236, 272, 1.05, turn=14),
    ]
    pot = _single_pot(paint, [*swirled, _word(label or "Yogurt", 200, 197, 170, 38)])
    return [*pot, tub.moved(tub.swirl("#fff8ec"), 192, 104, 0.85, 0.55), tub.moved(tub.strawberry(), 226, 100, 0.6, 0.42)]


DRAWINGS = {
    "butter wrap": butter,
    "cream yogurt pot": cream_pot,
    "fruit yogurt pot": fruit_pot,
    "ice cream tub": ice_cream,
    "spread tub": spread,
    "yogurt pack": yogurt,
}
