"""The repo root describes the repo to agentops in ``.agentops.yaml`` (#1279, #1340, agentops#3044).

agent-ops' ``v3/repofile.py onboard`` reads this file from main; its schema is agent-ops'
``v3/docs/each-product-repo-describes-itself-in-agent-ops-yaml.md``. The lane table is agentops'
``v3/lanes.json`` alone (agentops#4774), so this test pins only what the repo itself can vouch for:
the file names this repo and the required-checks list it points at is a real file in the tree,
the PR ceiling and p75 it sets by hand from ``python3 -m v3.flowmeasure`` (#1302), and that it
holds no ``lanes`` key (#1363).
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / ".agentops.yaml"


def test_the_settings_file_is_agentops_yaml_and_the_old_name_is_gone() -> None:
    """agentops reads only ``.agentops.yaml`` since agentops#3711: the file sits under that
    name, and no ``.agent-ops.yaml`` is left beside it to drift apart from it (#1340)."""
    assert FILE.is_file(), f"{FILE.name} is not at the repo root"
    assert not (ROOT / ".agent-ops.yaml").exists(), ".agent-ops.yaml is still at the repo root"


def test_agent_ops_yaml_describes_this_repo_and_points_at_a_real_check_list() -> None:
    data = yaml.safe_load(FILE.read_text())
    assert data["version"] == 1
    assert data["repo"] == "alexander-marquardt/synthetic-ecommerce-data"
    assert data["stable_branch"] == "main"
    assert data["merge_method"] in {"merge-queue", "optimistic-gate"}
    checks = ROOT / data["required_checks"]
    assert checks.is_file(), f"required_checks: {data['required_checks']} is not in the tree"
    assert json.loads(checks.read_text())["required"], "the required-checks list is empty"


def test_agent_ops_yaml_sets_the_pr_ceiling_and_drops_the_retired_pr_wait_h() -> None:
    """v3/prcap.py holds new starts only in a repo whose file sets ``pr_ceiling``, and
    agentops#3824 retired ``pr_wait_h``: the file sets the measured ceiling and p75 and
    no longer names the retired key, not even in a comment (#1302)."""
    text = FILE.read_text()
    data = yaml.safe_load(text)
    assert data.get("pr_ceiling") == 27
    assert data.get("pr_p75_h") == 16.7
    assert "pr_wait_h" not in text


def test_agent_ops_yaml_holds_no_lane_weights() -> None:
    """agentops' ``v3/lanes.json`` is the one lane table, changed by ``agentops lane
    weight|add|remove``, and ``python3 -m v3.laneowner`` refuses a repo file that holds
    ``lanes``: a copy here drifts at the next lane change (#1363, agentops#4774). The file
    holds no ``lanes`` key, not even a commented-out one."""
    text = FILE.read_text()
    assert "lanes" not in yaml.safe_load(text), "the file still hand-keeps lane weights"
    assert not any(line.lstrip("# ").startswith("lanes:") for line in text.splitlines())
