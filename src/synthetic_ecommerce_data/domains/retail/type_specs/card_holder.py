"""Card Holder (gen#1114): slim, zip and bifold card cases, a leaf of their own.

**Womens > Accessories > Purses & Wallets > Card Holders**, a breadth type: the scaled build derives
styles that swap the material; the form (``holder_style``), the closure, the card slots and the RFID
blocking stay the template's. One size, so a SKU is a color. The two Purse styles whose ``purse_type``
is Card Holder and the two men's Wallet card holders stay where they are, as the Handbags kept
their crossbody styles.

The drawing ``card_holder`` reads the form from ``holder_style`` and the surface from ``material``,
as the bag shapes of :mod:`kit_bags` do, so a derived style draws the material it states:

==========  ==========================================================
form        drawn as
==========  ==========================================================
slim        an upright case, a card in its top pocket, two curved pockets
zip         a square case zipped round three sides, a pull and a ring
bifold      open flat: two panels, a crease, four pockets and a snap tab
==========  ==========================================================

Each is drawn close up, lit from the left (:mod:`bag_light`), and fills at least half of the product
area (gen#1372, ``tests/test_bags_fill_1372.py``).
"""

# ruff: noqa: E501 -- data rows and SVG path literals read better whole than wrapped (prototype only).

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import bag_light as light
from synthetic_ecommerce_data.domains.retail import bags_common as bc
from synthetic_ecommerce_data.domains.retail.accessory_rows import ARow, _a, _count, _who
from synthetic_ecommerce_data.domains.retail.audience import WOMENS
from synthetic_ecommerce_data.domains.retail.kit import (
    INK,
    LW_DETAIL,
    Fill,
    _highlight,
    _line,
    _path,
    _shade,
    register,
)
from synthetic_ecommerce_data.domains.retail.kit_accessories import HARDWARE, _band, _circle, _rect
from synthetic_ecommerce_data.domains.retail.kit_bags import _label, _surface
from synthetic_ecommerce_data.domains.retail.kit_furniture import _dim
from synthetic_ecommerce_data.domains.retail.type_registry import TypeSpec

PT = "Card Holder"
PATH = ("Womens", "Accessories", "Purses & Wallets", "Card Holders")


def card_holder(paint: str, fill: Fill, label: str | None, holder_style: str = "slim", material: str = "leather") -> list[str]:  # fmt: skip
    """A card holder as a shop lays it out: a ``slim`` upright case with a card in it, a square
    ``zip`` case with a pull and a key ring, or a ``bifold`` case open flat with a snap tab."""
    ink = _shade(fill.base, 0.45)
    if holder_style == "zip":
        zip_line = "M74,340 L74,82 Q74,66 90,66 L326,66 Q342,66 342,82 L342,340"
        out = [light.ground(340, 136),
               *light.body("M80,50 L336,50 Q358,50 358,72 L358,318 Q358,340 336,340 L80,340 Q58,340 58,318 L58,72 Q58,50 80,50 Z", paint),
               *_surface(material, fill, 104, 100, 312, 312),
               _line(zip_line, 9), _line(zip_line, 4, light.ZIP, HARDWARE), *light.pull(312, 66),
               *_band("M34,312 A24,24 0 1,1 82,312 A24,24 0 1,1 34,312", HARDWARE, 6)]  # fmt: skip
    elif holder_style == "bifold":
        out = [light.ground(316, 146),
               *light.body("M44,84 L332,84 Q344,84 344,96 L344,304 Q344,316 332,316 L44,316 Q32,316 32,304 L32,96 Q32,84 44,84 Z", paint),
               *_surface(material, fill, 46, 98, 176, 302),
               _dim("M180,84 L196,84 L196,316 L180,316 Z", 0.2), _line("M188,84 L188,316", 2.6, "", ink)]  # fmt: skip
        for y in (112, 156, 200, 244):  # four pockets, each over the one behind it
            out += light.panel(f"M200,{y} L334,{y + 8} L334,306 L200,306 Z", paint, -6)
        out += [_path("M342,164 L366,164 Q376,164 376,174 L376,226 Q376,236 366,236 L342,236 Z", _shade(fill.base, 0.2)),
                _circle(359, 200, 9, HARDWARE, 1.6), _highlight("M354,197 Q356,193 360,193", 2, 0.9)]  # fmt: skip
    else:
        out = [light.ground(356, 114),
               '<rect x="98" y="34" width="204" height="130" rx="10" fill="#f4f1ea" '
               f'stroke="{INK}" stroke-width="{LW_DETAIL}"/>',
               _rect(116, 52, 34, 26, HARDWARE, 5, 1.6), _line("M166,58 L270,58 M166,72 L232,72", LW_DETAIL),
               *light.body("M78,92 Q200,126 322,92 L322,338 Q322,346 314,348 Q200,362 86,348 Q78,346 78,338 Z", paint),
               *_surface(material, fill, 100, 262, 300, 336)]  # fmt: skip
        for y in (156, 224):  # two curved pockets, the lower one over the upper
            out += [_dim(f"M78,{y - 7} Q200,{y + 27} 322,{y - 7} L322,{y} Q200,{y + 34} 78,{y} Z", 0.24),
                    _line(f"M78,{y} Q200,{y + 34} 322,{y}", 2.6, "", ink),
                    light.stitch(f"M82,{y + 9} Q200,{y + 42} 318,{y + 9}", ink)]  # fmt: skip
    return _label(out, label)


