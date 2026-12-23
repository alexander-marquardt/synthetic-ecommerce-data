"""The retail build says what each SKU really is and what its record leaves out (gen#1446)."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from retail_templates import templates
from synthetic_ecommerce_data.core import ground_truth
from synthetic_ecommerce_data.domains.retail import attribute_cleanup, scale, true_facts

SKUS = 2000
#: Styles read at a time.
BATCH = 250
#: Two builds under different hash seeds: a set's order that leaks into a file shows as a diff.
HASH_SEEDS = ("1", "987")


def _record(**attributes: str) -> dict[str, Any]:
    """An authored raincoat with one size run, its attributes replaced by ``attributes``."""
    rec = copy.deepcopy(next(r for r in templates() if r["product_type"] == "Raincoat"))
    rec["attributes"] = [
        {"key": key, "name": key.replace("_", " ").capitalize(), "value": value}
        for key, value in attributes.items()
    ]
    return rec


def _rows(records: list[dict]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    flat = scale.flat(scale.documents(scale.Scaled(records, {})))
    return list(true_facts.iter_rows(records, flat)), flat


def _undone(row: dict[str, Any]) -> dict[str, list[str]]:
    """The facets the record publishes: the row's facts less the ones it withholds."""
    facts = {a["key"]: a["values"] for a in row["attributes"]}
    for change in row["changes"]:
        assert facts.pop(change["key"]) == change["original"]
        assert change["published"] == []
    return facts


def test_a_withheld_no_is_in_every_sku_row_with_the_original() -> None:
    rec = _record(waterproof="No", hood="Yes")
    rows, flat = _rows([rec])
    assert len(rows) == rec["sku_count"]
    for row, doc in zip(rows, flat, strict=True):
        assert (row["sku"], row["product_id"]) == (doc["sku"], rec["product_id"])
        assert (row["product_type"], row["type_key"]) == ("Raincoat", "Raincoat")
        facts = {a["key"]: (a["name"], a["values"]) for a in row["attributes"]}
        assert facts["waterproof"] == ("Waterproof", ["No"])
        assert facts["hood"] == ("Hood", ["Yes"])
        assert "waterproof" not in doc["facets"]
        withheld = {"change": "withheld", "key": "waterproof", "original": ["No"], "published": []}
        assert withheld in row["changes"]
        assert "hood" not in {c["key"] for c in row["changes"]}


def test_a_sku_that_states_the_fact_itself_is_not_held_to_its_styles_no() -> None:
    rec = _record(edition="No")
    first, second, *_ = rec["skus"]
    first["edition"], second["theme"] = "Deluxe", "No"
    rows, _ = _rows([rec])
    held = {
        r["sku"]: [c["key"] for c in r["changes"] if c["key"] in {"edition", "theme"}] for r in rows
    }
    assert held[first["sku"]] == []
    assert held[second["sku"]] == ["edition", "theme"]
    assert all(keys == ["edition"] for sku, keys in list(held.items())[2:])


def test_every_authored_style_is_its_published_record_and_what_that_withholds() -> None:
    """Every style, so every way a fact is published: a fact of any other fate stops the build."""
    records = templates()
    kinds: Counter[str] = Counter()
    names: dict[str, str] = {}
    for start in range(0, len(records), BATCH):  # every row at once is 1.5 GB
        batch = records[start : start + BATCH]
        rows, flat = _rows(batch)
        assert [r["sku"] for r in rows] == [d["sku"] for d in flat]
        assert len(rows) == sum(r["sku_count"] for r in batch)
        for row, doc in zip(rows, flat, strict=True):
            assert _undone(row) == doc["facets"], row["sku"]
            kinds.update(c["change"] for c in row["changes"])
            names |= {a["key"]: a["name"] for a in row["attributes"]}
    assert set(kinds) == {"withheld"}
    assert (names["may_contain"], names["ingredients"]) == ("May contain", "Ingredients")


def test_a_value_that_only_repeats_the_type_is_not_a_lost_fact() -> None:
    entry = {"key": "type", "name": "Type", "value": "Raincoat"}
    assert attribute_cleanup.unpublished([entry], "Raincoat") == []
    assert attribute_cleanup.clean([entry], "Raincoat") == []


