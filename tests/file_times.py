"""Each test file's wall time, printed before the shuffled pass's seed cap kills the run (#1051).

The ``shuffled`` job's pass (agent-ops' ``vm/shuffled_pass.py`` in the runner image) gives a seed
10 min, then kills it. A killed pytest never reaches its summary, so ``--durations`` prints
nothing. On #1289 the log ended ``shuffled seed 13591657 timed out after 10 min`` after a row of
dots, and the slow files were found by running each one alone (#1051's comment of
2026-11-28T00:27Z).

This plugin adds up the wall time of each test file's tests (setup, call and teardown, so a
module fixture's build counts toward the file that built it). With ``--file-times-at=SECONDS``, a
timer prints that tally SECONDS after the plugin starts, which the step sets before the cap. The
tally lists each started file, slowest first, with how many of its tests have run. It also names
the test running at that moment. A run that ends prints the same tally at its end. Every line
starts with :data:`PREFIX`, and a tally's first line contains ``slowest first``, so a step can
pick the last tally out of a log.

The timer writes to a copy of the real stdout taken at configure time (capture is suspended
then). A test's output capture swaps file descriptor 1, so a write to ``sys.stdout`` from the
timer's thread would land in that test's captured output. Load it with ``-p file_times`` (the
``tests`` directory is on ``pythonpath``); the ``shuffled`` step's ``--pytest`` command does.
"""

from __future__ import annotations

import os
import threading
import time
from collections import Counter

PREFIX = "time per test file:"
TOP = 20  # files listed in a tally; the rest are counted


def pytest_addoption(parser):
    parser.addoption(
        "--file-times-at", type=float, default=None, metavar="SECONDS",
        help="print each test file's time so far this many seconds into the run (#1051)",
    )  # fmt: skip


def pytest_configure(config):
    config.pluginmanager.register(FileTimes(config), "file_times_tally")


def _file(nodeid: str) -> str:
    return nodeid.split("::", 1)[0]


def tally(seconds, done, total, running, elapsed, *, label, seed=None, top=TOP) -> list[str]:
    """One tally's lines: a header, a line per started file (slowest first), the running test.

    ``seconds``: each file's time so far; ``done``/``total``: tests run and collected per file;
    ``running``: ``(nodeid, seconds so far)`` or None."""
    started = sorted(seconds, key=lambda f: (-seconds[f], f))
    whose = f"seed {seed}, " if seed is not None else ""
    head = (
        f"{PREFIX} {whose}{label}, {len(started)} of {len(total)} files started, "
        f"{elapsed:.0f} s since start, slowest first (#1051)"
    )
    lines = [head]
    for f in started[:top]:
        lines.append(f"{PREFIX} {seconds[f]:8.1f} s  {done[f]}/{total[f]} tests  {f}")
    if len(started) > top:
        rest = sum(seconds[f] for f in started[top:])
        lines.append(f"{PREFIX} {rest:8.1f} s  in {len(started) - top} more files")
    if running is not None:
        lines.append(f"{PREFIX} running now: {running[0]}, {running[1]:.1f} s so far")
    return lines


class FileTimes:
    def __init__(self, config, clock=time.monotonic):
        self.clock = clock
        self.started = clock()
        self.seed = config.getoption("shuffle_seed", None)
        self.seconds: Counter[str] = Counter()
        self.done: Counter[str] = Counter()
        self.total: Counter[str] = Counter()
        self.running: tuple[str, float] | None = None
        self.lock = threading.Lock()
        self.timer = None
        at = config.getoption("file_times_at")
        if at is not None:
            self.out = os.dup(1)
            self.timer = threading.Timer(at, self._print_at, args=(at,))
            self.timer.daemon = True
            self.timer.start()

    def lines(self, label: str) -> list[str]:
        with self.lock:
            now = self.clock()
            seconds = Counter(self.seconds)
            running = None
            if self.running is not None:
                nodeid, since = self.running
                seconds[_file(nodeid)] += now - since
                running = (nodeid, now - since)
            return tally(seconds, Counter(self.done), self.total, running, now - self.started,
                         label=label, seed=self.seed)  # fmt: skip

    def _print_at(self, at: float) -> None:
        text = "\n" + "\n".join(self.lines(f"at {at:.0f} s, before the seed cap")) + "\n"
        os.write(self.out, text.encode("utf-8", "replace"))

    def pytest_collection_finish(self, session):
        with self.lock:
            self.total.update(_file(item.nodeid) for item in session.items)

    def pytest_runtest_logstart(self, nodeid, location):
        with self.lock:
            self.running = (nodeid, self.clock())

    def pytest_runtest_logfinish(self, nodeid, location):
        with self.lock:
            if self.running is not None and self.running[0] == nodeid:
                self.seconds[_file(nodeid)] += self.clock() - self.running[1]
                self.running = None
            self.done[_file(nodeid)] += 1

    def pytest_terminal_summary(self, terminalreporter):
        if self.timer is not None:
            self.timer.cancel()
        terminalreporter.write_line("")
        for line in self.lines("the whole run"):
            terminalreporter.write_line(line)

    def pytest_unconfigure(self, config):
        if self.timer is not None:
            self.timer.cancel()
            os.close(self.out)
