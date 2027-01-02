"""A family of textured looks is a module, found by walking its package (#1653)."""

from __future__ import annotations

from synthetic_ecommerce_data.domains.retail import textured_looks


def test_the_shared_module_holds_no_row_of_its_own() -> None:
    """A row written there is a line every pull request on another look edits too."""
    source = textured_looks.__file__
    assert source is not None
    with open(source, encoding="utf-8") as file:
        text = file.read()
    assert textured_looks.LOOKS and textured_looks.BOTTOMS
    assert [look for look in set(textured_looks.LOOKS.values()) if f'"{look}"' in text] == []
