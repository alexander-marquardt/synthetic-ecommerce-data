"""Car accessories and care for the retail drawing kit (gen#1450).

==================  ==============================================  ===========================
shape               draws                                           params
==================  ==============================================  ===========================
seat_organizer      an organizer from the front, by ``style`` its   style (:data:`ORGANIZERS`)
                    panel, its pockets and what it holds
cup_holder_coaster  a coaster from above, by ``style`` its edge     style (:data:`COASTERS`)
                    and its face
car_sticker         a decal on its backing sheet, by ``design``     design (:data:`STICKERS`)
                    what it shows
tail_light_tape     lens tape, by ``form`` a roll, a sheet, or a    form (:data:`TAPES`)
                    roll with its squeegee
dent_repair_kit     an open case, by ``kit_type`` the tools in it   kit_type (:data:`DENT_KITS`)
water_repellent     a glass treatment, by ``form`` a spray, a       form (:data:`REPELLENTS`)
                    bottle with its applicator, or a pack of wipes
motorcycle_cover    a covered motorcycle from the side, by          style (:data:`COVERS`)
                    ``style`` the cover's cut and its trim
==================  ==============================================  ===========================

Each param's values are the lower-cased attribute values of the spec rows. The product takes the
record's color: a kit and a bottle carry none, so they take the brand's pack color. The tools in a
case, the tablet and the bottle in an organizer and the wheels under a cover keep their own.
"""

# ruff: noqa: E501 -- SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import kit
from synthetic_ecommerce_data.domains.retail.kit import LW, LW_DETAIL, _line, _path, _shade, _tint
from synthetic_ecommerce_data.domains.retail.kit_audio import _face, _rr
from synthetic_ecommerce_data.domains.retail.kit_sports import _ell, _label, _rect

STEEL = "#c3c7cd"
RUBBER = "#2d2d33"
SCREEN = "#3a4656"
GLASS = "#cfe6f0"
BACKING = "#dfe6ec"
TAB_YELLOW = "#f2c230"

# --------------------------------------------------------------------------
# Car seat organizers
# --------------------------------------------------------------------------


def _strap(base: str) -> list[str]:
    """The strap that buckles round a headrest."""
    return [_line("M92,40 Q200,4 308,40", 12, stroke=_shade(base, 0.45)), _rect(182, 14, 36, 20, STEEL, 4, LW_DETAIL)]


def _pocket(x: float, y: float, w: float, h: float, base: str) -> list[str]:
    """A pocket sewn on the panel, its hem a darker band."""
    return [*_face(_rr(x, y, w, h, 10), _shade(base, 0.15), LW_DETAIL), _line(f"M{x + 6},{y + 10} h{w - 12}", 4.0, stroke=_shade(base, 0.4))]


def _bottle(x: float, y: float) -> list[str]:
    """A water bottle standing in a side pocket."""
    return [_path(_rr(x, y, 34, 96, 12), "#7fb8d8", LW_DETAIL), _rect(x + 8, y - 16, 18, 18, "#e9ecef", 3, LW_DETAIL)]


def _back_seat(paint: str, base: str) -> list[str]:
    return [
        *_strap(base),
        *_face(_rr(60, 36, 280, 350, 26), paint, LW),
        *_pocket(84, 70, 232, 110, base),
        *_pocket(84, 200, 104, 150, base),
        *_pocket(212, 200, 104, 150, base),
        *_bottle(100, 188),
        kit._gloss_arc((74, 330), (72, 220), (78, 90), 7, 0.5),
    ]


def _tablet_organizer(paint: str, base: str) -> list[str]:
    """A clear window that holds a tablet, over a row of pockets."""
    return [
        *_strap(base),
        *_face(_rr(60, 36, 280, 350, 26), paint, LW),
        _path(_rr(90, 62, 220, 150, 10), SCREEN, LW_DETAIL),
        _path(_rr(98, 70, 204, 134, 6), GLASS, LW_DETAIL, ' fill-opacity="0.45"'),
        _line("M120,90 L170,90 M120,104 L150,104", 3.0, stroke="#ffffff"),
        *_pocket(84, 232, 72, 128, base),
        *_pocket(164, 232, 72, 128, base),
        *_pocket(244, 232, 72, 128, base),
    ]


