#!/usr/bin/env python3
"""Token usage per merged pull request, from local agent transcripts (#10039).

The #10000 study measured what a merged PR costs in model tokens. #10039 asks
for the same measurement to be repeatable, so that the window before the
token-efficiency work (#9980) can be compared with the window after it. This
script is that measurement, as code: re-run it over a later window and the two
outputs are comparable column for column. No model reads the transcripts.

Inputs:

* the Claude Code transcript directory of the session(s) that ran the work
  (``~/.claude/projects/<dir named after the checkout>``): every
  ``<session>/subagents/*.jsonl`` file is one dispatched agent, a top-level
  ``<session>.jsonl`` file whose first prompt opens with a v3 job's
  ``BRIEF (<kind>) — elastic/prism`` line is one too (``JOB_BRIEF``; a sister
  repository's job is in neither table), and every other top-level file is a
  coordinator session (#16302);
* merged pull requests from GitHub (``gh api graphql``), with their arm time,
  force-pushes and comments, and every PR opened around the window (fix-ups,
  reverts, open work), cached in a JSON file OUTSIDE the repository because
  it holds titles;
* a git clone (``--repo``), from which each merged PR's code, test and
  doc-and-comment lines are read off its merge commit, and in which a
  force-pushed head's own change is compared with the head before it.

Outputs (numbers, dates, PR numbers and fixed labels only, never transcript
text, titles or paths), written to ``--out``:

* ``prs.csv`` -- one row per PR created in the window, merged by its end, with
  at least one attributed agent;
* ``agents.csv`` -- one row per agent that started in the window, or started
  before its end and worked on a PR in ``prs.csv`` (an agent that started at
  or after the window's end is not counted, #10057);
* ``coordinator_days.csv`` -- top-level session tokens per UTC day, with the
  weighted tokens of the coordinator and of the VM supervisor in a column each;
* ``summary.csv`` -- coverage counts, then work per dollar (waste share,
  cost per natural unit, tokens per 100 added code lines, the quality
  guardrails), then the headline statistics, and tokens per hour last, as a
  pacing figure only (#10113).

Docs: token-usage defines every column and the
blind spots.

The method is the #10000 study's, kept so the baseline and the re-run agree:

* A request's usage is counted once: the transcript writes one record per
  content block of a response, each repeating the request's usage, and only
  the LAST carries the final ``output_tokens``. A request id two agent files
  both hold is counted in the first file in sorted path order (#10057).
* Tokens are also weighted by price into input-token equivalents: input 1,
  cache write 1.25 for a 5-minute write and 2 for a 1-hour write (each tier
  read from ``usage.cache_creation``), cache read 0.1, output 5 (#10113).
* Estimated dollars (``est_dollars``) come from ``contributing/data/token-usage/prices.json`` (per model,
  with its source, date and a verified flag); a model with no price costs 0 and
  is counted in ``unpriced_requests``.
* Carried context: each request's cache read plus write is split into the
  system prompt and tool definitions, the brief, file reads, search results
  (grep, rg), other tool results and the agent's own prior output (assistant
  text plus tool inputs; thinking is not measured), by the characters of the
  transcript messages before it (#10113).
* An agent is attributed to a PR by, in order: a PR number its brief names
  (``PR #N``, ``pull/N``); else the first ``#N`` in the brief's first 600
  characters that is a merged PR, or an issue exactly one merged PR's title
  cites; else the only PR URL the transcript shows.
* An agent's kind (review, fix, rebase, impl, other) is read off its brief;
  when the brief decides nothing, off the short description the coordinator
  gave the agent (its ``.meta.json``), which this script adds to the study.
* PR size excludes generated files (goldens, OpenAPI, generated types,
  inventories, ``*.recorded.json``, lockfiles).

Run (Python standard library plus the ``gh`` CLI; no Elasticsearch)::

    python3 scripts/token_baseline.py \\
        --transcripts ~/.claude/projects/<dir> \\
        --since 2026-10-03 --until 2026-10-23 \\
        --out contributing/data/token-usage/2026-10-03_2026-10-23

``--since`` and ``--until`` take a date or an ISO datetime (#10319). A date is a
whole UTC day, so ``--since 2026-10-03 --until 2026-10-23`` runs from midnight
starting the 3rd to midnight ending the 23rd. A datetime is taken as given (UTC
when it has no offset) and its end is excluded, so ``--since 2026-10-03T12:00
--until 2026-10-04T06:00`` and a window that starts at 06:00 share no record.
The coordinator's records are per UTC day: a window that starts or ends mid-day
counts the whole of each day it touches for them.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import inspect
import json
import math
import os
import re
import shlex
import shutil
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_verdict  # noqa: E402  (path set up just above)
from file_reads import is_unranged_read  # noqa: E402  (path set up just above)
from token_expiry import ExpiryStats, ExpiryTracker, summary_rows  # noqa: E402
from token_session_roles import (  # noqa: E402  (path set up just above)
    BRIEF_CHARS,
    JOB_ROLES,
    _message_text,
    coordinator_files,
    job_files,
    session_role,
)

REPO = "elastic/prism"
REPO_ROOT = Path(__file__).resolve().parent.parent
PRICES_PATH = REPO_ROOT / "contributing/data/token-usage/prices.json"

# Price weights as input-token equivalents, held as twentieths so the weighted
# sum is exact integer arithmetic and the CSV is byte-identical on every run.
# ``cache_creation_input_tokens`` is weighted as a 5-minute write (1.25x); the
# part of it written to the 1-hour tier (``cache_creation_1h_input_tokens``, a
# subset) is weighted at CACHE_WRITE_1H_TWENTIETHS (2x). The cache-read weight
# is one figure for every model, so a window compares with a window; the
# dollars use each model's own cache-read price, which differs for two models.
WEIGHT_TWENTIETHS = {
    "input_tokens": 20,
    "cache_creation_input_tokens": 25,
    "cache_read_input_tokens": 2,
    "output_tokens": 100,
}
CACHE_WRITE_1H_TWENTIETHS = 40
USAGE_KEYS = tuple(WEIGHT_TWENTIETHS)
ONE_HOUR_KEY = "cache_creation_1h_input_tokens"
# The columns written to a CSV: the four usage counts plus the 1-hour subset.
CSV_USAGE_KEYS = (*USAGE_KEYS, ONE_HOUR_KEY)

# Generated files carry no review cost. The OpenAPI and emit-inventory renders
# stay listed though untracked (#10455): past pull requests' diffs carry them.
GENERATED_PATH = re.compile(
    r"^(tests/data/goldens/|search-ui/src/generated/|packages/[^/]+/openapi\.json$"
    r"|packages/prism-engine/customization\.schema\.json$"
    r"|build/contract/authoritative-emit-inventory\.md$"
    r"|contributing/agent-hazard-gates\.md$"
    r"|\.github/scripts/[^/]*(inventory|run_set)[^/]*\.txt$"
    r"|uv\.lock$|search-ui/package-lock\.json$)|\.recorded\.json$"
)

BRIEF_ISSUE_CHARS = 600

PR_REFERENCE = re.compile(r"(?:PR|pull request|pull/|PR\s#)\s*#?(\d{4,5})")
HASH_NUMBER = re.compile(r"#(\d{4,5})")
# The repository this tool measures. Any other repository an agent pushed to
# or opened a PR on is a sibling, read from the transcripts (#10113).
PRISM_REPO = "elastic/prism"
PR_URL = re.compile(r"github\.com/elastic/prism/pull/(\d{4,5})")

KINDS = ("review", "fix", "rebase", "impl", "other")
MODEL_FAMILIES = ("opus", "sonnet", "haiku", "other")
# An agent that never got a model response has no family; "other" would claim
# an unknown model ran.
NO_MODEL = "none"
SYNTHETIC_MODEL = "<synthetic>"

# Looking back this far before the window lets a brief that names a PR merged
# just before it resolve to that PR (and be dropped) instead of falling through
# to a later number in the brief.
FETCH_LOOKBACK_DAYS = 14
# GitHub search returns at most 1000 results per query.
FETCH_CHUNK_DAYS = 7
SEARCH_RESULT_CAP = 1000
TOP_COMMANDS = 10


# --------------------------------------------------------------------------
# Transcript scanning (streamed: one line in memory at a time)
# --------------------------------------------------------------------------


@dataclass
class Usage:
    input_tokens: int = 0
    cache_creation_input_tokens: int = 0
    cache_read_input_tokens: int = 0
    output_tokens: int = 0
    # Part of cache_creation_input_tokens written to the 1-hour tier; the rest
    # is the 5-minute tier.
    cache_creation_1h_input_tokens: int = 0

    def add(self, other: Usage) -> None:
        for key in CSV_USAGE_KEYS:
            setattr(self, key, getattr(self, key) + getattr(other, key))

    @property
    def raw(self) -> int:
        return sum(getattr(self, key) for key in USAGE_KEYS)

    @property
    def weighted(self) -> int:
        twentieths = sum(getattr(self, k) * w for k, w in WEIGHT_TWENTIETHS.items())
        twentieths += self.cache_creation_1h_input_tokens * (
            CACHE_WRITE_1H_TWENTIETHS - WEIGHT_TWENTIETHS["cache_creation_input_tokens"]
        )
        return int((twentieths + 10) // 20)

    @classmethod
    def from_record(cls, usage: dict) -> Usage:
        counts = {key: int(usage.get(key) or 0) for key in USAGE_KEYS}
        tiers = usage.get("cache_creation")
        one_hour = 0
        if isinstance(tiers, dict):
            one_hour = int(tiers.get("ephemeral_1h_input_tokens") or 0)
        # A record with no tier split is a 5-minute write, the API default.
        counts[ONE_HOUR_KEY] = min(one_hour, counts["cache_creation_input_tokens"])
        return cls(**counts)


@dataclass
class Request:
    model: str
    first_timestamp: str
    usage: Usage
    # Characters of the transcript before this request: user text (the brief
    # first), then file reads, search results, other tool results and the
    # agent's own output.
    chars_before: tuple[int, int, int, int, int] = (0, 0, 0, 0, 0)
    results_before: int = 0
    # The reply's text (only its head is kept) and tool calls, for idle wakes.
    text: str = ""
    tool_calls: int = 0

    @property
    def idle(self) -> bool:
        """A short wait message with no tool call: a wake that did nothing."""
        return self.tool_calls == 0 and is_wait_message(self.text)


# The places carried context comes from. The transcript records neither the
# system prompt nor the tool definitions, so ``system_tools`` is the first
# request's carried context less an estimate of the brief (BRIEF_TOKENS_PER_CHAR).
# Thinking is not a class: transcripts store it empty, so it is not measured.
CONTEXT_CLASSES = (
    "system_tools",
    "brief",
    "file_read",
    "search",
    "other_tool",
    "own_output",
)
# Estimated tokens per character of the brief (a proxy: file 0.36, other 0.41
# and assistant text 0.29 were measured in the #10135 review).
BRIEF_TOKENS_PER_CHAR_PERCENT = 33
FILE_READERS = frozenset({"cat", "sed", "head", "tail"})
SEARCHERS = frozenset({"grep", "rg", "Grep"})
# A set of tool NAMES, not a command line. `git` is deliberately not the first
# element: a container that opens with it reads as an argv to the #8040 census,
# which then reports an enumeration this module never runs.
SUBCOMMAND_TOOLS = frozenset(
    {"docker", "gh", "git", "make", "npm", "npx", "pnpm", "pre-commit", "uv", "yarn"}
)
WRAPPERS = frozenset({"agent_run", "time", "env", "nohup", "command", "sudo", "exec"})
SETUP_COMMANDS = frozenset({"cd", "source", ".", "export", "set", "pushd", "unset"})
SAFE_NAME = re.compile(r"^[A-Za-z0-9_.+:-]+$")
SUBCOMMAND = re.compile(r"^[a-z][a-z-]*$")
ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
SEGMENT_SPLIT = re.compile(r"&&|\|\||;|\||\n")


def classify_command(tool: str, tool_input: dict) -> str:
    """A tool call named by its command and subcommand, never by its content.

    ``Read`` is ``Read``; a Bash line is the first real command of its first
    pipeline (setup like ``cd`` and wrappers like ``agent_run``, ``uv run`` and
    ``python -m`` stripped), plus a subcommand for the tools that have them
    (``git status``). Arguments, paths, messages and flags are never kept.
    """
    if tool != "Bash":
        return tool if SAFE_NAME.match(tool) else "other"
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if not isinstance(command, str):
        return "Bash"
    for segment in SEGMENT_SPLIT.split(command):
        try:
            tokens = shlex.split(segment, posix=True)
        except ValueError:
            tokens = segment.split()
        tokens = _strip_wrappers(tokens)
        if not tokens or tokens[0] in SETUP_COMMANDS:
            continue
        name = os.path.basename(tokens[0])
        if not SAFE_NAME.match(name):
            return "other"
        if name in SUBCOMMAND_TOOLS:
            for token in tokens[1:]:
                if token.startswith("-") or "/" in token or "=" in token:
                    continue
                if SUBCOMMAND.match(token):
                    return f"{name} {token}"
                break
        return name
    return "other"


def _strip_wrappers(tokens: list[str]) -> list[str]:
    while tokens:
        head = tokens[0]
        if ENV_ASSIGNMENT.match(head) or head in WRAPPERS:
            tokens = tokens[1:]
        elif (
            head == "timeout"
            and len(tokens) > 2
            or head == "uv"
            and tokens[1:2] == ["run"]
            or head.startswith("python")
            and tokens[1:2] == ["-m"]
            and len(tokens) > 2
        ):
            tokens = tokens[2:]
        else:
            break
    return tokens


def is_file_read(tool: str, key: str) -> bool:
    return tool == "Read" or (tool == "Bash" and key.split(" ")[0] in FILE_READERS)


def is_search(tool: str, key: str) -> bool:
    return tool == "Grep" or (tool == "Bash" and key.split(" ")[0] in SEARCHERS)


def result_class_index(tool: str, key: str) -> int:
    """Index into the character counts: 1 file read, 2 search, 3 other."""
    if is_file_read(tool, key):
        return 1
    return 2 if is_search(tool, key) else 3


def _chars(content: object) -> int:
    if isinstance(content, str):
        return len(content)
    if isinstance(content, list):
        return sum(
            len(block.get("text") or "") for block in content if isinstance(block, dict)
        )
    return 0


_MODEL_DATE = re.compile(r"-\d{8}$")


def normalise_model(model: str) -> str:
    """``claude-opus-5-5[1m]`` and ``claude-haiku-4-5-20251001`` are the priced ids."""
    return _MODEL_DATE.sub("", model.split("[", 1)[0])


def model_family(model: str) -> str:
    lowered = model.lower()
    for family in ("opus", "sonnet", "haiku"):
        if family in lowered:
            return family
    return "other"


def request_key(record: dict) -> str | None:
    """The API request an assistant record belongs to, or None for no request.

    One request is written as several records (one per content block), each
    repeating the usage, so everything that counts requests keys them here.
    A "<synthetic>" record is a turn no model answered; it carries zero usage
    and is not a model, so it must not count in the model mix.
    """
    message = record.get("message") or {}
    if not message.get("usage") or message.get("model") == SYNTHETIC_MODEL:
        return None
    return str(record.get("requestId") or message.get("id") or record.get("uuid") or "")


def _requests(
    lines: Iterable[str], track_context: bool = True
) -> tuple[dict[str, Request], dict]:
    """Fold assistant records into one Request per API request.

    Returns the requests plus facts the agent scan needs from the same pass.
    With ``track_context`` it also counts the characters each message adds to
    the context, by class, and records every tool result's size.
    """
    requests: dict[str, Request] = {}
    facts: dict = {
        "brief": None,
        "t0": None,
        "t1": None,
        "prs_seen": set(),
        "last_text": "",
        "push_times": [],
        "review_posted": False,
        "other_repos": set(),
        "created_prs": [],
        "expiry": ExpiryTracker(),
    }
    tracked: dict[str, str] = {}  # tool_use id -> TRACKED_CALLS action
    chars = [0, 0, 0, 0, 0]  # user, file read, search, other tool, own output
    calls: dict[str, tuple[str, str, bool]] = {}  # tool_use id -> (tool, key, unranged)
    results: list[
        tuple[str, int, int, bool]
    ] = []  # (key, chars, requests before, unranged)
    facts["results"] = results
    for line in lines:
        if "pull/" in line:
            facts["prs_seen"].update(int(n) for n in PR_URL.findall(line))
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        timestamp = record.get("timestamp")
        if timestamp:
            facts["t0"] = facts["t0"] or timestamp
            facts["t1"] = timestamp
        kind = record.get("type")
        message = record.get("message") or {}
        if kind == "user":
            content = message.get("content")
            if facts["brief"] is None:
                facts["brief"] = _message_text(content)
            if track_context:
                _add_user_chars(content, chars, calls, results, len(requests))
            if tracked and timestamp:
                _record_landed(content, tracked, timestamp, facts)
        if kind != "assistant":
            continue
        key = request_key(record)
        if key is None:
            continue
        usage = message["usage"]
        model = message.get("model") or ""
        previous = requests.get(key)
        text, tools = _reply_parts(message.get("content"))
        tracked.update(_tracked_calls(message.get("content")))
        facts["expiry"].add(key, timestamp, message)
        if text.strip():
            facts["last_text"] = text
        # Later records of the same request repeat its input counts and carry
        # the final output count, so the last one replaces the earlier ones.
        requests[key] = Request(
            model=model,
            first_timestamp=previous.first_timestamp if previous else (timestamp or ""),
            usage=Usage.from_record(usage),
            chars_before=previous.chars_before
            if previous
            else (chars[0], chars[1], chars[2], chars[3], chars[4]),
            results_before=previous.results_before if previous else len(results),
            text=((previous.text if previous else "") + text)[: IDLE_TEXT_CHARS + 1],
            tool_calls=(previous.tool_calls if previous else 0) + tools,
        )
        if track_context:
            chars[4] += _add_assistant_chars(message.get("content"), calls)
    return requests, facts


def _tracked_calls(content: object) -> dict[str, str]:
    """tool_use id -> action, for the pushes, PR creations and review posts."""
    if not isinstance(content, list):
        return {}
    calls: dict[str, str] = {}
    for b in content:
        if not (
            isinstance(b, dict)
            and b.get("type") == "tool_use"
            and isinstance(b.get("input"), dict)
        ):
            continue
        # A background launch's result is its task id, never the push's.
        if b["input"].get("run_in_background"):
            continue
        command = str(b["input"].get("command") or "")
        for action, pattern in TRACKED_CALLS:
            matches = list(pattern.finditer(command))
            if action == "push":
                matches = [m for m in matches if not DRY_RUN.search(m.group("args"))]
            if matches:
                calls[str(b.get("id"))] = action
                break
    return calls


def _record_landed(
    content: object, tracked: dict[str, str], timestamp: str, facts: dict
) -> None:
    """Record each tracked call in one user record whose result says it landed.

    A push counts toward the agent's prism PR when its result names this
    repository or none; one naming only another is that repository's work.
    """
    if not isinstance(content, list):
        return
    for b in content:
        if not (isinstance(b, dict) and b.get("type") == "tool_result"):
            continue
        action = tracked.get(str(b.get("tool_use_id")))
        text = _result_text(b.get("content"))
        if action is None or b.get("is_error") or CALL_FAILED.search(text):
            continue
        if action == "push" and NOT_PUSHED.search(text):
            continue
        if action == "review":
            facts["review_posted"] = True
            continue
        named = set((PUSH_TO if action == "push" else PR_CREATED).findall(text))
        facts["other_repos"].update(named - {PRISM_REPO})
        if action == "create":
            facts["created_prs"].extend(int(n) for n in PR_URL.findall(text))
        if action == "push" and (not named or PRISM_REPO in named):
            facts["push_times"].append(timestamp)


def _result_text(content: object) -> str:
    if isinstance(content, list):
        return "\n".join(
            str(b.get("text") or "") for b in content if isinstance(b, dict)
        )
    return str(content or "")


def _reply_parts(content: object) -> tuple[str, int]:
    """One record's text blocks joined, and its tool calls."""
    if not isinstance(content, list):
        return "", 0
    text = "".join(
        str(b.get("text") or "")
        for b in content
        if isinstance(b, dict) and b.get("type") == "text"
    )
    tools = sum(
        1 for b in content if isinstance(b, dict) and b.get("type") == "tool_use"
    )
    return text, tools


