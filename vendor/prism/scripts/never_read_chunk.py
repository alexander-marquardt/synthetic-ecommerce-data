#!/usr/bin/env python3
"""Which lines of a ``##`` chunk marked never-read read as a rule (#9990, #15622).

A chunk whose first non-blank line is ``<!-- never-read: <reason> -->`` is data
a script parses or renders, not a rule, so no reading list holds it. A line in
it that states a rule would be read by no one. Three kinds of line are data:
the marker line itself, the rows of a table, and the lines of a
``BEGIN GENERATED`` region a script renders into the page (#15622).

``scripts/review_rules_for.py`` finds the marked chunks and refuses every line
this module names. It imports nothing of the router, so the router imports it;
it was split out of that over-cap file (#15405).
"""

from __future__ import annotations

import re
from collections.abc import Sequence

#: A chunk's marker line: the chunk is data, not a rule, and says why (#9990).
MARKER = re.compile(r"^<!--\s*never-read:\s*\S.*?-->\s*$")
#: The lines that open and close a region a script renders into a page.
GENERATED_BEGIN = "<!-- BEGIN GENERATED:"
GENERATED_END = "<!-- END GENERATED:"


def rule_lines(
    lines: Sequence[str], first_line: int, last_line: int, rule: re.Pattern[str]
) -> list[int]:
    """The numbers of a chunk's lines that match *rule* and are not data.

    *lines* is the whole file, and the chunk runs from its heading at
    *first_line* to *last_line*, both counted from 1. The heading is not read.
    """
    out = []
    generated = False
    for number in range(first_line + 1, last_line + 1):
        line = lines[number - 1]
        if line.startswith(GENERATED_BEGIN):
            generated = True
        elif line.startswith(GENERATED_END):
            generated = False
        elif (
            not generated
            and rule.search(line)
            and not line.lstrip().startswith("|")
            and not MARKER.match(line)
        ):
            out.append(number)
    return out
