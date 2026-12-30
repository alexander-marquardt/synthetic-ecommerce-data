"""Drawings of the six toy types of gen#424: a kite, a play kitchen, a dolls' house, a card game,
a marble run and a water gun, and gen#1130's trading card products. Each is its own shape and
registers itself with the kit.

==============  ==========================================  ==========================
shape           what it draws                               params
==============  ==========================================  ==========================
kite            a diamond, a delta, a parafoil of cells or  kind (diamond, delta,
                a wide stunt kite with two handles, on its  parafoil, stunt)
                line to a winder (gen#1209)
play_kitchen    a cooker with four rings, an oven door,     sink (yes, no)
                a shelf and, when it has one, a sink
dolls_house     an open-fronted house of rooms under a      floors (2, 3)
                pitched roof, with a front door
card_game       a tuck box with a fan of three cards        kind (family, party,
                before it, its pip marking the kind; a      strategy), theme
                themed game's name on the box (gen#960)
trading_cards   a trading card game's product (gen#1130):   form (booster_pack,
                a foil pack, a display box of packs, a      expansion, booster_box,
                deck, two decks on a mat, sleeves or a      starter_deck, battle_set,
                deck box                                    sleeves, deck_box), theme
marble_run      two towers of blocks on a base, a funnel    tiers (3, 4)
                and clear channels zig-zagging between
                them with marbles on them (gen#1209)
water_gun       a pistol, a blaster with a pump grip or a   kind (pistol, blaster,
                backpack tank with a hose and a nozzle,     backpack)
                each tank showing its water
==============  ==========================================  ==========================

No drawing prints a number: a style's sizes share one image. The kite, marble run, water gun and
trading card products fill half of the product area or more, lit and shaded (gen#1209,
``tests/test_toys_fill_1209.py``), and so does the card game (gen#1548,
``tests/test_games_texture_1548.py``).
"""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import dark_blues, ground_shadow
from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _tint,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim, _lit
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import _star

METAL, GLASS, WOOD = "#b9bdc4", "#cfe3ee", "#d9b98a"
#: A kite's wound line, a water gun's water and the marbles on a run (gen#1209).
LINE, WATER = "#f4f1ea", "#8cc4e8"
MARBLES = ("#f2c230", "#c8312e", "#3f6fb5")


def _box(x0: float, y0: float, x1: float, y1: float) -> str:
    """The path of the box from (x0, y0) to (x1, y1), for a lit or a shaded strip."""
    return f"M{x0:g},{y0:g} L{x1:g},{y0:g} L{x1:g},{y1:g} L{x0:g},{y1:g} Z"


def _winder(x: float, y: float) -> list[str]:
    """A kite's hand winder with its line wound on it: a wooden board notched at each end, lit
    on its left and shaded on its right, its top left at (x, y)."""
    board = (
        f"M{x:g},{y:g} L{x + 96:g},{y:g} L{x + 96:g},{y + 20:g} L{x + 84:g},{y + 30:g} "
        f"L{x + 96:g},{y + 40:g} L{x + 96:g},{y + 60:g} L{x:g},{y + 60:g} L{x:g},{y + 40:g} "
        f"L{x + 12:g},{y + 30:g} L{x:g},{y + 20:g} Z"
    )
    return [
        _path(board, WOOD),
        _rect(x + 22, y + 4, 52, 52, LINE, 3, 2),
        *(_line(f"M{x + 22:g},{y + 13 + i * 9:g} L{x + 74:g},{y + 11 + i * 9:g}", 1.2)
          for i in range(5)),
        _lit(_box(x + 2, y + 2, x + 18, y + 58), 0.35),
        _dim(_box(x + 78, y + 2, x + 94, y + 58), 0.18),
    ]  # fmt: skip


