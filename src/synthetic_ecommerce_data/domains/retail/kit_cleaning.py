"""Own-kind shapes for the cleaning packs, which were drawn as a tub (a yellow cup) or a plain bottle.

==============  ===============================================  ==========
shape           what it draws                                    params
==============  ===============================================  ==========
rim_block       a hanging cage clipped on a rim, a block in it   units
angled_bottle   a toilet cleaner: a bottle whose neck bends      kind
                forward to reach under a rim; ``kind="machine"``
                a washing machine cleaner's squat bottle
jug             a laundry jug: a grip hole, a cap in the         kind
                accent; ``kind="softener"`` a fabric
                conditioner's bottle under a dosing cap
squeeze_bottle  a waisted dish-soap bottle under a flip cap      --
==============  ===============================================  ==========

``jug`` and ``squeeze_bottle`` are gen#1028's (slice 2): liquid laundry detergent and fabric
softener, and dish soap, drew the plain ``bottle``, and their tablets, wipes and beads the
cup-like ``tub``. The bottle is the fill's base, the cap its accent.

A ``units`` param of ``"2"`` (a twin pack) draws two cages side by side. Every params
value is a string, as a style row's ``params`` carry it.

THE FILL (gen#1213, slice 1). Each pack is drawn large, a little from its left, so its side shows
in a shade of its base. The light falls across its front (:func:`_lit`, a gradient from a lit
left edge to a shaded right one, with a gloss stroke), and it stands on a ground shadow
(``class="ground"``), which the fill measure does not count. A jug and a rim block twin pack
paint over half the product area. A squeeze bottle and a toilet cleaner's bottle are narrower
than half the area's width at its full height, so their true outline cannot reach half
(``tests/test_fill_cleaning_1213.py`` names each one's floor). The pack scale keeps every smaller
size at its floor (:mod:`pack_scale_families.cleaning`).
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    PAPER,
    Fill,
    _highlight,
    _line,
    _panel,
    _path,
    _shade,
    _word,
    register,
)

#: The baseline every pack stands on.
BASE = 352.0
#: The light across a front face: lit at its left edge, clear in the middle, shaded at its right.
#: Bare, not in a ``<defs>``: a pack copies the drawing into its own ``<defs>`` (gen#1213).
_LIT_DEFS = (
    '<linearGradient id="cln-lit" x1="0" y1="0" x2="1" y2="0">'
    '<stop offset="0" stop-color="#ffffff" stop-opacity=".38"/>'
    '<stop offset=".42" stop-color="#ffffff" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000000" stop-opacity=".24"/></linearGradient>'
)
#: The kinds each shape with a ``kind`` param draws.
KINDS = {"angled_bottle": ("toilet", "machine"), "jug": ("detergent", "softener")}


def _ground(left: float, right: float) -> str:
    return (
        f'<ellipse class="ground" cx="{(left + right) / 2:g}" cy="{BASE:g}" '
        f'rx="{(right - left) / 2 + 14:g}" ry="8" fill="#000000" fill-opacity=".14"/>'
    )


def _lit(*faces: str) -> list[str]:
    """The light laid over each front face ``d``: the gradient once, then one path per face."""
    return [_LIT_DEFS, *(f'<path class="lit" d="{d}" fill="url(#cln-lit)"/>' for d in faces)]


def _side(d: str, fill: Fill) -> str:
    """A side face, turned from the light: the base's shade."""
    return _path(d, _shade(fill.base, 0.28), LW, ' class="side"')


def _kind(shape: str, kind: str) -> None:
    if kind not in KINDS[shape]:
        raise ValueError(f"no {shape} of kind {kind!r}; known: {KINDS[shape]}")


