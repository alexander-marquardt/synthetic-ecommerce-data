"""One command names the factors that shrank a retail SKU's picture (gen#1406).

A SKU's drawing is scaled down by its size-ladder rung (``<g class="size">``), its product's turn
(``<g class="turn">``, shrunk to stay inside ``house_styles.TURN_AREA``) and its house style
(``<g class="product">``). ``picture_factors`` reads each out of the bytes ``image_release.render``
serves and prints it by name. Run on the repo's own 352-style build: no cluster, no network.
"""

from __future__ import annotations

import pytest

from synthetic_ecommerce_data.domains.retail import picture_factors

#: Trousers turned -15 degrees, on the smallest of their size ladder's rungs (0.55 of 0.90).
TURNED_SMALL = "JEA-ROOKLEY-831F59A4"
#: A bottle drawn upright, on no ladder, its house scale cut below its lockup's 0.78 by the logo.
UPRIGHT_UNSCALED = "BEA-FNDSRM-7593EBBF"


def _printed(capsys: pytest.CaptureFixture[str], *keys: str) -> list[str]:
    assert picture_factors.main(list(keys)) == 0
    return capsys.readouterr().out.splitlines()


def test_a_turned_sku_on_a_lower_rung_prints_each_factor_by_name(capsys):
    assert _printed(capsys, TURNED_SMALL) == [
        f"{TURNED_SMALL} (product JEA-ROOKLEY)",
        "  size_rung_scale: 0.55 of the largest 0.9, drawn at 0.6111",
        "  turn_angle: -15",
        "  turn_fit_scale: 0.878",
        "  house_style_scale: 0.805 (the style's own 0.86)",
    ]


def test_an_upright_sku_on_no_ladder_prints_no_rung_and_no_turn(capsys):
    assert _printed(capsys, UPRIGHT_UNSCALED) == [
        f"{UPRIGHT_UNSCALED} (product BEA-FNDSRM)",
        "  size_rung_scale: none, drawn at 1",
        "  turn_angle: 0",
        "  turn_fit_scale: 1",
        "  house_style_scale: 0.662 (the style's own 0.78)",
    ]


def test_a_product_id_prints_every_sku_of_it(capsys):
    out = _printed(capsys, "BEA-FNDSRM")
    headers = [line for line in out if not line.startswith(" ")]
    assert len(headers) > 1
    assert all(line.endswith("(product BEA-FNDSRM)") for line in headers)


def test_a_key_naming_no_sku_fails_and_says_so(capsys):
    assert picture_factors.main(["NO-SUCH-SKU"]) == 1
    assert "NO-SUCH-SKU" in capsys.readouterr().err


def test_a_picture_with_two_different_turns_is_refused():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg">'
        '<g class="turn" transform="scale(0.9) rotate(5)"/>'
        '<g class="turn" transform="scale(0.8) rotate(5)"/></svg>'
    )
    with pytest.raises(ValueError, match="turn"):
        picture_factors.read(svg)


def test_a_picture_with_none_of_the_groups_reads_as_unscaled_upright_and_unplaced():
    assert picture_factors.read('<svg xmlns="http://www.w3.org/2000/svg"><g/></svg>') == {
        "size_drawn": 1.0,
        "turn_angle": 0.0,
        "turn_fit_scale": 1.0,
        "house_style_scale": None,
    }


def test_find_prefers_the_authored_styles_and_falls_back_to_the_scaled_templates(monkeypatch):
    authored = {"product_id": "P-A", "skus": [{"sku": "S-1"}], "from": "authored"}
    scaled = {"product_id": "P-A", "skus": [{"sku": "S-1"}], "from": "scaled"}
    only_scaled = {"product_id": "P-B", "skus": [{"sku": "S-2"}], "from": "scaled"}
    monkeypatch.setattr(picture_factors.image_release, "records", lambda: [authored])
    monkeypatch.setattr(picture_factors.scale, "templates", lambda: [scaled, only_scaled])
    assert picture_factors.find("S-1") == [(authored, {"sku": "S-1"})]
    assert picture_factors.find("S-2") == [(only_scaled, {"sku": "S-2"})]
    assert picture_factors.find("S-3") == []
