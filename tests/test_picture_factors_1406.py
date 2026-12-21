"""One command names the factors that shrank a retail SKU's picture (gen#1406).

A SKU's drawing is scaled down by its size-ladder rung (``<g class="size">``), its product's turn
(``<g class="turn">``, shrunk to stay inside ``house_styles.TURN_AREA``) and its house style
(``<g class="product">``). ``picture_factors`` reads each out of the bytes ``image_release.render``
serves and prints it by name, for the catalog a ``v*`` release renders (``--skus ceiling``). Run on
the repo's own builds: no cluster, no network.
"""

from __future__ import annotations

import pytest

from retail_ceiling import ceiling_build
from synthetic_ecommerce_data.domains.retail import image_release, picture_factors, retail_figures

#: Trousers turned -15 degrees, on the smallest of their size ladder's rungs (0.55 of 0.90).
TURNED_SMALL = "JEA-ROOKLEY-831F59A4"
#: A bottle drawn upright, on no ladder, its house scale cut below its lockup's 0.78 by the logo.
UPRIGHT_UNSCALED = "BEA-FNDSRM-7593EBBF"
#: Jeans whose size ladder is longer in the release than in the authored style, so its rung moves.
RELEASE_DIFFERS = "JEA-PENHALLOW-75E6BF6D"
#: A SKU of an authored style that the release's build of the style does not hold.
NOT_RELEASED = "FTW-WSLMOC-EB8B33BB"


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


def test_a_sku_the_release_draws_smaller_than_the_authored_style_prints_the_release(capsys):
    """The authored style alone gives this SKU rung 0.6083, drawn at 0.6759 (#1430's review)."""
    assert _printed(capsys, RELEASE_DIFFERS) == [
        f"{RELEASE_DIFFERS} (product JEA-PENHALLOW)",
        "  size_rung_scale: 0.5889 of the largest 0.9, drawn at 0.6543",
        "  turn_angle: 15",
        "  turn_fit_scale: 0.943",
        "  house_style_scale: 0.805 (the style's own 0.86)",
    ]


def test_a_product_id_prints_the_skus_the_release_adds_to_the_authored_style(capsys):
    def skus(recs: list[dict]) -> list[str]:
        return [s["sku"] for r in recs if r["product_id"] == "JEA-ROOKLEY" for s in r["skus"]]

    released = skus(ceiling_build().records)
    assert len(released) > len(skus(image_release.records()))
    out = _printed(capsys, "JEA-ROOKLEY")
    assert [line.split()[0] for line in out if not line.startswith(" ")] == released


def test_a_derived_style_only_the_ceiling_build_holds_is_found(capsys):
    build = ceiling_build()
    rec = next(r for r in build.records if r["product_id"] in build.template_of)
    sku = rec["skus"][0]["sku"]
    assert _printed(capsys, sku)[0] == f"{sku} (product {rec['product_id']})"


def test_an_authored_sku_the_release_does_not_hold_is_not_printed(capsys):
    assert any(s["sku"] == NOT_RELEASED for r in image_release.records() for s in r["skus"])
    assert picture_factors.main([NOT_RELEASED]) == 1
    got = capsys.readouterr()
    assert got.out == ""
    assert NOT_RELEASED in got.err


def test_the_ceiling_build_is_made_only_for_a_key_the_templates_do_not_hold(monkeypatch, capsys):
    template = next(r for r in image_release.records() if r["product_id"] == "BEA-FNDSRM")
    monkeypatch.setattr(picture_factors.scale, "templates", lambda: [template])

    def built():
        raise AssertionError("the ceiling build was made for a template's SKU")

    monkeypatch.setattr(retail_figures, "ceiling", built)
    assert _printed(capsys, UPRIGHT_UNSCALED)[0] == f"{UPRIGHT_UNSCALED} (product BEA-FNDSRM)"
