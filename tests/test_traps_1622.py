"""``docs/traps.md`` lists every kind of trap the generator sets (gen#1622)."""

from __future__ import annotations

from synthetic_ecommerce_data import traps


def test_every_kind_the_generator_registers_has_a_row():
    """Claim: a decoy class, a noise kind or a defect that no row covers fails here."""
    assert traps.missing_rows() == []
