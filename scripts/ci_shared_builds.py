#!/usr/bin/env python3
"""A shard's test files run before the shared builds arrive, then the files that read them (#1035).

    ci_shared_builds.py --free FILE...    # the files that read no shared build, one a line
    ci_shared_builds.py --reads FILE...   # the files that do, one a line
    ci_shared_builds.py --wait --out-ceiling DIR --out-hundred-k DIR   # fetch both builds

The ``ceiling-catalogue`` job builds the retail ceiling and its figures (#539) and the shared 100K
files (#790), once a run, in about three minutes. The ``tests`` shards used to wait for it: a push
to main's shards started at +3.8 min and most runners sat idle until then (docs/ci-sharding.md).
Now ``tests`` needs only the ``test-plan`` job, and a shard runs in two pytest sessions:

1. the files that read no shared build, with no build in the environment, while ``--wait`` runs
   in the background and downloads the two artifacts as soon as their legs upload them;
2. after ``--wait`` has ended green, the files that read one, with ``RETAIL_FIGURES_CACHE`` and
   ``SHARED_BUILDS_DIR`` naming what it downloaded.

Two sessions, not one that blocks a test until the builds are there: 7 modules call ``figures()``
at import (test_retail_scale.py, test_grocery_154.py, ...), so a block would hold the collection,
and a test has a limit of 300 s (pyproject.toml's ``timeout``, tests/per_test_timeout.py).

The split reads each file's text: a file that names one of ``READS`` (a module, helper or script
that builds or reads a shared build) is a reader, and so is a file that imports a test module of
its own directory that is one (``IMPORTS``). A file the rule misses still passes, as it
would have before #539: with no cache in its environment it builds what it reads itself, slowly.

``--wait`` polls the run's artifacts with the job's token (stdlib only, ``actions: read``). It
fails on a leg that ended without success and after ``DEADLINE_S``, so a shard never runs its
readers without the builds. The time a leg is queued for a runner does not count (#1599), and
``WHOLE_WAIT_S`` bounds the wait whatever the legs do. An artifact is listed while its leg still
finalizes the upload, and its archive answers 404 until then: that 404 is polled again, not a
red shard (#1350). So is any transient answer (``TRANSIENT_HTTP``, a 5xx, a timeout, a lost
connection) from any of its requests, the listings, the redirect or the download (#1349): one
blip is not a red shard whose tests all passed. The archive URL answers with a redirect to
storage that must be fetched without the token, so the redirect is followed by hand.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from http.client import HTTPException, IncompleteRead
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

#: What a test file names when it reads a shared build: the helpers that read them (the
#: ``retail_figures`` module and the conftest fixture ``retail_figures_measured``,
#: tests/shared_builds.py, tests/retail_ceiling.py), the src modules whose tests read the ceiling
#: (``clash_queries``, ``pack_counts``), and the scripts that make them.
#: A leading boundary only, so ``retail_figures_measured`` counts.
READS = re.compile(
    r"\b(?:retail_figures|shared_builds|retail_ceiling|clash_queries|pack_counts|build_derived"
    r"|build_ceiling|build_shared_100k)"
)

#: Each artifact a shard waits for, and the leg of ci.yaml's ceiling-catalogue job that uploads
#: it (tests/test_ceiling_artifact_539.py holds the names to the workflow's).
LEGS = {
    "ceiling-catalogue": "ceiling-catalogue (ceiling)",
    "hundred-k-builds": "ceiling-catalogue (hundred_k)",
}

#: Seconds ``--wait`` waits for an artifact: the ceiling leg's build step took 181 s, the whole
#: job about 3.8 min; past this the leg is stuck, and the shard is better red than idle. They
#: count from the last poll that saw the leg ``QUEUED``, or from the start if none did (#1599).
DEADLINE_S = 900.0
#: Seconds the whole wait may last, queued legs included. The ``tests`` job is killed at its
#: ``timeout-minutes: 25`` (1500 s) with no line that says why, so the wait ends while the files
#: that read a build can still run: a shard asks up to 17 s in, and those files took up to 365 s
#: (34 shards of three green runs, 2027-01-02), which leaves 38 s for the uploads.
WHOLE_WAIT_S = 1080.0
#: The status GitHub gives a job that waits for a runner. Any other, a leg the run does not list
#: and a listing that failed are not proof of a queue, so that time counts.
QUEUED = "queued"
#: Seconds between two polls of the run's artifacts.
POLL_S = 10.0
#: Seconds between two polls while every leg still waited for is queued: the token's 1,000
#: requests an hour are the whole repository's, and a leg that starts takes over two minutes.
QUEUED_POLL_S = 30.0
#: The HTTP answers below 500 that mean "not yet", asked again on the next poll: a listed
#: artifact's archive answers 404 while its upload finalizes (#1350); 408 and 429 ask the client
#: to come back. Every 5xx is transient too; any other 4xx (a 401 or 403 token) is red at once.
TRANSIENT_HTTP = frozenset({404, 408, 429})


def transient(error: BaseException) -> bool:
    """True for an answer the next poll may not get: ``TRANSIENT_HTTP``, a 5xx, a timeout, a
    refused, reset or cut connection (#1349)."""
    if isinstance(error, urllib.error.HTTPError):
        return error.code in TRANSIENT_HTTP or error.code >= 500
    return isinstance(error, (urllib.error.URLError, TimeoutError, ConnectionError, HTTPException))


def _why(error: BaseException) -> str:
    if isinstance(error, urllib.error.HTTPError):
        return f"answered {error.code}"
    reason = error.reason if isinstance(error, urllib.error.URLError) else error
    return f"failed ({type(reason).__name__}: {reason})"


@dataclass(frozen=True)
class Build:
    """One artifact a shard waits for: its name, the job leg that uploads it, where it goes."""

    artifact: str
    job: str
    out: Path


#: A test module a test file imports by its bare name (``from test_retail_scale import TARGET``,
#: ``import test_x as tx``): it runs at that import. Not ``conftest``, which every session loads.
IMPORTS = re.compile(r"^\s*(?:from\s+(test_\w+)\s+import\b|import\s+(test_\w+))", re.M)


def reads_a_build(path: str, root: Path = REPO, seen: frozenset[str] = frozenset()) -> bool:
    """True when the test file names a shared build (``READS``), or imports a module of its own
    directory that does: ``test_retail_upper_material_472.py`` takes ``TARGET`` from
    ``test_retail_scale``, which measures the figures at import (#1035)."""
    text = (root / path).read_text(encoding="utf-8")
    if READS.search(text):
        return True
    seen = seen | {path}
    for match in IMPORTS.finditer(text):
        name = (Path(path).parent / f"{match[1] or match[2]}.py").as_posix()
        if name not in seen and (root / name).is_file() and reads_a_build(name, root, seen):
            return True
    return False


def split(files: list[str], root: Path = REPO) -> tuple[list[str], list[str]]:
    """The files that read no shared build and those that do, each in the order given."""
    free = [f for f in files if not reads_a_build(f, root)]
    return free, [f for f in files if f not in free]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # noqa: ANN002, ANN003, ANN201
        return None


class Http:
    """The GitHub REST calls ``wait`` makes; a test passes a fake with the same three methods."""

    def __init__(self, token: str) -> None:
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        self._opener = urllib.request.build_opener(_NoRedirect)

    def get_json(self, url: str) -> dict:
        request = urllib.request.Request(url, headers=self.headers)
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)

    def location(self, url: str) -> str:
        """Where the archive URL redirects to; the storage URL is signed and takes no token."""
        request = urllib.request.Request(url, headers=self.headers)
        try:
            with self._opener.open(request, timeout=30) as response:
                raise OSError(f"{url} answered {response.status}, not a redirect")
        except urllib.error.HTTPError as error:
            if error.code in (301, 302, 303, 307, 308) and error.headers.get("Location"):
                return error.headers["Location"]
            raise

    def fetch(self, url: str, into: Path) -> None:
        """Write what ``url`` serves to ``into``, with no token. A sized read of a body cut partway
        ends short with no error, so a file shorter than its ``Content-Length`` raises
        ``IncompleteRead``, a lost connection ``wait`` asks again, not a ``BadZipFile`` (#1349)."""
        with urllib.request.urlopen(url, timeout=300) as response, into.open("wb") as out:
            written = 0
            while chunk := response.read(1 << 20):
                written += out.write(chunk)
            length = response.headers.get("Content-Length")
            if length and length.isdigit() and written < int(length):
                raise IncompleteRead(b"", int(length) - written)


