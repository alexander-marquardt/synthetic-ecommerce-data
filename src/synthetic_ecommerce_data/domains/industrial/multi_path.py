"""An industrial line filed at more than one category path (gen#1520).

The retail mugs are the worked example (:mod:`..retail.multi_path`, gen#602): a product document
carries ``category_paths``, its primary ``category_path`` first, then each further path. An
industrial line keeps its primary path in ``ProductLine.category`` and the further ones in
``ProductLine.also_filed``, which :mod:`...core.emit` writes as ``category_paths`` on the nested
and the flat documents. The protective glasses are the first: a shopper browsing the Eyewear
section meets them beside the sunglasses. Nothing else in the industrial catalog is filed twice.
"""

from __future__ import annotations

from synthetic_ecommerce_data.core.letter_case import sentence_case

#: A rooted primary path, in its published spelling -> the further paths its lines are filed at.
FURTHER: dict[tuple[str, ...], tuple[tuple[str, ...], ...]] = {
    ("Workshop & safety", "Safety", "Eye protection", "Protective glasses"): (
        ("Eyewear", "Protective glasses"),
    ),
}


def other_paths(category: tuple[str, ...]) -> tuple[tuple[str, ...], ...]:
    """The further paths a line at the rooted ``category`` is also filed at; empty for most."""
    return FURTHER.get(tuple(sentence_case(node) for node in category), ())