def kite(paint: str, fill: Fill, label: str | None, kind: str = "diamond") -> list[str]:
    """A kite as it is sold, across the product area, on its line to a hand winder (gen#1209).
    Each kind is lit on its upper left and shaded on its right half:

    * ``diamond``: four panels in two tones on a cross spar, a ribbon tail with bows;
    * ``delta``: a swept triangle on its spine and spreader, a keel and a tube tail;
    * ``parafoil``: a soft wing of open cells over a row of keels, bridled to one line;
    * ``stunt``: a wide swept wing with standoffs, on two lines to a pair of handles.
    """
    dark = _shade(fill.base, 0.3)
    pale = _tint(fill.base, 0.55)
    k = kind.lower()
    if k == "delta":
        out = [
            _path("M200,28 L372,292 L200,266 L28,292 Z", paint),
            _path("M200,28 L252,104 L200,96 L148,104 Z", pale, 2),
            _path("M200,124 L200,266 L250,320 Z", dark, 2),
            _path("M178,264 C182,292 222,292 262,304 C300,316 336,312 372,300 L372,354 "
                  "C330,368 290,364 250,350 C208,336 160,332 164,268 Z", pale, 2),
            _line("M28,292 L200,28 L372,292", 4.5),
            _line("M200,28 L200,266 M84,204 L316,204", 3),
            _lit("M196,44 L44,284 L92,278 L196,92 Z", 0.32),
            _dim("M200,28 L372,292 L200,266 Z", 0.16),
            _line("M250,320 C196,310 162,318 132,328", 2),
            *_winder(36, 298),
        ]  # fmt: skip
    elif k == "parafoil":
        out = [
            _path("M36,70 Q200,22 364,70 L372,204 Q200,184 28,204 Z", paint),
            _path("M36,70 Q200,22 364,70 L366,96 Q200,52 34,96 Z", dark, 2),
        ]
        for i in range(5):
            x = 64 + i * 68
            out.append(
                _path(f"M{x - 30},208 L{x + 30},206 L{x},262 Z", pale if i % 2 else paint, 2)
            )
            out.append(_line(f"M{x},262 L200,300", 1.4))
        out += [
            *(_line(f"M{x},{72 - (x - 200) ** 2 / 1400:.0f} L{x},{196 - (x - 200) ** 2 / 3200:.0f}",
                    2) for x in (98, 132, 166, 200, 234, 268, 302)),
            _lit("M44,98 L132,72 L132,196 L36,202 Z", 0.32),
            _dim("M268,62 L362,92 L370,202 L268,192 Z", 0.18),
            *_winder(152, 300),
        ]  # fmt: skip
    elif k == "stunt":
        out = [
            _path("M200,30 C270,62 346,138 372,236 L298,244 L200,224 L102,244 L28,236 "
                  "C54,138 130,62 200,30 Z", paint),
            _path("M200,30 C222,44 244,62 262,82 L200,224 L138,82 C156,62 178,44 200,30 Z",
                  pale, 2),
            _line("M28,236 C54,138 130,62 200,30 C270,62 346,138 372,236", 4.5),
            _line("M200,30 L200,224 M76,170 L324,170 M112,170 L146,232 M288,170 L254,232", 3),
            _lit("M196,46 L40,228 L92,232 L196,96 Z", 0.32),
            _dim("M200,30 C270,62 346,138 372,236 L298,244 L200,224 Z", 0.16),
            _line("M120,210 L100,288 M280,210 L300,288", 1.4),
        ]  # fmt: skip
        for x in (48, 260):
            out += [
                _rect(x, 284, 92, 72, "#f2c230", 12),
                _rect(x + 18, 296, 56, 48, LINE, 8, 2),
                _dim(_box(x + 70, 286, x + 90, 354), 0.18),
                _lit(_box(x + 2, 286, x + 14, 354), 0.35),
            ]
        return _label(out, label)
    else:
        out = [
            _path("M200,28 L370,128 L200,330 L30,128 Z", paint),
            _path("M200,28 L370,128 L200,128 Z", pale, 2),
            _path("M200,128 L200,330 L30,128 Z", pale, 2),
            _line("M200,28 L200,330 M30,128 L370,128", 3),
            _lit("M200,40 L50,128 L196,128 Z", 0.32),
            _dim("M200,28 L370,128 L200,330 Z", 0.16),
            _path("M200,326 C232,356 280,320 330,336 C346,342 360,344 372,344 L372,362 "
                  "C356,362 342,360 326,354 C280,340 236,376 196,342 Z", dark, 2),
            _line("M200,170 C170,230 150,290 132,322", 2),
            *_winder(36, 294),
        ]  # fmt: skip
    out.append(_highlight("M150,96 L190,64", 4, 0.6))
    return _label(out, label)


