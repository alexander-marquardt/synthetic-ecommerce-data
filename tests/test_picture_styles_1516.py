"""Each product type's picture style, ``technical`` or ``realistic``, is stored (#1516)."""

from __future__ import annotations

import pytest

from synthetic_ecommerce_data import picture_styles as ps

REBUILD = "run: uv run python -m synthetic_ecommerce_data.picture_styles"


def _doc(*options: str, part: bool = False, facts: tuple[str, ...] = ()) -> dict:
    """A published document with these options, facts and, for ``part``, part-numbered SKUs."""
    sku = {"sku": "1", "attributes": []} | ({"mfr_part_number": "HN1-1"} if part else {})
    return {
        "variant_axes": list(options),
        "attributes": [{"key": k, "value": "1"} for k in facts],
        "variants": [sku],
    }


BOLT = _doc("length", part=True)


@pytest.mark.parametrize(
    ("ptype", "style"),
    [
        ("bolt_hex", ps.TECHNICAL),
        ("nut_hex", ps.TECHNICAL),
        ("Tire", ps.TECHNICAL),
        ("Nuts & Popcorn", ps.REALISTIC),
        ("Chocolate Bar", ps.REALISTIC),
        ("Dress", ps.REALISTIC),
        ("safety_glasses", ps.REALISTIC),
        ("hammer_claw", ps.REALISTIC),
        ("Safety Boots", ps.REALISTIC),
    ],
)
def test_the_stored_style_of_an_example_type(ptype: str, style: str) -> None:
    assert ps.picture_style(ptype) == style


@pytest.mark.parametrize(
    ("doc", "style"),
    [
        (BOLT, ps.TECHNICAL),
        (_doc("tire_size", facts=("tire_size",)), ps.TECHNICAL),
        (_doc("lens_color", part=True), ps.REALISTIC),
        (_doc("color", "size_uk"), ps.REALISTIC),
        (_doc("item_width", facts=("item_width",)), ps.REALISTIC),
        (_doc("pack_size"), ps.REALISTIC),
    ],
    ids=["part number", "must match", "part by color", "clothing", "furniture", "food"],
)
def test_the_rule_reads_what_the_products_state(doc: dict, style: str) -> None:
    assert ps.decide("a type no override names", [doc]).style == style


def test_most_of_a_types_products_decide_it() -> None:
    plain = _doc("color")
    assert ps.decide("x", [BOLT, BOLT, plain]).style == ps.TECHNICAL
    assert ps.decide("x", [BOLT, plain, plain]).style == ps.REALISTIC


def test_the_work_boots_override_wins_over_the_rule() -> None:
    """Given the data of a bolt, the rule says technical and the override still says realistic."""
    assert ps.decide("bolt_hex", [BOLT]).style == ps.TECHNICAL
    boots = ps.decide("Safety Boots", [BOLT])
    assert boots.style == ps.REALISTIC
    assert boots.how.startswith("override: ")


@pytest.mark.parametrize("domain", ["retail", "industrial"])
def test_the_stored_styles_are_what_the_rule_gives_today(domain: str) -> None:
    built = ps.styles(ps.DOCUMENTS[domain]())
    assert len(built) > 100
    stored = ps.stored()
    assert {t: stored.get(t) for t in built} == built, REBUILD
    ours = {t for t, s in stored.items() if s.domain == domain}
    assert ours == built.keys(), REBUILD


def test_every_override_names_a_product_type() -> None:
    assert ps.OVERRIDES
    assert ps.OVERRIDES.keys() <= ps.stored().keys()
