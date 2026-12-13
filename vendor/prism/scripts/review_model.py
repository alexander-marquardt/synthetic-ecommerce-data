"""The model and effort a review of one diff implies (#10026).

``scripts/review_rules_for.py`` prints the tier of a diff. This module adds the
two lines that say which model the review runs on and at what effort, so the
depth of a review is read from the output and not chosen by hand.

* The model line is ``scripts/model_route.py``'s answer for kind ``review``,
  unchanged: that script owns the routing rule. It answers ``strongest`` for a
  diff it did not read, so a run with no diff (``--paths``) says so.
* The effort is not per diff. The Agent tool takes a model, not an effort, and
  the reviewer agent type's frontmatter (``.claude/agents/reviewer.md``) is the
  one place its model and effort live. The line reads that file.

Labels are read only with ``--pr``: a rev pair passes none, so a docs-only diff
of a ``sev:1-critical`` PR run as a rev pair says ``cheaper`` where ``--pr``
says ``strongest``. Dispatchers use ``--pr``.

Not seen: whether the answer is right for the diff. It is the routing rule's
reading of paths, labels and added lines, which a gate cannot judge.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import model_route  # noqa: E402  (path set up just above)

#: The checkout this script runs from: the reviewer agent type and the gate
#: configs the routing reads are its own, not those of the diff's repository.
CHECKOUT = Path(__file__).resolve().parent.parent
REVIEWER_RELATIVE = ".claude/agents/reviewer.md"
RULEBOOK_REASON = (
    "a rulebook edit is reviewed at the rulebook tier, never the docs downgrade"
)
_FIELD = re.compile(r"^(model|effort):[ \t]*(\S+)[ \t]*$", re.MULTILINE)


def model_lines(
    paths: list[str],
    diff: str | None,
    labels: list[str],
    root: Path = CHECKOUT,
    rulebook: list[str] | None = None,
) -> list[str]:
    """The ``model:`` and ``reviewer:`` lines of a review of *paths*.

    *rulebook* lists the paths that are the rules themselves. Such a diff is
    reviewed at the deepest docs pass (each removed rule sentence is checked
    against ``Rule-Retired``), and the router's docs downgrade only looks for
    an added gate claim, so a deleted rule would read as cheap: any rulebook
    path makes the answer ``strongest``.
    """
    if rulebook:
        return [
            f"model: strongest ({RULEBOOK_REASON}: {', '.join(rulebook[:3])})",
            reviewer_line(root),
        ]
    chosen = model_route.route(
        "review",
        model_route.Facts(tuple(paths), tuple(labels), None, diff),
        model_route.load_context(root),
    )
    return [
        f"model: {chosen.tier} (scripts/model_route.py --kind review: {chosen.reason})",
        reviewer_line(root),
    ]


def reviewer_line(root: Path) -> str:
    """The reviewer agent type's model and effort, read from its definition."""
    text = (root / REVIEWER_RELATIVE).read_text(encoding="utf-8")
    parts = text.split("---")
    found = dict(_FIELD.findall(parts[1])) if len(parts) > 2 else {}
    for key in ("model", "effort"):
        if key not in found:
            raise ValueError(f"{REVIEWER_RELATIVE} sets no {key} in its frontmatter")
    return (
        f"reviewer: model {found['model']}, effort {found['effort']} "
        f"({REVIEWER_RELATIVE}); the Agent tool sets a model per call and no "
        "effort, so the effort is the agent type's"
    )
