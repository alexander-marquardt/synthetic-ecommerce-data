"""The role play sets of the toy kit (:mod:`kit_toys`), lit and shaded (gen#1548): a play kitchen,
a tool bench, a doctor's case, a shop till and a tea set. The light is :mod:`kit_toy_light`'s."""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit_toy_light as light
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _line,
    _path,
    _shade,
    _tint,
)
from synthetic_ecommerce_data.domains.retail.kit_toy_parts import (
    BLACK,
    STEEL,
    WHITE,
    WOOD,
    _badge,
    _counts,
    _ell,
    _group,
    _rect,
    _shadow,
)

GREY = "#9a9ca0"
RED = "#d93b30"


def role_play(
    paint: str,
    fill: Fill,
    label: str | None,
    kind: str = "kitchen",
    counts: str = "",
    character: str = "",
) -> list[str]:
    """A play ``kitchen`` (hob, oven door, sink and tap), a ``tool_bench`` (pegboard of
    tools, a vice), a ``doctor``'s case and stethoscope, a ``shop_till`` (keys, screen,
    drawer, scanner) or a ``tea_set``, each piece of which is a ``class="piece"`` group."""
    if kind == "tea_set":
        drawn = _tea_set(paint, fill, counts)
    else:
        draw = {"tool_bench": _tool_bench, "doctor": _doctor, "shop_till": _till}
        drawn = draw.get(kind, _kitchen)(paint, fill)
    return [light.LIGHT, _shadow(200, 346, 170), *drawn, *_badge(character)]


def _kitchen(paint: str, fill: Fill) -> list[str]:
    door = _shade(fill.base, 0.12)
    out = [
        *light.box(66, 44, 256, 96, _tint(fill.base, 0.55), fill.base, 16, 10),
        *light.raised(88, 60, 104, 14, WOOD, 2),
        *light.ball(276, 84, 22, WHITE),
        _line("M276,84 L276,70 M276,84 L287,88", 1.8),
        *light.box(66, 158, 256, 184, paint, fill.base, 16, 0),
        light.wash_rect(66, 158, 256, 16, "fade"),
        *light.box(52, 138, 284, 22, WOOD, WOOD, 14, 12),
    ]
    for x in (116, 186):  # a hob ring, its red coil showing
        out += [
            *light.ball(x, 135, 31, BLACK, 7),
            _ell(x, 134, 19, 3.6, "none", 1.4).replace(INK, RED),
        ]
    out += [
        *light.ball(274, 134, 42, STEEL, 8),
        _ell(274, 135, 30, 4.6, _shade(STEEL, 0.35), 1),
        _line("M304,132 L304,104 Q304,92 290,92 L280,92 L280,100", 8),
        _line("M304,132 L304,104 Q304,92 290,92 L280,92 L280,100", 5, stroke=STEEL),
        _line("M302,130 L302,105 Q302,94 290,91", 1.4, stroke=WHITE),
        *(part for x in (94, 122, 150, 178) for part in light.ball(x, 176, 8, WHITE)),
        *light.raised(82, 192, 134, 138, door, 6),
        *light.raised(98, 218, 102, 72, "#3a3f4a", 6, 2),
        _path("M112,290 L150,218 L172,218 L134,290 Z", WHITE, 0, ' fill-opacity=".2"'),
        *light.raised(100, 201, 98, 8, STEEL, 4, 3),
        *light.raised(230, 192, 80, 138, door, 6),
        *light.raised(294, 240, 9, 34, STEEL, 4, 3),
    ]
    return out


def _tool_bench(paint: str, fill: Fill) -> list[str]:
    board, dark = _tint(fill.base, 0.6), _shade(fill.base, 0.15)
    out = [
        *light.box(60, 44, 268, 134, board, fill.base, 14, 10),
        *(f'<circle cx="{x}" cy="{y}" r="2.2" fill="{INK}" fill-opacity=".45"/>'
          for x in range(76, 326, 22) for y in range(58, 172, 22)),
        # a hammer, a saw and a spanner on their hooks
        light.cast(102, 80, 14, 74, 3, 5), *light.tube(102, 76, 14, 78, "#8a5a3a"),
        *light.raised(84, 66, 50, 22, GREY, 4, 4),
        '<g transform="translate(5 7)" opacity=".24">' + _path("M166,72 L252,72 L252,96 L172,134 Z", light.DARK, 0) + "</g>",
        _path("M166,72 L252,72 L252,96 L172,134 Z", STEEL, LW_DETAIL), light.wash("M166,72 L252,72 L252,96 L172,134 Z", "sheen"),
        *light.raised(248, 66, 26, 38, RED, 6, 4),
        light.cast(294, 72, 12, 84, 6, 5), *light.tube(294, 68, 12, 88, GREY, 6),
        *light.ball(300, 154, 11, GREY),
        # the bench: its back shelf, legs, drawers and top
        *light.box(78, 292, 242, 22, dark, fill.base, 8, 10),
        *light.tube(56, 206, 28, 138, paint), *light.tube(314, 206, 28, 138, paint),
        *light.face(84, 206, 230, 62, dark, 0), light.wash_rect(84, 206, 230, 18, "fade"),
    ]  # fmt: skip
    for x in (92, 202):
        out += [*light.raised(x, 214, 104, 46, paint, 4, 3), *light.ball(x + 52, 237, 7, STEEL)]
    out += [
        *light.box(36, 182, 316, 26, paint, fill.base, 14, 12),
        # the vice on the bench's left end
        _line("M36,160 L24,160", 6), _line("M36,159 L24,159", 3, stroke=STEEL),
        *light.ball(24, 160, 6, RED), *light.box(38, 146, 48, 30, GREY, GREY, 10, 8),
    ]  # fmt: skip
    return out


