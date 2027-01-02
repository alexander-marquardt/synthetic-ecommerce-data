"""The leather gift sets, each in its open presentation box, drawn textured (#1192).

``pieces`` names the two things in the box, as :func:`kit_more.wallet` reads it: a ``wallet``, a
``card_holder`` or a ``coin_purse``. Each is grained leather in the record's color, sewn along its
edges, in a recess of the box's card insert. The light is :data:`kit_play_parts.LIGHT`.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped.

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import ground_shadow
from synthetic_ecommerce_data.domains.retail.kit import Fill, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_car_mats import dashed
from synthetic_ecommerce_data.domains.retail.kit_play_parts import (
    LIGHT,
    box,
    clip,
    flat,
    gloss,
    ink,
    oval,
    solid,
    wash,
    within,
)

CARD, LINING, GOLD, WHITE, BLACK = "#2f3138", "#efe8da", "#d2aa4e", "#ffffff", "#000000"
#: The edges of the bank cards that show in a slot.
CARDS = ("#4f7fae", "#d9a441", "#6a9c78")


def _leather(cid: str, d: str, paint: str, color: str, size: tuple[float, float]) -> list[str]:
    """A panel of grained leather cut to ``d``, which spans ``size`` from its own corner."""
    w, h = size
    pores = " ".join(
        f"M{(i * 7 + (j * 5) % 7) % w:g},{j * 5 + (i * 3) % 4} q2,-2.4 4,0"
        for j in range(int(h / 5) + 1)
        for i in range(int(w / 7) + 1)
    )
    return [
        *solid(d, paint, "slab", 2.4),
        clip(cid, d),
        within(cid, ink(pores, 1.3, 0.38, _shade(color, 0.5))),
        within(cid, ink(pores.replace(" q", " m0,1.6 q"), 1, 0.3, _tint(color, 0.55))),
    ]


def _slot(x: float, y: float, w: float, h: float, card: str, paint: str, color: str) -> list[str]:
    """A card in its pocket: the card's edge, and the pocket's turned, sewn mouth below it."""
    pocket = f"M{x:g},{y:g} L{x + w:g},{y:g} L{x + w:g},{y + h:g} L{x:g},{y + h:g} Z"
    return [
        *solid(box(x + 4, y - 9, w - 8, 16, 3), card, "slab", 1.2),
        flat(box(x, y - 2, w, 3), BLACK, 0.3),
        _path(pocket, paint, 1.6),
        wash(pocket, "slab"),
        dashed(f"M{x + 3:g},{y + 4:g} L{x + w - 3:g},{y + 4:g}", 1.3, _tint(color, 0.65), "4 3"),
    ]


def _wallet(paint: str, color: str) -> list[str]:
    """A bifold lying open, 176 by 130: the note pocket with a note in it, a plain half with its
    flap, and a half of three card slots."""
    body = box(0, 10, 176, 120, 9)
    return [
        *solid(box(12, 0, 152, 40, 2), "#a8c3a0", "slab", 1.4),
        ink("M20,6 L156,6", 1.2, 0.4),
        *_leather("bifold", body, paint, color, (176, 130)),
        *(p for k, card in enumerate(CARDS) for p in _slot(96, 46 + 24 * k, 72, 24 if k < 2 else 30, card, paint, color)),
        _path(box(8, 34, 72, 88, 6), paint, 1.6),
        wash(box(8, 34, 72, 88, 6), "slab"),
        dashed(box(12, 38, 64, 80, 4), 1.3, _tint(color, 0.65), "4 3"),
        flat("M82,11 L94,11 L94,129 L82,129 Z", BLACK, 0.24),
        ink("M88,12 L88,128", 1.6, 0.7),
        dashed(box(4, 14, 168, 112, 6), 1.5, _tint(color, 0.65), "5 3"),
        gloss("M14,18 L72,18", 3, 0.5),
    ]  # fmt: skip


def _card_holder(paint: str, color: str) -> list[str]:
    """A slim holder, 92 by 130: cards standing out of its mouth, and two pockets on its face."""
    face = "M0,30 Q46,46 92,30 L92,122 Q92,130 84,130 L8,130 Q0,130 0,122 Z"
    return [
        *(p for k, card in enumerate(CARDS) for p in solid(box(8 + k * 2, k * 9, 76 - k * 4 + k, 50, 5), card, "slab", 1.4)),
        *_leather("holder", face, paint, color, (92, 130)),
        *(p for y in (62, 90) for p in (
            ink(f"M1,{y + 3} Q46,{y + 17} 91,{y + 3}", 5, 0.3, BLACK),
            ink(f"M1,{y} Q46,{y + 14} 91,{y}", 2, 0.85),
            dashed(f"M4,{y + 7} Q46,{y + 20} 88,{y + 7}", 1.3, _tint(color, 0.65), "4 3"),
        )),
        dashed("M5,38 L5,120 Q5,125 10,125 L82,125 Q87,125 87,120 L87,38", 1.5, _tint(color, 0.65), "5 3"),
        gloss("M10,44 Q30,52 46,52", 3, 0.5),
    ]  # fmt: skip


def _coin_purse(paint: str, color: str) -> list[str]:
    """A soft zip purse, 130 by 118: a brass zip along its top, the puller hanging at its end."""
    body = "M8,20 Q8,8 22,8 L108,8 Q122,8 122,20 Q134,72 128,100 Q126,116 108,117 Q65,122 22,117 Q4,116 2,100 Q-4,72 8,20 Z"
    teeth = " ".join(f"M{x},17 l0,8" for x in range(16, 116, 5))
    return [
        *_leather("purse", body, paint, color, (130, 122)),
        flat(box(10, 14, 110, 14, 5), _shade(color, 0.6)),
        ink(teeth, 2.6, 1, GOLD),
        ink("M14,21 L116,21", 1.2, 0.8, _shade(GOLD, 0.4)),
        ink("M10,34 Q65,42 120,34", 5, 0.22, BLACK),
        dashed("M11,33 Q65,40 119,33", 1.4, _tint(color, 0.65), "4 3"),
        dashed("M9,42 Q4,76 9,100 Q12,110 24,111 Q65,115 106,111 Q118,110 121,100 Q126,76 121,42", 1.5, _tint(color, 0.65), "5 3"),
        *solid(box(98, 14, 18, 14, 4), GOLD, "slab", 1.6),
        _path(oval(107, 34, 6, 7), "none", 3, "", GOLD),
        *solid(box(101, 40, 12, 36, 5), _shade(color, 0.2), "slab", 1.6),
        gloss("M20,50 Q16,72 20,92", 5, 0.34),
    ]  # fmt: skip


#: piece -> its drawing, and the width and height it is drawn at.
PIECES = {
    "wallet": (_wallet, 176.0, 130.0),
    "card_holder": (_card_holder, 92.0, 130.0),
    "coin_purse": (_coin_purse, 130.0, 120.0),
}


def boxed_leather(
    paint: str, fill: Fill, label: str | None, pieces: str = "wallet+card_holder"
) -> list[str]:
    """Two leather pieces in the recesses of an open presentation box, its lid standing behind."""
    names = pieces.split("+")
    wide = sum(PIECES[name][1] for name in names)
    gap = (300 - wide) / (len(names) + 1)
    x, laid = 50 + gap, []
    for name in names:
        draw, w, h = PIECES[name]
        y = 312 - h
        recess = box(x - 4, y - 4, w + 8, h + 8, 8)
        laid += [
            flat(recess, _shade(LINING, 0.34)),
            ink(recess, 2, 0.7, WHITE),
            f'<g class="piece" transform="translate({x:g} {y:g})">',
            *draw(paint, fill.base),
            "</g>",
        ]
        x += w + gap
    lid = "M50,38 L350,38 Q356,38 356,46 L350,152 L50,152 L44,46 Q44,38 50,38 Z"
    satin = "M62,52 L338,52 L333,146 L67,146 Z"
    folds = " ".join(f"M{x},48 Q{x + 9},98 {x - 5},150" for x in range(78, 340, 24))
    return [
        LIGHT,
        ground_shadow.ellipse(200, 358, 170, 10),
        *solid(lid, CARD, "slab", 2.8),
        *solid(satin, LINING, "slab", 1.6),
        clip("satin", satin),
        *(
            within("satin", ink(folds, width, 0.5, tone))
            for width, tone in ((9, _shade(LINING, 0.24)), (3, WHITE))
        ),
        ink(satin, 6, 0.22, BLACK),
        *solid("M50,150 L350,150 L362,332 L38,332 Z", CARD, "slab", 2.8),
        *solid("M60,160 L340,160 L348,324 L52,324 Z", LINING, "matte", 1.6),
        ink("M60,161 L340,161", 5, 0.3, BLACK),
        *laid,
        *solid(
            "M38,330 L362,330 L358,358 Q357,362 352,362 L48,362 Q43,362 42,358 Z", CARD, "slab", 2.8
        ),
        gloss("M52,337 L220,337", 3, 0.35),
    ]


DRAWINGS = {"boxed leather": boxed_leather}
