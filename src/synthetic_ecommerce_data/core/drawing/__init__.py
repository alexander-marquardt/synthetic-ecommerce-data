"""One drawing per SKU, drawn from that SKU's own published values.

Rulings this implements (elastic/prism-industrial-products#103, 2026-09-26 to
2026-09-28; synthetic-ecommerce-data#132, 2026-10-08):

* **One image per SKU**, so selecting a variant can switch the picture once a
  grouped view exists, and so two SKUs that differ in a visible specification
  look different today.
* **No text but the brand's wordmark** (:func:`svg_problems` is the gate): no
  dimension, callout, label, caption or SKU. The drawing reflects the
  specifications visually -- proportions, geometry, flute count, head style,
  thread density -- and the words stay on the record, where they can change
  without re-rendering. The one exception (#132) is the brand plate under
  the figure: the brand's mark and its full name, whose capitals render at
  least 10 px tall at the Studio tile (:data:`.sheet.MIN_NAME_PX`).
  The retail prototype sets its names in :mod:`.brand_type` on the same width model (#412).
* **Brands visibly different**, by house style (:mod:`.style`) and by the
  brand's mark (:mod:`...domains.industrial.drawing.brand_marks`), never by
  chance.
* **Small SVG**, a few hundred bytes to a couple of KB.

The drawing is a pure function of ``(product_type, brand, attributes)``. It
does not read the SKU, the product id or the title, so two SKUs publishing the
same drawn values draw the same bytes, which is the correct answer: the
picture has nothing to tell them apart with. A breadth product's fixed shape
also reads its siblings' sizes, for its rung (:data:`...size_rungs.LADDERS`).
"""

from __future__ import annotations

import functools
import re
import xml.etree.ElementTree as ET
from collections.abc import Mapping, Sequence

from synthetic_ecommerce_data.core import brands, domain, size_rungs
from synthetic_ecommerce_data.core.drawing import brand_mark, product_look
from synthetic_ecommerce_data.core.drawing.model import fan
from synthetic_ecommerce_data.core.drawing.sheet import (
    magnifier,
    outline_scale,
    paint,
    type_scale,
    wordmark_of,
)
from synthetic_ecommerce_data.core.drawing.style import house_style, material_hatch, part_fill
from synthetic_ecommerce_data.domains.industrial.geometry.palette import (
    FINISH_ATTRIBUTES,
    MATERIAL_ATTRIBUTES,
)

__all__ = [
    "draw_product",
    "draw_sku",
    "drawing_spec",
    "magnifier",
    "product_angle",
    "product_scale_for",
    "svg_problems",
    "UnknownTypeError",
]

#: THE ALLOW-LIST a drawing is checked against. A blacklist of text forms
#: (``<text>``, ``font-family``, one font's glyph ids) misses most of them --
#: ``<title>``, ``<desc>``, ``aria-label``, a comment, ``<metadata>``,
#: ``<foreignObject>``, an embedded raster, ``@font-face`` in a ``<style>``, a
#: glyph path from any other font. So the check is the other way round: every
#: element and attribute must be one the figures emit, no element may carry
#: character data, and nothing but elements may appear (no comment, processing
#: instruction, declaration or doctype).
#:
#: THE ONE TEXT ALLOWED (#132, revising the no-text ruling for the brand mark
#: only): ``<text>`` elements whose words, joined by a space, are one brand's
#: wordmark (:func:`.sheet.wordmark_of`: its full name, on one line or two).
#: Its face, weight and width adjustment are fixed values; any
#: other character data, and any ``<text>`` that spells something else, is
#: refused. Which brand's wordmark a drawing carries is the drawing tests'
#: check (``tests/test_brand_marks.py``): the gate does not know the brand.
ALLOWED_ELEMENTS: frozenset[str] = frozenset(
    {"svg", "rect", "defs", "pattern", "g", "path", "circle", "text"}
)
ALLOWED_ATTRIBUTES: frozenset[str] = frozenset(
    {
        "viewBox", "width", "height", "x", "y", "rx", "cx", "cy", "r", "d",
        "fill", "stroke", "stroke-width", "stroke-opacity", "stroke-linejoin",
        "opacity", "transform", "id", "patternUnits", "stroke-linecap", "stroke-dasharray",
        "font-family", "font-size", "font-weight", "textLength", "lengthAdjust",
    }
)  # fmt: skip
#: Attributes only the wordmark's ``<text>`` may carry.
_TEXT_ONLY = frozenset({"font-family", "font-size", "font-weight", "textLength", "lengthAdjust"})
#: Ids are the hatch patterns' own (``h45s5<ink>``): a font's glyph ids
#: (``DejaVuSans-31``), the background textures' ids no drawing has drawn since #849
#: (``tgrid<ink>``) and anything else are refused.
_ID = re.compile(r"^h[0-9-]*s[0-9.]+d?[0-9a-f]{6}$")

