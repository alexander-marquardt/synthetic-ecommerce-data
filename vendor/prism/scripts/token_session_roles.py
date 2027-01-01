"""Which kind of top-level session a transcript is, from its first prompt.

A top-level ``<session>.jsonl`` file is a coordinator session, a VM supervisor
session (#12560), or a v3 job: v3 starts each job as a top-level session, not
a ``subagents/`` file, so make_brief's ``BRIEF (<kind>) — <repo>`` header is
what makes it an agent (#16302). ``scripts/token_baseline.py`` reads these
roles; they live here so it does not grow (#15405).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

# The study read at most this much of a brief; attribution keeps the bound so
# a number deep in a pasted rulebook cannot outvote the task line.
BRIEF_CHARS = 1200


def _message_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(
            block.get("text", "") for block in content if isinstance(block, dict)
        )
    return ""


# A VM supervisor session starts in the same directory as the coordinator, so
# only its first prompt tells them apart (#12560): the start script names it a
# "VM supervisor session", or the prompt points at the worker notes.
SUPERVISOR_PROMPT = re.compile(
    r"VM supervisor session|vm/worker\.md|worker session on this VM|session worker only"
    r"|vm-supervisor-\d+ tick:"
    r"|\A\s*tick: run msg\.py read"
)


# How a v3 job opens: make_brief's header. v3 starts each job as a top-level
# session, not a sub-agent file, so this line is what makes it an agent (#16302).
# A kind may hold a space: v3/challenge.py opens `BRIEF (depends challenge) — `.
# A header that names no repository after the dash is this one's job too: a lane
# review, an adhoc or advisory brief, and the criteria brief (#18006).
JOB_BRIEF = re.compile(
    r"BRIEF \([\w -]+\) \N{EM DASH} (?:elastic/prism(?![-\w])|(?![\w.-]+/)\S)"
)
# The same header for any repository: a sister repository's job is no
# coordinator session, and no agent of this repository either.
ANY_JOB_BRIEF = re.compile(r"BRIEF \([\w -]+\) \N{EM DASH} [\w.-]+/[\w.-]+")
JOB_ROLES = ("job", "job_elsewhere")


def session_role(path: Path) -> str:
    """``job``, ``job_elsewhere``, ``supervisor`` or ``coordinator``, from the
    first user prompt (#12560, #16302)."""
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if record.get("type") == "user":
                text = _message_text((record.get("message") or {}).get("content"))
                head = text[:BRIEF_CHARS].lstrip()
                if JOB_BRIEF.match(head):
                    return "job"
                if ANY_JOB_BRIEF.match(head):
                    return "job_elsewhere"
                found = SUPERVISOR_PROMPT.search(head)
                return "supervisor" if found else "coordinator"
    return "coordinator"


def coordinator_files(transcripts: Path) -> list[Path]:
    return sorted(transcripts.glob("*.jsonl"))


def agent_files(transcripts: Path) -> list[Path]:
    return sorted(transcripts.glob("*/subagents/*.jsonl"))


def job_files(transcripts: Path) -> list[Path]:
    """The top-level sessions that are v3 jobs of this repository (#16302)."""
    return [p for p in coordinator_files(transcripts) if session_role(p) == "job"]


def agent_transcripts(transcripts: Path) -> list[Path]:
    """Every transcript that is one agent of this repository: the sub-agent
    files, then the v3 job sessions (#18006). A sister repository's job is left
    out, and so is every coordinator and supervisor session."""
    return [*agent_files(transcripts), *job_files(transcripts)]