def _cage(
    cx: float, top: float, paint: str, label: str | None, size: float, height: float
) -> list[str]:
    """One rim block: a wire hook over a rim, the cage under it, the block inside."""
    half = size / 2
    left, right, bottom = cx - half, cx + half, top + height
    cage = f"M{left + 12:g},{top:g} L{right - 12:g},{top:g} Q{right:g},{top:g} {right:g},{top + 12:g} L{right:g},{bottom - 12:g} Q{right:g},{bottom:g} {right - 12:g},{bottom:g} L{left + 12:g},{bottom:g} Q{left:g},{bottom:g} {left:g},{bottom - 12:g} L{left:g},{top + 12:g} Q{left:g},{top:g} {left + 12:g},{top:g} Z"
    block = f"M{left + 14:g},{top + 24:g} L{right - 14:g},{top + 24:g} L{right - 14:g},{bottom - 16:g} L{left + 14:g},{bottom - 16:g} Z"
    hook_top = top - height * 0.42
    out = [
        # the hook that clips over the bowl rim: a flat strip with a bend at its top
        _path(
            f"M{cx - 13:g},{top + 2:g} L{cx - 13:g},{hook_top + 18:g} Q{cx - 13:g},{hook_top:g} {cx + 6:g},{hook_top:g} "
            f"Q{cx + 30:g},{hook_top:g} {cx + 30:g},{hook_top + 24:g} L{cx + 30:g},{hook_top + 52:g} L{cx + 18:g},{hook_top + 52:g} "
            f"L{cx + 18:g},{hook_top + 24:g} Q{cx + 18:g},{hook_top + 12:g} {cx + 6:g},{hook_top + 12:g} Q{cx - 1:g},{hook_top + 12:g} {cx - 1:g},{hook_top + 20:g} L{cx - 1:g},{top + 2:g} Z",
            "#e9e5dc",
            LW,
            ' class="hook"',
        ),
        # the cage: a rounded frame, the block in the product's color behind its bars
        _path(cage, "#f4f1ea", LW, ' class="cage"'),
        _path(block, paint, LW_DETAIL, ' class="block"'),
        *_lit(cage),
        *(
            f'<path d="M{left + 6:g},{top + 24 + k * (height - 40) / 5:g} L{right - 6:g},{top + 24 + k * (height - 40) / 5:g}" fill="none" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            for k in (1, 2, 3, 4)
        ),
    ]
    if label:
        out.append(_word(label, cx, top + 24 + (height - 40) / 2, size - 36, 26, "#ffffff"))
    out.append(_highlight(f"M{left + 9:g},{top + 20:g} L{left + 9:g},{bottom - 20:g}", 5, 0.6))
    return out


def rim_block(paint: str, fill: Fill, label: str | None, units: str = "1") -> list[str]:
    if int(units) == 2:
        return [
            _ground(44, 356),
            *_cage(122, 126, paint, label, 152, BASE - 126),
            *_cage(278, 126, paint, label, 152, BASE - 126),
        ]
    return [_ground(108, 292), *_cage(200, 140, paint, label, 184, BASE - 140)]