class _Traced:
    """``http`` that keeps the URL of its latest request, for the line a failed one says. The
    storage URL's query is its signature, so the line names the URL without it."""

    def __init__(self, http: Http) -> None:
        self.http = http
        self.url = ""

    def get_json(self, url: str) -> dict:
        self.url = url
        return self.http.get_json(url)

    def location(self, url: str) -> str:
        self.url = url
        return self.http.location(url)

    def fetch(self, url: str, into: Path) -> None:
        self.url = url.split("?", 1)[0]
        self.http.fetch(url, into)


def _run_url(env: Mapping[str, str], tail: str) -> str:
    api = env.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    return f"{api}/repos/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}/{tail}"


def _newest_artifact(http: Http, env: Mapping[str, str], name: str) -> dict | None:
    query = urllib.parse.urlencode({"name": name})
    found = http.get_json(_run_url(env, f"artifacts?{query}")).get("artifacts", [])
    live = [a for a in found if a.get("name") == name and not a.get("expired")]
    return max(live, key=lambda a: a["id"]) if live else None


def _legs(http: Http, env: Mapping[str, str], jobs: set[str]) -> dict[str, tuple[str, str]]:
    """Each leg among ``jobs`` the run lists: its status and its conclusion (empty until done)."""
    listed = http.get_json(_run_url(env, "jobs?per_page=100")).get("jobs", [])
    return {
        job["name"]: (job.get("status") or "", job.get("conclusion") or "")
        for job in listed
        if job.get("name") in jobs
    }


