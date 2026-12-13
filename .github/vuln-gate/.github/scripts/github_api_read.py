#!/usr/bin/env python3
"""One paged GitHub REST read, shared by the workflow reporters (#8459).

WHY THIS IS ONE COPY
    ``merge_group_dequeue_notice.py`` (#7042) and ``rerun_rescue_notice.py``
    (#8459) both walk the Actions API through an injected command runner, and
    both must page to EXHAUSTION rather than truncate: a partial read makes
    either notice name SOME of the cause as though that were all of it. The
    second reporter was written by copying the first's reader verbatim, and
    ``scripts/check-duplication.sh`` caught the copy at 11 lines / 177 tokens
    against the script layer's floor. Copying it was the defect. This module is
    the fix rather than the exemption — the escape hatch
    (``jscpd:ignore-start``) would have kept two readers that can drift.

    The gate that caught it would NOT catch the same copy with its annotations
    and docstring removed (measured: exit 0, zero clones), so the single-sourcing
    of this reader is additionally pinned by symbol in
    ``tests/test_rerun_rescue_notice_8459.py`` ::

        test_the_paged_reader_is_imported_and_not_copied

    That covers this pair only. The general gap — a sub-floor re-copy of any
    extracted helper landing green — is **#8488**.

WHAT EACH CALLER STILL OWNS
    The REFUSAL, and only that. :func:`api_reader` binds a factory that builds
    the caller's own exception carrying the caller's own sentence: the two
    notices refuse for different reasons, cite different issues, and describe
    different damage. Collapsing those into one message would be the opposite
    mistake — one sentence pretending to be about two things.

A ZERO-BYTE PAGE IS NOT AN EMPTY RESULT
    An empty result from ``gh api`` is ``[]``; zero bytes is a ``gh`` that
    succeeded without answering, which this repository has met before. On a
    KEYED read that already failed loudly (``json.loads("[]")`` is a list and a
    list has no ``.get``). On a KEYLESS read it did not: it parsed as ``[]``,
    ended the loop, and returned a short list as though the read were complete.
    That is not abstract — ``rerun_rescue_notice.py`` reads
    ``commits/{sha}/pulls`` keylessly, so a blank page made it print "No pull
    request is associated with this run's head commit" for a run that has one,
    and drop the notice. A false sentence on the operator surface is precisely
    what that notice exists to prevent.

    So a blank page now RAISES the caller's own refusal, with a reason that says
    which of the two happened. Both refusal reasons live here rather than in the
    callers: they describe the READ, and the read is what moved.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import subprocess
import time
from collections.abc import Callable, Iterator
from typing import Any, Protocol

#: A command executor: takes an argv list, returns stdout, raises on failure.
#: Injected by the tests so every decision in a caller is provable without a
#: network call — the same seam ``.github/scripts/durable_issue.py`` uses.
Runner = Callable[[list[str]], str]


class GhCommandFailed(subprocess.CalledProcessError):
    """``gh`` exited non-zero, and this SAYS WHAT IT SAID (#8846).

    A subclass of :class:`subprocess.CalledProcessError` and not a new type,
    deliberately: ``merge_group_dequeue_notice.notify`` catches that class to
    forgive a 404 on one hand-parsed pull-request number, and the tests inject
    runners that raise the base class. A sibling type would have slipped past
    that arm in PRODUCTION while every test kept passing — the arm's own tests
    raise the base class directly and would never have noticed. Only ``__str__``
    moves.

    WHAT WAS WRONG WITH THE BASE CLASS: ``subprocess.run(capture_output=True,
    check=True)`` puts the child's stderr on the exception OBJECT, and the
    default ``__str__`` prints the argv and the exit status only. Four reporter
    scripts ran ``gh`` exactly that way, so a ``gh`` that failed for a readable
    reason — a permission GitHub named in one sentence, a GraphQL field a token
    may not select — reached the log as a bare status line.

    That cost is measured, not theoretical: ``merge-queue-stall-watch`` failed
    135 consecutive scheduled runs from 2026-09-10T09:23Z with no diagnosis in
    any of their logs, and the queue stall it exists to notice went unreported
    for the whole of it. The failure and the swallowing were two defects; this
    is the second one's fix, and it is applied to all four callers rather than
    to the one that was red.

    Stderr comes FIRST because that is where ``gh`` writes its diagnosis; the
    stdout excerpt follows because ``gh api graphql`` prints a GraphQL
    ``errors`` array to STDOUT while exiting non-zero — a shape in which stderr
    alone is empty and the whole reason is in the body.
    """

    def __str__(self) -> str:
        return (
            f"`gh` exited {self.returncode}.\n"
            f"  argv:   {self.cmd!r}\n"
            f"  stderr: {_excerpt(self.stderr)}\n"
            f"  stdout: {_excerpt(self.output)}"
        )


#: How much of each stream reaches the message. Long enough for a GraphQL
#: ``errors`` array, short enough that a runaway stream cannot bury the argv
#: line above it.
STREAM_EXCERPT = 4000


def _excerpt(stream: str | None) -> str:
    """One stream, trimmed, with EMPTY said out loud rather than left blank.

    A blank after ``stderr:`` reads as a formatting bug; ``(empty)`` is a
    measurement — it says the diagnosis is not there, which for ``gh api
    graphql`` is itself the pointer to the stdout line below it.
    """
    text = (stream or "").strip()
    if not text:
        return "(empty)"
    if len(text) <= STREAM_EXCERPT:
        return text
    return f"{text[:STREAM_EXCERPT]}\n… (truncated at {STREAM_EXCERPT} characters)"


def run_gh(cmd: list[str]) -> str:
    """Run ``cmd``, return stdout; on non-zero raise :class:`GhCommandFailed`.

    The one runner the reporter scripts share (#8846) — before it there were
    four byte-identical copies, and fixing the swallowing in the one script
    that was red would have left three that still swallow.

    ``check=True`` is not used: it raises the BASE class, whose ``__str__`` is
    the swallowing. The raise here is explicit so the subclass is what reaches
    the log.
    """
    completed = subprocess.run(  # noqa: S603  # non-shell argv, never `shell=True`. Every caller builds `cmd` from in-repo literals plus values it has already constrained — API paths interpolating integers from argparse or from the GitHub API, commit oids pattern-checked against `^[0-9a-f]{40}$`, and the operator-supplied `gh` binary path. No pull-request title, branch name or commit message is ever placed on a command line by any caller; bodies reach `gh` through files named by `-F body=@<path>` or `--input <path>`. The four per-caller justifications this consolidates are recorded on the `_run` wrappers that call it.
        cmd, capture_output=True, text=True, check=False
    )
    if completed.returncode != 0:
        raise GhCommandFailed(
            completed.returncode, cmd, output=completed.stdout, stderr=completed.stderr
        )
    return completed.stdout


@contextlib.contextmanager
def gh_token(token: str | None) -> Iterator[None]:
    """``GH_TOKEN`` is ``token`` inside the block, and what it was before after it.

    For the one ``gh`` call that must act as another identity (#16420): GitHub starts
    no workflow for an event the job's ``github.token`` causes, so a pull request that
    must run its own checks is opened under another token. :func:`run_gh`'s child
    inherits ``os.environ``. ``None`` changes nothing.
    """
    if token is None:
        yield
        return
    before = os.environ.get("GH_TOKEN")
    os.environ["GH_TOKEN"] = token
    try:
        yield
    finally:
        if before is None:
            os.environ.pop("GH_TOKEN", None)
        else:
            os.environ["GH_TOKEN"] = before


def read_job_log(
    run: Runner, gh_bin: str, repo: str, job_id: object
) -> tuple[str, str]:
    """One job's log and ``""``, or ``""`` and why it could not be read, in gh's words.

    A job log has escape sequences, and since v2.97.0 ``gh api`` refuses to print
    those without this flag (GHSA-3m3g-3wcr-px46, #13618). The reason is never empty,
    so a caller can tell a log it did not read from a log that names nothing.
    """
    path = f"repos/{repo}/actions/jobs/{job_id}/logs"
    try:
        return run([gh_bin, "api", "--allow-escape-sequences", path]), ""
    except subprocess.CalledProcessError as failed:
        words = " ".join((failed.stderr or "").split())
        return "", words or f"gh exited {failed.returncode}"


#: REST page size. GitHub's maximum, so it is the fewest round-trips that read
#: everything; each loop pages until a SHORT page proves exhaustion.
PER_PAGE = 100

#: Absolute stop for any pagination loop. Reaching it RAISES the caller's own
#: refusal rather than returning what was read.
MAX_PAGES = 20


#: Page sizes for a run's jobs, largest first. Not :data:`PER_PAGE`: a job carries
#: its steps, so a full page of jobs is a heavy response, and GitHub answers one that
#: takes about 10 s with a 502 or a 504. ``runs/40278101619/jobs`` did that at
#: ``per_page=100`` every day from 2026-10-27, and read in two pages at 50 (#9122).
JOBS_PAGE_SIZES = (50, 25)


def _is_server_error(failed: subprocess.CalledProcessError) -> bool:
    return re.search(r"\(HTTP 5\d\d\)", failed.stderr or "") is not None


#: Seconds waited before each repeat of a read GitHub answered with a 5xx.
READ_WAITS_S = (2.0, 8.0)


def read_past_server_error(run: Runner, cmd: list[str]) -> str:
    """``run(cmd)``, asked again after each of :data:`READ_WAITS_S` on a 5xx (#16936).

    For a READ only: a write GitHub answered with a 5xx may have happened, so a
    repeat could file it twice. The last 5xx raises, and so does any other failure
    at once. Main went red twice (2026-11-22, 2026-11-25) on one 502.
    """
    for wait in READ_WAITS_S:
        try:
            return run(cmd)
        except subprocess.CalledProcessError as failed:
            if not _is_server_error(failed):
                raise
        time.sleep(wait)
    return run(cmd)


def _jobs_at(
    run: Runner, run_id: object, size: int, gh_bin: str, repo: str
) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = []
    path = f"repos/{repo}/actions/runs/{run_id}/jobs"
    for page in range(1, MAX_PAGES + 1):
        raw = run(
            [
                gh_bin,
                "api",
                path,
                "-X",
                "GET",
                "-f",
                f"per_page={size}",
                "-f",
                f"page={page}",
            ]
        )
        batch = json.loads(raw or "{}").get("jobs") or []
        collected += batch
        if len(batch) < size:
            return collected
    raise GhCommandFailed(
        1, [path], stderr=f"still full pages after {MAX_PAGES} pages of {size} jobs"
    )


def run_jobs(
    run: Runner, run_id: object, *, gh_bin: str = "gh", repo: str = "{owner}/{repo}"
) -> list[dict[str, Any]]:
    """Every job of the run's latest attempt, steps included (#9122).

    A 5xx from GitHub gets the whole read again at the next size, which covers the
    heavy page and a passing fault alike. Anything else, or a 5xx at the last size,
    raises: a smaller page cannot help a 404. ``repo`` is ``owner/name``; the default
    is the one ``gh`` reads from the checkout it runs in.
    """
    for size in JOBS_PAGE_SIZES[:-1]:
        try:
            return _jobs_at(run, run_id, size, gh_bin, repo)
        except subprocess.CalledProcessError as failed:
            if not _is_server_error(failed):
                raise
    return _jobs_at(run, run_id, JOBS_PAGE_SIZES[-1], gh_bin, repo)


class ApiRead(Protocol):
    """What :func:`api_reader` returns: one REST read, optionally paged."""

    def __call__(
        self,
        run: Runner,
        gh_bin: str,
        path: str,
        *,
        paged: bool = False,
        key: str | None = None,
    ) -> Any: ...


#: Why a paged read refused. The caller supplies the damage ("the notice would
#: name SOME of the failing jobs…"); this supplies what the READ did, so the two
#: notices cannot describe the same mechanical event differently.
EXHAUSTED = (
    f"was still returning full pages after {MAX_PAGES} pages "
    f"({MAX_PAGES * PER_PAGE} records)."
)
BLANK_PAGE = (
    "answered a page with zero bytes, which is not an empty result — an empty "
    "result is `[]`."
)


def api_reader(refusal: Callable[[str, str], Exception]) -> ApiRead:
    """Bind a partial-read ``refusal`` and return the reader a module calls.

    ``refusal`` is handed the request path and one of :data:`EXHAUSTED` /
    :data:`BLANK_PAGE`, and returns the exception to raise. It is a factory
    rather than a message so each caller keeps its own exception TYPE — which is
    what its own tests assert against — and its own sentence about what a
    partial read would cost ITS reader.

    ``key`` names the array inside an object-shaped page (``jobs``,
    ``workflow_runs``); omit it for endpoints that return a bare array.
    """

    def read(
        run: Runner,
        gh_bin: str,
        path: str,
        *,
        paged: bool = False,
        key: str | None = None,
    ) -> Any:
        if not paged:
            return json.loads(run([gh_bin, "api", path]) or "null")
        joiner = "&" if "?" in path else "?"
        collected: list[Any] = []
        for page in range(1, MAX_PAGES + 1):
            raw = run([gh_bin, "api", f"{path}{joiner}per_page={PER_PAGE}&page={page}"])
            if not raw.strip():
                raise refusal(path, BLANK_PAGE)
            body = json.loads(raw)
            batch = body if key is None else body.get(key, [])
            collected.extend(batch)
            if len(batch) < PER_PAGE:
                return collected
        raise refusal(path, EXHAUSTED)

    return read