def _kick_mat(paint: str, base: str) -> list[str]:
    """A wide mat that covers the seat back from a child's shoes, with one deep pocket."""
    ribs = " ".join(f"M{x},70 V200" for x in range(60, 350, 18))
    return [
        *_strap(base),
        *_face(_rr(24, 40, 352, 346, 30), paint, LW),
        _line(ribs, 2.0, stroke=_shade(base, 0.25)),
        *_pocket(54, 220, 292, 140, base),
        _line("M70,214 Q200,196 330,214", 3.0, stroke=_tint(base, 0.5)),
    ]


def _seat_gap(paint: str, base: str) -> list[str]:
    """A wedge that fills the gap beside a front seat: a top with a cup holder, a side pocket."""
    return [
        *_face("M60,130 L300,90 L360,130 L120,176 Z", _tint(base, 0.2), LW),
        *_face("M60,130 L120,176 L120,384 L60,340 Z", _shade(base, 0.25), LW),
        *_face("M120,176 L360,130 L360,336 L120,384 Z", paint, LW),
        _ell(282, 120, 30, 12, RUBBER, LW_DETAIL),
        _line("M150,128 L240,112", 8, stroke=RUBBER),
        *_pocket(150, 210, 180, 130, base),
    ]


ORGANIZERS = {
    "back-seat": _back_seat, "tablet": _tablet_organizer, "kick mat": _kick_mat,
    "seat gap": _seat_gap,
}  # fmt: skip


