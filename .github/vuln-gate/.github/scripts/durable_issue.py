"""File-or-update ONE durable GitHub issue, idempotently (#5615, #5634, #6600).

Why this is its own module
--------------------------
Two scheduled detectors now report by keeping a single living issue rather than
by redding a check: the whole-tree ``audit-grep`` census (#5615) and the CI
runtime-budget trend arm (#6600). Both need the same three things, and both need
them to be *right* in the same non-obvious way:

* a dedup lookup that is COMPLETE rather than merely large — because the caller
  answers "no match" by CREATING, so a partial listing files a duplicate on
  every subsequent run (#5634, the defect this pagination replaces);
* an UPDATE-in-place while the issue is open, so a recurring cadence produces
  one inventory and not a notification stream;
* a refusal, loud and typed, when the listing could not be read to the end.

That is a mechanism, not a policy, so it lives once. The POLICY — which title,
which labels, what the body says, and whether a closed issue should be re-filed
— stays with each caller, where the reasoning for it belongs.

What is deliberately NOT here
-----------------------------
The decision to report through an issue at all. Both callers document that
choice in their own module docstring and workflow header, because it is a
different argument each time (a whole-tree scan must not red every open PR; a
runtime measurement must not red on runner variance). A shared helper that also
carried the justification would flatten two distinct arguments into one.

History: extracted verbatim from ``audit_grep_tree.py``, which keeps thin
wrappers bound to its own title and labels so its behaviour and its tests are
unchanged by the move.
"""

from __future__ import annotations

import json
import sys
import tempfile
from collections.abc import Callable, Sequence
from pathlib import Path

# ``.github/scripts`` is not a package, so a sibling module is reached the way
# merge_group_dequeue_notice.py and merge_queue_stall_watch.py reach theirs: by
# putting THIS file's directory on the path first.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from github_api_read import (  # noqa: E402  (path set up above)
    read_past_server_error,
    run_gh,
)

#: A command executor: takes an argv list, returns stdout, raises on failure.
#: Injected by the tests so the dedup / create / update decision is provable
#: without a network call — a real type, not a suppression-shaped ``object``.
Runner = Callable[[list[str]], str]

#: Page size for the dedup listing. GitHub's REST maximum, so it is the fewest
#: round-trips that read everything; the loop below pages until a SHORT page
#: proves exhaustion, so this is a request size and not a bound on what is read.
_ISSUES_PER_PAGE = 100

#: An absolute stop for the pagination loop, so a misbehaving endpoint that
#: keeps returning full pages cannot spin a scheduled job forever.
#:
#: NOT A COVERAGE BOUND, and the difference is the whole of #5634. Reaching it
#: RAISES; it never returns the pages read so far. A partial listing handed to a
#: dedup decision answers "no match" for an issue that exists, and these callers
#: respond to "no match" by FILING — so a silent truncation files a duplicate,
#: on every run, and the duplicate carries the same label and grows the
#: population that caused it. At 100 issues a page this is 10,000 OPEN issues
#: under one label; a repository that reaches it has a label that has stopped
#: meaning anything, which is a thing to be told about rather than to page
#: through.
_MAX_DEDUP_PAGES = 100


def _run(cmd: list[str]) -> str:
    """Run ``cmd``, return stdout. Raises on non-zero, SAYING WHAT IT SAID.

    One line, because the runner is shared (#8846): this used to be four
    byte-identical copies of ``subprocess.run(..., check=True)``, and
    ``CalledProcessError`` prints the argv and the exit status while the
    child's stderr sits unread on the exception object.
    """
    return run_gh(cmd)


class DedupLookupTruncated(RuntimeError):
    """The dedup listing could not be read to exhaustion (#5634).

    Its own type so a caller can tell "I could not read the issue list" from
    "gh failed" — the two want different responses, and only this one means the
    filing decision below it would have been made on a partial answer.
    """


