"""Industrial gloves are filed in the retail and garden sections they suit (gen#1521, slice 2).

``Hand protection`` holds the cut-resistant, work and insulated work gloves. A latex-dipped
cut-resistant glove is also filed at ``Garden > Garden tools > Gardening gloves``, and an insulated
work glove at ``Mens > Accessories > Gloves``. Each keeps its Hand protection path first; every
other cut-resistant glove and every work glove has that one path.
"""

from __future__ import annotations

import json

import pytest

import type_gates
from synthetic_ecommerce_data.core import emit
from synthetic_ecommerce_data.core.config import GeneratorConfig
from synthetic_ecommerce_data.core.model import Catalog
from synthetic_ecommerce_data.domains.industrial.generate import generate_type
from synthetic_ecommerce_data.prism import index

HAND = ("Workshop & safety", "Safety", "Hand protection")
CUT = (*HAND, "Cut-resistant gloves")
WORK = (*HAND, "Work gloves")
INSULATED = (*HAND, "Insulated work gloves")
GARDEN = ("Garden", "Garden tools", "Gardening gloves")
MENS = ("Mens", "Accessories", "Gloves")
KEYS = ("cut_resistant_gloves", "work_gloves", "insulated_work_gloves")


def _want(key: str, coating: str) -> list[tuple[str, ...]]:
    if key == "cut_resistant_gloves":
        return [CUT, GARDEN] if coating == "Latex" else [CUT]
    return [WORK] if key == "work_gloves" else [INSULATED, MENS]


def _paths(doc: dict) -> list[tuple[str, ...]]:
    return [tuple(p) for p in doc.get("category_paths", [doc["category_path"]])]


def _coating(doc: dict) -> str:
    return str(next(a["value"] for a in doc["attributes"] if a["name"] == "Coating"))


def _flat(key: str) -> list[dict]:
    return [json.loads(line) for line in type_gates.default_records(key)]


def test_every_glove_is_filed_at_the_sections_it_suits() -> None:
    for key in KEYS:
        lines = tuple(generate_type(GeneratorConfig(), key))
        nested = list(emit.iter_nested(Catalog(lines=lines)))
        for docs in (_flat(key), nested):
            assert docs, f"{key} built nothing"
            bad = [_paths(d) for d in docs if _paths(d) != _want(key, _coating(d))]
            assert bad == [], f"{key}: {len(bad)} of {len(docs)}, e.g. {bad[:2]}"


def test_some_cut_resistant_gloves_suit_the_garden_and_most_do_not() -> None:
    docs = _flat("cut_resistant_gloves")
    garden = [d for d in docs if GARDEN in _paths(d)]
    assert 0 < len(garden) < len(docs) / 2, (len(garden), len(docs))


@pytest.mark.parametrize(
    ("key", "further", "word"),
    [("cut_resistant_gloves", GARDEN, "Gardening gloves"), ("insulated_work_gloves", MENS, "Mens")],
)
def test_a_glove_is_found_by_either_path(key: str, further: tuple[str, ...], word: str) -> None:
    rows = [d for d in _flat(key) if "category_paths" in d]
    assert rows, f"no {key} is filed twice"
    for row in rows:
        joined = index.project(row)[index.CATEGORY_PATH_FIELD]
        want = {index.PATH_SEPARATOR.join(p) for p in (row["category_path"], further)}
        assert want <= set(joined), row["sku"]
        assert len(joined) == len(set(joined)), row["sku"]
        assert word in row["text"], row["sku"]


def test_every_insulated_work_glove_is_titled_as_a_winter_glove() -> None:
    docs = _flat("insulated_work_gloves")
    assert docs
    assert [d["title"] for d in docs if "Winter" not in d["title"]] == []