def _add_assistant_chars(
    content: object, calls: dict[str, tuple[str, str, bool]]
) -> int:
    """The agent's own output: its text and tool inputs. Thinking is not
    measured: the transcripts store it empty."""
    if not isinstance(content, list):
        return 0
    total = 0
    for block in content:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "text":
            total += len(block.get("text") or "")
        elif block.get("type") == "tool_use":
            tool_input = block.get("input")
            total += len(json.dumps(tool_input, sort_keys=True))
            name = str(block.get("name") or "")
            calls[str(block.get("id"))] = (
                name,
                classify_command(
                    name, tool_input if isinstance(tool_input, dict) else {}
                ),
                is_unranged_read(name, tool_input),
            )
    return total


def _add_user_chars(
    content: object,
    chars: list[int],
    calls: dict[str, tuple[str, str, bool]],
    results: list[tuple[str, int, int, bool]],
    requests_so_far: int,
) -> None:
    if isinstance(content, str):
        chars[0] += len(content)
        return
    if not isinstance(content, list):
        return
    for block in content:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "tool_result":
            size = _chars(block.get("content"))
            tool, key, whole = calls.get(
                str(block.get("tool_use_id")), ("", "other", False)
            )
            chars[result_class_index(tool, key)] += size
            results.append((key if tool else "other", size, requests_so_far, whole))
        else:
            chars[0] += len(block.get("text") or "")


@dataclass
class Agent:
    t0: str
    t1: str
    brief: str
    prs_seen: set[int]
    requests: int
    usage: Usage
    usage_by_family: dict[str, Usage]
    description: str = ""
    pr: int | None = None
    kind: str = "other"
    review_ordinal: int | None = None
    usage_by_model: dict[str, Usage] = field(default_factory=dict)
    requests_by_model: dict[str, int] = field(default_factory=dict)
    # Carried tokens (cache read plus write) by CONTEXT_CLASSES name.
    context: dict[str, int] = field(default_factory=dict)
    # Command key -> [results, characters, characters carried to later requests].
    commands: dict[str, list[int]] = field(default_factory=dict)
    agent_id: str = ""
    median_context: int = 0
    peak_context: int = 0
    idle_usage: Usage = field(default_factory=Usage)
    verdict: str = ""
    verdict_source: str = ""
    findings: int = 0
    mechanical_findings: int = 0
    # When each of the agent's own `git push` calls succeeded (#10180).
    push_times: list[str] = field(default_factory=list)
    review_posted: bool = False
    other_repos: set[str] = field(default_factory=set)
    # Result characters of file reads that named no lines (file_reads.py; #10539).
    read_chars_unranged: int = 0
    read_chars: int = 0
    # Each request's context (input + cache write + cache read), in order (#10136).
    contexts: tuple[int, ...] = ()
    # Prompt-cache expiries and over-cap foreground timeouts (token_expiry.py; #11945).
    expiry: ExpiryStats = field(default_factory=ExpiryStats)

    @property
    def model_family(self) -> str:
        """The family that spent the most weighted tokens (ties: listed order)."""
        if not self.usage_by_family:
            return NO_MODEL
        return max(
            MODEL_FAMILIES,
            key=lambda f: (
                self.usage_by_family.get(f, Usage()).weighted,
                -MODEL_FAMILIES.index(f),
            ),
        )


def split_carried_context(requests: Iterable[Request]) -> dict[str, int]:
    """Each request's cache read plus write, split by the transcript before it.

    The first request's whole context is the system prompt, the tool
    definitions and the brief. The brief's share of it is estimated from its
    characters (BRIEF_TOKENS_PER_CHAR_PERCENT); the rest is ``system_tools``,
    and the same amounts are held in those two classes for every later request.
    What a later request carries beyond that prefix is shared out by the
    characters of the file reads, search results, other tool results and the
    agent's own output (assistant text plus tool inputs) so far, a proxy because
    tokens per character differ by class. Thinking is not measured. Integer
    arithmetic, remainder to the agent's own output, so every carried token is
    counted once and the CSV is byte-stable.
    """
    totals = dict.fromkeys(CONTEXT_CLASSES, 0)
    prefix: int | None = None
    brief_tokens = 0
    for request in requests:
        carried = (
            request.usage.cache_creation_input_tokens
            + request.usage.cache_read_input_tokens
        )
        if prefix is None:
            prefix = carried
            brief_tokens = min(
                prefix, request.chars_before[0] * BRIEF_TOKENS_PER_CHAR_PERCENT // 100
            )
        in_prefix = min(prefix, carried)
        in_brief = min(brief_tokens, in_prefix)
        rest = carried - in_prefix
        _, file_chars, search_chars, other_chars, own_chars = request.chars_before
        measured = file_chars + search_chars + other_chars + own_chars
        totals["brief"] += in_brief
        totals["system_tools"] += in_prefix - in_brief
        if not measured:
            totals["system_tools"] += rest
            continue
        parts = {
            "file_read": rest * file_chars // measured,
            "search": rest * search_chars // measured,
            "other_tool": rest * other_chars // measured,
        }
        for name, part in parts.items():
            totals[name] += part
        totals["own_output"] += rest - sum(parts.values())
    return totals