def open_issues_with_label(
    label: str,
    *,
    gh_bin: str = "gh",
    runner: Runner | None = None,
    subject: str = "the tracking issue",
) -> list[dict[str, object]]:
    """Every OPEN issue carrying ``label`` — read to exhaustion, never trimmed.

    THE BUG THIS REPLACES (#5634). The dedup listing used to be a single
    ``gh issue list --limit 200``. ``--limit`` is a hard truncation with no
    detection: past 200 open issues under the label the tracking issue can fall
    outside the returned page, the lookup finds no match, and the run files a
    DUPLICATE — on every run, forever, each duplicate carrying the same label
    and so enlarging the population that caused it. Nothing errored, nothing
    warned; the run reported success while its dedup was partially blind.

    WHY PAGINATION AND NOT A BIGGER NUMBER. Raising 200 to 2000 moves the same
    cliff further away and leaves it silent, which is what the issue objects to.
    Paging until a SHORT page proves exhaustion removes the failure instead of
    deferring it, and it matches the shape already in the tree —
    ``test-es-image-drift.yaml`` paginates, and
    ``merged-over-red-gate.yaml`` keeps a bound but SAYS SO when it is reached.
    The label filter is what keeps the read cheap: it is server-side, so the
    ~6,500-issue repository costs one page, not sixty-five.

    WHY NOT ``--search "<title> in:title"``, weighed and rejected. It would
    narrow server-side and sidestep paging entirely, but it moves the dedup onto
    the SEARCH index, which lags writes by seconds to minutes. A lookup that
    cannot see an issue created moments ago answers "no match" and files a
    second one — the exact outcome being fixed, re-introduced through a
    different door. Search is the right tool for a human triaging; it is the
    wrong tool for an idempotence check.

    Pull requests are dropped: the REST ``/issues`` endpoint returns both, and a
    pull request sharing the tracking title is not something a detector could
    have filed, so matching one would suppress a real filing.

    A page GitHub answers with a 5xx is asked for again (#16936): the read is
    idempotent, and one 502 otherwise reds the push that ran it.

    ``subject`` names the caller's issue in the refusal message only.

    Raises:
        DedupLookupTruncated: the listing was still returning full pages at
            :data:`_MAX_DEDUP_PAGES`. Raised rather than returned-partial on
            purpose: the caller responds to "no match" by creating an issue, so
            a partial answer here is indistinguishable from an honest "nothing
            is filed yet" and produces the duplicate this function exists to
            prevent.
    """
    run: Runner = _run if runner is None else runner
    issues: list[dict[str, object]] = []
    for page in range(1, _MAX_DEDUP_PAGES + 1):
        raw = read_past_server_error(
            run,
            [
                gh_bin,
                "api",
                # gh substitutes the placeholders from the checkout's remote,
                # so this needs no repository slug plumbed in from the workflow.
                "repos/{owner}/{repo}/issues",
                "-X",
                "GET",
                "-f",
                f"labels={label}",
                "-f",
                "state=open",
                "-f",
                f"per_page={_ISSUES_PER_PAGE}",
                "-f",
                f"page={page}",
            ],
        )
        batch = json.loads(raw or "[]")
        issues.extend(item for item in batch if not item.get("pull_request"))
        if len(batch) < _ISSUES_PER_PAGE:
            return issues
    raise DedupLookupTruncated(
        f"Refusing to file: the dedup lookup for open {label!r} issues was "
        f"still returning full pages after {_MAX_DEDUP_PAGES} pages "
        f"({_MAX_DEDUP_PAGES * _ISSUES_PER_PAGE} issues read), so it was NOT "
        "read to exhaustion.\n"
        "\n"
        "WHY THIS IS FATAL rather than a partial answer: this listing decides "
        f"whether {subject} is already open. A partial listing answers "
        "'no match' for an issue that exists, and the caller responds to 'no "
        "match' by CREATING one — so continuing would file a duplicate every "
        "run, each one labelled the same and growing the population that "
        "caused the truncation (issue #5634).\n"
        "\n"
        "WHAT TO DO: this many open issues under one label means the label has "
        "stopped partitioning anything — triage them, or give this detector its "
        "own dedicated label so the lookup is one page by construction. Raising "
        "_MAX_DEDUP_PAGES in .github/scripts/durable_issue.py works too, and "
        "is the wrong fix twice over."
    )


def find_open_issue(
    *,
    title: str,
    labels: Sequence[str],
    gh_bin: str = "gh",
    runner: Runner | None = None,
) -> dict[str, object] | None:
    """The OPEN issue titled ``title`` under ``labels[0]`` (its REST dict), or ``None``.

    The same complete lookup :func:`file_or_update_issue` decides on, so a
    caller that reads the current body first reads the issue that will be
    rewritten.
    """
    run: Runner = _run if runner is None else runner
    existing = open_issues_with_label(
        labels[0], gh_bin=gh_bin, runner=run, subject=repr(title)
    )
    return next((i for i in existing if i.get("title") == title), None)


