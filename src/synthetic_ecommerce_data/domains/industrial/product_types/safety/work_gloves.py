"""Work gloves: everyday hand protection that claims no cut rating (gen#1521, slice 2).

``Hand protection`` held the cut-resistant gloves only, so a search for ``work gloves`` met no
plain pair. A line is one brand's glove of one style, shell material, palm coating and color; its
SKUs are a run of neighbouring EN ISO 21420 hand sizes, the table and the run of the
cut-resistant gloves (:mod:`.cut_resistant_gloves`).

**Lines.** :data:`BASES` are the usual kinds of work glove: a knit shell with a dipped palm, a
cotton knit with a dotted grip, a leather driver, a cloth-backed glove with a leather palm, and a
mechanic's glove of synthetic leather. They are generated, not read from one maker's guide, and
no standard fixes them, so a line claims none. The colors are the six main ones (gen#275), fewer
where the kind is not sold in all of them.

**Not filed in retail.** A work glove keeps its one path. The leather gardening gloves of the
Garden section are filed here too (:mod:`...retail.multi_path`).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, NamedTuple

from synthetic_ecommerce_data.core.drawing.model import Figure, Point
from synthetic_ecommerce_data.core.model import keyword_attribute
from synthetic_ecommerce_data.core.price import PriceModel
from synthetic_ecommerce_data.core.typespec import TypeSpec
from synthetic_ecommerce_data.domains.industrial.drawing.figures import Drawn
from synthetic_ecommerce_data.domains.industrial.product_types.safety import (
    cut_resistant_gloves as knit,
)
from synthetic_ecommerce_data.domains.industrial.vocab import AttrSpec

if TYPE_CHECKING:
    from synthetic_ecommerce_data.domains.industrial.generate import LineDraft

KEY = "work_gloves"
ITEM = "Work Glove"
PROVENANCE = "generated glove styles; sizes are the EN ISO 21420 hand sizes"

#: The six main colors (gen#275), and the swatch the drawing fills the glove with.
COLORS: dict[str, str] = {
    "Black": "#2d2d33",
    "Blue": "#3f6fb5",
    "Yellow": "#e3b23c",
    "Red": "#b8352c",
    "Green": "#4f8a3a",
    "White": "#f4f1ea",
}
ALL = tuple(COLORS)


class WorkLine(NamedTuple):
    """One glove a brand can offer: what every size of it shares."""

    style: str
    material: str
    coating: str
    color: str


#: Style, shell material, palm coating, and the colors it is sold in.
BASES: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = (
    (("Coated Knit", "Polyester", "Nitrile"), ALL),
    (("Leather Driver", "Cowhide Leather", "Uncoated"), ("Yellow", "Black", "White", "Red")),
    (("Dotted Knit", "Cotton", "PVC Dots"), ALL),
    (("Leather Palm", "Cowhide Leather", "Uncoated"), ALL),
    (("Coated Knit", "Nylon", "Polyurethane"), ALL),
    (("Mechanics", "Synthetic Leather", "Uncoated"), ("Black", "Red", "Blue", "Green")),
    (("Leather Driver", "Goatskin Leather", "Uncoated"), ("White", "Yellow", "Black", "Blue")),
    (("Coated Knit", "Cotton", "Latex"), ALL),
)


def lines_of(
    bases: Sequence[tuple[tuple[str, ...], tuple[str, ...]]],
) -> list[tuple[str, ...]]:
    """Every base in every color it is sold in. A round takes each base once, one color further
    on, so a small build already offers every style and a mix of colors."""
    rounds = max(len(colors) for _, colors in bases)
    return [
        (*base, colors[(turn + n) % len(colors)])
        for turn in range(rounds)
        for n, (base, colors) in enumerate(bases)
        if turn < len(colors)
    ]


LINES: tuple[WorkLine, ...] = tuple(WorkLine(*line) for line in lines_of(BASES))

VOCAB = (
    AttrSpec("Style", "line"),
    AttrSpec("Material", "line"),
    AttrSpec("Coating", "line"),
    AttrSpec("Color", "line"),
    AttrSpec("Size", "sku"),
)


def build(gen: Any, type_key: str, category: tuple[str, ...]) -> LineDraft:
    """One line: a brand's glove of one kind and color, in a run of neighbouring sizes."""
    line = LINES[gen._rotate(f"line:{type_key}", len(LINES))]
    attrs = [
        ("Style", line.style),
        ("Material", line.material),
        ("Coating", line.coating),
        ("Color", line.color),
    ]
    return draft_line(gen, type_key, category, ITEM, "WG", attrs)