def play_kitchen(paint: str, fill: Fill, label: str | None, sink: str = "yes") -> list[str]:
    """A play kitchen: a cooker block with four rings, an oven door with a window and a handle,
    a shelf above and, with ``sink`` yes, a basin with a tap beside it."""
    dark = _shade(fill.base, 0.35)
    out = [
        _rect(70, 150, 260 if sink == "yes" else 190, 215, paint, 8),
        _rect(60, 128, 280 if sink == "yes" else 210, 28, _tint(fill.base, 0.3), 6),
        _rect(80, 40, 180 if sink == "yes" else 170, 14, WOOD, 4),
        _line("M95,54 L95,128 M245,54 L245,128", 4),
    ]
    for cx, cy in ((110, 141), (160, 141)):
        out.append(_ell(cx, cy, 20, 6, "#4b4f58", 2))
    out += [
        _rect(90, 200, 150, 140, dark, 6),
        _rect(105, 215, 120, 70, GLASS, 5),
        _line("M110,308 L220,308", 6, "", METAL),
    ]
    if sink == "yes":
        out += [
            _rect(250, 135, 70, 18, METAL, 4),
            _line("M285,135 L285,100 Q285,86 300,92", 5, "", METAL),
            _rect(250, 200, 70, 70, _tint(fill.base, 0.5), 6),
        ]
    return _label(out, label)


def dolls_house(paint: str, fill: Fill, label: str | None, floors: str = "2") -> list[str]:
    """A dolls' house with its front open: ``floors`` rooms stacked under a pitched roof, each
    with a window, and a front door on the ground floor."""
    n = 3 if str(floors) == "3" else 2
    h = 200 // n
    top = 340 - n * h
    out = [
        _path(f"M70,{top} L200,{top - 70} L330,{top} Z", _shade(fill.base, 0.4)),
        _rect(250, top - 60, 24, 40, "#8a4b3a", 3),
    ]
    for i in range(n):
        y = top + i * h
        out += [
            _rect(80, y, 240, h, _tint(fill.base, 0.65), 2),
            _line(f"M200,{y} L200,{y + h}", 2),
            _rect(100, y + 14, 60, h - 34, GLASS, 3),
            _rect(240, y + 14, 60, h - 34, paint, 3),
        ]
    out += [
        _rect(172, 340 - 62, 56, 62, "#8a4b3a", 4),
        _ell(216, 310, 4, 4, METAL, 1.5),
        _line("M60,340 L340,340", 5),
    ]
    return _label(out, label)


def card_game(
    paint: str, fill: Fill, label: str | None, kind: str = "family", theme: str = ""
) -> list[str]:
    """A card game: a tuck box, its lit top and dark side showing, behind a fan of three cards, each
    on its own shadow (gen#1548). The kind is a pip on the cards and on an unnamed game's box:
    a round pip for family, a star for party, a square one for strategy. The kind may be a toy
    type's own words ("party card game", gen#960). A themed game's theme is on the box's panel,
    as its title shows it (gen#960)."""
    kind = kind.lower().removesuffix(" card game")
    ink, pip = {
        "party": ("#c8312e", _star(0, 0, 32, "#c8312e", LW_DETAIL)),
        "strategy": (dark_blues.NAVY, "".join(light.face(-23, -23, 46, 46, dark_blues.NAVY, 5))),
    }.get(kind, ("#c8312e", "".join(light.ball(0, 0, 26, "#c8312e"))))
    out = [
        light.LIGHT,
        ground_shadow.ellipse(206, 346, 168, 11),
        *light.box(44, 72, 182, 268, paint, fill.base, 22, 16),
        _path("M118,73 Q135,92 152,73 Z", _shade(fill.base, 0.38), LW_DETAIL),
        light.cast(58, 98, 154, 54, 6, 3),
        *_panel(58, 98, 154, 54, theme.title(), 24),
    ]
    if not theme:
        out.append(f'<g transform="translate(135 125) scale(.72)">{pip}</g>')
    out += [light.playing_card(x, 166, 114, 172, turn, pip, ink)
            for turn, x in ((-16, 112), (0, 172), (16, 226))]  # fmt: skip
    return _label(out, label)