#: Attribute VALUES, as the figures write them. A value grammar closes the
#: paint-server route: ``fill="url(data:...)"`` or ``url(https://...#p)`` would
#: pull in an external paint server -- the one way to render text from inside
#: an allowed attribute when the file is opened directly rather than in an
#: ``<img>``. A paint may only reference a hatch pattern in the same file.
#: WHAT NO STRUCTURAL CHECK CAN CATCH, stated rather than implied: a glyph's
#: outline drawn as a plain ``<path d="...">`` is indistinguishable from any
#: other outline; only the figures' own code keeps letters out of a path.
_NUMBER = r"-?(?:\d+\.?\d*|\.\d+)"
_COLOR = r"#[0-9a-f]{6}"
_VALUE_GRAMMAR: dict[str, re.Pattern[str]] = {
    "fill": re.compile(
        rf"^(?:{_COLOR}|none|url\(#h[0-9-]*s[0-9.]+d?[0-9a-f]{{6}}\))$"
    ),
    # The brand book's dash arrays (``brands.DASHES``), nothing else.
    "stroke-dasharray": re.compile(
        "^(?:" + "|".join(re.escape(d) for d in brands.DASHES if d) + ")$"
    ),
    "stroke": re.compile(rf"^{_COLOR}$"),
    "d": re.compile(r"^[MLHVZlhvz0-9 .\-]+$"),
    "transform": re.compile(rf"^rotate\({_NUMBER} {_NUMBER} {_NUMBER}\)$"),
    "viewBox": re.compile(rf"^{_NUMBER} {_NUMBER} {_NUMBER} {_NUMBER}$"),
    "patternUnits": re.compile(r"^userSpaceOnUse$"),
    "stroke-linejoin": re.compile(r"^round$"),
    # The magnifier glyph's round caps (the icon's own); nothing else.
    "stroke-linecap": re.compile(r"^round$"),
    "font-family": re.compile(rf"^{re.escape(brand_mark.FONT_FAMILY)}$"),
    "font-weight": re.compile(rf"^{brand_mark.FONT_WEIGHT}$"),
    "lengthAdjust": re.compile(r"^spacingAndGlyphs$"),
}
_NUMERIC = re.compile(rf"^{_NUMBER}$")
_SVG_NS = "{http://www.w3.org/2000/svg}"


@functools.cache
def _wordmarks() -> frozenset[str]:
    """Every brand's wordmark, as its ``<text>`` elements' words join."""
    return frozenset(wordmark_of(brand) for brand in brands.BY_NAME)


def svg_problems(svg: bytes) -> list[str]:
    """Every way ``svg`` departs from the allow-list; empty for a clean drawing."""
    problems: list[str] = []
    if b"<!" in svg or b"<?" in svg:
        problems.append("a comment, declaration, doctype or processing instruction")
    if b"&" in svg.replace(b"&amp;", b""):
        # The figures write no entity or character reference but the escaped
        # ampersand of a brand name ("Lark &amp; Lathe"); any other in a value
        # could spell a color the grammar then accepts, or anything else.
        problems.append("an entity or character reference")
    builder = ET.TreeBuilder(insert_comments=True, insert_pis=True)
    parser = ET.XMLParser(target=builder)
    try:
        parser.feed(svg)
        root = parser.close()
    except ET.ParseError as exc:
        return [f"not well-formed XML: {exc}"]
    words: list[str] = []
    for element in root.iter():
        tag = element.tag
        if not isinstance(tag, str):
            problems.append("a comment or processing instruction")
            continue
        local = tag[len(_SVG_NS) :] if tag.startswith(_SVG_NS) else tag
        if not tag.startswith(_SVG_NS):
            problems.append(f"element {tag!r} is outside the SVG namespace")
        if local not in ALLOWED_ELEMENTS:
            problems.append(f"element <{local}> is not allowed")
        if local == "svg" and element is not root:
            problems.append("a nested <svg> is not allowed")
        if local == "text":
            if len(element):
                problems.append("a <text> with child elements")
            words.append(element.text or "")
        for name, value in element.attrib.items():
            if name not in ALLOWED_ATTRIBUTES or (name in _TEXT_ONLY and local != "text"):
                problems.append(f"attribute {name!r} on <{local}> is not allowed")
            elif name == "id" and not _ID.match(value):
                problems.append(f"id {value!r} is not a hatch pattern id")
            elif name != "id" and not (_VALUE_GRAMMAR.get(name) or _NUMERIC).match(value):
                problems.append(f"{name}={value[:40]!r} on <{local}> is not a value it may take")
        for text in (element.tail,) if local == "text" else (element.text, element.tail):
            if text is not None and text.strip():
                problems.append(f"character data {text.strip()[:20]!r} in <{local}>")
    if words and " ".join(words) not in _wordmarks():
        problems.append(f"text {' '.join(words)[:40]!r} is not a brand's wordmark")
    return problems


class UnknownTypeError(KeyError):
    """No figure is defined for this product type."""


def _first(record: Mapping[str, str], names) -> str | None:
    for name in names:
        value = record.get(name)
        if value is not None and str(value).strip():
            return str(value).strip()
    return None