def draft_line(
    gen: Any,
    type_key: str,
    category: tuple[str, ...],
    item: str,
    series: str,
    attrs: list[tuple[str, str]],
) -> LineDraft:
    """A brand's glove with ``attrs``, titled by its style and color."""
    # Imported here: generate imports the type tables, which discover this module.
    from synthetic_ecommerce_data.core.brands import pick_brand
    from synthetic_ecommerce_data.domains.industrial.generate import LineDraft

    brand = pick_brand(gen.rng, type_key, gen._exhausted)
    draft = LineDraft(
        item=item,
        brand=brand,
        series=f"{series}{gen.rng.randint(100, 999)}",
        category=category,
        provenance=PROVENANCE,
    )
    draft.line_attrs = [keyword_attribute(name, value) for name, value in attrs]
    draft.descriptors = [(name, value) for name, value in attrs if name in ("Style", "Color")]
    knit.add_size_run(gen, draft)
    return draft


#: The usual tan of a split-leather palm, and the dark strap and pad of a mechanic's glove.
LEATHER_PALM = "#c08a4e"
TRIM = "#3b3e42"


def dress_style(
    fig: Figure, glove: Any, at: knit.Placed, palm: bool, record: dict[str, str], size: Any
) -> None:
    """What the style shows: the dip or dots and knit cuff of a knit glove, the finger seams and
    gathered wrist of a leather driver, the leather palm and wide cuff of a leather-palm glove,
    the knuckle pad and wrist strap of a mechanic's glove."""
    style = record.get("Style", "")
    if style in ("Coated Knit", "Dotted Knit", ""):
        if palm:
            knit.dip(fig, glove, at, record.get("Coating", ""), size)
        knit.ribs(fig, glove, at)
        return
    wrist = glove.outline[2][0]
    cuff = -glove.ribs[-1][0][1]
    top = min(y for _, y in glove.outline)
    if style == "Leather Palm":
        if palm:
            fig.poly(at(glove.coat), "grip", LEATHER_PALM)
        else:
            fig.poly(at(band(0.95 * wrist, -2.1 * cuff, -1.7 * cuff)), "grip", LEATHER_PALM)
        fig.poly(at(band(1.06 * wrist, -cuff, 0.0)), "grip", LEATHER_PALM)
        fig.lines([_across(at, 1.06 * wrist, -k * cuff) for k in (0.12, 0.88)])
        return
    seams = [((x * wrist, 0.52 * top), (0.8 * x * wrist, -1.35 * cuff)) for x in (-0.5, 0.0, 0.5)]
    fig.lines([tuple(at(list(seam))) for seam in seams])  # type: ignore[misc]
    if style == "Mechanics":
        if not palm:
            fig.poly(at(band(0.95 * wrist, 0.56 * top, 0.46 * top)), "grip", TRIM)
        fig.poly(at(band(wrist, -0.8 * cuff, -0.3 * cuff)), "grip", TRIM)
        return
    gathers = [_across(at, 0.98 * wrist, -k * cuff) for k in (0.86, 0.95, 1.04)]
    fig.lines([*gathers, _across(at, wrist, -0.12 * cuff)])


def band(half: float, top: float, bottom: float) -> list[Point]:
    """A strip across the glove, ``half`` to either side of its middle."""
    return [(-half, top), (half, top), (half, bottom), (-half, bottom)]


def _across(at: knit.Placed, half: float, y: float) -> tuple[Point, Point]:
    start, end = at([(-half, y), (half, y)])
    return start, end


def figure(record: dict[str, str]) -> Drawn:
    """A pair in the record's color and size, dressed by its style (:func:`dress_style`)."""
    size, source = knit.recorded_size(record)

    def dress(fig: Figure, glove: Any, at: knit.Placed, palm: bool) -> None:
        dress_style(fig, glove, at, palm, record, size)

    return Drawn(knit.pair(size, dress, COLORS.get(record.get("Color", ""))), source)


#: GENERATED, NOT MEASURED: about 9 USD for a standard-tier pair of coated knit gloves, every size
#: of one glove at one price, and leather dearer than a knit.
PRICE = PriceModel(
    9.0, 1.0, 0.0, 0.3, 0.0,
    measured=False,
    option_attribute="Style",
    option_factors={
        "Dotted Knit": 0.6, "Coated Knit": 1.0, "Leather Palm": 1.4, "Leather Driver": 2.0,
        "Mechanics": 2.4,
    },
)  # fmt: skip

SPEC = TypeSpec(
    KEY,
    label=ITEM,
    category=("Safety", "Hand Protection", "Work Gloves"),
    standards_family="hand_tool",
    vocab=VOCAB,
    figure=figure,
    extent=(11.1, 10.8),
    make=build,
    share=0.012,
    price=PRICE,
    claims=None,
    may_claim=frozenset(),
    key_attributes=("Size",),
    compat=False,
    use_lines=(
        "For lifting, hauling, loading and general site work.",
        "Sold as a pair. Not rated for cut resistance.",
    ),
)