def marble_run(paint: str, fill: Fill, label: str | None, tiers: str = "3") -> list[str]:
    """A marble run as it is sold, built (gen#1209): two towers of stacked blocks on a base board,
    a funnel on the left tower, ``tiers`` clear channels that zig-zag down between the towers,
    marbles on them and a cup at the foot. The blocks are lit on their left and shaded on their
    right, and the run stands on a ground shadow."""
    n = 4 if str(tiers) == "4" else 3
    tone = _tint(fill.base, 0.4)
    out = [
        ground_shadow.ellipse(200, 356, 176, 8),
        _rect(28, 318, 344, 38, WOOD, 6),
        _dim(_box(30, 340, 370, 354), 0.16),
    ]
    blocks = n + 1
    h = (318 - 64) / blocks
    for x in (36, 292):
        for i in range(blocks):
            y = 64 + i * h
            out += [
                _rect(x, y, 72, h, paint if i % 2 == 0 else tone, 4),
                _lit(_box(x + 2, y + 2, x + 14, y + h - 2), 0.32),
                _dim(_box(x + 50, y + 2, x + 70, y + h - 2), 0.2),
            ]
    out.append(_path("M28,30 L116,30 L98,64 L46,64 Z", tone))
    gap = 236 / n
    for i in range(n):
        y = 82 + i * gap
        ya, yb = (y, y + 34) if i % 2 == 0 else (y + 34, y)
        out += [
            _path(f"M108,{ya:g} L292,{yb:g} L292,{yb + 30:g} L108,{ya + 30:g} Z", GLASS, 2.6),
            _line(f"M108,{ya + 10:g} L292,{yb + 10:g}", 1.6),
            _dim(f"M108,{ya + 20:g} L292,{yb + 20:g} L292,{yb + 28:g} L108,{ya + 28:g} Z", 0.14),
        ]
        for j, color in enumerate(MARBLES[: 2 + i % 2]):
            t = 0.25 + j * 0.25
            cx, cy = 108 + 184 * t, ya + (yb - ya) * t - 1
            out += [_ell(cx, cy, 11, 11, color, 2), _ell(cx - 3, cy - 4, 3, 3, "#ffffff", 0)]
    out += [_path("M150,300 L250,300 L240,318 L160,318 Z", tone)]
    return _label(out, label)


def water_gun(paint: str, fill: Fill, label: str | None, kind: str = "pistol") -> list[str]:
    """A water gun seen from its side, across the product area (gen#1209): a ``pistol`` with a
    clear tank under the barrel, a ``blaster`` with a clear tank on top and a pump grip under a
    long barrel, or a ``backpack`` tank on its straps with a hose to a hand nozzle. Each tank
    shows its water; the body is lit along its top and shaded below, on a ground shadow."""
    dark = _shade(fill.base, 0.3)
    tone = _tint(fill.base, 0.35)
    k = kind.lower()
    if k == "backpack":
        out = [
            ground_shadow.ellipse(200, 356, 170, 8),
            _rect(30, 40, 160, 310, paint, 24),
            _rect(52, 92, 116, 220, GLASS, 10),
            _rect(54, 170, 112, 140, WATER, 8, 0),
            _rect(80, 28, 60, 20, dark, 5),
            _rect(30, 120, 160, 18, dark, 0, 2),
            _lit(_box(34, 52, 50, 338), 0.32),
            _dim(_box(166, 52, 186, 338), 0.2),
            _line("M190,270 C240,290 240,240 236,214", 9, "", "#4b4f58"),
            _rect(204, 150, 150, 56, paint, 12),
            _rect(350, 160, 22, 34, dark, 4),
            _path("M226,206 L286,206 L276,300 L226,300 Z", dark),
            _rect(236, 124, 70, 26, tone, 6),
            _lit(_box(208, 154, 350, 168), 0.32),
            _dim(_box(208, 188, 350, 204), 0.2),
        ]
    elif k == "blaster":
        out = [
            ground_shadow.ellipse(200, 356, 160, 8),
            _rect(56, 36, 210, 88, GLASS, 16),
            _rect(58, 74, 206, 48, WATER, 12, 0),
            _rect(28, 120, 324, 82, paint, 14),
            _rect(348, 142, 24, 40, dark, 5),
            _rect(214, 202, 128, 46, tone, 10),
            *(_line(f"M{x},206 L{x},244", 2) for x in (238, 262, 286, 310)),
            _path("M60,202 L146,202 L128,350 L40,350 Z", dark),
            _path("M146,202 C156,240 186,240 190,202", "none", 4),
            _lit(_box(32, 124, 348, 142), 0.32),
            _dim(_box(32, 180, 348, 200), 0.2),
            _highlight("M76,56 L236,56", 6, 0.6),
        ]
    else:
        out = [
            ground_shadow.ellipse(200, 356, 160, 8),
            _path("M48,92 L318,92 Q334,92 334,108 L334,196 L48,196 Q28,196 28,176 L28,112 "
                  "Q28,92 48,92 Z", paint),
            _rect(330, 122, 42, 40, dark, 6),
            _rect(96, 64, 96, 30, tone, 8),
            _rect(184, 196, 138, 112, GLASS, 14),
            _rect(186, 238, 134, 68, WATER, 12, 0),
            _path("M66,196 L164,196 L144,352 L40,352 Z", dark),
            _line("M164,214 Q176,250 184,250", 4),
            _lit(_box(32, 96, 330, 116), 0.32),
            _dim(_box(32, 172, 330, 194), 0.2),
            _highlight("M196,214 L196,290", 6, 0.6),
        ]  # fmt: skip
    return _label(out, label)


