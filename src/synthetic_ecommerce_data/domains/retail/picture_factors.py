"""Name the factors that shrank a retail SKU's picture (gen#1406).

Usage::

    uv run python -m synthetic_ecommerce_data.domains.retail.picture_factors <sku | product id>...

Up to three factors scale a SKU's drawing down. Each is written into its served SVG as the
transform of its own group, and until this command nothing printed them by name:

- ``size_rung_scale``: the SKU's rung on its product's size ladder (:mod:`.size_ladder`), its
  ``size_scale`` of the largest rung's :data:`.size_ladder.TOP`, and the scale the drawing is
  drawn at, ``size_scale / TOP`` (``<g class="size">``). The largest rung and a product with one
  size are drawn at 1.
- ``turn_angle`` and ``turn_fit_scale``: the product's turn (:mod:`.orientation`) and how far the
  turned drawing is shrunk to stay inside :data:`.house_styles.TURN_AREA`
  (:func:`.house_styles.turn`, ``<g class="turn">``). An upright product prints 0 and 1.
- ``house_style_scale``: the house style's product scale (:func:`.house_styles.product_transform`,
  ``<g class="product">``), beside the style's own (:func:`.house_styles.style_scale`, 0.86 or
  0.78): less than its own when the logo's reach leaves less room.

The values are read from the bytes :func:`.image_release.render` serves, so they are the ones the
picture holds; nothing on the render path changes, so no image id or content digest moves. A key
is looked up in the catalog a ``v*`` release renders (``--skus ceiling``): first in its templates
(:func:`.scale.templates`, about 20 s), which that build holds unchanged, then, for a derived
style, in the build itself (:func:`.retail_figures.ceiling`, about 2 min). The authored styles
alone are not read: a release gives some of them more sizes, which moves a SKU's rung. A product
id prints every SKU of it.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET

from synthetic_ecommerce_data.domains.retail import (
    house_styles,
    image_release,
    retail_figures,
    scale,
    size_ladder,
)

NS = "{http://www.w3.org/2000/svg}"
_SCALE = re.compile(r"scale\(([-\d.]+)\)")
_ROTATE = re.compile(r"rotate\(([-\d.]+)")


def _transform(root: ET.Element, name: str) -> str | None:
    """The transform of the picture's ``<g class="name">``, or ``None`` when it has none."""
    found = {g.get("transform", "") for g in root.iter(f"{NS}g") if g.get("class") == name}
    if len(found) > 1:
        raise ValueError(f'{len(found)} different <g class="{name}"> transforms: {sorted(found)}')
    return found.pop() if found else None


def _number(pattern: re.Pattern[str], transform: str) -> float:
    m = pattern.search(transform)
    if m is None:
        raise ValueError(f"no {pattern.pattern} in the transform {transform!r}")
    return float(m.group(1))


def read(svg: bytes | str) -> dict[str, float | None]:
    """The factors a served picture holds: ``size_drawn`` (1.0 when not scaled), ``turn_angle``
    (0.0 upright), ``turn_fit_scale`` (1.0 upright) and ``house_style_scale`` (``None`` on the
    plain sheet, which no house style places)."""
    root = ET.fromstring(svg)
    size, turn, product = (_transform(root, name) for name in ("size", "turn", "product"))
    return {
        "size_drawn": 1.0 if size is None else _number(_SCALE, size),
        "turn_angle": 0.0 if turn is None else _number(_ROTATE, turn),
        "turn_fit_scale": 1.0 if turn is None else _number(_SCALE, turn),
        "house_style_scale": None if product is None else _number(_SCALE, product),
    }


def lines(rec: dict, sku: dict) -> list[str]:
    """What the command prints for one SKU: a header, then each factor by name."""
    got = read(image_release.render(rec, sku))
    rung = size_ladder.size_scale(rec, sku)
    own = house_styles.style_scale(house_styles.HOUSE_STYLES[rec["brand"]])
    of = "none" if rung is None else f"{rung:g} of the largest {size_ladder.TOP:g}"
    return [
        f"{sku['sku']} (product {rec['product_id']})",
        f"  size_rung_scale: {of}, drawn at {got['size_drawn']:g}",
        f"  turn_angle: {got['turn_angle']:g}",
        f"  turn_fit_scale: {got['turn_fit_scale']:g}",
        f"  house_style_scale: {got['house_style_scale']:g} (the style's own {own:g})",
    ]


def _matches(recs: list[dict], key: str) -> list[tuple[dict, dict]]:
    return [(r, s) for r in recs for s in r["skus"] if key in (s["sku"], r["product_id"])]


def find(keys: list[str]) -> dict[str, list[tuple[dict, dict]]]:
    """``(record, sku)`` of each SKU a key names, as a SKU or a product id, in the released
    catalog. The ceiling build is made only for a key the templates do not hold."""
    tpls = scale.templates()
    found = {key: _matches(tpls, key) for key in keys}
    missing = [key for key, hits in found.items() if not hits]
    if missing:
        built = retail_figures.ceiling().records
        found.update((key, _matches(built, key)) for key in missing)
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="picture_factors.py", description=__doc__.split("\n")[0])
    parser.add_argument("keys", nargs="+", help="a retail SKU or product id")
    args = parser.parse_args(argv)
    found = find(args.keys)
    for hits in found.values():
        for rec, sku in hits:
            print("\n".join(lines(rec, sku)))
    missing = [key for key, hits in found.items() if not hits]
    for key in missing:
        print(f"no retail SKU or product id in the release is {key!r}", file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