def seat_organizer(paint: str, fill: kit.Fill, label: str | None, style: str = "back-seat") -> list[str]:
    """A car seat organizer, by ``style``."""
    return _label(ORGANIZERS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Cup holder coasters
# --------------------------------------------------------------------------


def _plain_coaster(paint: str, base: str) -> list[str]:
    return [
        _ell(200, 208, 172, 172, paint, LW),
        _ell(200, 208, 146, 146, _shade(base, 0.12), LW_DETAIL),
        _ell(200, 208, 40, 40, _tint(base, 0.3), LW_DETAIL),
        kit._gloss_arc((70, 250), (90, 120), (180, 64), 8, 0.6),
    ]


def _tab_coaster(paint: str, base: str) -> list[str]:
    """A tab on the edge to lift the coaster out of a deep cup holder."""
    return [
        *_face("M170,52 L170,18 Q170,8 180,8 L220,8 Q230,8 230,18 L230,52 Z", paint, LW),
        _ell(200, 24, 9, 9, _shade(base, 0.4), LW_DETAIL),
        _ell(200, 214, 168, 168, paint, LW),
        _ell(200, 214, 140, 140, _shade(base, 0.12), LW_DETAIL),
        kit._gloss_arc((70, 260), (92, 130), (170, 74), 8, 0.6),
    ]


def _patterned_coaster(paint: str, base: str) -> list[str]:
    """A raised diamond grid that keeps a wet cup from sticking."""
    grid = " ".join(f"M{x},{y} l20,-20 l20,20 l-20,20 Z" for y in range(108, 320, 40) for x in range(90, 300, 40) if (x - 200) ** 2 + (y - 208) ** 2 < 120**2)
    return [
        _ell(200, 208, 172, 172, paint, LW),
        _ell(200, 208, 150, 150, _shade(base, 0.1), LW_DETAIL),
        _path(grid, _tint(base, 0.25), LW_DETAIL),
        kit._gloss_arc((70, 250), (90, 120), (180, 64), 8, 0.6),
    ]


COASTERS = {"plain": _plain_coaster, "finger-tab": _tab_coaster, "patterned": _patterned_coaster}


def cup_holder_coaster(paint: str, fill: kit.Fill, label: str | None, style: str = "plain") -> list[str]:
    """A cup holder coaster from above, by ``style``."""
    return _label(COASTERS[style](paint, fill.base), label)


# --------------------------------------------------------------------------
# Car stickers
# --------------------------------------------------------------------------


def _sheet() -> list[str]:
    """The backing sheet the decal is sold on, its corner peeled up."""
    return [
        _path("M26,60 L374,60 L374,300 L330,340 L26,340 Z", BACKING, LW),
        _path("M374,300 L330,340 L340,296 Z", "#f4f6f8", LW_DETAIL),
    ]


def _mountains(paint: str, base: str) -> list[str]:
    return [
        *_sheet(),
        _path("M44,300 L120,150 L160,210 L220,96 L290,214 L320,178 L356,300 Z", paint, LW_DETAIL),
        _path("M44,318 L356,318 L356,326 L44,326 Z", paint, LW_DETAIL),
        _path("M206,122 L220,96 L236,124 L226,118 L220,128 L212,118 Z", _tint(base, 0.6), 1.0),
    ]


def _paw_prints(paint: str, base: str) -> list[str]:
    paws = []
    for x, y in ((110, 250), (196, 170), (288, 230)):
        paws += [_ell(x, y, 38, 32, paint, LW_DETAIL)]
        paws += [_ell(x + dx, y - 48 + dy, 13, 17, paint, LW_DETAIL) for dx, dy in ((-34, 12), (-12, 0), (12, 0), (34, 12))]
    return [*_sheet(), *paws]


def _wave(paint: str, base: str) -> list[str]:
    return [
        *_sheet(),
        _path("M44,300 C60,200 150,110 250,110 C320,110 356,160 340,212 C326,180 290,170 266,186 C300,196 310,240 284,262 C250,230 200,250 186,300 Z", paint, LW_DETAIL),
        _path("M44,312 C120,292 180,330 250,312 C300,298 330,306 356,312 L356,326 L44,326 Z", paint, LW_DETAIL),
    ]


STICKERS = {"mountains": _mountains, "paw prints": _paw_prints, "wave": _wave}


def car_sticker(paint: str, fill: kit.Fill, label: str | None, design: str = "mountains") -> list[str]:
    """A vinyl car decal on its backing sheet, by ``design``."""
    return _label(STICKERS[design](paint, fill.base), label)


# --------------------------------------------------------------------------
# Tail light repair tape
# --------------------------------------------------------------------------


def _roll(cx: float, cy: float, r: float, paint: str, base: str) -> list[str]:
    """A roll of lens tape: its tinted wrap, its card core and the end pulled off it."""
    return [
        _path(f"M{cx + r * 0.2},{cy + r} L{cx + r * 1.15},{cy + r} L{cx + r * 1.1},{cy + r * 0.72} Z", paint, LW_DETAIL, ' fill-opacity="0.85"'),
        _ell(cx, cy, r, r, paint, LW, ' fill-opacity="0.9"'),
        _ell(cx, cy, r * 0.8, r * 0.8, _shade(base, 0.12), LW_DETAIL, ' fill-opacity="0.6"'),
        _ell(cx, cy, r * 0.48, r * 0.48, "#c9a46b", LW_DETAIL),
        _ell(cx, cy, r * 0.36, r * 0.36, kit.PAPER, LW_DETAIL),
        kit._gloss_arc((cx - r * 0.7, cy + r * 0.3), (cx - r * 0.6, cy - r * 0.5), (cx, cy - r * 0.86), 6, 0.7),
    ]


def _tape_roll(paint: str, base: str) -> list[str]:
    return _roll(176, 196, 160, paint, base)


def _tape_sheet(paint: str, base: str) -> list[str]:
    """Precut sheets on a gridded backing, one corner lifted."""
    grid = " ".join(f"M{x},48 V352" for x in range(70, 340, 36)) + " " + " ".join(f"M30,{y} H370" for y in range(84, 340, 36))
    return [
        _path("M24,40 L376,40 L376,360 L24,360 Z", "#eef0f2", LW),
        _path("M44,60 L356,60 L356,300 L300,340 L44,340 Z", paint, LW_DETAIL, ' fill-opacity="0.85"'),
        _line(grid, 1.0, stroke=_shade(base, 0.3)),
        _path("M356,300 L300,340 L318,290 Z", _tint(base, 0.5), LW_DETAIL),
        kit._gloss_arc((70, 300), (80, 180), (120, 80), 7, 0.6),
    ]


def _tape_kit(paint: str, base: str) -> list[str]:
    """A roll with the squeegee and the blade that come with it."""
    return [
        *_roll(160, 190, 140, paint, base),
        *_face("M262,250 L382,250 L382,370 Q382,384 368,384 L276,384 Q262,384 262,370 Z", "#3b6fb6", LW),
        _line("M262,262 H382", 6, stroke=RUBBER),
        _path("M300,40 L330,40 L338,180 L292,180 Z", STEEL, LW_DETAIL),
        _path(_rr(286, 176, 58, 60, 8), "#e2532d", LW_DETAIL),
    ]


TAPES = {"roll": _tape_roll, "sheet": _tape_sheet, "kit": _tape_kit}


def tail_light_tape(paint: str, fill: kit.Fill, label: str | None, form: str = "roll") -> list[str]:
    """Tail light repair tape in its lens color, by ``form``."""
    return _label(TAPES[form](paint, fill.base), label)


# --------------------------------------------------------------------------
# Dent repair kits
# --------------------------------------------------------------------------


def _case(paint: str, base: str) -> list[str]:
    """The open case: its lid behind, its tray in front."""
    return [
        *_face(_rr(20, 24, 360, 150, 18), _shade(base, 0.15), LW),
        _path(_rr(36, 40, 328, 120, 12), _shade(base, 0.4), LW_DETAIL),
        *_face(_rr(20, 166, 360, 214, 18), paint, LW),
        _path(_rr(36, 182, 328, 182, 12), "#2f3136", LW_DETAIL),
        _rect(176, 160, 48, 16, STEEL, 4, LW_DETAIL),
    ]


def _tabs(x: float, y: float) -> list[str]:
    """The glue tabs a puller grips, in a row."""
    return [part for i in range(5) for part in (_ell(x + 34 * i, y, 13, 13, TAB_YELLOW, LW_DETAIL), _rect(x + 34 * i - 4, y - 30, 8, 30, TAB_YELLOW, 2, LW_DETAIL))]


def _suction_kit(paint: str, base: str) -> list[str]:
    """Two suction cup pullers, a large and a small, each with its handle."""
    return [
        *_case(paint, base),
        _ell(140, 270, 76, 70, "#e0473b", LW),
        _ell(140, 270, 30, 28, _shade("#e0473b", 0.3), LW_DETAIL),
        _rect(100, 92, 80, 26, RUBBER, 10, LW_DETAIL),
        _rect(128, 112, 24, 120, RUBBER, 6, LW_DETAIL),
        _ell(280, 280, 52, 48, "#e0473b", LW),
        _rect(262, 210, 36, 40, RUBBER, 6, LW_DETAIL),
    ]


def _glue_kit(paint: str, base: str) -> list[str]:
    """A glue gun, glue sticks and the tabs a T-bar puller pulls."""
    return [
        *_case(paint, base),
        *_face("M60,214 L210,214 Q226,214 226,230 L226,262 L60,262 Z", "#3b6fb6", LW_DETAIL),
        *_face("M150,262 L196,262 L208,350 L162,350 Z", "#3b6fb6", LW_DETAIL),
        _rect(40, 230, 22, 16, STEEL, 2, LW_DETAIL),
        _rect(240, 200, 120, 14, "#f6f2e2", 7, LW_DETAIL),
        _rect(240, 222, 120, 14, "#f6f2e2", 7, LW_DETAIL),
        *_tabs(236, 330),
        _rect(70, 70, 260, 22, STEEL, 8, LW_DETAIL),
        _rect(186, 92, 28, 50, STEEL, 4, LW_DETAIL),
    ]


def _slide_hammer_kit(paint: str, base: str) -> list[str]:
    """A slide hammer: a long rod, its sliding weight, its handle and a row of tabs."""
    return [
        *_case(paint, base),
        _rect(50, 232, 300, 14, STEEL, 6, LW_DETAIL),
        _rect(150, 214, 70, 50, "#e0473b", 8, LW),
        _rect(300, 220, 60, 38, RUBBER, 10, LW_DETAIL),
        *_tabs(70, 330),
        _rect(60, 84, 280, 40, _tint(base, 0.6), 8, LW_DETAIL),
    ]


DENT_KITS = {"suction cup": _suction_kit, "glue puller": _glue_kit, "slide hammer": _slide_hammer_kit}


def dent_repair_kit(paint: str, fill: kit.Fill, label: str | None, kit_type: str = "suction cup") -> list[str]:
    """An open dent repair kit, by ``kit_type``."""
    return _label(DENT_KITS[kit_type](paint, fill.base), label)


# --------------------------------------------------------------------------
# Windshield water repellents
# --------------------------------------------------------------------------


def _bottle_body(paint: str, base: str, top: float) -> list[str]:
    """A wide bottle from ``top`` down, with its label band and the rain on it."""
    drops = "".join(f"M{x},{y} q-8,14 0,18 q8,-4 0,-18 Z " for x, y in ((130, 236), (170, 282), (232, 244), (262, 296), (198, 210)))
    return [
        *_face(f"M80,{top + 30} Q80,{top} 110,{top} L290,{top} Q320,{top} 320,{top + 30} L320,368 Q320,388 300,388 L100,388 Q80,388 80,368 Z", paint, LW),
        _path(_rr(96, 196, 208, 140, 10), _tint(base, 0.7), LW_DETAIL),
        _path(drops, GLASS, 1.2),
        kit._gloss_arc((96, 360), (94, 260), (100, top + 40), 7, 0.6),
    ]


def _spray(paint: str, base: str) -> list[str]:
    return [
        *_bottle_body(paint, base, 120),
        _rect(160, 92, 80, 30, RUBBER, 4, LW),
        *_face("M150,30 L290,30 L300,62 L250,62 L250,94 L150,94 Z", RUBBER, LW),
        _path("M206,94 L222,94 L232,150 L214,150 Z", RUBBER, LW_DETAIL),
    ]


def _wipe_on(paint: str, base: str) -> list[str]:
    """A bottle with a felt pad on its neck that wipes the liquid on."""
    return [
        *_bottle_body(paint, base, 130),
        _rect(150, 94, 100, 40, RUBBER, 6, LW),
        *_face(_rr(120, 26, 160, 72, 26), "#ece7da", LW),
        _line("M134,46 H266 M134,62 H266 M134,78 H266", 1.4, stroke="#b6ad98"),
    ]


def _wipes(paint: str, base: str) -> list[str]:
    """A soft pack of wipes with its resealable flap."""
    return [
        *_face("M30,100 Q30,70 60,70 L340,70 Q370,70 370,100 L370,320 Q370,350 340,350 L60,350 Q30,350 30,320 Z", paint, LW),
        _path(_rr(120, 96, 160, 70, 26), _shade(base, 0.25), LW_DETAIL),
        _path("M150,120 Q200,108 250,120 Q200,140 150,120 Z", "#f6f4ee", LW_DETAIL),
        _path(_rr(60, 196, 280, 120, 10), _tint(base, 0.7), LW_DETAIL),
        _line("M80,230 Q120,214 160,230 T240,230 T320,230", 3.0, stroke=_shade(base, 0.4)),
        kit._gloss_arc((48, 300), (46, 200), (60, 110), 7, 0.6),
    ]


REPELLENTS = {"spray": _spray, "wipe-on": _wipe_on, "wipes": _wipes}


def water_repellent(paint: str, fill: kit.Fill, label: str | None, form: str = "spray") -> list[str]:
    """A windshield water repellent, by ``form``."""
    return _label(REPELLENTS[form](paint, fill.base), label)


# --------------------------------------------------------------------------
# Motorcycle covers
# --------------------------------------------------------------------------


def _wheels(xs: tuple[int, int], r: int) -> list[str]:
    """The wheels whose lower halves show under the cover's hem."""
    return [part for x in xs for part in (_ell(x, 384 - r, r, r, RUBBER, LW), _ell(x, 384 - r, r * 0.55, r * 0.55, "#8d9199", LW_DETAIL), _ell(x, 384 - r, r * 0.18, r * 0.18, STEEL, LW_DETAIL))]


def _outdoor_cover(paint: str, base: str) -> list[str]:
    """A loose waterproof cover over the tail, the seat, the tank and the bars: a silver lower
    band, a vent and a reflective strip."""
    return [
        *_wheels((80, 316), 54),
        *_face("M14,322 C12,280 16,246 30,226 C60,214 96,206 124,196 C150,160 186,146 220,148 C236,118 246,100 262,96 L300,92 C320,94 330,112 334,130 C360,150 380,200 386,250 L388,322 C300,330 100,330 14,322 Z", paint, LW),
        _path("M16,322 L16,288 C120,296 290,296 388,288 L388,322 C300,330 100,330 16,322 Z", _tint(base, 0.55), LW_DETAIL),
        _path(_rr(150, 196, 54, 24, 10), _shade(base, 0.35), LW_DETAIL),
        _line("M30,304 C120,310 290,310 380,304", 6, stroke="#f0f2f4"),
        _line("M124,196 C170,214 240,214 300,196 M262,96 C268,120 290,140 334,130", 2.0, stroke=_shade(base, 0.3)),
        kit._gloss_arc((40, 260), (120, 200), (220, 156), 8, 0.5),
    ]


def _stretch_cover(paint: str, base: str) -> list[str]:
    """A fitted indoor cover that shows the tail, the seat, the tank, the mirrors and the screen."""
    return [
        *_wheels((82, 318), 56),
        *_face("M24,316 C18,270 24,232 40,220 C80,212 110,214 136,206 C150,176 176,160 214,162 C236,164 246,172 252,150 L262,104 L280,98 L292,80 L304,98 C324,110 334,140 344,170 C370,200 382,250 380,316 C300,326 100,326 24,316 Z", paint, LW),
        _line("M40,220 C80,232 120,232 140,214 M214,162 C220,186 250,194 262,180", 2.4, stroke=_shade(base, 0.3)),
        _line("M262,104 L304,98 M344,170 C330,200 330,250 350,300", 2.4, stroke=_shade(base, 0.3)),
        _line("M24,312 C120,322 280,322 380,312", 5, stroke=_shade(base, 0.45)),
        kit._gloss_arc((50, 280), (110, 216), (200, 170), 8, 0.6),
    ]


def _scooter_cover(paint: str, base: str) -> list[str]:
    """A scooter's cover: a long flat seat, a tall front over the leg shield and the screen,
    small wheels."""
    return [
        *_wheels((90, 318), 42),
        *_face("M18,330 C14,290 18,240 40,226 L196,214 C214,214 226,206 232,190 L254,96 C258,62 280,42 306,40 C330,40 340,60 342,92 C356,150 378,240 386,330 C300,340 100,340 18,330 Z", paint, LW),
        _path("M262,64 C272,50 300,46 318,54 L314,96 L262,92 Z", _tint(base, 0.6), LW_DETAIL),
        _line("M40,226 C100,238 170,236 210,218", 3.0, stroke=_shade(base, 0.35)),
        _line("M20,318 C120,328 280,328 384,318", 5, stroke=_shade(base, 0.45)),
        kit._gloss_arc((40, 300), (80, 240), (170, 222), 8, 0.6),
    ]


COVERS = {"outdoor": _outdoor_cover, "indoor stretch": _stretch_cover, "scooter": _scooter_cover}


def motorcycle_cover(paint: str, fill: kit.Fill, label: str | None, style: str = "outdoor") -> list[str]:
    """A motorcycle cover over its bike, by ``style``."""
    return _label(COVERS[style](paint, fill.base), label)


SHAPES = {
    "seat_organizer": seat_organizer,
    "cup_holder_coaster": cup_holder_coaster,
    "car_sticker": car_sticker,
    "tail_light_tape": tail_light_tape,
    "dent_repair_kit": dent_repair_kit,
    "water_repellent": water_repellent,
    "motorcycle_cover": motorcycle_cover,
}
kit.register(SHAPES)
