"""The ceiling build does each piece of its work once (#1035).

A push run's last test shards wait for the ``ceiling-catalogue (ceiling)`` leg's slot, so that
leg's build step sets when they start. ``scripts/build_ceiling.py`` took 142 s at 392ace80 and
194 s at 40bbe676 on one machine: ``scale.build`` summed the SKUs of every record so far for each
of the 27,808 templates, and ``scale.templates()`` (about 19 s) ran five times in one
measurement (docs/ci-sharding.md, "The ceiling build does its work once").

These tests count the work on stand-in templates and build no catalogue.
"""

from __future__ import annotations

import pytest

from synthetic_ecommerce_data.domains.retail import retail_figures, scale, templates_hold


class _Counted(dict):
    """A template that counts how often its ``sku_count`` is read."""

    def __init__(self, reads: list[int], **fields: object) -> None:
        super().__init__(**fields)
        self._reads = reads

    def __getitem__(self, key: str) -> object:
        if key == "sku_count":
            self._reads[0] += 1
        return super().__getitem__(key)


def test_build_reads_each_templates_sku_count_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """Below the templates' own SKUs, ``build`` keeps a running total: one read a template,
    not a sum over every record so far (n² / 2 reads for n templates)."""
    reads = [0]
    tpls = [
        _Counted(reads, product_id=f"p{i}", product_type="stand-in", sku_count=1)
        for i in range(400)
    ]
    monkeypatch.setattr(scale, "templates", lambda: tpls)
    built = scale.build(skus=200)
    assert [r["product_id"] for r in built.records] == [f"p{i}" for i in range(200)]
    assert built.template_of == {}
    assert reads[0] <= len(tpls), f"{reads[0]} sku_count reads for {len(tpls)} templates"


def _stand_in(calls: list[bool]):
    def built(baseline: bool = True) -> list[dict]:
        calls.append(baseline)
        return [{"product_id": "a", "sku_count": 1, "skus": [{"sku": "a-1"}]}]

    return built


def test_templates_are_built_once_a_baseline_inside_the_hold() -> None:
    """Inside ``templates_hold.held()`` each ``baseline`` is built once and every caller gets
    its own copy; outside it ``templates()`` builds each time, as before."""
    calls: list[bool] = []
    templates = templates_hold.shared(_stand_in(calls))
    with templates_hold.held():
        first = templates()
        first[0]["sku_count"] = 9
        first[0]["skus"].append({"sku": "a-2"})
        again = templates()
        plain = templates(baseline=False)
        with templates_hold.held():
            nested = templates()
    assert calls == [True, False]
    built = [{"product_id": "a", "sku_count": 1, "skus": [{"sku": "a-1"}]}]
    assert again == nested == plain == built
    templates()
    assert calls == [True, False, True]


class _Stopped(Exception):
    pass


def test_the_ceiling_measurement_runs_inside_the_hold(monkeypatch: pytest.MonkeyPatch) -> None:
    """``retail_figures.measure`` (the ceiling, its figures and the template counts) asks for the
    templates five times; inside the hold they are built once a baseline."""
    calls: list[bool] = []
    monkeypatch.setattr(scale, "templates", templates_hold.shared(_stand_in(calls)))

    def samples() -> dict:
        scale.templates()
        scale.templates()
        raise _Stopped

    monkeypatch.setattr(retail_figures, "samples", samples)
    with pytest.raises(_Stopped):
        retail_figures.measure()
    assert calls == [True]
