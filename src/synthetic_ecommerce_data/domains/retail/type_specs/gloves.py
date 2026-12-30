"""Gloves (gen#422, a spec by gen#351; the sections of gen#1521): seven kinds, six colors, four sizes.

The Accessories leaves held bags and umbrellas, so ``touchscreen gloves`` and ``leather gloves``
found nothing or a baseball glove. The type sits in four sections (gen#1521): **Womens**, **Mens**
and **Kids > Accessories > Gloves** (gen#248: there is no top-level Accessories root; a Womens or
Kids pair is unisex, which the ``audience`` entry says and the path does not), and **Garden >
Garden Tools > Gardening Gloves** (a third level, as every retail path has three). Winter gloves
are the insulated pairs and mittens of the Mens and Kids sections. A leather gardening glove is
a work glove too, so ``multi_path.py`` also files it at Workshop & Safety > Safety > Hand
Protection > Work Gloves; every other glove has one path. The kind is the drawing's shape (``kind``), equal to the row's structured ``glove_style``
entry; the lining is a second entry. The SKU axes are the six main colors (gen#275) and the size
(``glove_size_letter``, S to XL, a kids' pair S to L; the baseball glove keeps ``glove_size`` in inches). Not derivable: the department grows by authored rows. Every name here
is invented.

The decoys are same-type pairs whose text claims what their structured entries deny (gen#294): a
knitted pair that names touchscreen fingertips (class 4), a blue lining in the description of a
black pair (class 5), a color word or another category's noun in a range name (two of class 6: "Red Tor Gloves" is black) and another brand's name in the description (class 7).
"""

# ruff: noqa: E501 -- data rows and SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW,
    LW_DETAIL,
    Fill,
    _line,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.type_registry import (
    Decoy,
    Option,
    Row,
    TypeSpec,
    a,
    cw,
)

_PATH = ("Womens", "Accessories", "Gloves")
_MENS = ("Mens", "Accessories", "Gloves")
_KIDS = ("Kids", "Accessories", "Gloves")
_GARDEN = ("Garden", "Garden Tools", "Gardening Gloves")
_W, _P = "Wrenfield", "Pellbrook"
_SIZES = ("S", "M", "L", "XL")
_KIDS_SIZES = ("S", "M", "L")
#: A right hand seen from the back, the thumb on the left: the cuff, the palm, four fingers, a thumb.
_THUMB = "L132,266 L104,236 Q84,212 98,196 Q112,184 128,200 L140,218"
_FINGERS = "L140,146 Q140,130 156,130 Q172,130 172,146 L172,128 Q172,112 188,112 Q204,112 204,128 L204,142 Q204,126 220,126 Q236,126 236,142 L236,160 Q236,150 250,150 Q264,150 264,166"
_GLOVE = f"M132,330 {_THUMB} {_FINGERS} L264,266 L270,330 Z"
_MITTEN = f"M132,330 {_THUMB} L140,176 Q140,112 202,112 Q264,112 264,176 L264,266 L270,330 Z"
_TIPS = ((156, 138), (188, 120), (220, 134), (250, 158))
#: Each finger's end and the thumb's, as the dip of a coated glove covers them.
_DIPS = (
    "M140,172 L140,146 Q140,130 156,130 Q172,130 172,146 L172,172 Z",
    "M172,156 L172,128 Q172,112 188,112 Q204,112 204,128 L204,156 Z",
    "M204,168 L204,142 Q204,126 220,126 Q236,126 236,142 L236,168 Z",
    "M236,190 L236,166 Q236,150 250,150 Q264,150 264,166 L264,190 Z",
    "M110,242 L104,236 Q84,212 98,196 Q112,184 128,200 L132,206 Z",
)
#: The flared leather cuff of a gauntlet, past the wrist.
_GAUNTLET = "M130,288 L272,288 L294,384 L106,384 Z"


def _cuff(paint: str, ribbed: bool) -> list[str]:
    out = [_path("M130,296 L272,296 L272,336 L128,336 Z", _shade(paint, 0.15), LW)]
    if ribbed:
        out += [
            _line(f"M{x},298 L{x},334", 1.4, ' stroke-opacity=".5"', _shade(paint, 0.45))
            for x in range(138, 270, 10)
        ]
    return out