def _card_back(x: float, y: float, w: float, h: float, paint: str) -> list[str]:
    """A trading card face down: a white border round a painted back with a diamond on it."""
    cx, cy = x + w / 2, y + h / 2
    return [
        _rect(x, y, w, h, "#ffffff", 8),
        _rect(x + 8, y + 8, w - 16, h - 16, paint, 5, 2),
        _path(
            f"M{cx:g},{cy - h / 4:g} L{cx + w / 4:g},{cy:g} L{cx:g},{cy + h / 4:g} "
            f"L{cx - w / 4:g},{cy:g} Z",
            _tint(paint, 0.45),
            2,
        ),
    ]


def _foil_pack(x: float, y: float, w: float, h: float, paint: str, theme: str = "") -> list[str]:
    """A sealed foil booster pack: crimped strips at its top and bottom, a gloss streak and a
    panel, the theme on it when the pack is an expansion's. Its left is lit and its right
    shaded, the foil's curve (gen#1209)."""
    dark = _shade(paint, 0.3)
    teeth = 8
    step = w / teeth
    top = " ".join(
        f"L{x + (i + 0.5) * step:g},{y} L{x + (i + 1) * step:g},{y + 8}" for i in range(teeth)
    )
    right = x + w
    bottom = " ".join(
        f"L{right - (i + 0.5) * step:g},{y + h} L{right - (i + 1) * step:g},{y + h - 8}"
        for i in range(teeth)
    )
    out = [
        _path(f"M{x},{y + 8} {top} L{x + w},{y + h - 8} {bottom} Z", paint),
        _rect(x, y + 8, w, 16, dark, 0, 2),
        _rect(x, y + h - 24, w, 16, dark, 0, 2),
        _lit(_box(x + 4, y + 26, x + w * 0.22, y + h - 26), 0.3),
        _dim(_box(x + w * 0.7, y + 26, x + w - 4, y + h - 26), 0.18),
        _highlight(f"M{x + 18:g},{y + 44:g} L{x + 34:g},{y + h - 44:g}", 7, 0.45),
    ]
    if theme:
        return out + _panel(x + 14, y + h * 0.58, w - 28, 44, theme, 20)
    cx, cy = x + w / 2, y + h * 0.45
    return out + [_path(f"M{cx:g},{cy - 34:g} L{cx + 26:g},{cy:g} L{cx:g},{cy + 34:g} "
                        f"L{cx - 26:g},{cy:g} Z", _tint(paint, 0.55), 2.4)]  # fmt: skip