def scan_agent(path: Path, claimed: set[str] | None = None) -> Agent | None:
    """One dispatched agent's totals, or None when it never received a brief."""
    with path.open(encoding="utf-8", errors="replace") as handle:
        requests, facts = _requests(handle)
    if facts["brief"] is None:
        return None
    order = list(requests)  # every request id this file holds, in order
    dropped: set[str] = set()
    if claimed is not None:
        # A request id an earlier file holds is that file's request (#10057).
        dropped = {k for k in requests if k in claimed}
        requests = {k: r for k, r in requests.items() if k not in dropped}
        claimed.update(k for k in requests if k)
        if dropped and not requests:
            return None  # every request is another file's: no agent row
    total = Usage()
    by_family: dict[str, Usage] = defaultdict(Usage)
    by_model: dict[str, Usage] = defaultdict(Usage)
    requests_by_model: Counter[str] = Counter()
    for request in requests.values():
        total.add(request.usage)
        by_family[model_family(request.model)].add(request.usage)
        by_model[normalise_model(request.model)].add(request.usage)
        requests_by_model[normalise_model(request.model)] += 1
    contexts = [
        r.usage.input_tokens
        + r.usage.cache_creation_input_tokens
        + r.usage.cache_read_input_tokens
        for r in requests.values()
    ]
    idle = Usage()
    # The final request is the agent's report, however short: not a wake.
    for request in list(requests.values())[:-1]:
        if request.idle:
            idle.add(request.usage)
    # The verdict and finding counts are read off the last reply; no text is kept.
    verdict = parse_verdict(facts["last_text"]) if facts["last_text"] else None
    findings, mechanical = parse_findings(facts["last_text"])
    commands: dict[str, list[int]] = {}
    kept_before = [0]
    for rid in order:
        kept_before.append(kept_before[-1] + (rid not in dropped))
    unranged = read_chars = 0
    for key, size, before, whole in facts["results"]:
        held = bool(before and order[before - 1] in dropped)
        if whole and not held:
            unranged += size
        if (key == "Read" or key.split(" ")[0] in FILE_READERS) and not held:
            read_chars += size
        if held:
            continue
        entry = commands.setdefault(key, [0, 0, 0])
        entry[0] += 1
        entry[1] += size
        entry[2] += size * (len(requests) - kept_before[before])
    return Agent(
        t0=facts["t0"] or "",
        t1=facts["t1"] or "",
        brief=facts["brief"][:BRIEF_CHARS],
        prs_seen=facts["prs_seen"],
        requests=len(requests),
        usage=total,
        usage_by_family=dict(by_family),
        description=_description(path),
        usage_by_model=dict(by_model),
        requests_by_model=dict(requests_by_model),
        context=split_carried_context(requests.values()),
        commands=commands,
        agent_id=path.stem,
        median_context=statistics.median_low(contexts) if contexts else 0,
        peak_context=max(contexts, default=0),
        idle_usage=idle,
        verdict=verdict[0] if verdict else "",
        verdict_source=verdict[1] if verdict else "",
        findings=findings,
        mechanical_findings=mechanical,
        push_times=facts["push_times"],
        review_posted=facts["review_posted"],
        other_repos=facts["other_repos"],
        read_chars_unranged=unranged,
        read_chars=read_chars,
        contexts=tuple(contexts),
        expiry=facts["expiry"].stats(),
    )


def scan_agents(paths: Iterable[Path]) -> list[Agent]:
    """Every agent's totals, a request id held by several files counted in the
    first file in ``paths`` order that holds it (#10057)."""
    claimed: set[str] = set()
    scanned = (scan_agent(path, claimed) for path in paths)
    return [a for a in scanned if a is not None]


def _description(transcript: Path) -> str:
    meta = transcript.with_suffix(".meta.json")
    try:
        return str(
            json.loads(meta.read_text(encoding="utf-8")).get("description") or ""
        )
    except (OSError, json.JSONDecodeError):
        return ""


def scan_coordinator(
    path: Path, idle: dict[str, Usage] | None = None
) -> dict[str, tuple[int, Usage]]:
    """Per UTC day: request count and usage of one coordinator session.

    With ``idle``, also adds each day's idle-wake usage to it.
    """
    with path.open(encoding="utf-8", errors="replace") as handle:
        requests, _ = _requests(handle, track_context=False)
    days: dict[str, tuple[int, Usage]] = {}
    for request in requests.values():
        day = request.first_timestamp[:10]
        count, usage = days.get(day, (0, Usage()))
        usage.add(request.usage)
        if idle is not None and request.idle:
            idle.setdefault(day, Usage()).add(request.usage)
        days[day] = (count + 1, usage)
    return days


def agent_files(transcripts: Path) -> list[Path]:
    return sorted(transcripts.glob("*/subagents/*.jsonl"))


# --------------------------------------------------------------------------
# Attribution and classification
# --------------------------------------------------------------------------


REVIEW_BRIEF = re.compile(
    r"adversarial(ly)? review|re-review|delta review|review (round|pass|of)"
    r"|you are (the|an?) (independent )?review|review pr|review #|^review|reviewer"
)
FIX_BRIEF = re.compile(
    r"fix rounds?|fix-round|address(ing)? the review|round \d+ fix|apply the review"
    r"|\bfixing pr\b|land the fixes|\bfix on pr\b|\bfix (the )?[\w -]{0,30}?findings\b"
    r"|\bfix (the )?[\w-]+ red\b"
)
# A read-only measurement or a benchmark has no PR to serve, so it is never
# judged as review or impl work, whatever its brief names later (#10199).
MEASUREMENT_BRIEF = re.compile(
    r"read-only measurement|measurement stacks?|run an? benchmark|benchmark (of|harness)"
)


def classify_kind(brief: str, description: str = "") -> str:
    kind = _kind_of(brief)
    if kind == "other" and description and not _is_measurement(brief):
        # Many briefs open with "Read <file> first", so the task is only in
        # the coordinator's label; the study classified those as "other".
        kind = _kind_of(description)
    return kind


def _is_measurement(text: str) -> bool:
    return bool(MEASUREMENT_BRIEF.search(text[:150].lower()))


#: The header ``scripts/make_brief.py`` writes: ``BRIEF (<kind>) — <repo> ...: <title>``.
BRIEF_HEADER = re.compile(r"\s*brief \((\w+)\)[^\n]*\n?")


def _kind_of(text: str) -> str:
    # A generated brief names its kind, and its first line carries the PR
    # title, which says nothing about the task. Read the marker, and for a kind
    # with no token-baseline kind of its own classify from the task lines.
    header = BRIEF_HEADER.match(text.lower())
    if header:
        if header.group(1) in ("impl", "review", "fix"):
            return header.group(1)
        text = text[header.end() :]
    head = text[:400].lower()
    if re.match(r"\W*(task:\s*)?rebase", head):
        return "rebase"
    # Whichever of measurement, review and fix the brief names first is its
    # task: a fix round names the review it answers, a review names the fix
    # round it reads, and a review of a benchmark PR is still a review.
    measurement = MEASUREMENT_BRIEF.search(head[:150])
    review, fix = REVIEW_BRIEF.search(head), FIX_BRIEF.search(head)
    named = sorted(
        (match.start(), kind)
        for match, kind in ((measurement, "other"), (review, "review"), (fix, "fix"))
        if match
    )
    if named:
        return named[0][1]
    if re.search(r"rebase", head[:150]):
        return "rebase"
    if re.search(r"implement|build|issue #|closes #|work issue|you are .*agent", head):
        return "impl"
    return "other"


def classifier_version() -> str:
    """A stamp of the code that types an agent by its brief (#10039).

    It is a hash of the typing rules, so a changed rule changes the stamp
    without anyone remembering to bump a number. ``token_compare.py`` refuses
    two windows whose stamps differ: their kinds, and so their rounds and fix
    counts, were typed by different rules.
    """
    parts = [inspect.getsource(fn) for fn in (classify_kind, _is_measurement, _kind_of)]
    parts += [
        pattern.pattern
        for pattern in (REVIEW_BRIEF, FIX_BRIEF, MEASUREMENT_BRIEF, BRIEF_HEADER)
    ]
    parts.append(",".join(KINDS))
    return hashlib.sha256("\x00".join(parts).encode("utf-8")).hexdigest()[:12]


def review_rounds[T](
    members: Iterable[T], key: Callable[[T], tuple[str, str]]
) -> list[T]:
    """One PR's review agents in the order they started: the first is round 1.

    ``key`` gives a member's kind (``classify_kind``) and first timestamp. The
    study and ``token_ledger.py`` both number rounds here (#10398).
    """
    return sorted(
        (m for m in members if key(m)[0] == "review"), key=lambda m: key(m)[1]
    )


def issue_to_prs(prs: dict[int, dict]) -> dict[int, set[int]]:
    """Every ``#N`` a PR title cites, other than the PR itself, maps to it."""
    mapping: dict[int, set[int]] = defaultdict(set)
    for number, pr in prs.items():
        for cited in HASH_NUMBER.findall(pr["title"]):
            if int(cited) != number:
                mapping[int(cited)].add(number)
    return mapping


def attribute(
    brief: str,
    prs_seen: set[int],
    prs: dict[int, dict],
    issue_map: dict[int, set[int]],
) -> int | None:
    named = [int(cited) for cited in PR_REFERENCE.findall(brief)]
    for number in named:
        if number in prs:
            return number
    if named:
        # The brief says which PR the agent served and that PR is not a row
        # (open, closed, or outside the window). A merged #N cited later in
        # the brief is context, so crediting it would inflate another PR (#10039).
        return None
    for cited in HASH_NUMBER.findall(brief[:BRIEF_ISSUE_CHARS]):
        number = int(cited)
        if number in prs:
            return number
        # An issue several PRs cite says nothing about which one this agent
        # served, so only an unambiguous issue attributes.
        if len(issue_map.get(number, ())) == 1:
            return next(iter(issue_map[number]))
    seen = {n for n in prs_seen if n in prs}
    if len(seen) == 1:
        return next(iter(seen))
    return None


def non_generated_size(pr: dict) -> tuple[int, int]:
    """(lines changed outside generated files, lines changed in them)."""
    total = generated = 0
    for changed in pr["files"]:
        lines = changed["additions"] + changed["deletions"]
        total += lines
        if GENERATED_PATH.search(changed["path"]):
            generated += lines
    return total - generated, generated


# --------------------------------------------------------------------------
# Work per dollar (#10113): line split, verdicts, rework after arming, waste
# --------------------------------------------------------------------------

# A cache written before the quality columns has none of the fields they read,
# and a missing field would read as a clean PR, so such a cache is refused.
CACHE_SCHEMA = 3
VERDICTS = ("ARM", "FIX")
PUSH_LABELS = ("rebase", "fix", "unknown")
WASTE_BUCKETS = ("abandoned", "superseded", "rebase_or_regenerate", "mechanical_fix")
WASTE_EXPLAIN_FIELDS = ["agent_id", "kind", "pr", "weighted_tokens", "bucket", "reason"]
SPLIT_KEYS = (
    "code_added",
    "code_deleted",
    "test_added",
    "test_deleted",
    "doc_added",
    "doc_deleted",
)
# A PR body or a citing PR's body is read this far, as the #10113 study did.
BODY_CHARS = 1500
FIXUP_HOURS = 48
# An agent whose last record is this close to the newest record in the
# transcripts may still be working, so it is never called abandoned.
PENDING_HOURS = 12
# The eventual states of a cited PR that mean an agent's work may have landed.
SERVED_STATES = frozenset({"OPEN", "MERGED"})
IDLE_TEXT_CHARS = 300

DOC_PATH = re.compile(r"(^|/)docs/|\.(md|mdx|rst|adoc|txt)$")
TEST_PATH = re.compile(
    r"(^|/)(tests?|__tests__|e2e)/|(^|/)test_[^/]*\.py$|_test\.py$"
    r"|\.(test|spec)\.[cm]?[jt]sx?$|(^|/)conftest\.py$"
)
HASH_COMMENT_SUFFIXES = frozenset(
    {".sh", ".bash", ".zsh", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".conf"}
    | {".rb", ".r", ".mk"}
)
HASH_COMMENT_NAMES = frozenset(
    {"Makefile", ".gitignore", ".dockerignore", ".gitattributes", ".env.example"}
    | {"CODEOWNERS"}
)
SLASH_COMMENT_SUFFIXES = frozenset(
    {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".css", ".scss"}
    | {".less", ".java", ".go", ".rs", ".c", ".h", ".cc", ".cpp", ".kt", ".swift"}
    | {".jsonc", ".json5"}
)
MARKUP_COMMENT_SUFFIXES = frozenset({".html", ".htm", ".xml", ".svg", ".vue"})
DOCSTRING_START = re.compile(r"[rRbBuUfF]{0,2}(\"\"\"|''')")
HUNK = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")