def test_a_fact_left_out_for_another_reason_stops_the_build(monkeypatch) -> None:
    """A clean-up that starts to lose a fact is found, not published as the whole truth."""
    rec = _record(waterproof="Yes", hood="Yes")
    real = attribute_cleanup.clean

    def lossy(entries, *args, **kwargs):
        return [e for e in real(entries, *args, **kwargs) if e["key"] != "hood"]

    monkeypatch.setattr(attribute_cleanup, "clean", lossy)
    stopped = ""
    try:
        _rows([rec])
    except ValueError as error:
        stopped = str(error)
    assert "publishes no hood" in stopped, "a lost fact went unlisted"


def test_a_lost_value_stops_the_build_when_its_key_keeps_another(monkeypatch) -> None:
    rec = _record(hood="Yes")
    rec["attributes"] += [
        {"key": "feature", "name": "Feature", "value": v} for v in ("Packable", "Taped seams")
    ]
    rows, _ = _rows([rec])
    for row in rows:
        facts = {a["key"]: a["values"] for a in row["attributes"]}
        assert facts["feature"] == ["Packable", "Taped seams"]
    real = attribute_cleanup.clean

    def lossy(entries, *args, **kwargs):
        return [e for e in real(entries, *args, **kwargs) if e["value"] != "Taped seams"]

    monkeypatch.setattr(attribute_cleanup, "clean", lossy)
    stopped = ""
    try:
        _rows([rec])
    except ValueError as error:
        stopped = str(error)
    assert "publishes no feature, made as 'Taped seams'" in stopped, "a lost value went unlisted"


def test_a_neck_that_gives_way_to_the_authored_neckline_is_not_a_lost_fact() -> None:
    def entry(key: str, value: str) -> dict[str, str]:
        return {"key": key, "name": key, "value": value}

    neck, cable = entry("knit_style", "Crew Neck"), entry("knit_style", "Cable Knit")
    collar = entry("neckline", "collared")
    assert attribute_cleanup.unpublished([neck, cable, collar], "Polo Jumper") == []
    published = attribute_cleanup.clean([neck, cable, collar], "Polo Jumper")
    assert [e["value"] for e in published] == ["Cable Knit", "Collared"]


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> list[Path]:
    """The retail build run twice at once, each under its own hash seed."""
    outs = [tmp_path_factory.mktemp(f"retail{seed}") for seed in HASH_SEEDS]
    runs = [
        subprocess.Popen(
            [sys.executable, "-m", scale.__name__, "--skus", str(SKUS)]
            + ["--out", str(out / "nested.jsonl"), "--flat", str(out / "flat.jsonl")],
            env={**os.environ, "PYTHONHASHSEED": seed},
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        for seed, out in zip(HASH_SEEDS, outs, strict=True)
    ]
    errors = [run.communicate()[1] for run in runs]
    assert [run.returncode for run in runs] == [0, 0], errors
    return outs


def test_the_retail_build_writes_one_row_per_published_sku(built: list[Path]) -> None:
    path = built[0] / ground_truth.FILE
    assert path.is_file(), "the retail build wrote no ground truth"
    skus = [json.loads(line)["sku"] for line in path.read_text("utf-8").splitlines()]
    flat = (built[0] / "flat.jsonl").read_text("utf-8").splitlines()
    assert skus == [json.loads(line)["sku"] for line in flat]
    assert len(set(skus)) == len(skus) >= SKUS


def test_two_retail_builds_write_the_same_bytes(built: list[Path]) -> None:
    first, second = (
        {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir()} for out in built
    )
    assert set(first) == {"nested.jsonl", "flat.jsonl", ground_truth.FILE}
    assert first == second


def test_the_other_files_are_the_documents_the_rows_were_read_from(built: list[Path]) -> None:
    """Reading the rows changes no record, and the file adds nothing to the other two."""
    scaled = scale.build(SKUS)
    docs = scale.documents(scaled)
    flat = scale.flat(docs)
    for name, rows in (("nested.jsonl", docs), ("flat.jsonl", flat)):
        want = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)
        assert (built[0] / name).read_text("utf-8") == want, name
    before = copy.deepcopy((scaled.records, flat))
    assert len(list(true_facts.iter_rows(scaled.records, flat))) == len(flat)
    assert (scaled.records, flat) == before
