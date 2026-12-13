"""What one agent tool call read off disk: the file, and whether it asked for a range.

``token_baseline.py`` counts the characters of reads with no range in its
``read_chars_unranged`` column, and ``read_replay.py`` replays those reads
against outline-first reading (#10539). Both ask this module, so the column
and the replay agree on which read was whole.

A read is a ``Read`` call or a Bash line that is one lone ``cat``, ``sed -n``
or ``head`` of one file: no pipe, no redirection of standard output, nothing
chained after it except setup (``cd``, ``source``) and wrappers
(``agent_run``). ``cat f | grep x`` is not a read of ``f``: its result is the
grep's. A read is unranged when it names no lines: a ``Read`` with neither
``offset`` nor ``limit``, or a ``cat``. ``sed -n 'A,Bp'`` and ``head -n N`` are
ranges. Only the path is returned, never the command's other text.
"""

from __future__ import annotations

import os
import re
import shlex
from typing import NamedTuple

# The Read tool's default page when it is given no limit.
READ_DEFAULT_LIMIT = 2000
HEAD_DEFAULT_LINES = 10
SETUP = frozenset({"cd", "source", ".", "export", "set", "pushd", "unset"})
WRAPPERS = frozenset({"agent_run", "time", "env", "nohup", "command", "exec"})
ENV_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
CHAIN = re.compile(r"&&|\|\||;|\n")
STDERR_REDIRECT = re.compile(r"^\d>")
SED_RANGE = re.compile(r"^(\d+)(?:,(\d+|\$))?p$")
HEAD_COUNT = re.compile(r"^-(?:n)?(\d+)$|^--lines=(\d+)$")
# A last line for an open range (`sed -n '40,$p'`): past any file read here.
TO_END = 10**9


class FileRead(NamedTuple):
    """The path a call read, and its first and last line (None: the whole file)."""

    path: str
    first: int | None
    last: int | None

    @property
    def unranged(self) -> bool:
        return self.first is None


def file_read_of(tool: str, tool_input: object) -> FileRead | None:
    """The file a tool call read, or None when it is not a read of one file."""
    if not isinstance(tool_input, dict):
        return None
    if tool == "Read":
        path = tool_input.get("file_path")
        if not isinstance(path, str) or not path:
            return None
        offset, limit = tool_input.get("offset"), tool_input.get("limit")
        if offset is None and limit is None:
            return FileRead(path, None, None)
        first = max(1, _int(offset, 1))
        return FileRead(path, first, first + _int(limit, READ_DEFAULT_LIMIT) - 1)
    command = tool_input.get("command")
    if tool != "Bash" or not isinstance(command, str):
        return None
    tokens = _lone_command(command)
    if not tokens:
        return None
    name = os.path.basename(tokens[0])
    args = tokens[1:]
    if name == "cat":
        files = [a for a in args if not a.startswith("-")]
        return FileRead(files[0], None, None) if len(files) == 1 else None
    if name == "sed":
        return _sed(args)
    if name == "head":
        return _head(args)
    return None


def is_unranged_read(tool: str, tool_input: object) -> bool:
    read = file_read_of(tool, tool_input)
    return read is not None and read.unranged


def _int(value: object, default: int) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) else default


def _lone_command(command: str) -> list[str] | None:
    """The tokens of the line's one real command, or None.

    None when there is a pipe, a redirection of standard output or input, or
    more than one real command; setup and wrappers do not count.
    """
    real: list[list[str]] = []
    for segment in CHAIN.split(command):
        if "|" in segment:
            return None
        try:
            tokens = shlex.split(segment, posix=True)
        except ValueError:
            return None
        tokens = [t for t in tokens if not STDERR_REDIRECT.match(t)]
        while tokens and (ENV_ASSIGNMENT.match(tokens[0]) or tokens[0] in WRAPPERS):
            tokens = tokens[1:]
        if not tokens or tokens[0] in SETUP:
            continue
        if any(">" in t or t.startswith("<") for t in tokens):
            return None
        real.append(tokens)
    return real[0] if len(real) == 1 else None


def _sed(args: list[str]) -> FileRead | None:
    if "-n" not in args:
        return None
    rest = [a for a in args if a != "-n"]
    if len(rest) != 2 or rest[1].startswith("-"):
        return None
    match = SED_RANGE.match(rest[0])
    if not match:
        return None
    first = int(match.group(1))
    end = match.group(2)
    last = first if end is None else TO_END if end == "$" else int(end)
    return FileRead(rest[1], first, last)


def _head(args: list[str]) -> FileRead | None:
    count = HEAD_DEFAULT_LINES
    files: list[str] = []
    pending_n = False
    for arg in args:
        if pending_n:
            if not arg.isdigit():
                return None
            count, pending_n = int(arg), False
        elif arg == "-n":
            pending_n = True
        elif match := HEAD_COUNT.match(arg):
            count = int(match.group(1) or match.group(2))
        elif arg.startswith("-"):
            return None
        else:
            files.append(arg)
    return FileRead(files[0], 1, count) if len(files) == 1 else None