def _doctor(paint: str, fill: Fill) -> list[str]:
    cross = "M168,204 L202,204 L202,232 L230,232 L230,266 L202,266 L202,294 L168,294 L168,266 L140,266 L140,232 L168,232 Z"
    grip = "M136,130 L136,100 Q136,82 154,82 L224,82 Q242,82 242,100 L242,130"
    tubes = "M290,164 Q276,112 296,72 M290,164 Q330,120 336,72"
    hose = "M290,164 Q366,190 354,262 Q346,314 304,322"
    out = [
        _line(grip, 15), _line(grip, 11, stroke=_shade(fill.base, 0.3)),
        _line("M133,128 L133,100 Q134,79 154,79 L222,79", 2.4, ' stroke-opacity=".6"', WHITE),
        *light.box(36, 136, 288, 202, paint, fill.base, 24, 16),
        *light.face(36, 136, 288, 38, _shade(fill.base, 0.15), 1),
        light.wash_rect(37, 174, 286, 14, "fade"),
        *(part for x in (76, 262) for part in light.raised(x, 162, 34, 24, STEEL, 3, 3)),
        f'<g transform="translate(4 5)" opacity=".24">{_path(cross, light.DARK, 0)}</g>',
        _path(cross, WHITE, LW_DETAIL), light.wash(cross, "sheen"),
        f'<g transform="translate(5 7)" opacity=".22">{_line(hose, 7, stroke=light.DARK)}</g>',
        _line(tubes, 5, stroke=GREY), _line(hose, 8, stroke=BLACK),
        _line(hose, 2, ' stroke-opacity=".45" transform="translate(-1.6 -1.6)"', WHITE),
        *light.ball(296, 70, 7, BLACK), *light.ball(336, 70, 7, BLACK),
        light.wash_ell(306, 332, 32, 28, "spot"),
        *light.ball(300, 322, 24, STEEL), *light.ball(300, 322, 14, _tint(STEEL, 0.5)),
    ]  # fmt: skip
    return out


def _till(paint: str, fill: Fill) -> list[str]:
    body = "M62,140 L298,140 L326,280 L40,280 Z"
    scanner = "M330,178 L374,166 L382,194 L346,204 L354,242 L334,246 Z"
    out = [
        *light.tube(184, 82, 16, 60, GREY),
        *light.box(130, 34, 118, 54, "#3a3f4a", "#3a3f4a", 12, 8),
        *light.face(141, 45, 96, 32, "#8fc07a", 3),
        _path("M62,140 L76,128 L312,128 L298,140 Z", _tint(fill.base, 0.35), LW_DETAIL),
        _path("M298,140 L312,128 L340,268 L326,280 Z", _shade(fill.base, 0.38), LW_DETAIL),
        _path(body, paint),
        light.wash(body, "sheen"),
    ]
    for r in range(4):
        for c in range(5):
            key = _shade(WHITE, 0.04) if c < 4 else ("#5f9a4a", RED, "#f08a24", "#2f8fc4")[r]
            out += light.raised(88 + c * 38, 154 + r * 29, 30, 21, key, 4, 2)
    out += [
        *light.box(46, 304, 288, 40, _tint(fill.base, 0.5), fill.base, 10, 0),
        *light.box(30, 280, 312, 28, _shade(fill.base, 0.2), fill.base, 14, 9),
        light.wash_rect(46, 308, 288, 12, "fade"),
        *light.raised(168, 320, 56, 10, STEEL, 5, 2),
        *(part for x in (82, 112, 276, 304) for part in light.ball(x, 329, 11, "#e6c46a", 6)),
        _path(scanner, BLACK, LW_DETAIL),
        light.wash(scanner, "tube"),
        _line("M374,166 L382,194", 4, stroke=RED),
    ]
    return out