def _extract(http: Http, artifact: dict, out: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="shared-build-") as scratch:
        archive = Path(scratch) / "artifact.zip"
        http.fetch(http.location(artifact["archive_download_url"]), archive)
        out.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(archive) as zipped:
            zipped.extractall(out)


def wait(
    builds: list[Build],
    env: Mapping[str, str],
    http: Http,
    *,
    deadline_s: float = DEADLINE_S,
    whole_wait_s: float = WHOLE_WAIT_S,
    poll_s: float = POLL_S,
    queued_poll_s: float = QUEUED_POLL_S,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
    say: Callable[[str], None] = print,
) -> int:
    """Download each build once its artifact is listed; 0, or 1 with the reason said. A transient
    answer from any request is said and asked again on the next poll, until the deadline; any
    other error escapes (``main`` says it, exit 1). A build's ``deadline_s`` starts again at each
    poll that sees its leg queued; ``whole_wait_s`` counts from the start of the wait."""
    started = clock()
    pending = list(builds)
    counts_from = {b.job: started for b in builds}
    queued: set[str] = set()  # the legs the latest job listing, if it answered, says are queued
    traced = _Traced(http)
    legs: dict[str, tuple[str, str]] = {}
    last = ""  # the request that failed last, its error and when, for the deadline line

    def again(what: str, error: BaseException) -> None:
        nonlocal last
        # GitHub lists an artifact while its leg still finalizes the upload, and its archive
        # answers 404 until then: run 47846911294 lost three shards so (#1350); run 47822504152's
        # tests (2) lost its 2147 passed tests to one 404 (#1349).
        if not transient(error):
            raise error
        last = f"{traced.url} {_why(error)}, {clock() - started:.0f} s after this shard asked"
        say(f"ci_shared_builds: {what}: {last}: polling again")

    while pending:
        for build in list(pending):
            if build.job in queued:
                continue  # a leg with no runner has uploaded nothing: save the request
            try:
                artifact = _newest_artifact(traced, env, build.artifact)
                if artifact is None:
                    continue
                _extract(traced, artifact, build.out)
            except (OSError, HTTPException) as error:
                again(build.artifact, error)
                continue
            say(
                f"ci_shared_builds: {build.artifact} is in {build.out}, "
                f"{clock() - started:.0f} s after this shard asked"
            )
            pending.remove(build)
        if not pending:
            return 0
        try:
            legs = _legs(traced, env, {b.job for b in pending})
            queued = {name for name, (state, _) in legs.items() if state == QUEUED}
        except (OSError, HTTPException) as error:
            queued = set()
            again("the run's jobs", error)  # the legs this shard saw last poll stand
        red = [
            f"{name}: {end}"
            for name, (state, end) in legs.items()
            if state == "completed" and end != "success"
        ]
        if red:
            ended = "; ".join(red)
            say(
                f"ci_shared_builds: a leg that builds what these tests read ended red ({ended}): "
                "the shard's tests that read it cannot run"
            )
            return 1
        now = clock()
        counts_from.update(dict.fromkeys(queued, now))
        late = any(now - counts_from[b.job] >= deadline_s for b in pending)
        left = started + whole_wait_s - now
        if late or left <= 0:
            names = ", ".join(b.artifact for b in pending)
            where = "; ".join(f"{name}: {state}" for name, (state, _) in sorted(legs.items()))
            # A request that kept failing is likelier the cause than a stuck leg: name it (#1349)
            failed = f"; last failed: {last}" if last else ""
            limit = (
                f"the {deadline_s:.0f} s limit of a leg that is not queued"
                if late
                else f"the {whole_wait_s:.0f} s limit of the whole wait"
            )
            say(
                f"ci_shared_builds: {names} not uploaded {now - started:.0f} s after this shard "
                f"asked ({where or 'no such leg in the run'}{failed}), past {limit}: the leg is "
                "queued, stuck or its upload failed"
            )
            return 1
        idle = all(b.job in queued for b in pending)
        sleep(min(queued_poll_s if idle else poll_s, left))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--free", nargs="+", metavar="FILE", help="print the files reading no build")
    mode.add_argument("--reads", nargs="+", metavar="FILE", help="print the files reading one")
    mode.add_argument("--wait", action="store_true", help="download both builds of this run")
    parser.add_argument("--out-ceiling", type=Path, default=Path("build/ceiling"))
    parser.add_argument("--out-hundred-k", type=Path, default=Path("build/hundred_k"))
    args = parser.parse_args(argv)
    if args.free or args.reads:
        # The paths are the repository's, and the step runs at its root.
        free, reads = split(args.free or args.reads, Path.cwd())
        for name in free if args.free else reads:
            print(name)
        return 0
    env = os.environ
    missing = [k for k in ("GH_TOKEN", "GITHUB_REPOSITORY", "GITHUB_RUN_ID") if not env.get(k)]
    if missing:
        print(f"ci_shared_builds: {', '.join(missing)} unset: no run to wait on", file=sys.stderr)
        return 1
    outs = {"ceiling-catalogue": args.out_ceiling, "hundred-k-builds": args.out_hundred_k}
    builds = [Build(name, LEGS[name], outs[name]) for name in LEGS]
    try:
        return wait(builds, env, Http(env["GH_TOKEN"]))
    except (OSError, zipfile.BadZipFile, ValueError) as error:
        print(f"ci_shared_builds: fetching the builds failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