register({"card_holder": card_holder})


def _row(code, title, brand, price, desc, colors, form, material, closure, slots, rfid) -> ARow:
    attrs = (_a("holder_style", "Holder style", form), _a("material", "Material", material),
             _a("closure", "Closure", closure), _count("card_slots", "Card slots", slots),
             _a("rfid_blocking", "RFID blocking", rfid))  # fmt: skip
    return ARow(code, title, brand, bc.DEPARTMENT, PATH, PT, price, "card_holder", desc, colors,
                _who(attrs, WOMENS), params=(("holder_style", form.lower()), ("material", material.lower())))  # fmt: skip


_ROWS = (
    _row("CHDSLL", "Leather Slim Card Holder", bc.CALDERBY, 18.0,
         "A slim leather card holder with four angled pockets and a middle pocket for folded notes.",
         bc.CLASSIC, "Slim", "Leather", "Open", 4, "No"),
    _row("CHDSLC", "Canvas Slim Card Holder", bc.WRENFIELD, 9.0,
         "A thin canvas card holder with three pockets, for a travel pass and two bank cards.",
         bc.SOFT, "Slim", "Canvas", "Open", 3, "No"),
    _row("CHDZPF", "Faux Leather Zip Card Holder", bc.THISTLE, 14.0,
         "A faux leather card holder that zips round three sides, with six card slots, a key ring and a shielding layer against contactless reads.",
         bc.BRIGHT, "Zip", "Faux Leather", "Zip", 6, "Yes"),
    _row("CHDBFS", "Suede Bifold Card Holder", bc.HARBOUR, 22.0,
         "A suede card holder that folds in two and closes with a snap tab, with eight card slots.",
         bc.EARTH, "Bifold", "Suede", "Snap", 8, "No"),
    _row("CHDBFL", "Leather Bifold Card Holder", bc.CALDERBY, 26.0,
         "A leather card holder that folds in two and closes with a snap tab, with eight card slots and a shielding layer against contactless reads.",
         bc.SOFT, "Bifold", "Leather", "Snap", 8, "Yes"),
)  # fmt: skip

SPEC = TypeSpec(
    key="card_holder",
    department=bc.DEPARTMENT,
    product_type=PT,
    rows=_ROWS,
    derivable=True,
    apparel_exempt=bc.APPAREL_EXEMPT,
    decoys=(
        bc.decoy(1, "red card holder", "color", _row(
            "CHDDRD", "Contrast Lining Card Holder", bc.WRENFIELD, 15.0,
            "A black faux leather card holder that zips shut over a red lining.", (bc.BLACK,), "Zip", "Faux Leather", "Zip", 6, "No")),
        bc.decoy(4, "leather card holder", "generic", _row(
            "CHDDLK", "Faux Leather Slim Card Holder", bc.THISTLE, 8.0,
            "A slim faux leather card holder with four pockets; there is no leather in it.", (bc.TAN,), "Slim", "Faux Leather", "Open", 4, "No")),
        bc.decoy(6, "green card holder", "color", _row(
            "CHDDGN", "Green Park Card Holder", bc.HARBOUR, 20.0,
            "From the Green Park range: a card holder that folds in two and closes with a snap tab.", (bc.NAVY,), "Bifold", "Leather", "Snap", 8, "No")),
    ),
)  # fmt: skip