def gloves(paint: str, fill: Fill, label: str | None, kind: str = "Knitted") -> list[str]:
    """One glove seen from the back. ``kind`` is knitted (a ribbed cuff and knit rows), leather
    (seams between the fingers and a wrist strap with a stud), touchscreen (a glove with a pad on
    each fingertip), mittens (the four fingers in one block, with a ribbed cuff), insulated
    (quilted and cinched), coated (a knit glove dipped at the tips) or gauntlet (a leather glove
    with a long flared cuff)."""
    kind = kind.lower()
    mitten = kind == "mittens"
    out = [_path(_MITTEN if mitten else _GLOVE, paint, LW)]
    if not mitten:
        out += [
            _line(f"M{x},{y} L{x},262", LW_DETAIL) for x, y in ((172, 146), (204, 142), (236, 160))
        ]
    if kind in ("knitted", "mittens"):
        out += [
            _line(f"M{x},{y} l6,8 l6,-8", 1.2, ' stroke-opacity=".45"', _shade(paint, 0.45))
            for y in range(200, 290, 14)
            for x in range(144, 244, 14)
        ]
        out += _cuff(paint, True)
    elif kind == "leather":
        out += [
            _line(f"M{x},{y} L{x},258", 1.3, ' stroke-dasharray="3 3"', _shade(paint, 0.4))
            for x, y in ((156, 150), (188, 134), (220, 148), (250, 170))
        ]
        out += _cuff(paint, False)
        out += [
            _path("M128,304 L274,304 L274,322 L128,322 Z", _shade(paint, 0.3), LW_DETAIL),
            f'<circle cx="244" cy="313" r="5" fill="#d6b56a" stroke="{INK}" stroke-width="1.2"/>',
        ]
    elif kind == "insulated":
        out += _insulated(paint)
    elif kind == "coated":
        out += _coated(paint)
    elif kind == "gauntlet":
        out += _gauntlet(paint)
    else:
        out += [
            f'<circle cx="{x}" cy="{y}" r="9" fill="{_shade(paint, 0.35)}" stroke="{INK}" stroke-width="{LW_DETAIL}"/>'
            for x, y in _TIPS
        ]
        out += [
            f'<circle cx="{x}" cy="{y}" r="3.4" fill="#ffffff" fill-opacity=".7"/>'
            for x, y in _TIPS
        ]
        out += _cuff(paint, True)
    return out


def _insulated(paint: str) -> list[str]:
    """A padded winter glove: quilted rows across the back and a cinched cuff with a toggle."""
    out = [
        _line(f"M{x0},{y} Q202,{y + 8} 262,{y}", LW_DETAIL, "", _shade(paint, 0.4))
        for x0, y in ((140, 214), (136, 240), (134, 266))
    ]
    out += [
        _line(f"M{x},{y} l4,4", 1.2, ' stroke-opacity=".5"', "#ffffff")
        for y in (196, 224, 250) for x in range(150, 256, 18)
    ]  # fmt: skip
    out += _cuff(paint, False)
    out += [
        _line("M150,316 Q200,326 252,316", LW_DETAIL, "", _shade(paint, 0.45)),
        _path("M236,306 L250,306 L250,330 L236,330 Z", "#3a3a40", LW_DETAIL),
    ]
    return out


def _coated(paint: str) -> list[str]:
    """A knit gardening glove dipped at the fingertips and thumb, the dip stippled for grip."""
    out = [
        _line(f"M{x},{y} l6,8 l6,-8", 1.2, ' stroke-opacity=".45"', _shade(paint, 0.45))
        for y in range(206, 290, 14)
        for x in range(144, 244, 14)
    ]
    coat = _shade(paint, 0.55)
    out += [_path(d, coat, LW_DETAIL) for d in _DIPS]
    out += [
        f'<circle cx="{x}" cy="{y}" r="1.8" fill="#ffffff" fill-opacity=".45"/>'
        for x, y in ((150, 150), (162, 160), (182, 128), (196, 142), (214, 144), (228, 156),
                     (246, 168), (256, 180), (100, 210), (112, 222))
    ]  # fmt: skip
    return out + _cuff(paint, True)


def _gauntlet(paint: str) -> list[str]:
    """A leather glove with a long flared cuff that covers the forearm, stitched at the seam."""
    out = [
        _line(f"M{x},{y} L{x},258", 1.3, ' stroke-dasharray="3 3"', _shade(paint, 0.4))
        for x, y in ((156, 150), (188, 134), (220, 148), (250, 170))
    ]
    out += [
        _path(_GAUNTLET, _shade(paint, 0.12), LW),
        _line("M134,300 L268,300", 1.3, ' stroke-dasharray="4 3"', _shade(paint, 0.45)),
        _line("M200,300 L200,384", LW_DETAIL, "", _shade(paint, 0.35)),
    ]
    out += [
        f'<circle cx="{x}" cy="{y}" r="1.6" fill="{_shade(paint, 0.4)}"/>'
        for y in (322, 344, 366) for x in range(128, 280, 22)
    ]  # fmt: skip
    return out


