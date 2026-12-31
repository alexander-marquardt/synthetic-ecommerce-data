"""An industrial line filed at more than one category path (gen#1520).

The retail mugs are the worked example (:mod:`..retail.multi_path`, gen#602): a product document
carries ``category_paths``, its primary ``category_path`` first, then each further path. An
industrial line keeps its primary path in ``ProductLine.category`` and the further ones in
``ProductLine.also_filed``, which :mod:`...core.emit` writes as ``category_paths`` on the nested
and the flat documents. The protective glasses are the first: a shopper browsing the Eyewear
section meets them beside the sunglasses. Two kinds of glove follow (gen#1521): an insulated
work glove is a winter glove, so it is filed with the Mens gloves, and a cut-resistant glove with
a latex-dipped palm, the dip of a gardening glove, is filed with the gardening gloves.
Nothing else in the industrial catalog is filed twice.
"""

from __future__ import annotations

from collections.abc import Iterable

from synthetic_ecommerce_data.core.letter_case import sentence_case
from synthetic_ecommerce_data.core.model import Attribute

#: A rooted primary path, in its published spelling -> the further paths its lines are filed at.
FURTHER: dict[tuple[str, ...], tuple[tuple[str, ...], ...]] = {
    ("Workshop & safety", "Safety", "Eye protection", "Protective glasses"): (
        ("Eyewear", "Protective glasses"),
    ),
    ("Workshop & safety", "Safety", "Hand protection", "Insulated work gloves"): (
        ("Mens", "Accessories", "Gloves"),
    ),
}
CUT_RESISTANT = ("Workshop & safety", "Safety", "Hand protection", "Cut-resistant gloves")
GARDENING_GLOVES = ("Garden", "Garden tools", "Gardening gloves")
#: The palm coating of a cut-resistant glove that suits gardening: it grips wet soil and stems.
GARDEN_COATING = "Latex"


def other_paths(
    category: tuple[str, ...], attributes: Iterable[Attribute] = ()
) -> tuple[tuple[str, ...], ...]:
    """The further paths a line at the rooted ``category`` with ``attributes`` is also filed at;
    empty for most."""
    here = tuple(sentence_case(node) for node in category)
    if here == CUT_RESISTANT:
        suits = any(a.name == "Coating" and a.value == GARDEN_COATING for a in attributes)
        return (GARDENING_GLOVES,) if suits else ()
    return FURTHER.get(here, ())
