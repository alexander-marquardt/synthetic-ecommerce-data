"""Insulated work gloves: lined hand protection for cold work (gen#1521, slice 2).

The sibling of :mod:`.work_gloves` with a warm lining. A line is one brand's glove of one style,
shell material, palm coating, lining and color, in a run of neighbouring EN ISO 21420 hand sizes.
The kinds are generated and no standard fixes them, so a line claims none, no cold rating (EN 511)
among them.

**Two places.** It is a winter glove as well, so :mod:`...industrial.multi_path` also files it at
``Mens > Accessories > Gloves``. All of them go there, so the type's share is kept small: at the
usual share its SKUs would outnumber the section's own gloves many times over.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, NamedTuple

from synthetic_ecommerce_data.core.drawing.model import Figure
from synthetic_ecommerce_data.core.price import PriceModel
from synthetic_ecommerce_data.core.typespec import TypeSpec
from synthetic_ecommerce_data.domains.industrial.drawing.figures import Drawn
from synthetic_ecommerce_data.domains.industrial.product_types.safety import (
    cut_resistant_gloves as knit,
)
from synthetic_ecommerce_data.domains.industrial.product_types.safety import work_gloves
from synthetic_ecommerce_data.domains.industrial.vocab import AttrSpec

if TYPE_CHECKING:
    from synthetic_ecommerce_data.domains.industrial.generate import LineDraft

KEY = "insulated_work_gloves"
LABEL = "Insulated Work Glove"
#: The title says winter: a description prints no use line, so the word would be nowhere else.
ITEM = "Insulated Winter Work Glove"


class InsulatedLine(NamedTuple):
    """One glove a brand can offer: what every size of it shares."""

    style: str
    material: str
    coating: str
    lining: str
    color: str


#: Style, shell material, palm coating, lining, and the colors it is sold in.
BASES: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = (
    (("Coated Knit", "Acrylic", "Latex", "Fleece"), work_gloves.ALL),
    (("Leather Driver", "Cowhide Leather", "Uncoated", "Wool"), ("Yellow", "Black", "White")),
    (("Leather Palm", "Cowhide Leather", "Uncoated", "Fleece"), work_gloves.ALL),
    (("Coated Knit", "Polyester", "Nitrile", "Thermal"), work_gloves.ALL),
    (("Mechanics", "Synthetic Leather", "Uncoated", "Thermal"), ("Black", "Red", "Blue")),
    (("Leather Driver", "Goatskin Leather", "Uncoated", "Fleece"), ("White", "Yellow", "Black")),
)
LINES: tuple[InsulatedLine, ...] = tuple(
    InsulatedLine(*line) for line in work_gloves.lines_of(BASES)
)

VOCAB = (
    AttrSpec("Style", "line"),
    AttrSpec("Material", "line"),
    AttrSpec("Coating", "line"),
    AttrSpec("Lining", "line"),
    AttrSpec("Color", "line"),
    AttrSpec("Size", "sku"),
)


def build(gen: Any, type_key: str, category: tuple[str, ...]) -> LineDraft:
    """One line: a brand's lined glove of one kind and color, in a run of neighbouring sizes."""
    line = LINES[gen._rotate(f"line:{type_key}", len(LINES))]
    attrs = [
        ("Style", line.style),
        ("Material", line.material),
        ("Coating", line.coating),
        ("Lining", line.lining),
        ("Color", line.color),
    ]
    return work_gloves.draft_line(gen, type_key, category, ITEM, "IG", attrs)


#: The lining's pale pile, turned out over the cuff's edge.
PILE = "#efe6d2"


def figure(record: dict[str, str]) -> Drawn:
    """The pair of its style (:func:`work_gloves.dress_style`), with the pile of its lining turned
    out in a band over each cuff."""
    size, source = knit.recorded_size(record)

    def dress(fig: Figure, glove: Any, at: knit.Placed, palm: bool) -> None:
        work_gloves.dress_style(fig, glove, at, palm, record, size)
        half = 1.08 * glove.outline[2][0]
        cuff = -glove.ribs[-1][0][1]
        fig.poly(at(work_gloves.band(half, -0.5 * cuff, 0.0)), "grip", PILE)
        tufts = [
            (half * (n / 6 - 1 + (row % 2) / 12), -cuff * (0.1 + 0.15 * row))
            for row in range(3)
            for n in range(1, 12)
        ]
        fig.dots(at(tufts), 0.03 * cuff)

    fill = work_gloves.COLORS.get(record.get("Color", ""))
    return Drawn(knit.pair(size, dress, fill), source)


#: GENERATED, NOT MEASURED: about 16 USD for a standard-tier pair of lined knit gloves, every size
#: of one glove at one price, and leather dearer than a knit.
PRICE = PriceModel(
    16.0, 1.0, 0.0, 0.3, 0.0,
    measured=False,
    option_attribute="Style",
    option_factors={
        "Coated Knit": 1.0, "Leather Palm": 1.3, "Leather Driver": 1.8, "Mechanics": 2.0,
    },
)  # fmt: skip

SPEC = TypeSpec(
    KEY,
    label=LABEL,
    category=("Safety", "Hand Protection", "Insulated Work Gloves"),
    standards_family="hand_tool",
    vocab=VOCAB,
    figure=figure,
    extent=(11.6, 10.9),
    make=build,
    share=0.005,
    price=PRICE,
    claims=None,
    may_claim=frozenset(),
    key_attributes=("Size",),
    compat=False,
    use_lines=(
        "Warm winter gloves for outdoor work, cold stores and snow clearing.",
        "Sold as a pair, lined for the cold. Not rated for cut resistance.",
    ),
)