# Review verdicts. ``review_verdict.parse``, the one grammar (#12857), is read
# first; reports written before that format fall back to the
# study's vocabulary, case-sensitive, FIX words checked before ARM words. The
# prose forms, any case, are the ones real reviews used (#10180 r2): a FIX
# form anywhere in the text after "verdict" or in the first lines, an ARM form
# only after "verdict", except a first-person approval.
VERDICT_PHRASE = re.compile(r"verdict\W{0,6}([^\n]{0,60})", re.IGNORECASE)
FIX_WORDS = re.compile(
    r"\b(FIX(?: ROUND)?|CHANGES REQUESTED|DO NOT MERGE|MERGE WITH FIXES"
    r"|REDUCE-TO-REFUSE|BLOCK(?:ED)?|NOT READY)\b"
)
ARM_WORDS = re.compile(r"\b(ARM|APPROVED?|MERGE|LGTM|READY TO MERGE)\b")
FIX_PROSE = re.compile(
    r"\bfix(?:es)?(?: round)? (?:is |are )?needed\b"
    r"|\bmerge (?:with|after) (?:[\w-]+ ){0,3}fix(?:es)?\b"
    r"|\bchanges requested\b|\brequest(?:ing)? changes\b|\bneeds? changes\b"
    r"|\b(?:do not|don't|should not) merge\b",
    re.IGNORECASE,
)
ARM_PROSE = re.compile(
    r"(?<!n't )(?<!not )\b(?:approved?|lgtm|ready to merge|can merge|merge)\b",
    re.IGNORECASE,
)
FIRST_PERSON_APPROVAL = re.compile(r"\bI(?:'ve| have)? approved\b", re.IGNORECASE)
REVIEW_COMMENT = re.compile(r"review|verdict", re.IGNORECASE)
# A finding is an F-numbered bold lead (#10107): ``- **F1** ...``,
# ``- **F2 (mechanical):** ...`` or ``**F3 (judgment):** ...``. A numbered list
# is not one: reviews number their scope checks too.
FINDING_LINE = re.compile(r"^\s{0,3}(?:[-*]\s+)?\*\*F\d+\b.*$", re.M)
MECHANICAL = re.compile(r"\bmechanical\b", re.IGNORECASE)
JUDGMENT = re.compile(r"\bjudge?ment\b", re.IGNORECASE)
CLAIMS = re.compile(r"\b(\d[\d,]*)\s+claims?\b", re.IGNORECASE)
SI_TITLE = re.compile(r"\bSI\b|\bimplement(?:or|er)s?\b|\bintegrators?\b")
FIXUP_TITLE = re.compile(r"^(fix|revert)\b", re.IGNORECASE)
REVERT_TITLE = re.compile(r"^revert\b", re.IGNORECASE)
# GitHub's revert body names the PR it reverts; failing that, the ``(#N)``
# closing the quoted title. A number the quoted title merely cites is not it.
REVERTS_LINE = re.compile(r"^Reverts (?:elastic/prism)?#(\d+)\b", re.M)
REVERTED_TITLE_TAIL = re.compile(r"\(#(\d+)\)\W*$")
# A command the agent ran, as a command word: at the start of the command or
# after a separator, behind env assignments and the wrappers briefs use. A
# `grep "git push"` names git inside an argument, so it is not one.
COMMAND_WORD = (
    r"(?:^|[;&|({]|\b(?:then|do)\b)\s*"
    r"(?:(?:agent_run|command|env|nohup)\s+|timeout\s+\S+\s+|\w+=\S*\s+)*"
)
GIT_PUSH = re.compile(
    COMMAND_WORD + r"git\b(?:\s+(?:-[Cc]\s+\S+|-\S+))*\s+push\b(?P<args>[^;&|\n]*)",
    re.M,
)
DRY_RUN = re.compile(r"(?:^|\s)(?:--dry-run|-n)\b")
GH_PR_CREATE = re.compile(COMMAND_WORD + r"gh\s+pr\s+create\b", re.M)
GH_REVIEW_POST = re.compile(COMMAND_WORD + r"gh\s+pr\s+(?:comment|review)\b", re.M)
TRACKED_CALLS = (
    ("push", GIT_PUSH),
    ("create", GH_PR_CREATE),
    ("review", GH_REVIEW_POST),
)
# Result text of a call that did not land, or of a push that moved nothing.
CALL_FAILED = re.compile(
    r"\[rejected\]|\[remote rejected\]|^(?:fatal|error|failed)\b|^GraphQL:", re.M
)
NOT_PUSHED = re.compile(
    r"Everything up-to-date|running in background with ID|moved to the background"
)
# The repository a push result or a created PR's URL names.
PUSH_TO = re.compile(
    r"^To (?:https://github\.com/|(?:ssh://)?git@github\.com[:/]|github\.com:)"
    r"([\w.-]+/[\w.-]+?)(?:\.git)?/?\s*$",
    re.M,
)
PR_CREATED = re.compile(r"github\.com/([\w.-]+/[\w.-]+)/pull/\d+")
# A regenerate task opens its brief with the instruction; a brief whose
# subject merely regenerates something (a hook, a code map) is not one.
REGENERATE = re.compile(r"\W*(?:task:\s*)?regenerat")
WAIT_MESSAGE = re.compile(
    r"\b(wait(?:ing)?|standing by|still (?:running|pending|in progress)"
    r"|no (?:change|update)s?|nothing new)\b"
    r"|^\s*(?:ok(?:ay)?|noted|ack(?:nowledged)?)\W*$",
    re.IGNORECASE,
)
GitRunner = Callable[[list[str], bytes], bytes]


def path_category(path: str) -> str:
    """``generated``, ``test``, ``doc`` or ``code``, by path alone."""
    if GENERATED_PATH.search(path):
        return "generated"
    if TEST_PATH.search(path):
        return "test"
    if DOC_PATH.search(path):
        return "doc"
    return "code"


def _split_lines(text: str) -> list[str]:
    # git numbers lines by "\n" only; str.splitlines also splits on \x0c and
    # U+2028, which would shift every line number after one.
    lines = text.split("\n")
    return lines[:-1] if lines and lines[-1] == "" else lines


def classify_file_lines(path: str, text: str) -> list[str]:
    """Per line of a whole file: ``blank``, ``comment`` or ``code``.

    Line-based and deliberately simple: Python ``#`` lines and docstrings (a
    triple-quoted string that opens a line); ``//`` and ``/* */`` for the C
    family, a block counted only when it opens a line, so ``'src/**/*.ts'`` is
    code; ``<!-- -->`` for markup; ``#`` (not ``#!``) for shell, YAML, TOML and
    the like. Every other file has no comments. A trailing comment is code.
    """
    lines = _split_lines(text)
    name = path.rsplit("/", 1)[-1]
    suffix = os.path.splitext(name)[1].lower()
    if suffix in (".py", ".pyi"):
        return _python_lines(lines)
    if suffix in SLASH_COMMENT_SUFFIXES:
        return _block_lines(lines, ("//",), "/*", "*/")
    if suffix in MARKUP_COMMENT_SUFFIXES:
        return _block_lines(lines, (), "<!--", "-->")
    if (
        suffix in HASH_COMMENT_SUFFIXES
        or name in HASH_COMMENT_NAMES
        or name.startswith("Dockerfile")
    ):
        return [
            "blank"
            if not line.strip()
            else "comment"
            if line.strip().startswith("#") and not line.strip().startswith("#!")
            else "code"
            for line in lines
        ]
    return ["blank" if not line.strip() else "code" for line in lines]


def _python_lines(lines: list[str]) -> list[str]:
    out = []
    open_delim = ""
    docstring = False
    for line in lines:
        stripped = line.strip()
        if open_delim:
            out.append("blank" if not stripped else "comment" if docstring else "code")
            if line.count(open_delim) % 2 == 1:
                open_delim = ""
            continue
        if not stripped:
            out.append("blank")
            continue
        if stripped.startswith("#"):
            out.append("comment")
            continue
        start = DOCSTRING_START.match(stripped)
        if start:
            out.append("comment")
            if stripped[start.end() :].count(start.group(1)) % 2 == 0:
                open_delim, docstring = start.group(1), True
            continue
        out.append("code")
        for delim in ('"""', "'''"):
            if line.count(delim) % 2 == 1:
                open_delim, docstring = delim, False
                break
    return out


def _block_lines(
    lines: list[str], line_markers: tuple[str, ...], opener: str, closer: str
) -> list[str]:
    out = []
    inside = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            out.append("blank")
            continue
        if inside:
            out.append("comment")
            inside = closer not in stripped
            continue
        if line_markers and stripped.startswith(line_markers):
            out.append("comment")
            continue
        body = stripped[1:] if stripped.startswith("{" + opener) else stripped
        if body.startswith(opener):
            out.append("comment")
            inside = closer not in body[len(opener) :]
            continue
        out.append("code")
    return out


def git_runner(repo: Path) -> GitRunner:  # pragma: no cover - I/O
    git = shutil.which("git")
    if git is None:
        raise SystemExit("git is not on PATH; it reads each merged PR's diff")

    def run(args: list[str], stdin: bytes) -> bytes:
        return subprocess.run(  # noqa: S603  # git comes from shutil.which; args are commit ids, refs and repository paths
            [git, "-C", str(repo), *args], input=stdin, capture_output=True, check=True
        ).stdout

    return run


@dataclass
class _FileDiff:
    path: str = ""
    old_path: str = ""
    added: list[tuple[int, str]] = field(default_factory=list)
    deleted: list[tuple[int, str]] = field(default_factory=list)


DIFF_ARGS = ("-c", "core.quotePath=false", "diff", "-U0", "--no-color")
# Rename detection on, as GitHub counts it: without it a renamed file is a
# whole-file delete plus a whole-file add (#10113, measured on #9999).
DIFF_FLAGS = ("--no-ext-diff", "--find-renames")


def _parse_diff(text: str) -> list[_FileDiff]:
    files: list[_FileDiff] = []
    current: _FileDiff | None = None
    header = False
    old = new = 0
    for line in text.split("\n"):
        if line.startswith("diff --git "):
            current = _FileDiff()
            files.append(current)
            header = True
            continue
        if current is None:
            continue
        if header and not line.startswith("@@"):
            if line.startswith("--- "):
                current.old_path = line[6:] if line.startswith("--- a/") else ""
            elif line.startswith("+++ "):
                current.path = (
                    line[6:] if line.startswith("+++ b/") else current.old_path
                )
            continue
        hunk = HUNK.match(line)
        if hunk:
            old, new = int(hunk.group(1)), int(hunk.group(2))
            header = False
        elif line.startswith("-"):
            current.deleted.append((old, line[1:]))
            old += 1
        elif line.startswith("+"):
            current.added.append((new, line[1:]))
            new += 1
    return files


def _cat_files(git: GitRunner, specs: list[str]) -> dict[str, str]:
    """``<rev>:<path>`` -> the blob's text, for the specs git has."""
    if not specs:
        return {}
    out = git(["cat-file", "--batch"], "".join(f"{s}\n" for s in specs).encode())
    blobs: dict[str, str] = {}
    pos = 0
    for spec in specs:
        end = out.index(b"\n", pos)
        header = out[pos:end]
        pos = end + 1
        if header.endswith((b" missing", b" ambiguous")):
            continue
        _, kind, size = header.rsplit(b" ", 2)
        if kind == b"blob":
            blobs[spec] = out[pos : pos + int(size)].decode("utf-8", "replace")
        pos += int(size) + 1
    return blobs


def line_split(merge_oid: str, git: GitRunner) -> dict[str, int] | None:
    """Added and deleted lines of a merged PR by class, or None without its commit.

    The diff is the merge commit against its first parent (a squash merge is
    the PR's whole change). Generated files are left out and blank lines count
    nowhere. A doc file's lines are doc lines. In a test or code file a comment
    line is a doc line and any other line a test or code line; whether a line
    is a comment is read off the WHOLE file before or after the change, so a
    line edited inside an unchanged docstring is still prose.
    """
    try:
        diff = git([*DIFF_ARGS, *DIFF_FLAGS, f"{merge_oid}^1", merge_oid], b"")
    except subprocess.CalledProcessError:
        return None
    files = [
        f for f in _parse_diff(diff.decode("utf-8", "replace")) if f.path or f.old_path
    ]
    specs = []
    for f in files:
        if path_category(f.path or f.old_path) in ("code", "test"):
            if f.deleted:
                specs.append(f"{merge_oid}^1:{f.old_path}")
            if f.added:
                specs.append(f"{merge_oid}:{f.path}")
    blobs = _cat_files(git, specs)
    totals = dict.fromkeys(SPLIT_KEYS, 0)
    for f in files:
        path = f.path or f.old_path
        category = path_category(path)
        if category == "generated":
            continue
        for side, entries, spec in (
            ("deleted", f.deleted, f"{merge_oid}^1:{f.old_path}"),
            ("added", f.added, f"{merge_oid}:{f.path}"),
        ):
            classes = (
                classify_file_lines(path, blobs[spec])
                if category != "doc" and spec in blobs
                else []
            )
            for number, line in entries:
                if not line.strip():
                    continue
                if category == "doc":
                    bucket = "doc"
                else:
                    cls = (
                        classes[number - 1]
                        if number - 1 < len(classes)
                        else classify_file_lines(path, line)[0]
                    )
                    bucket = "doc" if cls == "comment" else category
                totals[f"{bucket}_{side}"] += 1
    return totals


def push_label(
    before: str, after: str, git: GitRunner, base_ref: str = "origin/main"
) -> str:
    """``rebase`` when a force-push left the PR's own changes as they were.

    Each head's own change is its diff against its merge base with
    ``base_ref``, compared by its +/- lines only: hunk positions and context
    move when the base moves, which is exactly what a rebase does, so git's
    patch-id (which hashes context) would call a clean rebase a fix.
    ``unknown`` when git has neither commit.
    """
    try:
        own = [_own_change(oid, git, base_ref) for oid in (before, after)]
    except subprocess.CalledProcessError:
        return "unknown"
    return "rebase" if own[0] == own[1] else "fix"


def _own_change(oid: str, git: GitRunner, base_ref: str) -> bytes:
    base = git(["merge-base", base_ref, oid], b"").strip().decode()
    diff = git([*DIFF_ARGS, *DIFF_FLAGS, base, oid], b"")
    return b"\n".join(
        line for line in diff.split(b"\n") if not line.startswith((b"@@", b"index "))
    )


