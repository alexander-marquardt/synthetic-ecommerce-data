"""A shard starts its tests before the shared builds are there, and fetches them itself (#1035).

``tests`` needed ``ceiling-catalogue``, so a push run's 12 shards started at +3.8 min, after the
ceiling build's 181 s, and most runners sat idle until then. Now ``tests`` needs only the
``test-plan`` job. A shard runs the files that read no shared build first, while
``scripts/ci_shared_builds.py --wait`` downloads both builds of the run in the background, and
then the files that read one, with ``RETAIL_FIGURES_CACHE`` and ``SHARED_BUILDS_DIR`` set.

* the split: a file that names a shared build's helper, module or script reads one;
* the waiter, on a fake API: both builds arrive late, a leg ends red, the deadline passes, a
  leg is queued for a runner (that time does not count, up to a limit on the whole wait, #1599), a
  request answers a transient error once (polled again) or a 403 (red at once, #1349); and
  the archive's redirect is followed without the token, on a local server;
* the Tests step, run: two sessions, the builds only in the second; a red waiter is a red step;
* ci.yaml: ``test-plan`` plans, ``tests`` needs only it and may read the run's artifacts.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import urllib.error
import zipfile
from email.message import Message
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import ModuleType

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "ci_shared_builds.py"
CI = yaml.safe_load((REPO / ".github" / "workflows" / "ci.yaml").read_text(encoding="utf-8"))
JOBS = CI["jobs"]
TESTS = JOBS["tests"]


def _script() -> ModuleType:
    """scripts/ci_shared_builds.py by path: a missing script fails a test, not the collection."""
    assert SCRIPT.is_file(), "scripts/ci_shared_builds.py is missing"
    spec = importlib.util.spec_from_file_location("ci_shared_builds", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["ci_shared_builds"] = module
    spec.loader.exec_module(module)
    return module


def _tests_step() -> dict:
    return next(s for s in TESTS["steps"] if s.get("name") == "Tests")


# --- the split ----------------------------------------------------------------------------------

FILES = {
    "tests/test_figures.py": "from retail_figures import figures\nFIGURES = figures()\n",
    "tests/test_fixture.py": "def test_x(retail_figures_measured):\n    pass\n",
    "tests/test_hundred.py": "import shared_builds\n",
    "tests/test_ceiling.py": "from retail_ceiling import ceiling_build\n",
    "tests/test_clash.py": "from synthetic_ecommerce_data import clash_queries as cq\n",
    "tests/test_script.py": "SCRIPT = 'scripts/build_shared_100k.py'\n",
    "tests/test_plain.py": "def test_x():\n    assert 1\n",
    "tests/test_inside.py": "my_retail_figures = 1\n",
}
READERS = [
    "tests/test_figures.py",
    "tests/test_fixture.py",
    "tests/test_hundred.py",
    "tests/test_ceiling.py",
    "tests/test_clash.py",
    "tests/test_script.py",
]


def _plant(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")


def test_a_file_that_names_a_shared_build_reads_one_and_the_rest_run_first(tmp_path: Path) -> None:
    _plant(tmp_path, FILES)
    free, reads = _script().split(list(FILES), tmp_path)
    assert reads == READERS
    assert free == ["tests/test_plain.py", "tests/test_inside.py"], "a name inside a longer one"


def test_the_modules_that_measure_the_figures_at_import_are_readers() -> None:
    """A module that calls ``figures()`` at import would measure them in the first session."""
    at_import = ["tests/test_retail_scale.py", "tests/test_grocery_154.py"]
    assert _script().split(at_import) == ([], at_import)


IMPORTERS = {
    "tests/test_figures.py": FILES["tests/test_figures.py"],
    "tests/test_plain.py": FILES["tests/test_plain.py"],
    "tests/test_takes.py": "from test_figures import FIGURES  # noqa: E402\n",
    "tests/test_named.py": "import test_figures as tf\n",
    "tests/test_twice.py": "from test_takes import FIGURES\n",
    "tests/test_loop_a.py": "import test_loop_b\n",
    "tests/test_loop_b.py": "from test_loop_a import X\n",
    "tests/test_plain_import.py": "from test_plain import test_x\nimport json\n",
    "tests/test_conftest_import.py": "def test_x():\n    from conftest import option\n",
}


def test_a_file_that_imports_a_reader_test_module_reads_one_too(tmp_path: Path) -> None:
    """Importing a test module runs it, so its ``figures()`` at import is measured with no cache
    in the first session: ``test_retail_upper_material_472.py`` took 178 s to collect so (#1035)."""
    _plant(tmp_path, {**IMPORTERS, "tests/conftest.py": "import retail_figures\n"})
    free, reads = _script().split(list(IMPORTERS), tmp_path)
    assert reads == [
        "tests/test_figures.py",
        "tests/test_takes.py",
        "tests/test_named.py",
        "tests/test_twice.py",
    ]
    assert free == [
        "tests/test_plain.py",
        "tests/test_loop_a.py",
        "tests/test_loop_b.py",
        "tests/test_plain_import.py",
        "tests/test_conftest_import.py",
    ], "an import cycle ends; a plain test module, a stdlib one or conftest reads nothing"


def test_the_module_that_takes_the_target_from_test_retail_scale_is_a_reader() -> None:
    name = "tests/test_retail_upper_material_472.py"
    assert "from test_retail_scale import" in (REPO / name).read_text(encoding="utf-8")
    assert _script().split([name]) == ([], [name])


def test_the_command_prints_each_side_in_the_order_given(tmp_path: Path) -> None:
    _plant(tmp_path, FILES)
    for side, want in (
        ("--free", ["tests/test_plain.py", "tests/test_inside.py"]),
        ("--reads", READERS),
    ):
        done = subprocess.run(
            [sys.executable, str(SCRIPT), side, *FILES],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0, done.stderr
        assert done.stdout.split() == want


# --- the waiter ---------------------------------------------------------------------------------

ENV = {"GITHUB_API_URL": "https://api.test", "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "7"}


def _zip(files: dict[str, str]) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as zipped:
        for name, text in files.items():
            zipped.writestr(name, text)
    return out.getvalue()


class EndlessWait(Exception):
    """The waiter spins, or is still polling long past every limit."""


class FakeApi:
    """The run's artifacts and jobs as GitHub lists them, on a clock the waiter's sleep moves."""

    def __init__(
        self,
        arrive: dict[str, float],
        jobs: dict[str, tuple[str, str | None]],
        serves: dict[str, float] | None = None,
    ) -> None:
        self.now = 0.0
        self.arrive = arrive  # artifact name -> second it is listed
        self.jobs = jobs  # job name -> (status, conclusion)
        # artifact name -> second its archive URL stops answering 404 (#1350): GitHub lists an
        # artifact while its leg is still finalizing the upload; by default it serves once listed
        self.serves = serves or {}
        self.archives = {
            "ceiling-catalogue": _zip({"figures.json": "{}", "ceiling.pickle": "c"}),
            "hundred-k-builds": _zip({"default-abc.pickle": "h"}),
        }
        self.fetched: list[str] = []

    def get_json(self, url: str) -> dict:
        prefix = "https://api.test/repos/o/r/actions/runs/7/"
        assert url.startswith(prefix), url
        tail = url[len(prefix) :]
        if tail.startswith("artifacts?name="):
            name = tail.split("=", 1)[1]
            listed = (
                [
                    {
                        "id": 1,
                        "name": name,
                        "expired": False,
                        "archive_download_url": f"https://api.test/artifacts/{name}/zip",
                    }
                ]
                if self.arrive.get(name, float("inf")) <= self.now
                else []
            )
            return {"total_count": len(listed), "artifacts": listed}
        assert tail == "jobs?per_page=100", tail
        return {
            "jobs": [{"name": n, "status": s, "conclusion": c} for n, (s, c) in self.jobs.items()]
        }

    def location(self, url: str) -> str:
        name = url.removeprefix("https://api.test/artifacts/").removesuffix("/zip")
        if self.now < self.serves.get(name, 0.0):
            raise urllib.error.HTTPError(url, 404, "Not Found", Message(), io.BytesIO())
        return url.replace("https://api.test/artifacts/", "https://storage.test/")

    def fetch(self, url: str, into: Path) -> None:
        name = url.removeprefix("https://storage.test/").removesuffix("/zip")
        self.fetched.append(name)
        into.write_bytes(self.archives[name])

    def sleep(self, seconds: float) -> None:
        self.now += seconds
        if seconds <= 0 or self.now > 10_000:
            raise EndlessWait(f"it sleeps {seconds} s at {self.now} s")


RUNNING: dict[str, tuple[str, str | None]] = {
    "ceiling-catalogue (ceiling)": ("in_progress", None),
    "ceiling-catalogue (hundred_k)": ("in_progress", None),
}


def _wait(tmp_path: Path, api: FakeApi, **options: float) -> tuple[int, list[str]]:
    module = _script()
    said: list[str] = []
    builds = [
        module.Build("ceiling-catalogue", "ceiling-catalogue (ceiling)", tmp_path / "ceiling"),
        module.Build("hundred-k-builds", "ceiling-catalogue (hundred_k)", tmp_path / "hundred_k"),
    ]
    try:
        status = module.wait(
            builds,
            ENV,
            api,
            clock=lambda: 5000.0 + api.now,  # a monotonic clock starts anywhere
            sleep=api.sleep,
            say=said.append,
            **options,
        )
    except EndlessWait as error:
        said.append(f"the wait has no end: {error}")
        return -2, said
    except urllib.error.HTTPError as error:
        # a waiter that lets an archive's HTTP error escape ends the shard on a traceback, neither
        # green (0) nor the named red line (1): the status is the HTTP code, so the test says so
        said.append(f"wait raised HTTP {error.code} on {error.url}")
        return error.code, said
    except OSError as error:
        # a timeout or a lost connection that escapes is no status at all: -1, so the test says so
        said.append(f"wait raised {error!r}")
        return -1, said
    return status, said


def test_the_builds_are_fetched_as_each_leg_uploads_it(tmp_path: Path) -> None:
    api = FakeApi({"hundred-k-builds": 30.0, "ceiling-catalogue": 180.0}, RUNNING)
    status, said = _wait(tmp_path, api)
    assert status == 0, said
    assert api.fetched == ["hundred-k-builds", "ceiling-catalogue"]
    assert (tmp_path / "ceiling" / "figures.json").read_text() == "{}"
    assert (tmp_path / "hundred_k" / "default-abc.pickle").read_text() == "h"
    assert api.now == 180.0, "it waited past the upload, or stopped polling before it"


def test_a_leg_that_ended_red_ends_the_wait_red(tmp_path: Path) -> None:
    jobs = {**RUNNING, "ceiling-catalogue (ceiling)": ("completed", "failure")}
    api = FakeApi({"hundred-k-builds": 0.0}, jobs)
    status, said = _wait(tmp_path, api)
    assert status == 1
    assert "ceiling-catalogue (ceiling): failure" in said[-1]
    assert api.now == 0.0, "it polled on after the leg ended"
    assert not (tmp_path / "ceiling").exists()


def test_a_build_never_uploaded_ends_the_wait_red_at_the_deadline(tmp_path: Path) -> None:
    api = FakeApi({"ceiling-catalogue": 0.0}, RUNNING)
    status, said = _wait(tmp_path, api, deadline_s=120.0, poll_s=10.0)
    assert status == 1
    assert api.now == 120.0
    assert "hundred-k-builds not uploaded 120 s" in said[-1]
    assert "ceiling-catalogue (hundred_k): in_progress" in said[-1], (
        "the line does not say where it is"
    )


def test_an_artifact_listed_before_its_archive_serves_is_fetched_on_a_later_poll(
    tmp_path: Path,
) -> None:
    """Run 47846911294 at 928c239afe93: shards 8, 9 and 11 passed every test and still went red.
    Each asked for an artifact 1-2 s before its leg ended, while the archive URL still answered
    404, and the waiter took that 404 as fatal (#1350). A 404 on a listed artifact is not yet."""
    api = FakeApi(
        {"hundred-k-builds": 0.0, "ceiling-catalogue": 0.0}, RUNNING, {"hundred-k-builds": 15.0}
    )
    status, said = _wait(tmp_path, api, poll_s=10.0)
    assert status == 0, said
    assert api.fetched == ["ceiling-catalogue", "hundred-k-builds"]
    assert (tmp_path / "hundred_k" / "default-abc.pickle").read_text() == "h"
    assert api.now == 20.0, "it fetched before the archive served, or polled on past it"
    archive = "hundred-k-builds: https://api.test/artifacts/hundred-k-builds/zip answered 404"
    assert any(archive in line for line in said), said


def test_an_archive_that_never_serves_ends_the_wait_red_at_the_deadline(tmp_path: Path) -> None:
    api = FakeApi(
        {"hundred-k-builds": 0.0, "ceiling-catalogue": 0.0}, RUNNING, {"ceiling-catalogue": 1e9}
    )
    status, said = _wait(tmp_path, api, deadline_s=60.0, poll_s=10.0)
    assert status == 1
    assert api.now == 60.0
    assert "ceiling-catalogue not uploaded 60 s" in said[-1]
    assert not (tmp_path / "ceiling").exists()


class FlakyApi(FakeApi):
    """A ``FakeApi`` whose requests of one kind (``artifacts``, ``jobs``, ``location``, ``fetch``)
    first answer with the errors given, one a request, then as ``FakeApi`` does (#1349)."""

    def __init__(self, arrive: dict[str, float], kind: str, errors: list[Exception]) -> None:
        super().__init__(arrive, RUNNING)
        self.kind, self.errors = kind, list(errors)

    def _answer(self, kind: str) -> None:
        if kind == self.kind and self.errors:
            raise self.errors.pop(0)

    def get_json(self, url: str) -> dict:
        self._answer("artifacts" if "/artifacts?" in url else "jobs")
        return super().get_json(url)

    def location(self, url: str) -> str:
        self._answer("location")
        return super().location(url)

    def fetch(self, url: str, into: Path) -> None:
        self._answer("fetch")
        super().fetch(url, into)


def _http(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError("https://api.test/x", code, "x", Message(), io.BytesIO())


#: Each request ``wait`` makes, the URL its line names, and when the artifacts are listed: the
#: job listing is asked only while a build is still pending, so hundred-k-builds comes later.
RUN = "https://api.test/repos/o/r/actions/runs/7/"
REQUESTS = {
    "artifacts": (f"{RUN}artifacts?name=ceiling-catalogue", 0.0),
    "jobs": (f"{RUN}jobs?per_page=100", 20.0),
    "location": ("https://api.test/artifacts/ceiling-catalogue/zip", 0.0),
    "fetch": ("https://storage.test/ceiling-catalogue/zip", 0.0),
}

TRANSIENT = {
    "404": (_http(404), "answered 404"),
    "503": (_http(503), "answered 503"),
    "timeout": (TimeoutError("timed out"), "timed out"),
    "refused": (urllib.error.URLError(ConnectionRefusedError(111, "refused")), "refused"),
}


@pytest.mark.parametrize("error", sorted(TRANSIENT))
@pytest.mark.parametrize("kind", sorted(REQUESTS))
def test_a_transient_answer_from_any_request_is_asked_again_on_the_next_poll(
    tmp_path: Path, kind: str, error: str
) -> None:
    """Run 47822504152's tests (2) passed its 2147 tests and went red on one 404 (#1349): any
    request of the wait (listing, jobs, redirect, download) may answer 404, 5xx or time out once
    while GitHub finalizes an upload or blips. That is "not yet", until the deadline."""
    url, later = REQUESTS[kind]
    raised, says = TRANSIENT[error]
    api = FlakyApi({"ceiling-catalogue": 0.0, "hundred-k-builds": later}, kind, [raised])
    status, said = _wait(tmp_path, api, poll_s=10.0)
    assert status == 0, said
    assert sorted(api.fetched) == ["ceiling-catalogue", "hundred-k-builds"]
    assert (tmp_path / "ceiling" / "figures.json").read_text() == "{}"
    retried = [line for line in said if "polling again" in line]
    assert len(retried) == 1, said
    assert url in retried[0] and says in retried[0], "the line does not name the URL or the error"


@pytest.mark.parametrize("code", [401, 403, 422])
def test_an_answer_that_is_not_transient_ends_the_wait_at_once(tmp_path: Path, code: int) -> None:
    """A token without ``actions: read`` answers 403 on every poll: waiting 900 s on it only hides
    it. It escapes ``wait``, and ``main`` turns it into exit 1 with the error."""
    api = FlakyApi({"ceiling-catalogue": 0.0, "hundred-k-builds": 0.0}, "artifacts", [_http(code)])
    status, said = _wait(tmp_path, api)
    assert status == code, said
    assert api.now == 0.0, "it polled on after a non-transient answer"


def test_a_listing_that_answers_503_until_the_deadline_is_named_in_the_deadline_line(
    tmp_path: Path,
) -> None:
    """A listing that answers 503 on every poll ends the wait at the deadline (#1349's slice 2):
    the red line names the URL that last failed and its error, so the log's last line says why
    the builds never arrived, not only that the legs were still running."""
    api = FlakyApi({}, "artifacts", [_http(503) for _ in range(100)])
    status, said = _wait(tmp_path, api, deadline_s=60.0, poll_s=10.0)
    assert status == 1, said
    assert api.now == 60.0, "it gave up before the deadline, or polled on past it"
    assert "not uploaded 60 s" in said[-1], said
    url = f"{RUN}artifacts?name=hundred-k-builds"
    assert url in said[-1] and "answered 503" in said[-1], "the line does not name the URL or 503"


def test_a_deadline_with_no_failed_request_names_none(tmp_path: Path) -> None:
    api = FakeApi({"ceiling-catalogue": 0.0}, RUNNING)
    status, said = _wait(tmp_path, api, deadline_s=60.0, poll_s=10.0)
    assert status == 1, said
    assert "last failed" not in said[-1], said


# --- the waiter, on a leg that queues for a runner (#1599) --------------------------------------

CEILING, HUNDRED_K = RUNNING
ONE_QUEUED = {**RUNNING, HUNDRED_K: ("queued", None)}


class QueuedApi(FakeApi):
    """A ``FakeApi`` whose ``hundred_k`` leg is queued until ``starts``, then runs for ``takes``
    seconds and ends with ``end``; its artifact is listed when it ends green. The other leg's
    artifact is there from the start, unless ``both`` legs queue and run alike. ``breaks`` maps a
    second to what every job listing answers from then on: an error, or a body."""

    def __init__(
        self,
        starts: float,
        takes: float = float("inf"),
        end: str = "success",
        *,
        both: bool = False,
        breaks: tuple[float, Exception | dict] | None = None,
    ) -> None:
        done = starts + takes if end == "success" else float("inf")
        super().__init__({"ceiling-catalogue": done if both else 0.0, "hundred-k-builds": done}, {})
        self.starts, self.ends, self.end, self.breaks = starts, starts + takes, end, breaks
        self.legs = [CEILING, HUNDRED_K] if both else [HUNDRED_K]
        self.asked: list[tuple[float, str]] = []  # each GitHub API request: when, and its URL

    def get_json(self, url: str) -> dict:
        self.asked.append((self.now, url))
        if "/jobs?" in url:
            if self.breaks and self.now >= self.breaks[0]:
                if isinstance(self.breaks[1], Exception):
                    raise self.breaks[1]
                return self.breaks[1]
            state: tuple[str, str | None] = ("in_progress", None)
            if self.now < self.starts:
                state = ("queued", None)
            elif self.now >= self.ends:
                state = ("completed", self.end)
            self.jobs = {CEILING: ("completed", "success"), **dict.fromkeys(self.legs, state)}
        return super().get_json(url)

    def location(self, url: str) -> str:
        self.asked.append((self.now, url))
        return super().location(url)


def test_the_time_a_leg_is_queued_for_a_runner_does_not_count(tmp_path: Path) -> None:
    """Run 52910178174's tests (2) gave up 900 s after it asked, on a leg that had queued for
    13 min 56 s and was 2 min into its 3 min build (#1599)."""
    api = QueuedApi(starts=840.0, takes=180.0)
    status, said = _wait(tmp_path, api)
    assert status == 0, said
    assert api.fetched == ["ceiling-catalogue", "hundred-k-builds"]
    assert api.now == 1020.0, "it fetched later than the first poll after the upload"


def test_a_leg_queued_past_the_whole_waits_limit_ends_it_red(tmp_path: Path) -> None:
    api = QueuedApi(starts=float("inf"))
    status, said = _wait(tmp_path, api)
    assert status == 1, said
    assert api.now == 1080.0, "the whole wait is not bounded at 1080 s"
    assert "hundred-k-builds not uploaded 1080 s after this shard asked" in said[-1], said
    assert "ceiling-catalogue (hundred_k): queued" in said[-1], said
    assert "the 1080 s limit of the whole wait" in said[-1], said


def test_a_queued_leg_is_asked_for_rarely_and_its_artifact_not_at_all(tmp_path: Path) -> None:
    """The run's token has 1,000 requests an hour for the whole repository: a wait that lasts
    longer must not ask more. A leg that is queued has uploaded nothing."""
    api = QueuedApi(starts=840.0, takes=180.0, both=True)
    status, said = _wait(tmp_path, api)
    assert status == 0, said
    queued = [url for when, url in api.asked if 0.0 < when < 840.0]
    assert set(queued) == {f"{RUN}jobs?per_page=100"}, "it asked for a queued leg's artifact"
    assert len(queued) == 27, "not one request each 30 s"
    assert len(api.asked) < 100, "the 900 s wait before #1599 made 270 requests"


def test_a_leg_that_started_and_is_too_slow_has_900_s_from_its_last_queued_poll(
    tmp_path: Path,
) -> None:
    api = QueuedApi(starts=100.0)
    status, said = _wait(tmp_path, api)
    assert status == 1, said
    # polls at 0, 30, 60 and 90 s see it queued; from 120 s on it runs
    assert api.now == 990.0
    assert "hundred-k-builds not uploaded 990 s after this shard asked" in said[-1], said
    assert "ceiling-catalogue (hundred_k): in_progress" in said[-1], said
    assert "the 900 s limit of a leg that is not queued" in said[-1], said


def test_a_leg_that_runs_is_late_though_the_other_one_is_still_queued(tmp_path: Path) -> None:
    """Each leg has its own count: one that is stuck does not hide behind one with no runner."""
    api = FakeApi({}, ONE_QUEUED)
    status, said = _wait(tmp_path, api)
    assert status == 1, said
    assert api.now == 900.0


def test_a_running_leg_is_polled_each_10_s_though_the_other_one_is_queued(tmp_path: Path) -> None:
    api = FakeApi({"ceiling-catalogue": 50.0}, ONE_QUEUED)
    status, said = _wait(tmp_path, api)
    assert status == 1, said
    assert any("ceiling-catalogue is in" in line and ", 50 s after" in line for line in said), said


@pytest.mark.parametrize("end", ["failure", "cancelled", "timed_out"])
def test_a_leg_that_ends_red_after_its_queue_ends_the_wait_at_the_next_poll(
    tmp_path: Path, end: str
) -> None:
    api = QueuedApi(starts=300.0, takes=60.0, end=end)
    status, said = _wait(tmp_path, api)
    assert status == 1, said
    assert api.now == 360.0
    assert f"ceiling-catalogue (hundred_k): {end}" in said[-1], said


def test_a_leg_cancelled_in_the_queue_ends_the_wait_at_the_next_poll(tmp_path: Path) -> None:
    api = QueuedApi(starts=300.0, takes=0.0, end="cancelled")
    status, said = _wait(tmp_path, api)
    assert status == 1, said
    assert api.now == 300.0


@pytest.mark.parametrize(
    "answer",
    [
        _http(503),
        TimeoutError("timed out"),
        {},
        {"jobs": []},
        {"jobs": [{"name": "ceiling-catalogue (hundred_k)", "status": None}]},
        {"jobs": [{"name": "ceiling-catalogue (hundred_k)", "status": "no such status"}]},
    ],
    ids=["503", "timeout", "no-jobs-key", "no-leg", "no-status", "unknown-status"],
)
def test_a_job_listing_that_stops_answering_is_no_proof_of_a_queue(
    tmp_path: Path, answer: Exception | dict
) -> None:
    """The last poll that saw the leg queued is at 90 s: the 900 s count from there, not from
    the last thing the waiter believed, so the wait ends though the listing never recovers."""
    api = QueuedApi(starts=float("inf"), breaks=(100.0, answer))
    status, said = _wait(tmp_path, api)
    assert status == 1, said
    assert api.now == 990.0
    assert "the 900 s limit" in said[-1], said


def test_a_build_is_still_fetched_when_the_job_listing_breaks_after_a_queued_poll(
    tmp_path: Path,
) -> None:
    api = QueuedApi(starts=200.0, takes=180.0, breaks=(100.0, _http(503)))
    status, said = _wait(tmp_path, api)
    assert status == 0, said
    assert api.now == 380.0


def test_a_job_listing_that_never_answers_ends_the_wait_at_900_s(tmp_path: Path) -> None:
    api = QueuedApi(starts=float("inf"), breaks=(0.0, _http(503)))
    status, said = _wait(tmp_path, api)
    assert status == 1, said
    assert api.now == 900.0
    assert "answered 503" in said[-1], said


@pytest.mark.parametrize("limit", [100.0, 90.5])
def test_the_last_poll_is_at_the_whole_waits_limit_not_past_it(
    tmp_path: Path, limit: float
) -> None:
    api = QueuedApi(starts=float("inf"))
    status, said = _wait(tmp_path, api, whole_wait_s=limit)
    assert status == 1, said
    assert api.now == limit


def test_the_whole_wait_leaves_the_shard_time_to_run_the_files_that_read_a_build() -> None:
    """A shard killed at the job's own limit says nothing of why. The longest ``-builds`` session
    of 34 shards (runs 53217946527, 53217975927 and 53218039259) took 365 s, and the latest wait
    began 17 s into its job."""
    assert TESTS["timeout-minutes"] * 60 > 17 + _script().WHOLE_WAIT_S + 365


def test_the_command_refuses_to_wait_with_no_run_to_wait_on(tmp_path: Path) -> None:
    env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_RUN_ID")}
    env["GITHUB_REPOSITORY"] = "o/r"
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--wait"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert done.returncode == 1
    assert "GH_TOKEN, GITHUB_RUN_ID unset" in done.stderr


class _Server(BaseHTTPRequestHandler):
    seen: list[tuple[str, str | None]] = []

    def do_GET(self) -> None:  # noqa: N802
        self.seen.append((self.path, self.headers.get("Authorization")))
        if self.path == "/archive":
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{self.server.server_port}/blob")
            self.end_headers()
        else:
            body = b"zip bytes"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, *args: object) -> None:
        pass


def test_the_archive_redirect_is_followed_without_the_token(tmp_path: Path) -> None:
    """The archive URL redirects to signed storage, which a token in the request would refuse."""
    server = HTTPServer(("127.0.0.1", 0), _Server)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        http = _script().Http("secret")
        base = f"http://127.0.0.1:{server.server_port}"
        where = http.location(f"{base}/archive")
        assert where == f"{base}/blob"
        http.fetch(where, tmp_path / "a.zip")
    finally:
        server.shutdown()
    assert (tmp_path / "a.zip").read_bytes() == b"zip bytes"
    assert _Server.seen == [("/archive", "Bearer secret"), ("/blob", None)]


class _CutOnce(BaseHTTPRequestHandler):
    """The run's GitHub API and storage, whose first download of the ceiling sends half the zip
    under the whole file's ``Content-Length`` and closes: a connection cut partway (#1349)."""

    cut: set[str] = set()
    blobs: list[str] = []

    def _send(self, code: int, body: bytes, length: int | None = None, **headers: str) -> None:
        self.send_response(code)
        self.send_header("Content-Length", str(len(body) if length is None else length))
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        base = f"http://127.0.0.1:{self.server.server_port}"
        run = "/repos/o/r/actions/runs/7/"
        if self.path.startswith(f"{run}artifacts?name="):
            name = self.path.split("=", 1)[1]
            listed = {"id": 1, "name": name, "archive_download_url": f"{base}/archive/{name}"}
            self._send(200, json.dumps({"artifacts": [listed]}).encode())
        elif self.path.startswith(f"{run}jobs"):
            jobs = [{"name": n, "status": s} for n, (s, _) in RUNNING.items()]
            self._send(200, json.dumps({"jobs": jobs}).encode())
        elif self.path.startswith("/archive/"):
            self._send(302, b"", Location=f"{base}/blob/{self.path.removeprefix('/archive/')}")
        else:
            name = self.path.removeprefix("/blob/")
            self.blobs.append(name)
            body = FakeApi({}, {}).archives[name]
            if name not in self.cut:
                self.cut.add(name)
                self._send(200, body[: len(body) // 2], length=len(body))
            else:
                self._send(200, body)

    def log_message(self, *args: object) -> None:
        pass


def test_a_download_cut_partway_is_asked_again_on_the_next_poll(tmp_path: Path) -> None:
    """A sized read of a cut body ends short with no error, and the short file reached
    ``ZipFile`` as ``BadZipFile``, which escaped ``wait`` and redded the shard (#1349's review).
    Through the real ``Http``: the cut is said with its URL and fetched again on the next poll."""
    module = _script()
    _CutOnce.cut, _CutOnce.blobs = set(), []
    server = HTTPServer(("127.0.0.1", 0), _CutOnce)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env = {**ENV, "GITHUB_API_URL": f"http://127.0.0.1:{server.server_port}"}
    builds = [
        module.Build("ceiling-catalogue", "ceiling-catalogue (ceiling)", tmp_path / "ceiling"),
        module.Build("hundred-k-builds", "ceiling-catalogue (hundred_k)", tmp_path / "hundred_k"),
    ]
    clock = FakeApi({}, {})  # its clock only: the requests go to the server
    said: list[str] = []
    try:
        status = module.wait(
            builds,
            env,
            module.Http("t"),
            clock=lambda: clock.now,
            sleep=clock.sleep,
            say=said.append,
        )
    except Exception as error:  # noqa: BLE001 - an escape is the defect: say it, fail on it
        said.append(f"wait raised {error!r}")
        status = -1
    finally:
        server.shutdown()
    assert status == 0, said
    assert (tmp_path / "ceiling" / "figures.json").read_text() == "{}"
    assert sorted(_CutOnce.blobs) == ["ceiling-catalogue"] * 2 + ["hundred-k-builds"] * 2
    retried = [line for line in said if "polling again" in line]
    assert len(retried) == 2, said  # each archive cut once, each said once
    for line, name in zip(retried, ("ceiling-catalogue", "hundred-k-builds"), strict=True):
        assert f"/blob/{name} failed (IncompleteRead" in line, line


# --- the Tests step, run ------------------------------------------------------------------------

#: Records each pytest session: its files and what it had in its environment.
RUNNER = """
import json, os, sys
names = ("RETAIL_FIGURES_CACHE", "SHARED_BUILDS_DIR", "MODULE_PEAKS_OUT", "TYPE_READS_OUT",
         "MODULE_RESIDUE_OUT",
         "PYTEST_ADDOPTS", "PYTEST_XDIST_AUTO_NUM_WORKERS", "ARTIFACTS_TOKEN", "GH_TOKEN")
with open("sessions", "a") as out:
    out.write(json.dumps({"files": sys.argv[6:], **{n: os.environ.get(n) for n in names}}) + "\\n")
"""
#: The planner's worker count; the plan is the saved one.
WORKERS = "import sys\nprint(len(sys.argv) - 2 if '--workers' in sys.argv else '')\n"
#: The real split; the wait is planted: it makes the builds, or fails when told to.
SPLIT = """
import os, sys
from pathlib import Path
if "--wait" in sys.argv:
    Path("waited").write_text(os.environ.get("GH_TOKEN", ""))
    if os.environ.get("FAKE_WAIT_RED"):
        print("a leg ended red")
        sys.exit(1)
    Path("build/ceiling").mkdir(parents=True)
    Path("build/ceiling/figures.json").write_text("{}")
    Path("build/hundred_k").mkdir()
    sys.exit(0)
sys.path.insert(0, SCRIPTS)
import ci_shared_builds
sys.exit(ci_shared_builds.main(sys.argv[1:]))
""".replace("SCRIPTS", repr(str(REPO / "scripts")))


def _run_tests_step(
    tmp_path: Path, files: list[str], *, run_id: str | None, red_wait: bool = False
) -> tuple[int, list[dict], str]:
    """Shard 1's Tests step on a runner whose plan holds ``files``: status, sessions, output."""
    _plant(
        tmp_path,
        {
            **FILES,
            "scripts/ci_run_pytest.py": RUNNER,
            "scripts/ci_shards.py": WORKERS,
            "scripts/ci_shared_builds.py": SPLIT,
        },
    )
    temp = tmp_path / "temp"
    (temp / "test-plans").mkdir(parents=True)
    (temp / "test-plans" / "test-plan-1.txt").write_text(
        "shards=1\n" + "".join(f + "\n" for f in files)
    )
    drop = ("GITHUB_", "GH_TOKEN", "RETAIL_", "SHARED_", "MODULE_", "TYPE_READS", "PYTEST_")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    env.update(
        {
            "RUNNER_TEMP": str(temp),
            "PYTEST_ADDOPTS": "-n auto --junitxml=J1",
            "ARTIFACTS_TOKEN": "tok",
        }
    )
    if run_id:
        env["GITHUB_RUN_ID"] = run_id
    if red_wait:
        env["FAKE_WAIT_RED"] = "1"
    script = re.sub(r"\$\{\{.*?\}\}", "1", _tests_step()["run"])
    done = subprocess.run(
        ["bash", "-e", "-c", script],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    recorded = tmp_path / "sessions"
    sessions = (
        [json.loads(line) for line in recorded.read_text().splitlines()]
        if recorded.exists()
        else []
    )
    return done.returncode, sessions, done.stdout + done.stderr


def test_a_hosted_shard_runs_the_free_files_first_and_the_readers_with_the_builds(
    tmp_path: Path,
) -> None:
    status, sessions, out = _run_tests_step(
        tmp_path,
        ["tests/test_plain.py", "tests/test_figures.py", "tests/test_hundred.py"],
        run_id="7",
    )
    assert status == 0, out
    assert [s["files"] for s in sessions] == [
        ["tests/test_plain.py"],
        ["tests/test_figures.py", "tests/test_hundred.py"],
    ]
    first, second = sessions
    assert first["RETAIL_FIGURES_CACHE"] is first["SHARED_BUILDS_DIR"] is None
    assert second["RETAIL_FIGURES_CACHE"] == str(tmp_path / "build" / "ceiling")
    assert second["SHARED_BUILDS_DIR"] == str(tmp_path / "build" / "hundred_k")
    temp = tmp_path / "temp"
    assert first["MODULE_PEAKS_OUT"] == f"{temp}/module-peaks-1.json"
    assert second["MODULE_PEAKS_OUT"] == f"{temp}/module-peaks-1-builds.json"
    assert first["MODULE_RESIDUE_OUT"] == f"{temp}/module-residue-1.json"
    assert second["MODULE_RESIDUE_OUT"] == f"{temp}/module-residue-1-builds.json"
    assert second["TYPE_READS_OUT"] == f"{temp}/type-reads-1-builds.json"
    assert first["PYTEST_ADDOPTS"] == "-n auto --junitxml=J1"
    assert second["PYTEST_ADDOPTS"].endswith(f"--junitxml={temp}/junit-1-builds.xml")
    assert (first["PYTEST_XDIST_AUTO_NUM_WORKERS"], second["PYTEST_XDIST_AUTO_NUM_WORKERS"]) == (
        "1",
        "2",
    )
    assert (tmp_path / "waited").read_text() == "tok", "the waiter had no token"
    assert {s["ARTIFACTS_TOKEN"] for s in sessions} == {s["GH_TOKEN"] for s in sessions} == {None}


def test_a_waiter_that_fails_is_a_red_step_and_the_readers_never_run(tmp_path: Path) -> None:
    status, sessions, out = _run_tests_step(
        tmp_path, ["tests/test_plain.py", "tests/test_figures.py"], run_id="7", red_wait=True
    )
    assert status == 1
    assert "a leg ended red" in out and "did not arrive" in out
    assert [s["files"] for s in sessions] == [["tests/test_plain.py"]]


def test_a_shard_with_no_reader_waits_for_nothing(tmp_path: Path) -> None:
    status, sessions, out = _run_tests_step(tmp_path, ["tests/test_plain.py"], run_id="7")
    assert status == 0, out
    assert [s["files"] for s in sessions] == [["tests/test_plain.py"]]
    assert not (tmp_path / "waited").exists()


def test_a_local_run_reads_the_builds_its_own_job_made(tmp_path: Path) -> None:
    """No GITHUB_RUN_ID: the local run's ceiling-catalogue job made them in the tree already."""
    (tmp_path / "build" / "ceiling").mkdir(parents=True)
    (tmp_path / "build" / "ceiling" / "figures.json").write_text("{}")
    status, sessions, out = _run_tests_step(tmp_path, ["tests/test_figures.py"], run_id=None)
    assert status == 0, out
    assert not (tmp_path / "waited").exists()
    assert [s["files"] for s in sessions] == [["tests/test_figures.py"]]
    assert sessions[0]["RETAIL_FIGURES_CACHE"] == str(tmp_path / "build" / "ceiling")
    assert sessions[0]["SHARED_BUILDS_DIR"] is None


# --- ci.yaml ------------------------------------------------------------------------------------


def test_the_plan_is_a_job_of_its_own_that_tests_alone_waits_for() -> None:
    assert TESTS["needs"] == "test-plan"
    assert TESTS.get("if") == "${{ !cancelled() }}", (
        "a failed plan must leave tests red, not skipped"
    )
    assert "test-plan" in JOBS, "no test-plan job"
    plan = JOBS["test-plan"]
    assert TESTS["permissions"] == {"contents": "read", "actions": "read"}
    assert plan["runs-on"] == TESTS["runs-on"]
    names = list(JOBS)
    assert names.index("test-plan") < names.index("tests"), "the local run takes file order"
    checkout = next(s for s in plan["steps"] if s.get("uses", "").startswith("actions/checkout"))
    assert checkout["with"]["fetch-depth"] == "${{ github.event_name == 'push' && 1 || 0 }}"
    upload = next(
        s for s in plan["steps"] if s.get("uses", "").startswith("actions/upload-artifact")
    )
    assert upload["with"] == {
        "name": "test-plans",
        "path": "${{ runner.temp }}/test-plans",
        "if-no-files-found": "error",
    }


def test_no_shard_downloads_a_build_by_action_and_the_catalogue_job_plans_nothing() -> None:
    downloads = [
        s["with"]["name"]
        for s in TESTS["steps"]
        if s.get("uses", "").startswith("actions/download-artifact")
    ]
    assert downloads == ["test-plans"]
    catalogue = JOBS["ceiling-catalogue"]
    assert not any("--plans-out" in s.get("run", "") for s in catalogue["steps"])
    checkout = next(
        s for s in catalogue["steps"] if s.get("uses", "").startswith("actions/checkout")
    )
    assert checkout["with"]["fetch-depth"] == 1


def test_each_shard_uploads_both_sessions_reports() -> None:
    paths = {
        s["with"]["name"]: s["with"]["path"]
        for s in TESTS["steps"]
        if s.get("uses", "").startswith("actions/upload-artifact")
    }
    kinds = {"junit": "xml", "module-peaks": "json", "module-residue": "json", "type-reads": "json"}
    for kind, ext in kinds.items():
        name = f"{kind}-${{{{ matrix.shard }}}}"
        assert paths.get(name) == f"${{{{ runner.temp }}}}/{name}*.{ext}"


def test_the_token_reaches_the_waiter_only() -> None:
    step = _tests_step()
    assert step.get("env", {}).get("ARTIFACTS_TOKEN") == "${{ github.token }}"
    run = step["run"]
    assert run.index("unset ARTIFACTS_TOKEN") < run.index('session ""')


def test_the_script_runs_on_the_standard_library_only() -> None:
    """The waiter starts before ``uv`` has a reason to sync: it runs on the runner's python3."""
    imported = re.findall(r"^(?:from|import) (\w+)", SCRIPT.read_text(), re.MULTILINE)
    assert set(imported) - {"__future__"} <= set(sys.stdlib_module_names)
    assert shutil.which("python3")