def _teapot(cx: float, base: float, paint: str) -> str:
    spout = f"M{cx + 62:.1f},{base - 30:.1f} Q{cx + 104:.1f},{base - 60:.1f} {cx + 108:.1f},{base - 112:.1f} L{cx + 126:.1f},{base - 116:.1f} Q{cx + 124:.1f},{base - 40:.1f} {cx + 66:.1f},{base - 4:.1f} Z"
    grip = f"M{cx - 64:.1f},{base - 98:.1f} Q{cx - 118:.1f},{base - 92:.1f} {cx - 106:.1f},{base - 54:.1f} Q{cx - 96:.1f},{base - 26:.1f} {cx - 70:.1f},{base - 24:.1f}"
    body = f"M{cx - 52:.1f},{base - 2:.1f} Q{cx - 90:.1f},{base - 30:.1f} {cx - 78:.1f},{base - 74:.1f} Q{cx - 64:.1f},{base - 118:.1f} {cx:.1f},{base - 118:.1f} Q{cx + 64:.1f},{base - 118:.1f} {cx + 78:.1f},{base - 74:.1f} Q{cx + 90:.1f},{base - 30:.1f} {cx + 52:.1f},{base - 2:.1f} Z"
    return _group("piece", [
        light.wash_ell(cx + 10, base, 104, 9, "spot"),
        _path(spout, paint, LW_DETAIL), light.wash(spout, "tube"),
        _line(grip, 13), _line(grip, 9, stroke=BLACK), _line(grip, 2, ' stroke-opacity=".5" transform="translate(-2 -2)"', WHITE),
        _path(body, paint), light.wash(body, "ball"),
        *light.ball(cx, base - 118, 42, WHITE, 11), *light.ball(cx, base - 134, 10, WHITE),
    ])  # fmt: skip


def _jug(cx: float, base: float, paint: str) -> str:
    body = f"M{cx - 38:.1f},{base - 82:.1f} L{cx - 26:.1f},{base - 76:.1f} L{cx + 28:.1f},{base - 80:.1f} Q{cx + 22:.1f},{base - 52:.1f} {cx + 32:.1f},{base - 30:.1f} Q{cx + 36:.1f},{base - 8:.1f} {cx + 22:.1f},{base - 2:.1f} L{cx - 24:.1f},{base - 2:.1f} Q{cx - 38:.1f},{base - 10:.1f} {cx - 32:.1f},{base - 32:.1f} Q{cx - 22:.1f},{base - 56:.1f} {cx - 38:.1f},{base - 82:.1f} Z"
    grip = f"M{cx + 26:.1f},{base - 68:.1f} Q{cx + 56:.1f},{base - 58:.1f} {cx + 32:.1f},{base - 22:.1f}"
    return _group("piece", [
        light.wash_ell(cx + 6, base, 46, 7, "spot"),
        _line(grip, 8), _line(grip, 5, stroke=paint), _path(body, paint), light.wash(body, "tube"),
    ])  # fmt: skip


def _cup(cx: float, base: float, paint: str) -> str:
    body = f"M{cx - 32:.1f},{base - 58:.1f} L{cx + 32:.1f},{base - 58:.1f} Q{cx + 30:.1f},{base - 4:.1f} {cx:.1f},{base - 4:.1f} Q{cx - 30:.1f},{base - 4:.1f} {cx - 32:.1f},{base - 58:.1f} Z"
    grip = f"M{cx + 28:.1f},{base - 46:.1f} Q{cx + 50:.1f},{base - 40:.1f} {cx + 22:.1f},{base - 18:.1f}"
    return _group("piece", [
        _line(grip, 7), _line(grip, 4, stroke=paint), _path(body, paint, LW_DETAIL), light.wash(body, "tube"),
        _ell(cx, base - 58, 32, 7, _tint(WHITE, 0), LW_DETAIL), light.wash_ell(cx, base - 57, 27, 4.6, "fade"),
    ])  # fmt: skip


def _tea_set(paint: str, fill: Fill, counts: str) -> list[str]:
    """The set in its open display box: the pot and the jug on the upper shelf, the cups on their
    saucers on the lower one."""
    pots, cups, saucers, jugs = (_counts(counts, (1, 4, 4, 1)) + [0, 0, 0])[:4]
    out = [
        *light.face(28, 44, 344, 306, _tint(fill.base, 0.8), 4),
        light.wash_rect(28, 44, 344, 26, "fade"),
        light.wash_rect(28, 238, 344, 22, "fade"),
    ]
    for y in (218, 334):
        out += [
            _rect(24, y, 352, 20, WOOD, 2, LW_DETAIL, ' class="shelf"'),
            light.wash_rect(24, y, 352, 20, "sheen", 2),
        ]
    if jugs:
        out.append(_jug(72, 220, paint))
    if pots:
        out.append(_teapot(222, 220, paint))
    n = max(cups, saucers)
    xs = [70 + i * (258 / max(n - 1, 1)) for i in range(n)]
    for x in xs[:saucers]:
        dish = [light.wash_ell(x + 3, 334, 46, 7, "spot"), *light.ball(x, 328, 41, WHITE, 8)]
        out.append(_group("piece", dish))
    return [*out, *(_cup(x, 330, paint) for x in xs[:cups])]