def ensure_commits(git: GitRunner, oids: Iterable[str]) -> None:  # pragma: no cover
    """Fetch the commits git lacks (force-pushed-away heads), by id.

    A fetch by id writes objects and FETCH_HEAD only, never a branch or the
    working tree. A commit GitHub no longer serves stays missing and its push
    is labelled ``unknown``.
    """
    wanted = sorted({oid for oid in oids if oid})
    if not wanted:
        return
    check = git(
        ["cat-file", "--batch-check"], "".join(f"{o}\n" for o in wanted).encode()
    )
    missing = [
        line.split(b" ", 1)[0].decode()
        for line in check.splitlines()
        if line.endswith(b" missing")
    ]
    for start in range(0, len(missing), 50):
        try:
            git(
                [
                    "fetch",
                    "--quiet",
                    "--no-tags",
                    "origin",
                    *missing[start : start + 50],
                ],
                b"",
            )
        except subprocess.CalledProcessError:
            continue


def enrich_with_git(
    prs: list[dict], numbers: set[int], git: GitRunner, base_ref: str
) -> None:  # pragma: no cover - I/O, each step tested on its own
    """Add the line split and the post-arm push labels to the window's PRs."""
    window = [pr for pr in prs if pr["number"] in numbers]
    ensure_commits(
        git,
        [pr.get("mergeOid", "") for pr in window]
        + [
            oid
            for pr in window
            for push in pr.get("forcePushes", [])
            for oid in (push.get("before"), push.get("after"))
            if oid
        ],
    )
    for pr in window:
        pr["split"] = line_split(pr["mergeOid"], git) if pr.get("mergeOid") else None
        armed = pr.get("armedAt")
        for push in pr.get("forcePushes", []):
            if armed and _ts(push["at"]) > _ts(armed):
                push["label"] = (
                    push_label(push["before"], push["after"], git, base_ref)
                    if push.get("before") and push.get("after")
                    else "unknown"
                )


def parse_verdict(text: str) -> tuple[str, str] | None:
    """(``ARM`` or ``FIX``, ``line`` or ``regex``), or None when none is found."""
    lines = text.strip().split("\n")
    verdict = review_verdict.parse(text)
    if verdict is not None and verdict.kind is not None:
        return ("ARM" if verdict.kind == "ARM" else "FIX", "line")
    phrase = VERDICT_PHRASE.search(text)
    candidates = [(phrase.group(1), ARM_PROSE)] if phrase else []
    candidates += [(line, FIRST_PERSON_APPROVAL) for line in lines[:3]]
    for candidate, arm_prose in candidates:
        if FIX_WORDS.search(candidate) or FIX_PROSE.search(candidate):
            return ("FIX", "regex")
        if ARM_WORDS.search(candidate) or arm_prose.search(candidate):
            return ("ARM", "regex")
    return None


def parse_findings(text: str) -> tuple[int, int]:
    """(findings, findings tagged ``mechanical`` and not ``judgment``).

    A finding is a numbered line or a ``- **F1**`` bullet, the study's crude
    count.
    """
    findings = FINDING_LINE.findall(text)
    mechanical = sum(
        1 for line in findings if MECHANICAL.search(line) and not JUDGMENT.search(line)
    )
    return len(findings), mechanical


def reverted_number(title: str, body: str) -> int | None:
    """The PR a revert PR reverts: its ``Reverts elastic/prism#N`` line, else
    the ``(#N)`` closing its quoted title, else None."""
    line = REVERTS_LINE.search(body)
    if line:
        return int(line.group(1))
    tail = REVERTED_TITLE_TAIL.search(title)
    return int(tail.group(1)) if tail else None


def cited_numbers(agent: Agent) -> set[int]:
    """The PR and issue numbers an agent's brief and transcript cite."""
    return (
        {int(n) for n in PR_REFERENCE.findall(agent.brief)}
        | {int(n) for n in HASH_NUMBER.findall(agent.brief[:BRIEF_ISSUE_CHARS])}
        | set(agent.prs_seen)
    )


def parse_claims(body: str) -> int | None:
    """The ``N claims`` an SI audit's PR body states, or None."""
    found = CLAIMS.search(body)
    return int(found.group(1).replace(",", "")) if found else None


def is_wait_message(text: str) -> bool:
    stripped = text.strip()
    return 0 < len(stripped) <= IDLE_TEXT_CHARS and bool(WAIT_MESSAGE.search(stripped))


def _ts(value: str) -> dt.datetime:
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


# --------------------------------------------------------------------------
# The window (#10319)
# --------------------------------------------------------------------------

ONE_DAY = dt.timedelta(days=1)


def _as_utc(moment: dt.datetime) -> dt.datetime:
    """``moment`` in UTC; a time with no offset is read as UTC."""
    if moment.tzinfo is None:
        return moment.replace(tzinfo=dt.UTC)
    return moment.astimezone(dt.UTC)


def parse_bound(text: str) -> dt.date | dt.datetime:
    """A ``--since``/``--until`` value: a date (a whole UTC day) or an ISO
    datetime (UTC when it has no offset)."""
    try:
        return dt.date.fromisoformat(text)
    except ValueError:
        pass
    try:
        return _as_utc(_ts(text))
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"{text!r} is neither a date (2026-10-03) nor an ISO datetime "
            "(2026-10-03T12:00)"
        ) from None


def window_bounds(
    since: dt.date | dt.datetime, until: dt.date | dt.datetime
) -> tuple[dt.datetime, dt.datetime]:
    """The window as ``[start, end)`` in UTC. A date is a whole UTC day, so a
    date ``since`` starts at its midnight and a date ``until`` ends at the next
    one; a datetime is taken as it is, and its end is exclusive."""
    if isinstance(since, dt.datetime):
        start = _as_utc(since)
    else:
        start = dt.datetime.combine(since, dt.time(), tzinfo=dt.UTC)
    if isinstance(until, dt.datetime):
        end = _as_utc(until)
    else:
        end = dt.datetime.combine(until + ONE_DAY, dt.time(), tzinfo=dt.UTC)
    return start, end


def window_days(
    since: dt.date | dt.datetime, until: dt.date | dt.datetime
) -> list[dt.date]:
    """Every UTC day the window touches, first to last."""
    start, end = window_bounds(since, until)
    first = start.date()
    last = (end - dt.timedelta(microseconds=1)).date()
    return [first + dt.timedelta(days=i) for i in range((last - first).days + 1)]


# --------------------------------------------------------------------------
# GitHub
# --------------------------------------------------------------------------

SEARCH_QUERY = """
query($q: String!, $after: String) {
  search(query: $q, type: ISSUE, first: 25, after: $after) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes {
      ... on PullRequest {
        number title body createdAt mergedAt additions deletions
        mergeCommit { oid }
        commits { totalCount }
        pushes: commits(last: 100) { nodes { commit { committedDate } } }
        files(first: 100) { totalCount nodes { path additions deletions } }
        comments(first: 100) { totalCount nodes { createdAt body } }
        timelineItems(
          first: 100
          itemTypes: [AUTO_MERGE_ENABLED_EVENT, HEAD_REF_FORCE_PUSHED_EVENT]
        ) {
          totalCount
          filteredCount
          nodes {
            __typename
            ... on AutoMergeEnabledEvent { createdAt }
            ... on HeadRefForcePushedEvent {
              createdAt
              beforeCommit { oid }
              afterCommit { oid }
            }
          }
        }
      }
    }
  }
}
"""

# Every PR opened in a span, whatever its state: the fix-ups and reverts that
# cite a merged PR, and the open PRs an agent may still be serving.
OPENED_QUERY = """
query($q: String!, $after: String) {
  search(query: $q, type: ISSUE, first: 100, after: $after) {
    issueCount
    pageInfo { hasNextPage endCursor }
    nodes { ... on PullRequest { number title body createdAt state } }
  }
}
"""

Runner = Callable[[list[str]], str]


def run_gh_partial(args: list[str]) -> str:  # pragma: no cover - I/O
    """``run_gh`` for a query whose aliases may name a missing number: gh exits
    1 on a NOT_FOUND alias yet prints the data of the others."""
    gh = shutil.which("gh")
    if gh is None:
        raise SystemExit("the gh CLI is not on PATH; it fetches the merged PRs")
    done = subprocess.run(  # noqa: S603  # gh comes from shutil.which and args are built from PR numbers only
        [gh, *args], check=False, capture_output=True, text=True
    )
    if '"data"' not in done.stdout:
        raise SystemExit(f"gh api graphql failed: {done.stderr.strip()[:300]}")
    return done.stdout


def run_gh(args: list[str]) -> str:  # pragma: no cover - I/O
    gh = shutil.which("gh")
    if gh is None:
        raise SystemExit("the gh CLI is not on PATH; it fetches the merged PRs")
    return subprocess.run(  # noqa: S603  # gh comes from shutil.which and args are built from dates and PR numbers only
        [gh, *args], check=True, capture_output=True, text=True
    ).stdout


def _date_chunks(start: dt.date, end: dt.date) -> list[tuple[dt.date, dt.date]]:
    chunks = []
    while start <= end:
        stop = min(start + dt.timedelta(days=FETCH_CHUNK_DAYS - 1), end)
        chunks.append((start, stop))
        start = stop + dt.timedelta(days=1)
    return chunks


def _search(query: str, graphql: str, runner: Runner) -> Iterable[dict]:
    after: str | None = None
    while True:
        args = ["api", "graphql", "-f", f"query={graphql}", "-f", f"q={query}"]
        if after:
            args += ["-f", f"after={after}"]
        search = json.loads(runner(args))["data"]["search"]
        if search["issueCount"] >= SEARCH_RESULT_CAP:
            raise SystemExit(
                f"search {query!r} matched {search['issueCount']} PRs; GitHub "
                f"serves at most {SEARCH_RESULT_CAP}, so lower FETCH_CHUNK_DAYS"
            )
        yield from (node for node in search["nodes"] if node)
        if not search["pageInfo"]["hasNextPage"]:
            return
        after = search["pageInfo"]["endCursor"]


def fetch_prs(since: dt.date, until: dt.date, runner: Runner = run_gh) -> list[dict]:
    """Merged PRs from ``since - lookback`` to ``until``, with every changed file."""
    found: dict[int, dict] = {}
    start = since - dt.timedelta(days=FETCH_LOOKBACK_DAYS)
    for lo, hi in _date_chunks(start, until):
        query = f"repo:{REPO} is:pr is:merged merged:{lo.isoformat()}..{hi.isoformat()}"
        for node in _search(query, SEARCH_QUERY, runner):
            found[node["number"]] = _pr_record(node, runner)
    return [found[n] for n in sorted(found)]


def fetch_opened(since: dt.date, until: dt.date, runner: Runner = run_gh) -> list[dict]:
    """Every PR opened from ``since - lookback`` to the fix-up window past ``until``."""
    found: dict[int, dict] = {}
    start = since - dt.timedelta(days=FETCH_LOOKBACK_DAYS)
    end = until + dt.timedelta(hours=FIXUP_HOURS)
    for lo, hi in _date_chunks(start, end):
        query = f"repo:{REPO} is:pr created:{lo.isoformat()}..{hi.isoformat()}"
        for node in _search(query, OPENED_QUERY, runner):
            found[node["number"]] = {
                "number": node["number"],
                "title": node["title"],
                "body": (node.get("body") or "")[:BODY_CHARS],
                "createdAt": node["createdAt"],
                "state": node["state"],
            }
    return [found[n] for n in sorted(found)]


STATES_BATCH = 50


def fetch_states(numbers: Iterable[int], runner: Runner = run_gh_partial) -> list[dict]:
    """The current state of each cited number that is a PR, in the shape of
    ``fetch_opened``'s records (no title or body: they are never a fix-up)."""
    owner, name = REPO.split("/")
    wanted = sorted(set(numbers))
    found: list[dict] = []
    for start in range(0, len(wanted), STATES_BATCH):
        fields = " ".join(
            f"n{n}: issueOrPullRequest(number: {n}) "
            "{ ... on PullRequest { number state createdAt } }"
            for n in wanted[start : start + STATES_BATCH]
        )
        query = f'{{ repository(owner: "{owner}", name: "{name}") {{ {fields} }} }}'
        repository = json.loads(runner(["api", "graphql", "-f", f"query={query}"]))[
            "data"
        ]["repository"]
        found.extend(
            {
                "number": node["number"],
                "title": "",
                "body": "",
                "createdAt": node["createdAt"],
                "state": node["state"],
            }
            for node in repository.values()
            if node and "number" in node
        )
    return found


