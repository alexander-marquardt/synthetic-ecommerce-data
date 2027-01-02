"""A pull request's shard runs the test files the pull request changed first (#1331).

The order of the files on pytest's command line is not the order they run in: xdist sorts its
queue by each group's number of tests, most first (``--loadscope-reorder``, its default), and
gives a free worker the next group. So this moves the changed files' groups to the front of that
queue. The other groups keep the order xdist gave them, and every test still runs once.

``CHANGED_TESTS_FIRST`` names a file with one test file per line, the ones to move
(``scripts/ci_select.py --changed-tests``). Without it, or without ``--dist loadgroup``, xdist's
own scheduler runs. ``tests/conftest.py`` registers this.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

LIST_ENV = "CHANGED_TESTS_FIRST"


def pytest_configure(config) -> None:
    """Take the list out of the environment before a worker starts: a pytest that one of this
    shard's tests starts is another run."""
    config._changed_first = os.environ.pop(LIST_ENV, "")


@pytest.hookimpl(optionalhook=True)
def pytest_xdist_make_scheduler(config, log):
    """xdist's loadgroup scheduler with the changed files' groups first, or None for xdist's own."""
    listed = config._changed_first
    if not listed or config.getvalue("dist") != "loadgroup":
        return None
    # Imported here: a run may have no xdist.
    from xdist.scheduler import (  # type: ignore[import-untyped]  # noqa: PLC0415
        LoadGroupScheduling,
    )

    changed = frozenset(Path(listed).read_text(encoding="utf-8").split())

    class ChangedFirst(LoadGroupScheduling):
        def _assign_work_unit(self, node) -> None:
            """The first queued group of a changed file, or the first of all when none is left."""
            for group, tests in self.workqueue.items():
                if next(iter(tests)).split("::")[0] in changed:
                    self.workqueue.move_to_end(group, last=False)
                    break
            super()._assign_work_unit(node)

    return ChangedFirst(config, log)
