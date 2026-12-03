"""The PR template asks for a ``What this could break:`` line (synthetic-ecommerce-data#1043).

A change that breaks code reading what it changed merged unseen in agent-ops about once per 11
merges; its PR body now names what else the change could affect (agent-ops#1943). The generator's
pull requests get the same line from ``.github/pull_request_template.md``: the line names the
callers, data, jobs or repos the change could affect, or says ``nothing outside <scope>`` and why.
The template leaves a placeholder in it, so a body opened from it says nothing until the author
fills it in; a later slice of #1043 makes CI refuse a body whose line is still that placeholder.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / ".github" / "pull_request_template.md"
README = ROOT / "README.md"
COULD_BREAK = "What this could break:"

_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)


def could_break_line(body: str) -> str | None:
    """The value of the first ``What this could break:`` line outside an HTML comment, or None."""
    text = _COMMENT_RE.sub("", body)
    found = re.search(r"^[ \t]*" + re.escape(COULD_BREAK) + r"(?P<value>.*)$", text, re.M)
    return None if found is None else found.group("value").strip()


def test_the_template_asks_for_the_could_break_line() -> None:
    value = could_break_line(TEMPLATE.read_text(encoding="utf-8"))
    where = TEMPLATE.relative_to(ROOT)
    assert value is not None, f"{where} has no `{COULD_BREAK}` line outside a comment"
    assert value.startswith("<") and value.endswith(">"), (
        f"the template's `{COULD_BREAK}` value should be a placeholder to replace, got {value!r}"
    )
    assert "nothing outside <scope>" in value, "the placeholder names the `nothing outside` form"


def test_a_line_inside_a_comment_does_not_count() -> None:
    assert could_break_line(f"<!-- {COULD_BREAK} the tests -->\n") is None
    assert could_break_line(f"{COULD_BREAK} the golden catalog\n") == "the golden catalog"


def test_the_readme_names_the_template_and_the_line() -> None:
    text = README.read_text(encoding="utf-8")
    assert ".github/pull_request_template.md" in text
    assert f"`{COULD_BREAK}`" in text