def _pr_record(node: dict, runner: Runner) -> dict:
    files = node["files"]
    if files["totalCount"] > len(files["nodes"]):
        files_nodes = _all_files(node["number"], runner)
    else:
        files_nodes = files["nodes"]
    items = node.get("timelineItems") or {}
    timeline = items.get("nodes") or []
    arms = sorted(
        e["createdAt"]
        for e in timeline
        if e.get("__typename") == "AutoMergeEnabledEvent"
    )
    comments = node.get("comments") or {}
    record: dict = {
        "number": node["number"],
        "title": node["title"],
        "createdAt": node["createdAt"],
        "mergedAt": node["mergedAt"],
        "additions": node["additions"],
        "deletions": node["deletions"],
        "commits": node["commits"]["totalCount"],
        "body": node.get("body") or "",
        "mergeOid": (node.get("mergeCommit") or {}).get("oid") or "",
        # The FIRST arm: a PR disarmed and re-armed was armed from then on.
        "armedAt": arms[0] if arms else None,
        "forcePushes": sorted(
            (
                {
                    "at": e["createdAt"],
                    "before": (e.get("beforeCommit") or {}).get("oid"),
                    "after": (e.get("afterCommit") or {}).get("oid"),
                }
                for e in timeline
                if e.get("__typename") == "HeadRefForcePushedEvent"
            ),
            key=lambda push: push["at"],
        ),
        "comments": [
            {"at": c["createdAt"], "body": c["body"]}
            for c in comments.get("nodes") or []
        ],
        # A first page of comments, arm and force-push events or commits that
        # is shorter than its total: the rest were not read.
        "truncated": int(
            any(
                connection.get("totalCount", 0) > len(connection.get("nodes") or [])
                for connection in (
                    comments,
                    # totalCount ignores itemTypes; filteredCount is the
                    # count of the arm and force-push events asked for.
                    {
                        "totalCount": items.get("filteredCount", len(timeline)),
                        "nodes": timeline,
                    },
                    {
                        "totalCount": node["commits"]["totalCount"],
                        "nodes": (node.get("pushes") or {}).get("nodes") or [],
                    }
                    if "pushes" in node
                    else {},
                )
            )
        ),
        "files": [
            {
                "path": f["path"],
                "additions": f["additions"],
                "deletions": f["deletions"],
            }
            for f in files_nodes
        ],
    }
    if "pushes" in node:
        record["pushTimes"] = sorted(
            c["commit"]["committedDate"] for c in node["pushes"]["nodes"]
        )
    return record


def _all_files(number: int, runner: Runner) -> list[dict]:
    out = runner(
        [
            "api",
            "--paginate",
            f"repos/{REPO}/pulls/{number}/files?per_page=100",
            "--jq",
            ".[] | [.filename, .additions, .deletions] | @tsv",
        ]
    )
    files = []
    for line in out.splitlines():
        path, additions, deletions = line.split("\t")
        files.append(
            {"path": path, "additions": int(additions), "deletions": int(deletions)}
        )
    return files


# --------------------------------------------------------------------------
# Aggregation
# --------------------------------------------------------------------------


def nearest_rank(values: list[int], fraction: float) -> int:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(fraction * len(ordered)) - 1)]


def _hours(created: str, merged: str) -> float:
    parse = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731
    return (parse(merged) - parse(created)).total_seconds() / 3600


@dataclass
class Result:
    pr_rows: list[dict] = field(default_factory=list)
    agent_rows: list[dict] = field(default_factory=list)
    coordinator_rows: list[dict] = field(default_factory=list)
    summary_rows: list[dict] = field(default_factory=list)
    context_rows: list[dict] = field(default_factory=list)
    command_rows: list[dict] = field(default_factory=list)
    model_rows: list[dict] = field(default_factory=list)
    kind_rows: list[dict] = field(default_factory=list)
    waste_rows: list[dict] = field(default_factory=list)


def load_prices(path: Path = PRICES_PATH) -> dict[str, dict[str, Decimal]]:
    """Per-model dollars per million tokens, as exact decimals."""
    table = json.loads(path.read_text(encoding="utf-8"))["models"]
    return {
        model: {k: Decimal(price[k]) for k in PRICE_KEYS}
        for model, price in table.items()
    }


PRICE_KEYS = ("input", "cache_write_5m", "cache_write_1h", "cache_read", "output")
# Usage field -> price name. The cache write is priced per tier in cost_of.
USAGE_TO_PRICE = {
    "input_tokens": "input",
    "cache_read_input_tokens": "cache_read",
    "output_tokens": "output",
}


def cost_of(usage: Usage, price: dict[str, Decimal]) -> Decimal:
    one_hour = usage.cache_creation_1h_input_tokens
    five_minute = usage.cache_creation_input_tokens - one_hour
    writes = (
        Decimal(five_minute) * price["cache_write_5m"]
        + Decimal(one_hour) * price["cache_write_1h"]
    )
    return sum(
        (
            Decimal(getattr(usage, key)) * price[name] / 1_000_000
            for key, name in USAGE_TO_PRICE.items()
        ),
        writes / 1_000_000,
    )


def agent_dollars(agent: Agent, prices: dict[str, dict[str, Decimal]]) -> Decimal:
    return sum(
        (
            cost_of(usage, prices[model])
            for model, usage in agent.usage_by_model.items()
            if model in prices
        ),
        Decimal(0),
    )


def money(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_EVEN))


def in_window(
    stamp: str, since: dt.date | dt.datetime, until: dt.date | dt.datetime
) -> bool:
    """Whether the timestamp is in ``[since, until)``; a record with none is not."""
    if not stamp:
        return False
    start, end = window_bounds(since, until)
    return start <= _as_utc(_ts(stamp)) < end


def day_in_window(
    day: str, since: dt.date | dt.datetime, until: dt.date | dt.datetime
) -> bool:
    """Whether any of the UTC day ``YYYY-MM-DD`` is in the window. A day's
    record is not split, so a window that starts or ends mid-day counts the
    whole of each day it touches."""
    start, end = window_bounds(since, until)
    day_start = dt.datetime.combine(
        dt.date.fromisoformat(day), dt.time(), tzinfo=dt.UTC
    )
    return day_start < end and day_start + ONE_DAY > start


def pr_in_window(
    pr: dict, since: dt.date | dt.datetime, until: dt.date | dt.datetime
) -> bool:
    """A PR is in the window when it was created in it and merged before its end."""
    start, end = window_bounds(since, until)
    return _as_utc(_ts(pr["createdAt"])) >= start and _as_utc(_ts(pr["mergedAt"])) < end


def _when(value: str) -> dt.datetime | None:
    return _ts(value) if value else None


def _ratio(numerator: int, denominator: int, scale: int = 1) -> int | str:
    """``numerator * scale / denominator`` as a whole number, blank on no data."""
    if denominator <= 0:
        return ""
    exact = Decimal(numerator) * scale / Decimal(denominator)
    return int(exact.quantize(Decimal(1), rounding=ROUND_HALF_EVEN))


def _share(part: int, whole: int) -> str:
    return f"{part / whole:.4f}" if whole else ""


def _quality(pr: dict, members: list[Agent], candidates: dict[int, dict]) -> dict:
    """The quality columns of one merged PR: verdicts, rework, fix-ups."""
    number = pr["number"]
    agent_verdicts = sorted(
        (_ts(a.t1), a.verdict, a.verdict_source)
        for a in members
        if a.kind == "review" and a.verdict and a.t1
    )
    comment_verdicts = []
    for comment in pr.get("comments", []):
        first = comment["body"].strip().split("\n")[0]
        parsed = (
            parse_verdict(comment["body"]) if REVIEW_COMMENT.search(first) else None
        )
        if parsed:
            comment_verdicts.append((_ts(comment["at"]), *parsed))
    comment_verdicts.sort()
    # A review agent's report is usually also posted, so the two sources are
    # not added: the one that saw more verdicts is the PR's sequence.
    verdicts = (
        agent_verdicts
        if len(agent_verdicts) > len(comment_verdicts)
        else comment_verdicts
    )
    armed = _when(pr.get("armedAt") or "")
    after_arm = [p for p in pr.get("forcePushes", []) if armed and _ts(p["at"]) > armed]
    labels = Counter(p.get("label", "unknown") for p in after_arm)
    fix_agents_after = sum(
        1 for a in members if armed and a.kind == "fix" and a.t0 and _ts(a.t0) > armed
    )
    fix_verdicts_after = sum(
        1
        for when, verdict, _ in verdicts
        if armed and verdict == "FIX" and when > armed
    )
    merged = _ts(pr["mergedAt"])
    cites = re.compile(rf"#{number}\b")
    fixups = reverted = 0
    for other in candidates.values():
        if other["number"] == number:
            continue
        text = other["title"] + "\n" + (other.get("body") or "")[:BODY_CHARS]
        if not cites.search(text):
            continue
        if REVERT_TITLE.search(other["title"]) and number == reverted_number(
            other["title"], other.get("body") or ""
        ):
            reverted = 1
        created = _ts(other["createdAt"])
        if FIXUP_TITLE.search(other["title"]) and (
            merged < created <= merged + dt.timedelta(hours=FIXUP_HOURS)
        ):
            fixups += 1
    si = bool(SI_TITLE.search(pr["title"]))
    claims = parse_claims(pr.get("body") or "") if si else None
    return {
        "armed": int(armed is not None),
        "review_verdicts": len(verdicts),
        "fix_verdicts": sum(1 for _, verdict, _ in verdicts if verdict == "FIX"),
        "first_verdict": verdicts[0][1] if verdicts else "",
        "verdicts_by_regex": sum(1 for *_, source in verdicts if source == "regex"),
        "fix_agents_after_arm": fix_agents_after,
        "fix_verdicts_after_arm": fix_verdicts_after,
        "rework_after_arm": int(bool(fix_agents_after or fix_verdicts_after)),
        "force_pushes_after_arm": len(after_arm),
        "rebase_pushes_after_arm": labels.get("rebase", 0),
        "fix_pushes_after_arm": labels.get("fix", 0),
        "fixup_prs_48h": fixups,
        "reverted": reverted,
        "si": int(si),
        "si_claims": "" if claims is None else claims,
        "comments_or_events_truncated": int(pr.get("truncated", 0)),
    }


def _previous_review(agent: Agent, reviews: list[Agent]) -> Agent | None:
    earlier = [r for r in reviews if r.pr == agent.pr and r.t0 < agent.t0]
    return earlier[-1] if earlier else None


def sibling_brief_pattern(agents: Iterable[Agent]) -> re.Pattern[str] | None:
    """A brief citing a PR or issue of a repository some agent pushed to.

    The names come from the transcripts, so a new sibling needs no edit here.
    """
    names = sorted({repo.split("/", 1)[1] for a in agents for repo in a.other_repos})
    if not names:
        return None
    name = "(?:" + "|".join(map(re.escape, names)) + ")"
    return re.compile(
        rf"(?<![\w.-])(?:[\w.-]+/)?{name}(?:#|/pull/|/issues/)\d+|\b[\w.-]+/{name}\b"
    )


def _returned(agent: Agent) -> str:
    """Why a review did its job, or "" when nothing shows it did."""
    if agent.kind != "review":
        return ""
    if agent.verdict:
        return f"review returned its verdict ({agent.verdict})"
    return "review posted its comment on a PR" if agent.review_posted else ""


def _waste_buckets(
    started: list[Agent],
    reviews: list[Agent],
    prs: dict[int, dict],
    issue_map: dict[int, set[int]],
    opened: dict[int, dict],
    latest: dt.datetime | None,
    sibling: re.Pattern[str] | None = None,
    why: dict[int, str] | None = None,
) -> dict[int, str]:
    """id(agent) -> waste bucket, for the agents started in the window.

    Only agents whose job was a PR (impl, fix, rebase, review) are judged for
    abandoned or superseded work; an ``other`` agent (an audit, a board check)
    is bucketed only by the regenerate arm, whose brief test needs no PR. One
    bucket per agent, in WASTE_BUCKETS order. ``why`` is filled with each
    judged agent's reason, bucketed or not, and ``waste_rows`` lists exactly
    the agents that have a reason or a bucket.
    """
    why = {} if why is None else why
    buckets: dict[int, str] = {}
    for agent in started:
        if agent.kind == "other" or agent.pr is not None:
            continue
        cited = cited_numbers(agent)
        ended = _when(agent.t1)
        if agent.other_repos:
            why[id(agent)] = "pushed to or opened a PR on another repository"
        elif _returned(agent):
            why[id(agent)] = _returned(agent)
        elif sibling and sibling.search(agent.brief[:BRIEF_ISSUE_CHARS]):
            why[id(agent)] = "brief cites a PR or issue of another repository"
        # Attribution may have failed on an ambiguous issue; such an agent may
        # have served a merged PR, so it is not called abandoned.
        elif any(n in prs or issue_map.get(n) for n in cited):
            why[id(agent)] = "cites a PR or issue of a merged PR in the window"
        # A PR still open, or merged after the window, may be what it served.
        elif any(opened.get(n, {}).get("state") in SERVED_STATES for n in cited):
            why[id(agent)] = "cites a PR still open or merged after the window"
        elif latest and ended and ended > latest - dt.timedelta(hours=PENDING_HOURS):
            why[id(agent)] = f"ended within {PENDING_HOURS}h of the newest record"
        else:
            buckets[id(agent)] = "abandoned"
            why[id(agent)] = "cites no merged, open or sibling-repo work"
    groups: dict[tuple[int, str], list[Agent]] = defaultdict(list)
    # A rebase rewrites every commit date, so GitHub's record loses the pushes
    # made before it; the pushes each agent ran itself are added back.
    agent_pushes: dict[int, list[dt.datetime]] = defaultdict(list)
    for agent in started:
        if agent.pr is not None:
            agent_pushes[agent.pr].extend(_ts(t) for t in agent.push_times)
            why.setdefault(id(agent), f"attributed to PR #{agent.pr}")
        if agent.pr is not None and agent.kind != "other" and agent.t0 and agent.t1:
            groups[(agent.pr, agent.kind)].append(agent)
    for (number, kind), members in groups.items():
        pr = prs[number]
        if "pushTimes" not in pr and not agent_pushes[number]:
            continue  # no push record is not "no push"
        pushes = (
            [_ts(t) for t in pr.get("pushTimes", [])]
            + [_ts(p["at"]) for p in pr.get("forcePushes", [])]
            + agent_pushes[number]
        )
        members.sort(key=lambda a: a.t0)
        for earlier, later in zip(members, members[1:], strict=False):
            # A review that returned a verdict did its job, even when a second
            # lens reviews the same head after it; work pushed to another
            # repository landed there.
            if _returned(earlier) or earlier.other_repos:
                why[id(earlier)] = _returned(earlier) or (
                    "pushed to or opened a PR on another repository"
                )
                continue
            began, next_began = _ts(earlier.t0), _ts(later.t0)
            if _ts(earlier.t1) < next_began and not any(
                began < push <= next_began for push in pushes
            ):
                buckets[id(earlier)] = "superseded"
                why[id(earlier)] = (
                    f"a later {kind} agent on PR #{number} began with no push "
                    "since this one began"
                )
    for agent in started:
        if id(agent) in buckets:
            continue
        if agent.kind == "rebase" or (
            agent.kind != "review" and REGENERATE.match(agent.brief.lower())
        ):
            buckets[id(agent)] = "rebase_or_regenerate"
            why[id(agent)] = (
                "rebase agent" if agent.kind == "rebase" else "brief regenerates"
            )
        elif agent.kind == "fix":
            review = _previous_review(agent, reviews)
            if (
                review
                and review.findings
                and review.mechanical_findings == review.findings
            ):
                buckets[id(agent)] = "mechanical_fix"
                why[id(agent)] = "every finding of the review before it is mechanical"
    return buckets