register({"gloves": gloves})

RED = cw("Red", "#c8312e")
BLUE = cw("Blue", "#3f6fb5")
GREEN = cw("Green", "#4f8a3a")
YELLOW = cw("Yellow", "#f2c230")
BLACK = cw("Black", "#2d2d33")
WHITE = cw("White", "#f4f1ea", "solid", "#9a9ca0")
_SIX = (BLACK, RED, BLUE, GREEN, YELLOW, WHITE)


def _attrs(kind: str, lining: str, audience: str = "Unisex") -> tuple[tuple[str, str, str], ...]:
    return (
        a("glove_style", "Glove style", kind), a("lining", "Lining", lining),
        a("audience", "Audience", audience),
    )  # fmt: skip


def _row(code: str, title: str, brand: str, price: float, kind: str, lining: str, desc: str,
         colors: tuple = _SIX, path: tuple[str, ...] = _PATH) -> Row:  # fmt: skip
    mens, kids = path == _MENS, path == _KIDS
    sizes = _KIDS_SIZES if kids else _SIZES
    return Row(code, title, brand, "Clothing", path, "Gloves", price, "gloves", desc, colors,
               _attrs(kind, lining, "Mens" if mens else "Unisex"), tuple((s, price) for s in sizes),
               audience="kids" if kids else "adult", size_key="glove_size_letter",
               params=(("kind", kind),))  # fmt: skip


def _mens(code: str, title: str, brand: str, price: float, kind: str, lining: str,
          desc: str, colors: tuple = _SIX) -> Row:  # fmt: skip
    return _row(code, title, brand, price, kind, lining, desc, colors, _MENS)


def _kids(code: str, title: str, brand: str, price: float, kind: str, lining: str,
          desc: str, colors: tuple = _SIX) -> Row:  # fmt: skip
    return _row(code, title, brand, price, kind, lining, desc, colors, _KIDS)


def _garden(code: str, title: str, brand: str, price: float, kind: str, lining: str,
            desc: str, colors: tuple = _SIX) -> Row:  # fmt: skip
    return _row(code, title, brand, price, kind, lining, desc, colors, _GARDEN)