def product_scale_for(
    product_type: str, records: Sequence[Mapping[str, str]], angle: float = 0.0
) -> float:
    """The scale every SKU of a product is drawn at (sheet units per inch): its TYPE's, at
    its ``angle``.

    One constant per type and angle, so siblings draw a head, a thread or a bore
    they share identically and every part of a product is in true proportion; the
    type's largest extent, turned by ``angle``, fills the figure area, so no part of
    the type turned leaves it (#849). A part too small to read gets the magnifier
    (:func:`.sheet.magnifier`) rather than a larger scale. ``records`` is accepted
    so a caller need not know that no record changes the answer.
    """
    # A figure drawn ``fit_turned`` takes its own scale instead, in :func:`_draw`.
    del records
    _, extent = _figure(product_type)
    outline = product_look.OUTLINES.get(product_type)
    if outline is not None and angle:
        return type_scale(product_look.turned_outline(outline, angle))
    return type_scale(product_look.turned(*extent, angle))


def product_angle(
    product_type: str, records: Sequence[Mapping[str, str]], product_id: str
) -> int:
    """The angle every SKU of product ``product_id`` is drawn at: over its type's orientation
    (#849), or level when any of its ``records`` is a pack of several items (#884)."""
    packed = any(_pack_count(product_type, record) > 1 for record in records)
    orientation = product_look.product_orientation(domain.orientation(product_type), packed)
    return product_look.angle_of(product_id, orientation)


def draw_product(
    product_type: str,
    brand: str,
    records: Sequence[Mapping[str, str]],
    product_id: str | None = None,
) -> list[tuple[bytes, str]]:
    """``(svg_bytes, source)`` for each SKU of one product, all at the product's one scale and
    angle (:func:`product_angle`; upright with no ``product_id``); the fixed shape of a breadth
    product steps down its size ladder (gen#719)."""
    angle = product_angle(product_type, records, product_id) if product_id is not None else 0
    scale = product_scale_for(product_type, records, angle)
    ladder = size_rungs.LADDERS.get(product_type)
    ratios = ladder(records) if ladder else [1.0] * len(records)
    return [
        _draw(product_type, brand, record, scale * ratio, angle)
        for record, ratio in zip(records, ratios, strict=True)
    ]


def draw_sku(
    product_type: str, brand: str, record: Mapping[str, str], product_id: str | None = None
) -> tuple[bytes, str]:
    """``(svg_bytes, source)`` for a SKU drawn on its own -- a product of one variant.

    ``source`` is ``record``, ``partial`` or ``nominal`` -- see
    :mod:`.figures` for what each means.
    """
    return draw_product(product_type, brand, [record], product_id)[0]


def drawing_spec(product_type: str, record: Mapping[str, str]) -> dict[str, object]:
    """What one SKU's drawing is asked to render (gen#924): its type's figure (``shape``), the
    fill its ``part`` is painted in (``fill``: the figure's own, such as the record's ``Color``,
    else the one its finish or material picks, as :func:`.sheet.paint` chooses, #1577) and the
    published values the figure reads (``params``). Written beside the image release, so a
    drawing that contradicts its title is traced without re-deriving it."""
    finish = _first(record, FINISH_ATTRIBUTES)
    material = _first(record, MATERIAL_ATTRIBUTES)
    figure = _figure(product_type)[0](dict(record)).figure
    parts = (shape for shape in figure.shapes if getattr(shape, "role", None) == "part")
    own = next((fill for part in parts if (fill := getattr(part, "fill", None))), None)
    fill = own or part_fill(finish, material)
    return {"shape": product_type, "fill": fill, "params": dict(record)}


def _figure(product_type: str):
    try:
        return domain.figure(product_type)
    except KeyError as exc:
        raise UnknownTypeError(f"no figure for product type {product_type!r}") from exc


def _pack_count(product_type: str, record: Mapping[str, str]) -> int:
    """How many items a SKU's card draws: its published pack, on a type with a pack axis.

    A bolt's ``Units per Pack`` is how its price is quoted, not a variant, and its one drawing
    is the item's (gen#14)."""
    if not domain.is_pack_type(product_type):
        return 1
    return int(record.get("Units per Pack") or 1)


def _draw(
    product_type: str, brand: str, record: Mapping[str, str], scale: float, angle: float
) -> tuple[bytes, str]:
    figure_fn, _ = _figure(product_type)
    drawn = figure_fn(dict(record))
    figure = drawn.figure
    if figure.fit_turned:
        scale = outline_scale(figure, angle)
    count = _pack_count(product_type, record)
    if count > 1:
        figure = fan(figure, count)
        x0, y0, x1, y1 = figure.bounds()
        scale = min(scale, type_scale(product_look.turned(x1 - x0, y1 - y0, angle)))
    material = _first(record, MATERIAL_ATTRIBUTES)
    finish = _first(record, FINISH_ATTRIBUTES)
    data = paint(
        figure,
        house_style(brand),
        part_fill(finish, material),
        material_hatch(material),
        scale,
        angle,
    )
    return data, drawn.source


# A domain's figures fill core's drawing slots as they load (its brand marks,
# :func:`.brand_mark.use_marks`), so every registered domain's figures load with this
# package: a caller of :func:`.style.house_style` finds the slot filled (#128).
for _domain in domain.domains():
    _domain.figures()