def _work_per_dollar_rows(
    started: list[Agent],
    reviews: list[Agent],
    buckets: dict[int, str],
    coordinator_weighted: int,
    coordinator_idle: int,
    pr_rows: list[dict],
    quality: dict[int, dict],
) -> dict[str, object]:
    """Waste share, cost per natural unit, tokens per code line, guardrails."""
    denominator = sum(a.usage.weighted for a in started) + coordinator_weighted
    spent: Counter[str] = Counter()
    counts: Counter[str] = Counter()
    for agent in started:
        bucket = buckets.get(id(agent))
        if bucket:
            group = "abandoned_or_superseded" if bucket in WASTE_BUCKETS[:2] else bucket
            spent[group] += agent.usage.weighted
            counts[bucket] += 1
        else:
            spent["idle"] += agent.idle_usage.weighted
    spent["idle"] += coordinator_idle
    rows: dict[str, object] = {
        "waste_denominator_weighted_tokens": denominator,
        "waste_share_total": _share(sum(spent.values()), denominator),
        "waste_share_abandoned_or_superseded_heuristic": _share(
            spent["abandoned_or_superseded"], denominator
        ),
        "waste_share_idle_wakes_heuristic": _share(spent["idle"], denominator),
        "waste_share_rebase_or_regenerate_heuristic": _share(
            spent["rebase_or_regenerate"], denominator
        ),
        "waste_share_mechanical_fix_tag_based": _share(
            spent["mechanical_fix"], denominator
        ),
        **{f"waste_agents_{bucket}": counts[bucket] for bucket in WASTE_BUCKETS},
    }

    si_rows = [r for r in pr_rows if r["si"] and r["si_claims"] != ""]
    review_agents = [a for a in started if a.kind == "review"]
    rebases = [a for a in started if a.kind == "rebase"]
    fixed = [
        (a, review)
        for a in started
        if a.kind == "fix"
        and (review := _previous_review(a, reviews)) is not None
        and review.findings
    ]
    # A review's findings count once, however many fix agents followed it.
    findings_fixed = sum(
        review.findings for review in {id(r): r for _, r in fixed}.values()
    )
    rows.update(
        {
            "weighted_tokens_per_si_claim_checked": _ratio(
                sum(r["weighted_tokens"] for r in si_rows),
                sum(int(r["si_claims"]) for r in si_rows),
            ),
            "si_prs_with_a_claim_count": len(si_rows),
            "weighted_tokens_per_review": _ratio(
                sum(a.usage.weighted for a in review_agents), len(review_agents)
            ),
            "reviews": len(review_agents),
            "weighted_tokens_per_rebase": _ratio(
                sum(a.usage.weighted for a in rebases), len(rebases)
            ),
            "rebases": len(rebases),
            "weighted_tokens_per_finding_fixed": _ratio(
                sum(a.usage.weighted for a, _ in fixed), findings_fixed
            ),
            "findings_fixed": findings_fixed,
        }
    )

    coded = [r for r in pr_rows if r["code_added"] not in ("", 0)]
    per_pr = [r["weighted_per_100_added_code_lines"] for r in coded]
    rows.update(
        {
            "weighted_tokens_per_100_added_code_lines": _ratio(
                sum(r["weighted_tokens"] for r in coded),
                sum(r["code_added"] for r in coded),
                100,
            ),
            "weighted_tokens_per_100_added_code_lines_pr_median": _median(per_pr),
            "prs_with_added_code_lines": len(coded),
            "prs_without_a_line_split": sum(
                1 for r in pr_rows if r["code_added"] == ""
            ),
        }
    )

    merged = list(quality.values())
    armed = [q for q in merged if q["armed"]]
    reviewed = [q for q in merged if q["first_verdict"]]
    pushes = sum(q["force_pushes_after_arm"] for q in merged)
    rebased = sum(q["rebase_pushes_after_arm"] for q in merged)
    fixes = sum(q["fix_pushes_after_arm"] for q in merged)
    verdicts = sum(q["review_verdicts"] for q in merged)
    rows.update(
        {
            "guardrail_merged_prs": len(merged),
            "guardrail_reverted_prs": sum(q["reverted"] for q in merged),
            "guardrail_armed_prs": len(armed),
            "guardrail_prs_with_rework_after_arm": sum(
                q["rework_after_arm"] for q in armed
            ),
            "guardrail_prs_with_a_fixup_pr_within_48h": sum(
                1 for q in merged if q["fixup_prs_48h"]
            ),
            "guardrail_force_pushes_after_arm": pushes,
            "guardrail_force_pushes_after_arm_rebase": rebased,
            "guardrail_force_pushes_after_arm_fix": fixes,
            "guardrail_force_pushes_after_arm_unknown": pushes - rebased - fixes,
            "guardrail_reviewed_prs": len(reviewed),
            "guardrail_first_verdict_fix_share": _share(
                sum(1 for q in reviewed if q["first_verdict"] == "FIX"), len(reviewed)
            ),
            "guardrail_verdicts_read_by_regex_share": _share(
                sum(q["verdicts_by_regex"] for q in merged), verdicts
            ),
            "prs_with_truncated_comments_or_events": sum(
                q["comments_or_events_truncated"] for q in merged
            ),
        }
    )
    return rows


def aggregate(
    agents: list[Agent],
    coordinator_days: dict[str, tuple[int, Usage, int]],
    prs_list: list[dict],
    since: dt.date,
    until: dt.date,
    prices: dict[str, dict[str, Decimal]] | None = None,
    opened: list[dict] | None = None,
    coordinator_idle: dict[str, Usage] | None = None,
    supervisor_days: dict[str, Usage] | None = None,
) -> Result:
    prices = load_prices() if prices is None else prices
    supervisor_days = supervisor_days or {}
    opened = opened or []
    prs = {pr["number"]: pr for pr in prs_list}
    issue_map = issue_to_prs(prs)
    for agent in agents:
        agent.pr = attribute(agent.brief, agent.prs_seen, prs, issue_map)
        agent.kind = classify_kind(agent.brief, agent.description)

    window_prs = {n for n, pr in prs.items() if pr_in_window(pr, since, until)}
    window_end = window_bounds(since, until)[1]

    def started_late(agent: Agent) -> bool:
        return bool(agent.t0) and _as_utc(_ts(agent.t0)) >= window_end

    by_pr: dict[int, list[Agent]] = defaultdict(list)
    for agent in agents:
        if agent.pr is not None and agent.pr in window_prs and not started_late(agent):
            by_pr[agent.pr].append(agent)
    for members in by_pr.values():
        reviews = review_rounds(members, lambda a: (a.kind, a.t0))
        for ordinal, agent in enumerate(reviews, start=1):
            agent.review_ordinal = ordinal

    candidates = {pr["number"]: pr for pr in opened}
    candidates.update(prs)
    quality = {
        n: _quality(prs[n], by_pr.get(n, []), candidates) for n in sorted(window_prs)
    }

    result = Result()
    for number in sorted(by_pr):
        members = by_pr[number]
        pr = prs[number]
        size, generated = non_generated_size(pr)
        total = Usage()
        by_family: dict[str, Usage] = defaultdict(Usage)
        for agent in members:
            total.add(agent.usage)
            for family, usage in agent.usage_by_family.items():
                by_family[family].add(usage)
        kinds = Counter(agent.kind for agent in members)
        row = {
            "pr": number,
            "created_date": pr["createdAt"][:10],
            "merged_date": pr["mergedAt"][:10],
            "hours_open_to_merge": f"{_hours(pr['createdAt'], pr['mergedAt']):.2f}",
            "lines_changed": size,
            "lines_generated": generated,
            "files_changed": len(pr["files"]),
            "commits": pr["commits"],
            "agents": len(members),
            **{f"{kind}_agents": kinds.get(kind, 0) for kind in KINDS},
            "requests": sum(agent.requests for agent in members),
            **{key: pr["split"][key] if pr.get("split") else "" for key in SPLIT_KEYS},
            **{key: getattr(total, key) for key in CSV_USAGE_KEYS},
            "raw_tokens": total.raw,
            "weighted_tokens": total.weighted,
            "est_dollars": money(
                sum((agent_dollars(a, prices) for a in members), Decimal(0))
            ),
            **{
                f"weighted_{family}": by_family.get(family, Usage()).weighted
                for family in MODEL_FAMILIES
            },
            "weighted_per_100_added_code_lines": _ratio(
                total.weighted * 100,
                pr["split"]["code_added"] if pr.get("split") else 0,
            ),
            **quality[number],
        }
        result.pr_rows.append(row)

    window_agents = [
        a
        for a in agents
        if (a.pr in window_prs and not started_late(a)) or in_window(a.t0, since, until)
    ]
    window_agents.sort(key=lambda a: (a.t0, a.pr or 0, a.usage.raw, a.requests))
    started = [a for a in agents if in_window(a.t0, since, until)]
    reviews = sorted(
        (a for a in agents if a.kind == "review" and a.pr is not None),
        key=lambda a: a.t0,
    )
    latest = max((_ts(a.t1) for a in agents if a.t1), default=None)
    why: dict[int, str] = {}
    buckets = _waste_buckets(
        started,
        reviews,
        prs,
        issue_map,
        {pr["number"]: pr for pr in opened},
        latest,
        sibling_brief_pattern(agents),
        why,
    )
    result.waste_rows = [
        {
            "agent_id": agent.agent_id,
            "kind": agent.kind,
            "pr": agent.pr or "",
            "weighted_tokens": agent.usage.weighted,
            "bucket": buckets.get(id(agent), ""),
            "reason": why.get(id(agent), ""),
        }
        for agent in sorted(started, key=lambda a: (a.t0, a.agent_id))
        if id(agent) in why or id(agent) in buckets
    ]
    for agent in window_agents:
        result.agent_rows.append(
            {
                "start_date": agent.t0[:10],
                "pr": agent.pr if agent.pr in window_prs else "",
                "kind": agent.kind,
                "review_ordinal": agent.review_ordinal or "",
                "model_family": agent.model_family,
                "requests": agent.requests,
                **{key: getattr(agent.usage, key) for key in CSV_USAGE_KEYS},
                "weighted_tokens": agent.usage.weighted,
                "est_dollars": money(agent_dollars(agent, prices)),
                **{
                    f"ctx_{name}": agent.context.get(name, 0)
                    for name in CONTEXT_CLASSES
                },
                "agent_id": agent.agent_id,
                "median_context_per_request": agent.median_context,
                "peak_context": agent.peak_context,
                "verdict": agent.verdict if agent.kind == "review" else "",
                "findings": agent.findings if agent.kind == "review" else "",
                "mechanical_findings": agent.mechanical_findings
                if agent.kind == "review"
                else "",
                "waste_bucket": buckets.get(id(agent), ""),
                "idle_wake_weighted": agent.idle_usage.weighted,
                "read_chars_unranged": agent.read_chars_unranged,
            }
        )

    for day in sorted(coordinator_days):
        if not day_in_window(day, since, until):
            continue
        requests, usage, sessions = coordinator_days[day]
        supervised = supervisor_days.get(day, Usage()).weighted
        result.coordinator_rows.append(
            {
                "date": day,
                "sessions": sessions,
                "requests": requests,
                **{key: getattr(usage, key) for key in CSV_USAGE_KEYS},
                "weighted_tokens": usage.weighted,
                "coordinator_weighted_tokens": usage.weighted - supervised,
                "supervisor_weighted_tokens": supervised,
            }
        )

    _breakdowns(result, window_agents, prices)
    coordinator_idle = coordinator_idle or {}
    work = _work_per_dollar_rows(
        started,
        reviews,
        buckets,
        sum(row["weighted_tokens"] for row in result.coordinator_rows),
        sum(
            usage.weighted
            for day, usage in coordinator_idle.items()
            if day_in_window(day, since, until)
        ),
        result.pr_rows,
        quality,
    )
    result.summary_rows = _summary(
        agents,
        window_agents,
        window_prs,
        result,
        coordinator_days,
        since,
        until,
        prices,
        work,
    )
    return result