def trading_cards(paint: str, fill: Fill, label: str | None, form: str = "booster_pack",
                  theme: str = "") -> list[str]:  # fmt: skip
    """A deck-building trading card game's product (gen#1130), its ``form``: a foil
    ``booster_pack`` (an ``expansion`` pack shows its theme), a ``booster_box`` of pack tops in an
    open display box, a ``starter_deck`` of stacked cards with the top one face up, a
    ``battle_set`` of two decks on a play mat, ``sleeves``, a clear stack with a card half in it,
    or an upright ``deck_box`` with a flip lid. No form is the tuck box and fan of
    :func:`card_game`. Each is drawn across the product area, lit on its left and shaded on its
    right (gen#1209)."""
    dark = _shade(fill.base, 0.3)
    f = form.lower()
    if f == "booster_box":
        out = [ground_shadow.ellipse(200, 354, 176, 8), _rect(30, 116, 340, 100, dark, 6)]
        for i in range(6):
            px, py = 44 + i * 53, 76 + (i % 2) * 12
            tone = paint if i % 2 else _tint(paint, 0.3)
            out += [_rect(px, py, 48, 120, tone, 3, 2), _rect(px, py, 48, 12, dark, 0, 1.6)]
        out += [
            _rect(30, 196, 340, 154, paint, 6),
            *_panel(100, 240, 200, 64, theme or None, 26),
            _lit(_box(34, 200, 92, 346), 0.3),
            _dim(_box(296, 200, 366, 346), 0.18),
        ]
    elif f == "starter_deck":
        out = [ground_shadow.ellipse(200, 356, 150, 8)]
        for i in (3, 2, 1):
            out += [_rect(76 + i * 8, 30 + i * 8, 222, 300, "#ffffff", 10)]
        out += [
            _dim(_box(306, 48, 322, 352), 0.16),
            _rect(76, 30, 222, 300, paint, 10),
            _rect(94, 50, 186, 136, _tint(paint, 0.55), 5, 2),
            _rect(94, 200, 186, 114, "#ffffff", 5, 2),
            *(_line(f"M108,{y} L266,{y}", 2.4) for y in (226, 254, 282)),
            _lit(_box(80, 34, 92, 326), 0.32),
            _dim(_box(260, 34, 294, 326), 0.18),
        ]
    elif f == "battle_set":
        mat = _tint(fill.base, 0.5)
        out = [
            _rect(28, 176, 344, 180, mat, 18),
            _lit(_box(32, 180, 80, 352), 0.3),
            _dim(_box(318, 180, 368, 352), 0.16),
        ]
        for x in (52, 216):
            for i in (3, 2, 1):
                out.append(_rect(x + i * 6, 100 + i * 6, 132, 196, "#ffffff", 8))
            out += _card_back(x, 100, 132, 196, paint)
            out.append(_dim(_box(x + 98, 108, x + 124, 288), 0.16))
    elif f == "sleeves":
        out = [_rect(132 + i * 8, 92 + i * 8, 150, 230, GLASS, 8, 2) for i in (3, 2, 1)]
        out += _card_back(140, 50, 134, 200, paint)
        out += [
            _path(
                "M124,140 L290,140 L290,322 Q290,330 282,330 L132,330 Q124,330 124,322 Z",
                GLASS,
                2.6,
                ' fill-opacity="0.75"',
            ),
            _highlight("M140,160 L140,310", 6, 0.6),
        ]
    elif f == "deck_box":
        out = [
            ground_shadow.ellipse(200, 356, 150, 8),
            _path("M300,96 L348,64 L348,318 L300,350 Z", dark),
            _rect(72, 96, 228, 254, paint, 8),
            _path("M72,96 L120,64 L348,64 L300,96 Z", _shade(paint, 0.15)),
            _rect(72, 96, 228, 80, _shade(paint, 0.2), 8, 2),
            _rect(166, 156, 40, 36, METAL, 6, 2),
            *_panel(100, 236, 172, 72, None),
            _lit(_box(76, 180, 90, 346), 0.32),
            _dim(_box(262, 180, 296, 346), 0.2),
        ]
    else:
        out = [ground_shadow.ellipse(200, 356, 110, 7)]
        out += _foil_pack(94, 28, 212, 324, paint, theme if f == "expansion" else "")
    return _label(out, label)


SHAPES = {
    "kite": kite,
    "play_kitchen": play_kitchen,
    "dolls_house": dolls_house,
    "card_game": card_game,
    "trading_cards": trading_cards,
    "marble_run": marble_run,
    "water_gun": water_gun,
}
register(SHAPES)