SPEC = TypeSpec(
    key="gloves",
    department="Clothing",
    product_type="Gloves",
    options=(Option("glove_size_letter", "glove_size_letter", "Glove size (S to XL)"),),
    owners=((_W, "own"), (_P, "third_party")),
    apparel_exempt="an accessory, not a garment: its decoys are authored here (gen#294)",
    rows=(
        _row("GLVKNT", "Knitted Gloves", _W, 8.0, "Knitted", "Fleece",
             "Stretchy ribbed knit gloves with a soft fleece lining, warm enough for a winter commute."),
        _row("GLVLTH", "Leather Gloves", _P, 24.0, "Leather", "Wool",
             "Smooth leather gloves with a wool lining, a wrist strap and a snug fit through the fingers."),
        _row("GLVTCH", "Touchscreen Gloves", _W, 12.0, "Touchscreen", "Thermal",
             "Warm gloves with conductive fingertip pads, so you can answer a phone or swipe a screen without taking them off."),
        _row("GLVMIT", "Fleece Lined Mittens", _P, 9.0, "Mittens", "Fleece",
             "Chunky knitted mittens with a soft fleece lining that keeps all four fingers together and warm."),
        _row("GLVDRV", "Leather Driving Gloves", _W, 28.0, "Leather", "Unlined",
             "Unlined leather driving gloves with a thin palm for a firm grip on the wheel and a snap wrist strap."),
        _row("GLVTHM", "Thermal Touchscreen Gloves", _P, 15.0, "Touchscreen", "Thermal",
             "Thermal gloves with a brushed lining and touchscreen fingertip pads, light enough to type in."),
        _mens("GLVMIN", "Insulated Winter Gloves", _W, 22.0, "Insulated", "Thermal",
              "Padded winter gloves with a quilted shell, a thermal lining and a cinch cuff that keeps out the cold.",
              (BLUE, BLACK, RED, GREEN, YELLOW, WHITE)),
        _mens("GLVMKW", "Ribbed Knit Winter Gloves", _P, 11.0, "Knitted", "Wool",
              "Thick ribbed knit gloves with a wool lining for cold mornings and winter walks.",
              (RED, BLACK, BLUE, GREEN, YELLOW, WHITE)),
        _mens("GLVMLT", "Cashmere Lined Leather Gloves", _P, 36.0, "Leather", "Cashmere",
              "Soft leather gloves with a cashmere lining, a wrist strap and a close fit through the fingers.",
              (BLUE, BLACK, RED, GREEN)),
        _mens("GLVMTS", "Touchscreen Running Gloves", _W, 14.0, "Touchscreen", "Unlined",
              "Light stretch gloves with touchscreen fingertip pads for running and cycling on cool days.",
              (YELLOW, BLACK, BLUE, WHITE)),
        _kids("GLVKMT", "Kids Waterproof Winter Mittens", _W, 10.0, "Mittens", "Fleece",
              "Waterproof mittens with a fleece lining and a long cuff for snowball fights and sledging.",
              (RED, BLUE, GREEN, YELLOW, BLACK, WHITE)),
        _kids("GLVKIN", "Kids Insulated Winter Gloves", _P, 12.0, "Insulated", "Thermal",
              "Padded winter gloves for school and play, with a thermal lining and a cinch cuff.",
              (YELLOW, RED, BLUE, GREEN, BLACK, WHITE)),
        _kids("GLVKMG", "Kids Magic Stretch Gloves", _W, 4.0, "Knitted", "Unlined",
              "Stretchy knitted gloves that fit a range of small hands, for the school run.",
              (GREEN, RED, BLUE, YELLOW, BLACK, WHITE)),
        _kids("GLVKTS", "Kids Touchscreen Gloves", _P, 8.0, "Touchscreen", "Fleece",
              "Fleece lined gloves with touchscreen fingertip pads, so a tablet works with them on.",
              (BLUE, RED, GREEN, YELLOW, BLACK, WHITE)),
        _garden("GLVGCT", "Latex Coated Gardening Gloves", _W, 6.0, "Coated", "Unlined",
                "Knit gardening gloves dipped in latex at the fingers and thumb for a firm grip on wet soil and pots."),
        _garden("GLVGBM", "Bamboo Grip Gardening Gloves", _P, 8.0, "Coated", "Unlined",
                "Breathable bamboo knit gardening gloves with coated fingertips, for weeding and planting.",
                (GREEN, YELLOW, BLACK, RED, BLUE, WHITE)),
        _garden("GLVGTH", "Thermal Winter Gardening Gloves", _W, 12.0, "Coated", "Thermal",
                "Coated gardening gloves with a thermal lining for pruning and clearing leaves in cold weather.",
                (BLUE, BLACK, RED, GREEN, YELLOW, WHITE)),
        _garden("GLVGLT", "Leather Gardening Gloves", _P, 16.0, "Leather", "Unlined",
                "Tough leather gardening gloves with a wrist strap, for digging, hauling logs and handling brambles.",
                (YELLOW, GREEN, BLUE, BLACK)),
        _garden("GLVGGT", "Leather Gauntlet Gardening Gloves", _W, 21.0, "Gauntlet", "Unlined",
                "Leather gardening gloves with a long gauntlet cuff that guards the forearm when pruning thorny shrubs.",
                (GREEN, YELLOW, RED, WHITE)),
    ),
    decoys=(
        Decoy(4, "touchscreen gloves", "style facet: a touchscreen query keeps the Touchscreen style",
              _row("DCGLV1", "Fashion Knitted Gloves", _W, 6.0, "Knitted", "Unlined",
                   "Knitted gloves in a style like our touchscreen gloves, for looks only: the fingertips are plain knit and do not work on a screen.",
                   (BLACK,))),
        Decoy(5, "blue gloves", "color facet: blue means the glove color, not a word in the text",
              _row("DCGLV2", "Lined Leather Gloves", _P, 13.0, "Leather", "Fleece",
                   "Black leather gloves with a blue fleece lining that shows at the wrist.",
                   (BLACK,))),
        Decoy(6, "red gloves", "color facet: a color word in a range name is not the glove color",
              _row("DCGLV4", "Red Tor Gloves", _P, 7.0, "Knitted", "Unlined",
                   "Black knitted gloves from the Tor range, in a plain ribbed knit.",
                   (BLACK,))),
        Decoy(6, "sock gloves", "type facet: another category's noun in a range name does not make the gloves that category",
              _row("DCGLV5", "Sock Point Gloves", _W, 8.0, "Leather", "Wool",
                   "Black leather gloves from the Point range, with a wool lining.",
                   (BLACK,))),
        Decoy(7, "pellbrook gloves", "brand facet: a brand named in the text is not the product's brand",
              _row("DCGLV3", "Everyday Knitted Gloves", _W, 5.0, "Knitted", "Unlined",
                   "A budget alternative to Pellbrook knitted gloves, in a plain black knit.",
                   (BLACK,))),
    ),
)  # fmt: skip