def _breakdowns(
    result: Result, window_agents: list[Agent], prices: dict[str, dict[str, Decimal]]
) -> None:
    """Context by class and kind, top commands, dollars by model and by kind."""
    for kind in (*KINDS, "all"):
        members = [a for a in window_agents if kind == "all" or a.kind == kind]
        carried = {
            n: sum(a.context.get(n, 0) for a in members) for n in CONTEXT_CLASSES
        }
        everything = sum(carried.values())
        for name in CONTEXT_CLASSES:
            result.context_rows.append(
                {
                    "kind": kind,
                    "class": name,
                    "carried_tokens": carried[name],
                    "share_of_carried": f"{carried[name] / everything:.4f}"
                    if everything
                    else "",
                }
            )
        if kind != "all":
            usage = Usage()
            for a in members:
                usage.add(a.usage)
            result.kind_rows.append(
                {
                    "kind": kind,
                    "agents": len(members),
                    "requests": sum(a.requests for a in members),
                    "weighted_tokens": usage.weighted,
                    "est_dollars": money(
                        sum((agent_dollars(a, prices) for a in members), Decimal(0))
                    ),
                }
            )

    totals: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for agent in window_agents:
        for key, (count, size, carried_chars) in agent.commands.items():
            entry = totals[key]
            entry[0] += count
            entry[1] += size
            entry[2] += carried_chars
    ranked = sorted(totals.items(), key=lambda item: (-item[1][2], item[0]))
    for rank, (key, (count, size, carried_chars)) in enumerate(
        ranked[:TOP_COMMANDS], 1
    ):
        result.command_rows.append(
            {
                "rank": rank,
                "command": key,
                "results": count,
                "result_chars": size,
                "carried_chars": carried_chars,
            }
        )

    by_model: dict[str, Usage] = defaultdict(Usage)
    requests: Counter[str] = Counter()
    for agent in window_agents:
        for model, usage in agent.usage_by_model.items():
            by_model[model].add(usage)
            requests[model] += agent.requests_by_model.get(model, 0)
    for model in sorted(by_model):
        usage = by_model[model]
        priced = model in prices
        result.model_rows.append(
            {
                "model": model,
                "priced": int(priced),
                "requests": requests[model],
                **{key: getattr(usage, key) for key in CSV_USAGE_KEYS},
                "weighted_tokens": usage.weighted,
                "est_dollars": money(
                    cost_of(usage, prices[model]) if priced else Decimal(0)
                ),
            }
        )


def _summary(
    agents: list[Agent],
    window_agents: list[Agent],
    window_prs: set[int],
    result: Result,
    coordinator_days: dict[str, tuple[int, Usage, int]],
    since: dt.date,
    until: dt.date,
    prices: dict[str, dict[str, Decimal]],
    work: dict[str, object],
) -> list[dict]:
    """Coverage, then the work-per-dollar rows (waste, cost per unit, tokens
    per code line, guardrails), then the per-PR figures, and tokens per hour
    last: it is a pacing signal, not a goal (#10113)."""
    weighted = [row["weighted_tokens"] for row in result.pr_rows]
    dollars = [Decimal(row["est_dollars"]) for row in result.pr_rows]
    reviews = [row["review_agents"] for row in result.pr_rows]
    output = sum(row["output_tokens"] for row in result.pr_rows)
    raw = sum(row["raw_tokens"] for row in result.pr_rows)
    started = [a for a in agents if in_window(a.t0, since, until)]
    days = [day.isoformat() for day in window_days(since, until)]
    agent_days = {a.t0[:10] for a in agents}
    rows = {
        "window_since": since.isoformat(),
        "window_until": until.isoformat(),
        "classifier_version": classifier_version(),
        "earliest_agent_transcript": min(
            (a.t0[:10] for a in agents if a.t0), default=""
        ),
        "earliest_coordinator_day": min(coordinator_days, default=""),
        "window_days": len(days),
        "window_days_without_agent_transcripts": sum(
            1 for d in days if d not in agent_days
        ),
        "window_days_without_coordinator_records": sum(
            1 for d in days if d not in coordinator_days
        ),
        "agent_transcripts_started_in_window": len(started),
        "agent_transcripts_written": len(window_agents),
        "agents_attributed_to_merged_window_prs": sum(
            1 for a in window_agents if a.pr in window_prs
        ),
        "window_weighted_tokens_all_agents": sum(a.usage.weighted for a in started),
        "window_weighted_tokens_attributed": sum(
            a.usage.weighted for a in started if a.pr in window_prs
        ),
        "merged_prs_created_in_window": len(window_prs),
        "merged_prs_with_attributed_agents": len(result.pr_rows),
        **work,
        "weighted_tokens_per_pr_median": _median(weighted),
        "weighted_tokens_per_pr_p90": nearest_rank(weighted, 0.9) if weighted else "",
        "raw_tokens_per_pr_median": _median(
            [row["raw_tokens"] for row in result.pr_rows]
        ),
        "review_agents_per_pr_mean": f"{statistics.mean(reviews):.2f}"
        if reviews
        else "",
        "output_token_share_of_raw": f"{output / raw:.4f}" if raw else "",
        "output_token_share_of_weighted": (
            f"{output * 5 / sum(weighted):.4f}" if weighted else ""
        ),
        "coordinator_weighted_tokens_per_day_median": _median(
            [row["weighted_tokens"] for row in result.coordinator_rows]
        ),
        "est_dollars_all_agents": money(
            sum((Decimal(r["est_dollars"]) for r in result.model_rows), Decimal(0))
        ),
        "est_dollars_attributed": money(
            sum((Decimal(r["est_dollars"]) for r in result.pr_rows), Decimal(0))
        ),
        "est_dollars_per_pr_median": f"{statistics.median(dollars):.4f}"
        if dollars
        else "",
        "unpriced_requests": sum(
            r["requests"] for r in result.model_rows if not r["priced"]
        ),
        "read_chars_unranged_total": sum(a.read_chars_unranged for a in window_agents),
        "read_chars_unranged_share_of_file_reads": _share(
            sum(a.read_chars_unranged for a in window_agents),
            sum(a.read_chars for a in window_agents),
        ),
        **summary_rows(started),
    }
    start, end = window_bounds(since, until)
    ends = [_ts(a.t1) for a in agents if a.t1 and in_window(a.t0, since, until)]
    if ends:
        end = min(end, max(ends))
    hours = (end - start).total_seconds() / 3600
    spent = sum(a.usage.weighted for a in agents if in_window(a.t0, since, until))
    spent += sum(row["weighted_tokens"] for row in result.coordinator_rows)
    rows["pacing_only_weighted_tokens_per_hour"] = (
        _ratio(spent, int(hours * 3600), 3600) if hours > 0 else ""
    )
    return [{"metric": key, "value": value} for key, value in rows.items()]


def _median(values: list[int]) -> str:
    return f"{statistics.median(values):.1f}" if values else ""


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        if not rows:
            return
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_coordinators(
    transcripts: Path,
    idle: dict[str, Usage] | None = None,
    supervisor: dict[str, Usage] | None = None,
) -> dict[str, tuple[int, Usage, int]]:
    """Per UTC day, every top-level session but a v3 job together; with
    ``supervisor``, also adds each day's VM-supervisor usage to it (#12560).
    A job is an agent, not a coordinator session (#16302)."""
    days: dict[str, tuple[int, Usage, int]] = {}
    for path in coordinator_files(transcripts):
        role = session_role(path)
        if role in JOB_ROLES:
            continue
        is_supervisor = supervisor is not None and role == "supervisor"
        for day, (count, usage) in scan_coordinator(path, idle).items():
            if is_supervisor and supervisor is not None:
                supervisor.setdefault(day, Usage()).add(usage)
            prev_count, prev_usage, sessions = days.get(day, (0, Usage(), 0))
            prev_usage.add(usage)
            days[day] = (prev_count + count, prev_usage, sessions + 1)
    return days


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--transcripts", type=Path, required=True)
    parser.add_argument(
        "--since",
        type=parse_bound,
        required=True,
        help="the window's start: a date (midnight UTC) or an ISO datetime",
    )
    parser.add_argument(
        "--until",
        type=parse_bound,
        required=True,
        help="the window's end: a date (through the end of that UTC day) or an "
        "ISO datetime, which is excluded",
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--prices",
        type=Path,
        default=PRICES_PATH,
        help="per-model $ per million tokens (default: the checked-in prices.json)",
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=REPO_ROOT,
        help="a full (not shallow) prism clone; each merged PR's diff is read "
        "from its merge commit, and force-pushed heads are fetched into it by id",
    )
    parser.add_argument(
        "--base-ref",
        default="origin/main",
        help="the ref a force-pushed head's own change is measured against",
    )
    parser.add_argument(
        "--prs-cache",
        type=Path,
        help="JSON of fetched PRs and the window they were fetched for; read when "
        "present and refused when the window differs, written after a fetch. "
        "Keep it outside the repository: it holds PR titles.",
    )
    parser.add_argument(
        "--explain-waste",
        type=Path,
        help="also write a CSV of each judged agent's id, kind, PR, weighted "
        "tokens, waste bucket and the reason for it, for a hand check. Keep it "
        "outside the repository: agent ids name local transcripts.",
    )
    args = parser.parse_args(argv)
    transcripts = args.transcripts.expanduser()
    if not transcripts.is_dir():
        print(f"no transcript directory at {transcripts}", file=sys.stderr)
        return 2

    start, end = window_bounds(args.since, args.until)
    if end <= start:
        print(
            f"the window ends ({end.isoformat()}) at or before it starts "
            f"({start.isoformat()})",
            file=sys.stderr,
        )
        return 2
    window = {"since": args.since.isoformat(), "until": args.until.isoformat()}
    if args.prs_cache and args.prs_cache.exists():
        cached = json.loads(args.prs_cache.read_text(encoding="utf-8"))
        schema = cached.get("schema") if isinstance(cached, dict) else None
        if schema != CACHE_SCHEMA:
            print(
                f"{args.prs_cache} was written with cache schema {schema}, not "
                f"{CACHE_SCHEMA}: it lacks the fields the quality columns read. "
                "Delete it, or point --prs-cache at a new path.",
                file=sys.stderr,
            )
            return 2
        # A cache fetched for another window silently drops PRs (#10039).
        got = (
            {key: cached.get(key) for key in window} if isinstance(cached, dict) else {}
        )
        if got != window:
            print(
                f"{args.prs_cache} holds PRs fetched for window "
                f"{got.get('since')}..{got.get('until')}, not "
                f"{window['since']}..{window['until']}. "
                "Delete it, or point --prs-cache at a new path.",
                file=sys.stderr,
            )
            return 2
        prs = cached["prs"]
        opened = cached["opened"]
        checked = set(cached.get("states_checked", []))
    else:
        days = window_days(args.since, args.until)
        prs = fetch_prs(days[0], days[-1])
        opened = fetch_opened(days[0], days[-1])
        checked = set()
    agents = scan_agents([*agent_files(transcripts), *job_files(transcripts)])
    # A cited PR outside both fetches may have merged after the window; its
    # state keeps the agent that served it off abandoned.
    known = {pr["number"] for pr in prs} | {pr["number"] for pr in opened} | checked
    unknown = {n for a in agents for n in cited_numbers(a)} - known
    if unknown:
        opened += fetch_states(unknown)
        checked |= unknown
    if args.prs_cache:
        args.prs_cache.write_text(
            json.dumps(
                {
                    **window,
                    "schema": CACHE_SCHEMA,
                    "prs": prs,
                    "opened": opened,
                    "states_checked": sorted(checked),
                }
            ),
            encoding="utf-8",
        )
    numbers = {pr["number"] for pr in prs if pr_in_window(pr, args.since, args.until)}
    enrich_with_git(prs, numbers, git_runner(args.repo), args.base_ref)

    idle: dict[str, Usage] = {}
    supervisor: dict[str, Usage] = {}
    coordinators = load_coordinators(transcripts, idle, supervisor)
    result = aggregate(
        agents,
        coordinators,
        prs,
        args.since,
        args.until,
        load_prices(args.prices),
        opened=opened,
        coordinator_idle=idle,
        supervisor_days=supervisor,
    )
    write_csv(args.out / "prs.csv", result.pr_rows)
    write_csv(args.out / "agents.csv", result.agent_rows)
    write_csv(args.out / "coordinator_days.csv", result.coordinator_rows)
    write_csv(args.out / "summary.csv", result.summary_rows)
    write_csv(args.out / "context_split.csv", result.context_rows)
    write_csv(args.out / "top_commands.csv", result.command_rows)
    write_csv(args.out / "dollars_by_model.csv", result.model_rows)
    write_csv(args.out / "kinds.csv", result.kind_rows)
    if args.explain_waste:
        with args.explain_waste.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle, fieldnames=WASTE_EXPLAIN_FIELDS, lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(result.waste_rows)
    for row in result.summary_rows:
        print(f"{row['metric']}: {row['value']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