def comment_on_issue(
    number: str,
    body: str,
    *,
    gh_bin: str = "gh",
    runner: Runner | None = None,
) -> None:
    """Post ``body`` as a comment on issue ``number``: a comment notifies, an edit does not."""
    run: Runner = _run if runner is None else runner
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir) / "comment.md"
        tmp.write_text(body, encoding="utf-8")
        run([gh_bin, "issue", "comment", number, "--body-file", str(tmp)])


def file_or_update_issue(
    body: str,
    *,
    title: str,
    labels: Sequence[str],
    gh_bin: str = "gh",
    runner: Runner | None = None,
) -> str:
    """File ``title``, or update the open issue with that title in place. Idempotent.

    ``runner`` is the command executor (defaults to :func:`_run`); the tests
    inject a fake so the dedup / create / update decision is provable without
    touching GitHub.

    **Dedup decision, recorded deliberately (#5615 asks for it):** the lookup is
    over **OPEN** issues only, matching the existing scheduled detector
    (``test-es-image-drift.yaml``). The consequence is stated rather than
    discovered: if a maintainer CLOSES the issue while the condition still
    holds, the next scheduled run files a NEW one. That is the intended
    behaviour — closing an issue does not remove the condition, and a detector
    that honours a stale closure would go quiet on exactly the thing it exists
    to surface. The way to stop it is to remove the condition, which is a
    reviewable diff either way.

    While the issue is OPEN the body is REWRITTEN, not commented on: one living
    report, no notification stream. A body edit therefore reaches NOBODY; a
    caller whose news must reach a person reads the open issue with
    :func:`find_open_issue` and posts that news with :func:`comment_on_issue`
    (``order_leak_hunt.py`` does, once per new finding).

    THE DEDUP LOOKUP IS COMPLETE, NOT MERELY LARGE (#5634). It reads every open
    issue under ``labels[0]`` through :func:`open_issues_with_label`, which pages
    to exhaustion and RAISES rather than returning a partial list. That matters
    here specifically because of the asymmetry below: a wrong "match" only skips
    a rewrite, but a wrong "no match" CREATES — so the one answer this function
    must never receive on incomplete evidence is the one a truncated listing
    produces.
    """
    run: Runner = _run if runner is None else runner
    match = find_open_issue(title=title, labels=labels, gh_bin=gh_bin, runner=run)
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir) / "issue-body.md"
        tmp.write_text(body, encoding="utf-8")
        if match is not None:
            number = str(match["number"])
            run([gh_bin, "issue", "edit", number, "--body-file", str(tmp)])
            return f"updated #{number}"
        run(
            [
                gh_bin,
                "issue",
                "create",
                "--title",
                title,
                "--body-file",
                str(tmp),
                "--label",
                ",".join(labels),
            ]
        )
        return "created"


def open_issue_body(
    *,
    title: str,
    labels: Sequence[str],
    gh_bin: str = "gh",
    runner: Runner | None = None,
) -> str | None:
    """The body of the open issue titled ``title``; None when none is open.

    For a detector that closes its issue only once the problems the issue
    names are gone, so it must read what the issue names first.
    """
    run: Runner = _run if runner is None else runner
    existing = open_issues_with_label(
        labels[0], gh_bin=gh_bin, runner=run, subject=repr(title)
    )
    match = next((i for i in existing if i.get("title") == title), None)
    return None if match is None else str(match.get("body") or "")


def close_issue_if_open(
    comment: str,
    *,
    title: str,
    labels: Sequence[str],
    gh_bin: str = "gh",
    runner: Runner | None = None,
) -> str:
    """Close the open issue titled ``title`` with ``comment``; a no-op when none is.

    The other half of :func:`file_or_update_issue`, for a detector whose green
    run means the condition is gone: an issue left open after that reads as a
    live problem nobody can find. Same complete dedup lookup, so a truncated
    listing raises rather than reporting "nothing open".
    """
    run: Runner = _run if runner is None else runner
    existing = open_issues_with_label(
        labels[0], gh_bin=gh_bin, runner=run, subject=repr(title)
    )
    match = next((i for i in existing if i.get("title") == title), None)
    if match is None:
        return "none open"
    number = str(match["number"])
    run([gh_bin, "issue", "close", number, "--comment", comment])
    return f"closed #{number}"
