#!/usr/bin/env bash
#
# Resolve the COMMIT RANGE that a commit-scanning CI gate should scan, from the
# event that triggered the workflow (issue #7469). Prints ``<base>..<head>`` on
# stdout; everything else goes to stderr, so the caller can do:
#
#     RANGE="$(bash .github/scripts/ci_commit_range.sh)"
#
# WHY THIS IS A SCRIPT AND NOT AN INLINE BLOCK
# --------------------------------------------
# Two jobs in ``ci.yaml`` (``attribution-check`` and ``proprietary-data-guard``)
# each carried a hand-copied copy of this computation, and BOTH copies read
# ``github.event.before`` / ``github.event.after`` for every non-pull_request
# event. Those are PUSH-event fields. On ``merge_group`` — and on ``schedule``
# and ``workflow_dispatch`` — they interpolate to the empty string, the
# all-zeros first-push fallback cannot match an empty string, and the range
# became the literal ``..``.
#
# Measured on merge_group run 32578147877, job 97043424951 (2026-08-22 14:15
# UTC), whose log reads, on three consecutive lines:
#
#     Scanning ..
#     fatal: ..: '..' is outside repository at '/home/runner/work/prism/prism'
#     All commits in .. have clean human attribution.
#
# — and the job reported success. The same three lines were measured on a
# ``schedule`` run (job 96984201940, 2026-08-22 05:09 UTC) and on a
# ``workflow_dispatch`` run (job 95807536602, 2026-08-18 17:37 UTC): three of
# the five events ``ci.yaml`` declares resolved no range at all.
#
# ``scripts/check_attribution.sh`` now refuses an unresolvable range; this
# script is the other half, and the two must ship together because the refusal
# alone would red every merge-queue run.
#
# ONE source for the computation so a fix cannot land in one copy and not the
# other: Docs: single-source-truth.
#
# WHAT EACH EVENT SUPPLIES — MEASURED, NOT INFERRED
# -------------------------------------------------
# ``merge_group`` carries its endpoints under ``github.event.merge_group``.
# Read off the ``audit-grep`` job of the merge_group run for the same queue
# candidate (run 32578147881, job 97043424513, 2026-08-22 14:15:46 UTC), which
# already passes these fields through and echoes them:
#
#     MERGE_GROUP_BASE: 382d6ef1a90a485534ff16b18ed13faae983a281
#     MERGE_GROUP_HEAD: e20bea7ff8ea70a80a68ab4568a7da7996ecf9fd
#
# In the same window the attribution job's log printed ``PR_HEAD_SHA:``,
# ``PUSH_BEFORE_SHA:`` and ``PUSH_AFTER_SHA:`` all empty. For that candidate
# ``git rev-list --count 382d6ef..e20bea7`` is 1: the single squash commit for
# the queued PR. Replayed over the 20 ``merge_group`` events the Actions API
# still held on 2026-08-22, ``base_sha..head_sha`` resolved to a non-empty
# range 20 times out of 20.
#
# ``schedule`` and ``workflow_dispatch`` carry no inbound delta. They get
# ``HEAD~1..HEAD`` — the tip commit of whatever was checked out — the same range
# ``nightly-full.yaml`` scans.
#
# FAIL LOUDLY
# -----------
# An event with no rule here, or an event whose endpoints come back empty, is an
# ERROR. It is never a ``..``, and it is never a silent skip: a range this
# script cannot resolve is an unknown, and a gate handed an unknown must not be
# able to report a clean result. Whether a resolved range is then allowed to be
# EMPTY is the consuming gate's decision, not this script's.
set -euo pipefail

ZERO_SHA=0000000000000000000000000000000000000000

fail() {
  echo "::error::ci_commit_range.sh: $1" >&2
  exit 1
}

# ``GITHUB_EVENT_NAME`` is set by the Actions runner itself; the call sites in
# ``ci.yaml`` also pass it explicitly so the dependency is visible where the
# script is invoked rather than only here.
EVENT_NAME="${GITHUB_EVENT_NAME:-}"

# ONLY the events a workflow in this repository actually declares get an arm.
# ``pull_request_target`` had one and no workflow declares it (#7469 review): a
# dead arm is untested by construction and contradicts the refusal doctrine
# below, which says an event nobody has decided about is an error. Adding it
# back is one arm plus one row in the test's payload table.
case "$EVENT_NAME" in
  pull_request)
    BASE="${PR_BASE_SHA:-}"
    HEAD="${PR_HEAD_SHA:-}"
    SOURCE="github.event.pull_request.base.sha .. github.event.pull_request.head.sha"
    ;;
  merge_group)
    BASE="${MERGE_GROUP_BASE_SHA:-}"
    HEAD="${MERGE_GROUP_HEAD_SHA:-}"
    SOURCE="github.event.merge_group.base_sha .. github.event.merge_group.head_sha"
    ;;
  push)
    BASE="${PUSH_BEFORE_SHA:-}"
    HEAD="${PUSH_AFTER_SHA:-}"
    SOURCE="github.event.before .. github.event.after"
    if [ "$BASE" = "$ZERO_SHA" ]; then
      # First push to a new ref: there is no previous tip to diff against.
      BASE="HEAD~1"
      HEAD="HEAD"
      SOURCE="first push to a new ref (github.event.before is all-zeros)"
    fi
    ;;
  schedule | workflow_dispatch)
    BASE="HEAD~1"
    HEAD="HEAD"
    SOURCE="no inbound delta on this event; the checked-out tip commit"
    ;;
  "")
    fail "GITHUB_EVENT_NAME is unset, so there is no event to resolve a range from. Set it (the Actions runner does) or pass the range to the gate directly."
    ;;
  *)
    fail "no range rule for event '$EVENT_NAME'. Add a case above rather than letting the range fall through to a default: an event that reached here is one nobody has decided what to scan for, and guessing is how #7469 happened."
    ;;
esac

if [ -z "$BASE" ] || [ -z "$HEAD" ]; then
  fail "event '$EVENT_NAME' left a range endpoint empty (base='$BASE', head='$HEAD', read from $SOURCE). The gate would scan nothing. Check that the workflow step passes the payload fields this event actually carries."
fi

echo "ci_commit_range.sh: event=$EVENT_NAME range=$BASE..$HEAD (from $SOURCE)" >&2
printf '%s..%s\n' "$BASE" "$HEAD"
