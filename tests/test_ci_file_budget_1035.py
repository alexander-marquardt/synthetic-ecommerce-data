"""No test file weighs over 3 minutes in the weights table, or it has a reason on file (#1035).

A module's tests stay on one xdist worker (``--dist loadgroup``), so the heaviest file is the
floor of its shard's time, and a file that builds what the shared catalogues already hold (the
ceiling-catalogue job's ceiling and 100K files) pays for it in every run that selects it. The
table is ``scripts/ci_shard_weights.json``, refreshed from a green run's junit reports
(docs/ci-sharding.md); it holds the seconds the runners of that run measured.

* every file over :data:`FILE_BUDGET_SECONDS` names its reason in :data:`REASONS`;
* every reason names a file still over it, so a reason goes when its file is cut and the table is
  refreshed, and a new heavy file is never excused by an old line.

It times nothing: it reads the committed table.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WEIGHTS = REPO / "scripts" / "ci_shard_weights.json"

#: Three minutes of the weights' seconds: the issue's target for one test file.
FILE_BUDGET_SECONDS = 180.0

#: Why each file over the budget is over it. The seconds are the table's (push run 45800458450,
#: main 392ace80, on the self-hosted runners). A file #1035 cut keeps its line until a
#: refresh measures the cut; then the line goes, or says what is left.
REASONS = {
    "tests/test_merge_pr.py": (
        "965 s: each case clones the repository and runs scripts/merge_pr.sh, which gen_train "
        "still calls for a conflicted PR; a store the run's workers share replays a build whose "
        "inputs one of them already built (#790). Selected only by a change to the merge path "
        "(#1037) and split over every shard (SPLIT_FILES)."
    ),
    "tests/test_lowerbody_fill_1189.py": (
        "380 s, timed on the agent VM: it draws and measures each distinct picture of 23,400 "
        "SKUs, since a color, a fit or a size can each take one under the floor. Equal outlines "
        "are scanned once (picture_fill_1129._inside). Its cases spread over the workers "
        "(XDIST_SPREAD), so no worker holds all of it."
    ),
    "tests/test_type_seam.py": (
        "310 s: it builds the small catalogue whole once per worker, and again for each left-out, "
        "resized and edited case, since the difference between two builds is what it tests; it "
        "also compares the default build with the committed golden once for every type (#790). "
        "Its cases spread over the workers (XDIST_SPREAD), so no worker holds all of it."
    ),
}


def _weights() -> dict[str, float]:
    return json.loads(WEIGHTS.read_text(encoding="utf-8"))


def over_budget(weights: dict[str, float]) -> dict[str, float]:
    return {name: s for name, s in sorted(weights.items()) if s > FILE_BUDGET_SECONDS}


def unexcused(weights: dict[str, float], reasons: dict[str, str]) -> dict[str, float]:
    """The files over the budget with no reason, and their seconds."""
    return {name: s for name, s in over_budget(weights).items() if name not in reasons}


def test_every_file_over_the_budget_has_a_reason() -> None:
    """Guard. Metric: each unexcused file and its seconds, in the message."""
    missing = unexcused(_weights(), REASONS)
    assert missing == {}, (
        f"over {FILE_BUDGET_SECONDS:.0f} s with no reason in REASONS: {missing}. Share the "
        "build it makes (tests/retail_ceiling.py, tests/retail_templates.py, "
        "tests/shared_builds.py) or split the file; a reason is for a cost that stays."
    )


def test_every_reason_names_a_file_still_over_the_budget() -> None:
    stale = sorted(set(REASONS) - set(over_budget(_weights())))
    assert stale == [], f"under {FILE_BUDGET_SECONDS:.0f} s now, or gone, drop the reason: {stale}"


def test_a_heavy_file_with_no_reason_is_caught() -> None:
    """The guard bites: a planted 200 s file is named, a 180 s one is not."""
    planted = {**_weights(), "tests/test_planted_heavy.py": 200.0, "tests/test_at_budget.py": 180.0}
    assert unexcused(planted, REASONS) == {"tests/test_planted_heavy.py": 200.0}
