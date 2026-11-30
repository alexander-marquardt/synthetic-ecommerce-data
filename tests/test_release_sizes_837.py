"""Each domain's release size is a named setting, recorded beside its build (gen#837, Done-when 3).

The release (``.github/workflows/release.yaml``) builds the industrial catalog at
``config.LARGE_BUILD_LINES`` lines and the retail catalog at ``config.RETAIL_RELEASE_SKUS``
(``ceiling``: every SKU its templates can make). ``measured_builds`` writes each setting into
``measured_builds.json``: the industrial one beside the ``lines`` and ``skus`` it measured on that
build, the retail one alone. Retail's totals move with every retail pull request, so they stay
uncommitted (gen#536) and are measured on each CI run (``retail_figures``). These tests make a
setting that moves without the rebuild fail, naming the rebuild, and a setting that differs from
the size ``release.yaml`` builds fail, naming the step, so a recorded build can only be the size
the release makes.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from synthetic_ecommerce_data.core import config, price
from synthetic_ecommerce_data.domains.industrial import measured_builds
from synthetic_ecommerce_data.domains.retail import scale

ROOT = Path(__file__).resolve().parents[1]
RELEASE = yaml.safe_load((ROOT / ".github" / "workflows" / "release.yaml").read_text("utf-8"))
#: The release steps that build the retail half at its size: the catalog and its image bundle.
RETAIL_STEPS = ("Build the retail ceiling", "Build the image bundle")
#: The release step that builds the industrial half at its size.
INDUSTRIAL_STEP = "Build the industrial catalog"


def _recorded() -> dict:
    return json.loads(price.BUILDS_FILE.read_text("utf-8"))


def _run_text(name: str) -> str:
    found = [s["run"] for s in RELEASE["jobs"]["release"]["steps"] if s.get("name") == name]
    assert found, f"release.yaml has no step named {name!r}"
    return found[0]


def test_the_retail_release_size_is_a_named_setting_the_retail_build_takes() -> None:
    assert config.RETAIL_RELEASE_SKUS == scale.CEILING
    for step in RETAIL_STEPS:
        assert f'--skus "${{RELEASE_SKUS:-{config.RETAIL_RELEASE_SKUS}}}"' in _run_text(step), (
            f"release.yaml's step {step!r} does not build at RETAIL_RELEASE_SKUS"
        )


def test_the_industrial_release_size_is_the_named_setting_the_industrial_build_takes() -> None:
    step = INDUSTRIAL_STEP
    flag = f'--lines "${{RELEASE_INDUSTRIAL_LINES:-{config.LARGE_BUILD_LINES}}}"'
    assert flag in _run_text(step), (
        f"release.yaml's step {step!r} does not build at LARGE_BUILD_LINES"
    )


def test_the_rebuild_records_each_release_setting(monkeypatch: pytest.MonkeyPatch) -> None:
    """``figures`` writes the settings it was run under, beside the industrial build's own
    measured ``lines`` and ``skus``; a stand-in measurement keeps this test off the build."""
    monkeypatch.setattr(measured_builds, "_pins", lambda catalog: {})
    hundred_k = {"lines": 1, "price_pins": {}, "skus": 2, "skus_by_type": {}}
    built = measured_builds.figures(None, hundred_k)
    assert built.get("hundred_k", {}).get("release_lines") == config.LARGE_BUILD_LINES
    assert (built["hundred_k"]["lines"], built["hundred_k"]["skus"]) == (1, 2)
    assert built.get("retail") == {"release_skus": config.RETAIL_RELEASE_SKUS}


def test_every_release_setting_is_the_value_the_committed_file_records() -> None:
    recorded = _recorded()
    assert recorded.get("hundred_k", {}).get("release_lines") == config.LARGE_BUILD_LINES
    assert recorded.get("retail", {}).get("release_skus") == config.RETAIL_RELEASE_SKUS
    assert measured_builds.setting_drift(recorded) == []


@pytest.mark.parametrize(
    ("setting", "moved"),
    [("LARGE_BUILD_LINES", 40000), ("RETAIL_RELEASE_SKUS", "500000")],
)
def test_a_setting_that_differs_from_its_recorded_value_is_named_with_the_rebuild(
    monkeypatch: pytest.MonkeyPatch, setting: str, moved: object
) -> None:
    monkeypatch.setattr(config, setting, moved)
    drift = measured_builds.setting_drift(_recorded())
    assert len(drift) == 1, drift
    assert setting in drift[0]
    assert measured_builds.REBUILD in drift[0]
