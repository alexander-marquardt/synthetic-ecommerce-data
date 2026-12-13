"""Read the ``File-Size-Exception:`` lines of a rendered PR body (#10091, #10966).

``scripts/check_file_size.py`` owns the verdict and the rule, and names the
targets a line may still clear: a cap, never a file (#15405). This module reads
which targets a body declares, as GitHub renders it, so a line in an HTML
comment, a fenced block or wholly inside a code span declares nothing. Moved out
of the gate whole when it reached its own cap (#15405); the rule and the data
behind it: Docs: file-size-budget.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# The rendered-body reader lives with the docs-impact gate; imported, not copied.
_GITHUB_SCRIPTS = Path(__file__).resolve().parent.parent / ".github" / "scripts"
if str(_GITHUB_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_GITHUB_SCRIPTS))

from check_docs_impact import _blocks, _Element  # noqa: E402  (path set up above)
from check_review_verdict import parse_html  # noqa: E402  (as above)

_LABEL_RE = re.compile(r"^\s*file-size-exception\s*:(?P<rest>.*)$", re.IGNORECASE)
#: The label's name anywhere in the body as written, colon or no colon (``**label**:``
#: renders to a line that reads). A body without it is not rendered
#: (:func:`render_when_labelled`): the Markdown API spends the shared REST quota.
_RAW_LABEL_RE = re.compile(r"file-size-exception", re.IGNORECASE)
_EXCEPTION_RE = re.compile(r"^\s*(?P<target>\S+)\s+(?:—|–|--?)\s*(?P<reason>.*?)\s*$")
_HAS_CONTENT_RE = re.compile(r"[^\W_]")


# A code span's text is fenced in these marks, so the target alone may sit in one.
_SPAN_OPEN, _SPAN_CLOSE = "\x02", "\x03"
_SPAN_TARGET_RE = re.compile(
    rf"^\s*{_SPAN_OPEN}(?P<target>[^{_SPAN_OPEN}{_SPAN_CLOSE}\s]+){_SPAN_CLOSE}"
    r"\s+(?:—|–|--?)\s*(?P<reason>.*?)\s*$"
)


def _lines_with_spans(node: _Element) -> list[str]:
    """Like ``_text_lines``, but an inline code span is kept, fenced in marks.

    GitHub renders a bare ``__init__`` as bold, so a path with a dunder can only
    be written in backticks. A fenced block (``pre``) and a line that opens in a
    span stay unread: the line's label no longer starts the line (#10091, F1).
    """
    parts: list[str] = []

    def walk(element: _Element) -> None:
        for child in element.children:
            if isinstance(child, str):
                parts.append(child)
            elif child.tag == "code":
                parts.append(_SPAN_OPEN + "".join(_all_text(child)) + _SPAN_CLOSE)
            elif child.tag in {"pre", "ul", "ol", "p", "li"}:
                continue
            else:
                walk(child)

    walk(node)
    return "".join(parts).splitlines()


def _all_text(node: _Element) -> list[str]:
    return [
        part if isinstance(part, str) else "".join(_all_text(part))
        for part in node.children
    ]


#: The words the printed exception line ends in, for the agent to replace (#10966).
#: A reason that still holds them explains nothing, so it declares nothing.
WHY_PLACEHOLDER = "(say why)"


def declared_targets(html: str) -> set[str]:
    """The targets of every well-formed ``File-Size-Exception:`` line.

    The target is plain text or one code span; the rest of the line must be plain.
    """
    targets: set[str] = set()
    for block in _blocks(parse_html(html)):
        for raw in _lines_with_spans(block):
            label = _LABEL_RE.match(raw)
            if not label:
                continue
            rest = label.group("rest")
            parsed = _SPAN_TARGET_RE.match(rest) or _EXCEPTION_RE.match(rest)
            if (
                parsed
                and _HAS_CONTENT_RE.search(parsed.group("reason"))
                and WHY_PLACEHOLDER not in parsed.group("reason")
            ):
                targets.add(parsed.group("target"))
    return targets
