"""The thread rows an industrial document publishes (gen#1408)."""

from __future__ import annotations

from synthetic_ecommerce_data.core.model import Attribute


def published_rows(attributes: tuple[Attribute, ...]) -> tuple[Attribute, ...]:
    """``attributes`` as the export writes them."""
    return attributes