def _toilet_bottle(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A toilet cleaner's bottle: a deep body, its neck rising at the back and bent forward
    over the front, so the nozzle reaches under the bowl rim."""
    bottle = "M80,342 L80,182 Q80,146 116,142 L196,136 L206,104 Q210,86 190,80 L112,62 L120,30 L206,48 Q252,60 246,112 L240,140 Q272,150 272,184 L272,342 Q176,358 80,342 Z"
    return [
        _ground(80, 272),
        _path(bottle, paint, LW, ' class="bottle"'),
        *_lit(
            "M80,342 L80,182 Q80,146 116,142 L240,140 Q272,150 272,184 L272,342 Q176,358 80,342 Z"
        ),
        _path("M112,62 L120,30 L140,35 L132,67 Z", _shade(fill.accent, 0.1), LW, ' class="cap"'),
        *_panel(98, 196, 142, 118, label, 40),
        _highlight("M94,330 L94,188 Q94,162 118,158", 6, 0.6),
        _highlight("M196,62 Q228,72 226,104", 4, 0.5),
    ]


def _machine_bottle(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A washing machine cleaner: a squat bottle with square shoulders under a wide screw cap,
    a drum's round door on its label."""
    front = "M70,340 L70,128 Q70,104 96,102 L136,98 L136,80 L204,80 L204,98 L266,102 L266,340 Q168,356 70,340 Z"
    side = "M266,102 L304,90 Q320,90 320,106 L320,326 Q300,342 266,340 Z"
    cap = "M124,82 L124,42 Q124,34 132,34 L208,34 Q216,34 216,42 L216,82 Z"
    return [
        _ground(70, 320),
        _side(side, fill),
        _path(front, paint, LW, ' class="bottle"'),
        *_lit("M70,340 L70,128 Q70,104 96,102 L266,102 L266,340 Q168,356 70,340 Z"),
        _path(cap, _shade(fill.accent, 0.05), LW, ' class="cap"'),
        _line(
            " ".join(f"M{x},40 L{x},78" for x in range(134, 210, 10)), 1.2, ' stroke-opacity=".45"'
        ),
        *_panel(88, 150, 160, 160, label, 40),
        f'<circle class="door" cx="168" cy="180" r="20" fill="#d8e4ec" stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
        _highlight("M86,326 L86,132", 7, 0.6),
    ]


def angled_bottle(paint: str, fill: Fill, label: str | None, kind: str = "toilet") -> list[str]:
    """A toilet cleaner's bent-neck bottle, or (``kind="machine"``) a washing machine cleaner's."""
    _kind("angled_bottle", kind)
    if kind == "machine":
        return _machine_bottle(paint, fill, label)
    return _toilet_bottle(paint, fill, label)


def _detergent_jug(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A laundry jug: a wide body, a grip hole cut through its raised upper right, a ribbed cap
    on the neck at its upper left."""
    body = "M54,340 L54,128 Q54,104 80,104 L190,104 Q196,104 198,98 L206,72 Q210,60 224,60 L262,60 L262,352 Q150,356 66,352 Q54,352 54,340 Z"
    side = "M262,60 L322,42 Q340,40 340,58 L340,330 Q340,342 328,342 L262,352 Z"
    cap = _shade(fill.accent, 0.0)
    return [
        _ground(54, 340),
        _side(side, fill),
        _path(body, paint, extra=' class="jug"'),
        *_lit(body),
        f'<rect class="handle" x="208" y="84" width="38" height="78" rx="17" fill="{PAPER}" stroke="{INK}" stroke-width="{LW}"/>',
        _path("M92,104 L92,88 L150,88 L150,104 Z", _shade(fill.base, 0.12), LW),
        f'<rect class="cap" x="82" y="40" width="78" height="50" rx="8" fill="{cap}" stroke="{INK}" stroke-width="{LW}"/>',
        _line(" ".join(f"M{x},46 L{x},84" for x in range(92, 154, 9)), LW_DETAIL),
        *_panel(72, 176, 172, 140, label, 46),
        _highlight("M68,326 L68,132 Q68,118 82,118", 7, 0.6),
        _highlight("M92,48 L92,82", 4, 0.5),
    ]


def _softener_bottle(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A fabric conditioner's bottle: rounded shoulders, a grip waist, a handle cut through its
    upper back, under a tall dosing cap."""
    body = "M64,340 L64,270 Q56,236 64,202 L64,132 Q64,100 100,96 L148,94 L148,86 L212,86 L212,94 L272,96 Q312,100 312,132 L312,202 Q320,236 312,270 L312,340 Q188,358 64,340 Z"
    cap = "M138,88 L134,44 Q134,30 148,30 L212,30 Q226,30 226,44 L222,88 Z"
    return [
        _ground(64, 312),
        _path(body, paint, extra=' class="jug"'),
        *_lit(body),
        f'<ellipse class="handle" cx="274" cy="146" rx="15" ry="32" fill="{PAPER}" stroke="{INK}" stroke-width="{LW}"/>',
        _path(cap, _shade(fill.accent, 0.0), LW, ' class="cap"'),
        _line("M138,60 L222,60", LW_DETAIL),
        *_panel(86, 196, 196, 112, label, 44),
        _highlight("M78,326 L78,272 Q70,236 78,204 L78,136 Q78,114 102,110", 7, 0.6),
        _highlight("M150,38 L148,56", 4, 0.5),
    ]


def jug(paint: str, fill: Fill, label: str | None, kind: str = "detergent") -> list[str]:
    """A laundry jug, or (``kind="softener"``) a fabric conditioner's bottle."""
    _kind("jug", kind)
    if kind == "softener":
        return _softener_bottle(paint, fill, label)
    return _detergent_jug(paint, fill, label)


def squeeze_bottle(paint: str, fill: Fill, label: str | None) -> list[str]:
    """A dish-soap squeeze bottle: tall, pinched at the waist for the grip, under a flip cap
    whose spout is folded down."""
    body = "M112,342 L110,272 Q100,236 114,204 Q128,176 128,146 Q128,116 162,112 L218,112 Q252,116 252,146 Q252,176 266,204 Q280,236 270,272 L268,342 Q190,356 112,342 Z"
    cap = _shade(fill.accent, 0.0)
    return [
        _ground(110, 270),
        _path(body, paint, extra=' class="bottle"'),
        *_lit(body),
        f'<rect class="cap" x="154" y="60" width="72" height="54" rx="10" fill="{cap}" stroke="{INK}" stroke-width="{LW}"/>',
        _path(
            "M174,60 L178,32 L202,32 L206,60 Z",
            _shade(fill.accent, 0.2),
            LW_DETAIL,
            ' class="flip"',
        ),
        _path("M154,84 L226,84", "none", LW_DETAIL),
        *_panel(128, 226, 124, 96, label, 30),
        _highlight("M124,330 L122,272 Q114,240 128,212", 6, 0.6),
        _highlight("M164,68 L164,108", 4, 0.5),
    ]


register(
    {
        "rim_block": rim_block,
        "angled_bottle": angled_bottle,
        "jug": jug,
        "squeeze_bottle": squeeze_bottle,
    }
)
