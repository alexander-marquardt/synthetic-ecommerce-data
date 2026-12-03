"""A fruit or vegetable is never drawn dashed, whatever its brand's house style (gen#1311, slice 1).

A ``dashed`` house style (#55) gave every ink stroke of 2.5 px or more ``stroke-dasharray="9 4"``,
the fruit in a pile or a punnet included: a grocery search for "orange" showed Freshfold's oranges
with dashed skins. The dash is a brand lever for manufactured goods. A natural object is drawn in
a ``fruit`` group (``kit_produce``, ``kit_punnet``), and ``house_styles.restyle`` leaves every
stroke inside one solid. Packaging and every other drawn good still dash.
"""

from __future__ import annotations

import functools
import xml.etree.ElementTree as ET

from synthetic_ecommerce_data.domains.retail import grocery, house_styles, image_release, kit
from synthetic_ecommerce_data.domains.retail.kit import INK, Fill

PRODUCE = ("produce_pile", "punnet")
DASHED_BRAND = "Freshfold"


@functools.cache
def _produce() -> tuple[tuple[dict, dict], ...]:
    """Every produce SKU of a grocery build that sells each produce family."""
    return tuple(
        (rec, sku)
        for rec in grocery.build(1200)
        if rec["drawing"]["shape"] in PRODUCE
        for sku in rec["skus"]
    )


def _dashed_in_fruit(svg: str) -> list[str]:
    """The tags of the strokes ``svg`` dashes inside a ``fruit`` group (or on a fruit itself)."""
    out: list[str] = []

    def walk(el: ET.Element, inside: bool) -> None:
        inside = inside or el.get("class") == "fruit"
        if inside and el.get("stroke-dasharray"):
            out.append(el.tag.rsplit("}", 1)[-1])
        for child in el:
            walk(child, inside)

    walk(ET.fromstring(svg), False)
    return out


def test_no_produce_sku_draws_a_dashed_fruit_body() -> None:
    """Every produce SKU, as the image release draws it, has no dash on a fruit; the build sells
    produce of a dashed brand, so the check is not met by having none to dash."""
    skus = _produce()
    assert {rec["product_id"].split("-")[1] for rec, _ in skus} >= {"ORA", "APP", "LEM", "VEG"}
    assert any(house_styles.HOUSE_STYLES[rec["brand"]].dashed for rec, _ in skus)
    dashed = {
        sku["sku"]: tags
        for rec, sku in skus
        if (tags := _dashed_in_fruit(image_release.render(rec, sku).decode()))
    }
    assert dashed == {}


def test_a_dashed_brand_still_dashes_a_manufactured_good_and_a_punnet_tray() -> None:
    style = house_styles.HOUSE_STYLES[DASHED_BRAND]
    assert style.dashed
    fill = Fill("solid", "#d0a040", "#a07020")
    jar = house_styles.restyle("".join(kit.shapes()["jar"]("#d0a040", fill, "Jam")), style)
    assert 'stroke-dasharray="9 4"' in jar
    punnet = house_styles.restyle(
        "".join(kit.shapes()["punnet"]("#2f6b3c", fill, "Veg", produce="tomato")), style
    )
    assert 'stroke-dasharray="9 4"' in punnet
    assert _dashed_in_fruit(f'<svg xmlns="http://www.w3.org/2000/svg">{punnet}</svg>') == []


def test_a_stroke_in_a_group_nested_in_a_fruit_stays_solid() -> None:
    """The fruit group's own children nest (a gloss, a calyx): its whole subtree stays solid, and
    the strokes after it close dash again."""
    stroke = f'<path d="M0,0 L9,9" fill="none" stroke="{INK}" stroke-width="3"/>'
    fragment = f'<g class="fruit"><g>{stroke}</g>{stroke}</g><g/>{stroke}'
    out = house_styles.restyle(fragment, house_styles.HOUSE_STYLES[DASHED_BRAND])
    assert out.count("stroke-dasharray") == 1
    assert out.endswith('stroke-dasharray="9 4"/>')
