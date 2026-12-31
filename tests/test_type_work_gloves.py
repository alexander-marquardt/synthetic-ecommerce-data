"""Per-type gates for ``work_gloves``, a hand protection type of gen#1521.

The shared gates of :mod:`type_gates`, plus the ones this type adds: every published glove is one
of the module's lines, a product's sizes are neighbouring EN ISO 21420 hand sizes, and each style
is drawn differently.
"""

from __future__ import annotations

import collections
import importlib
import json
from pathlib import Path

import pytest

import type_gates
from published import authored_attributes, authored_entries
from synthetic_ecommerce_data.core import typespec
from synthetic_ecommerce_data.core.drawing import draw_product
from synthetic_ecommerce_data.domains.industrial import names, taxonomy
from synthetic_ecommerce_data.domains.industrial.product_types.safety import work_gloves
from test_attribute_names import CENSUS, OBSERVED
from test_catalog_brands_voice import same_product_duplicates

KEY = "work_gloves"
MODULE = f"synthetic_ecommerce_data.domains.industrial.product_types.safety.{KEY}"
PATH = ("Workshop & safety", "Safety", "Hand protection", "Work gloves")

#: The committed slice: this type's flat records at the default build.
SLICE = Path(__file__).parent / "data" / "golden_slices" / f"{KEY}.jsonl"

#: Two thirds of the default build's SKUs, rounded down to ten.
DEFAULT_SKU_FLOOR = 30
MAIN_COLORS = {"Red", "Blue", "Green", "Yellow", "Black", "White"}


def _module():
    return importlib.import_module(MODULE)


def _default_docs() -> list[dict]:
    return [json.loads(line) for line in type_gates.default_records(KEY)]


def _values(doc: dict) -> dict[str, str]:
    return {a["name"]: a["value"] for a in authored_entries(doc)}


def test_the_type_is_modelled_in_its_own_module():
    assert KEY in typespec.modelled(), f"{KEY} is not a modelled type"


def test_the_default_build_is_deep():
    assert len(_default_docs()) >= DEFAULT_SKU_FLOOR


def test_the_type_sits_under_hand_protection():
    docs = _default_docs()
    assert docs, f"{KEY} built nothing"
    assert {tuple(d["category_path"]) for d in docs} == {PATH}


def test_every_published_glove_is_one_of_the_lines():
    lines = {tuple(line) for line in _module().LINES}
    docs = _default_docs()
    assert docs, f"{KEY} built nothing"
    fields = ("Style", "Material", "Coating", "Color")
    built = {tuple(_values(d)[name] for name in fields) for d in docs}
    assert built <= lines
    assert {line[0] for line in built} == {line[0] for line in lines}, "every style is built"


def test_the_lines_are_distinct_and_come_in_the_main_colors():
    lines = _module().LINES
    assert len(lines) == len(set(lines)) == 42
    assert {line.color for line in lines} == MAIN_COLORS


def test_a_products_sizes_are_neighbouring_hand_sizes():
    order = ["X-Small", "Small", "Medium", "Large", "X-Large", "XX-Large"]
    by_product = collections.defaultdict(list)
    for doc in _default_docs():
        by_product[doc["product_id"]].append(order.index(_values(doc)["Size"]))
    assert by_product, f"{KEY} built nothing"
    for product, indexes in by_product.items():
        assert sorted(indexes) == list(range(min(indexes), max(indexes) + 1)), product


def test_each_style_and_each_color_is_drawn_differently():
    module = _module()
    first = {line.style: line for line in reversed(module.LINES)}
    assert len(first) >= 3
    drawn = {repr(module.figure(_record(line, "Red")).figure.shapes) for line in first.values()}
    assert len(drawn) == len(first)
    line = module.LINES[0]
    colors = {repr(module.figure(_record(line, c)).figure.shapes) for c in MAIN_COLORS}
    assert len(colors) == len(MAIN_COLORS)


def test_the_picture_is_painted_in_the_gloves_color():
    # Read from the SVG: a figure can carry a fill the painter drops.
    module = _module()
    assert module.LINES, "the type has product lines to draw"
    for line in module.LINES:
        record = {**_record(line, line.color), "Material": line.material}
        svg, _ = draw_product(module.KEY, "Tervasko", [record])[0]
        assert f'fill="{work_gloves.COLORS[line.color]}"'.encode() in svg, line


def _record(line, color: str) -> dict[str, str]:
    return {"Style": line.style, "Coating": line.coating, "Color": color, "Size": "Large"}


def test_a_larger_size_is_a_bigger_drawing_read_from_the_record():
    module = _module()
    record = _record(module.LINES[0], "Black")
    small = module.figure({**record, "Size": "Small"})
    large = module.figure(record)
    assert (small.source, large.source) == ("record", "record")
    assert large.figure.size_in > small.figure.size_in


def test_a_work_glove_claims_no_cut_level():
    """The cut-rated gloves are a type of their own beside this one."""
    docs = _default_docs()
    assert docs, f"{KEY} built nothing"
    assert [d["sku"] for d in docs if {"ANSI Cut Level", "Standards"} & set(_values(d))] == []


def test_no_two_skus_of_one_brand_are_the_same_product():
    docs = _default_docs()
    assert docs, f"{KEY} built nothing"
    assert same_product_duplicates(docs) == []


def test_every_published_name_passes_the_census_gate():
    (path,) = taxonomy.LEAVES[KEY]
    emitted = {a["name"] for doc in _default_docs() for a in authored_attributes(doc)}
    assert emitted, f"{KEY} published no attribute"
    assert names.name_problems(emitted, OBSERVED, CENSUS, names.own_nouns(path)) == []


def test_two_builds_are_byte_identical():
    """In two processes: a set-order draw agrees with itself in one."""
    first, second = type_gates.builds_under_two_hash_seeds(KEY)
    assert first, f"{KEY} built nothing"
    report = type_gates.difference(first, second)
    if report:
        pytest.fail(f"{KEY} builds differently under two hash seeds: {report}")


def test_the_committed_golden_slice_is_a_fresh_build():
    """Regenerate with ``uv run python tests/test_type_work_gloves.py``."""
    assert SLICE.is_file(), f"no golden slice at {SLICE}"
    committed = SLICE.read_text(encoding="utf-8").splitlines()
    report = type_gates.difference(committed, type_gates.default_records(KEY))
    if report:
        pytest.fail(f"{SLICE.name} is not a fresh build: {report}")


if __name__ == "__main__":
    SLICE.parent.mkdir(parents=True, exist_ok=True)
    SLICE.write_text(
        "".join(line + "\n" for line in type_gates.default_records(KEY)), encoding="utf-8"
    )
