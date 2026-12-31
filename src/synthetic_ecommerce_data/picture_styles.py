"""Each product type's picture style: ``technical`` or ``realistic`` (#1516).

    uv run python -m synthetic_ecommerce_data.picture_styles

``technical``: bought on its specification (a bolt, a bearing, a tire). Its line drawing is right as
it is, so it gets no redraw. ``realistic``: chosen by looking (food, clothing, decor, toys).

:func:`decide` reads the style off the type's published documents, never off its name, and
:data:`OVERRIDES` holds the odd case. The command builds both domains and writes every type's
style to ``picture_styles.json``, which :func:`picture_style` reads. How to use it:
docs/picture-styles.md.
"""

from __future__ import annotations

import collections
import concurrent.futures
import functools
import json
from collections.abc import Callable, Iterable, Iterator
from pathlib import Path
from typing import Any, NamedTuple

TECHNICAL, REALISTIC = "technical", "realistic"
STORE = Path(__file__).with_suffix(".json")

#: The SKU options a shopper picks by looking. A product that offers one is not bought on its
#: specification, whatever else it states.
LOOK_OPTIONS = frozenset(
    {
        "color",
        "edition",
        "finish",
        "flavor",
        "lens_color",
        "pattern",
        "shade",
        "shade_color",
        "theme",
        "upper_material",
    }
)

#: The facts a product must match to fit or to work, for a product with no part number. A
#: measurement alone is not one: a sofa states its width and is still chosen by looking.
MATCH_FACTS = frozenset(
    {
        "battery_size",
        "brake_pad_fit",
        "bulb_base",
        "bulb_fitting",
        "coolant_chemistry",
        "max_pressure",
        "output_current",
        "peak_current",
        "power_output",
        "roof_opening",
        "tire_size",
        "trailer_connector",
        "viscosity_grade",
        "wiper_position",
    }
)

_HAMMER = "the maintainer named hammers as realistic (2026-11-21, #1129)"
#: Product type -> its style and why, over whatever the rule says.
OVERRIDES: dict[str, tuple[str, str]] = {
    "Safety Boots": (REALISTIC, "work boots are worn, so chosen by looking (#1516)"),
    "cut_resistant_gloves": (REALISTIC, "gloves are worn, so chosen by looking (#1217)"),
    "hammer_ball_pein": (REALISTIC, _HAMMER),
    "hammer_claw": (REALISTIC, _HAMMER),
    "hammer_club": (REALISTIC, _HAMMER),
    "hammer_dead_blow": (REALISTIC, _HAMMER),
    "hammer_framing": (REALISTIC, _HAMMER),
    "hammer_rubber_mallet": (REALISTIC, _HAMMER),
    "hammer_sledge": (REALISTIC, _HAMMER),
    "insulated_work_gloves": (REALISTIC, "gloves are worn, so chosen by looking (#1521)"),
    "safety_glasses": (REALISTIC, "glasses are worn, so chosen by looking (#1217)"),
    "work_gloves": (REALISTIC, "gloves are worn, so chosen by looking (#1521)"),
}


class Style(NamedTuple):
    """A product type's stored style, how it was decided, and the domain that builds it."""

    style: str
    how: str
    domain: str = ""


def bought_on_specification(doc: dict[str, Any]) -> bool:
    """Whether one product is bought on its specification: no option is picked by looking, and
    either every SKU has a manufacturer part number or the product states a fact to match."""
    if LOOK_OPTIONS.intersection(doc["variant_axes"]):
        return False
    if all("mfr_part_number" in v for v in doc["variants"]):
        return True
    entries = [*doc["attributes"], *(e for v in doc["variants"] for e in v["attributes"])]
    return any(e["key"] in MATCH_FACTS for e in entries)


def decide(ptype: str, docs: list[dict[str, Any]], domain: str = "") -> Style:
    """The style of ``ptype``: its override, else ``technical`` when at least half of its products
    are bought on their specification."""
    if ptype in OVERRIDES:
        style, why = OVERRIDES[ptype]
        return Style(style, f"override: {why}", domain)
    share = sum(map(bought_on_specification, docs)) / len(docs)
    style = TECHNICAL if share >= 0.5 else REALISTIC
    return Style(style, f"rule: {share:.0%} of products bought on specification", domain)


Typed = tuple[str, str, dict[str, Any]]


def _retail() -> Iterator[Typed]:
    """The retail templates, each under its record's type (``Tee`` is published as T-Shirt)."""
    from synthetic_ecommerce_data.domains.retail import export, scale  # noqa: PLC0415

    for rec in scale.templates():
        yield "retail", rec["product_type"], export.standard_document(rec)


def _industrial() -> Iterator[Typed]:
    from synthetic_ecommerce_data.core import emit  # noqa: PLC0415
    from synthetic_ecommerce_data.domains.industrial.generate import generate  # noqa: PLC0415

    for doc in emit.iter_nested(generate()):
        yield "industrial", doc["product_type"], doc


#: Domain -> its published documents, each with its domain and product type.
DOCUMENTS: dict[str, Callable[[], Iterator[Typed]]] = {"retail": _retail, "industrial": _industrial}


def styles(documents: Iterable[Typed]) -> dict[str, Style]:
    """Every product type's style, from its documents."""
    docs: dict[tuple[str, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for domain, ptype, doc in documents:
        docs[(ptype, domain)].append(doc)
    return {ptype: decide(ptype, ds, domain) for (ptype, domain), ds in sorted(docs.items())}


@functools.cache
def stored() -> dict[str, Style]:
    """The stored style of every product type of both domains."""
    return {t: Style(**row) for t, row in json.loads(STORE.read_text(encoding="utf-8")).items()}


def picture_style(ptype: str) -> str:
    """``technical`` or ``realistic``. ``KeyError`` for a type the store does not hold."""
    return stored()[ptype].style


def _built(domain: str) -> dict[str, Style]:
    return styles(DOCUMENTS[domain]())


def main() -> int:
    with concurrent.futures.ProcessPoolExecutor(len(DOCUMENTS)) as pool:
        built = {t: s for part in pool.map(_built, DOCUMENTS) for t, s in part.items()}
    rows = [f"{json.dumps(t)}: {json.dumps(s._asdict())}" for t, s in sorted(built.items())]
    STORE.write_text("{\n" + ",\n".join(rows) + "\n}\n", encoding="utf-8")
    counts = collections.Counter((s.domain, s.style) for s in built.values())
    for (domain, style), n in sorted(counts.items()):
        print(f"{domain} {style}: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
