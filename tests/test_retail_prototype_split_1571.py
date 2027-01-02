"""What one family's PR drew or added is told on that family's page, not on a shared one (#1571).

``docs/retail-prototype.md`` held one sentence that listed every family drawn to fill its picture,
and a run of pointers to every food added; ``docs/picture-styles.md`` listed every kit and module
of looks. Each new PR extended the same lines, so 36 open PRs conflicted there. Each family's words
are now one ``**In short:**`` line on its own page under ``docs/retail-prototype/``, and the shared
page gives the ``grep`` that lists them.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "docs" / "retail-prototype.md"
STYLES = ROOT / "docs" / "picture-styles.md"
PAGES = ROOT / "docs" / "retail-prototype"
LABEL = "**In short:**"

#: The family pages each shared page cites for a rule it states. Take one out when its citation
#: goes; a PR's own page is never added.
CITED = {
    PAGE: {
        "eyewear-1520",
        "fill-floor-1373",
        "gift-mugs-1522",
        "gloves-sections-1521",
        "juice-children-299",
        "label-lists-1518",
        "range-names-851",
        "safety-boots-two-sections-1519",
        "shoe-sizes-colors-935",
        "shoppers-1131",
        "silver-chef-1380",
    },
    STYLES: {"textured-looks-1559"},
}

MOVE = f"put it on your own page in docs/retail-prototype/, on one line that opens with {LABEL}"


def _linked(text: str) -> set[str]:
    return set(re.findall(r"\]\((?:docs/)?retail-prototype/([\w-]+)\.md", text))


def _told_redraws(text: str) -> list[str]:
    """Words that say how a family's picture was redrawn."""
    flat = " ".join(text.split())
    return re.findall(
        r"\bfill (?:their pictures?|(?:over |at least )?half)\b"
        r"|\b(?:are|is) (?:drawn )?(?:lit|textured)\b|\blit and shaded\b",
        flat,
    )


def _looks_modules(text: str) -> set[str]:
    return set(re.findall(r"\b(?:kit_textured\w*|\w+_looks)\b", text)) - {"textured_looks"}


def _short_lines(page: Path) -> list[str]:
    lines = page.read_text(encoding="utf-8").splitlines()
    return [ln for ln in lines if ln.startswith(LABEL)]


@pytest.mark.parametrize("page", [PAGE, STYLES], ids=lambda p: p.stem)
def test_a_shared_page_links_only_the_family_pages_it_cites(page: Path) -> None:
    linked = _linked(page.read_text(encoding="utf-8"))
    assert linked - CITED[page] == set(), f"docs/{page.name} lists a family: {MOVE}"
    assert CITED[page] - linked == set(), "no longer cited: take it out of CITED"


def test_the_shared_page_tells_no_redraw() -> None:
    assert _told_redraws(PAGE.read_text(encoding="utf-8")) == [], f"a family's redraw: {MOVE}"


def test_the_styles_page_names_no_familys_module_of_looks() -> None:
    assert _looks_modules(STYLES.read_text(encoding="utf-8")) == set(), f"a look: {MOVE}"


def test_the_shared_page_says_how_to_list_the_families() -> None:
    text = PAGE.read_text(encoding="utf-8")
    assert "](retail-prototype/)" in text
    assert "grep -rF '**In short:**' docs/retail-prototype/" in text


def test_each_familys_words_are_one_whole_line_of_its_page() -> None:
    told = {p.stem: lines for p in sorted(PAGES.glob("*.md")) if (lines := _short_lines(p))}
    assert len(told) >= 42, "the pages the lists moved to"
    assert [name for name, lines in told.items() if len(lines) > 1] == []
    assert [name for name, lines in told.items() if not lines[0].endswith(".")] == []


@pytest.mark.parametrize(
    "line",
    [
        "Pies (#1460):\n[retail-prototype/pies-1460.md](retail-prototype/pies-1460.md).",
        "food sold in a bag\n([food-bags-fill-1195](retail-prototype/food-bags-fill-1195.md)),",
    ],
)
def test_a_pointer_to_a_new_family_page_is_seen(line: str) -> None:
    assert len(_linked(line) - CITED[PAGE]) == 1


@pytest.mark.parametrize(
    "line",
    [
        "Sleepsuits and snowsuits are drawn lit and shaded and fill\nhalf the product area.",
        "desks and cushions fill their picture too",
        "fridges, freezers and dishwashers are drawn\nlit, in brushed steel",
        "jackets are drawn textured",
    ],
)
def test_a_redraw_told_without_a_link_is_seen(line: str) -> None:
    assert _told_redraws(line) != []


@pytest.mark.parametrize(
    "line", ["`kit_textured_sprays`", "in `bag_looks.LOOKS`", "its record by `suit_looks`"]
)
def test_a_familys_module_of_looks_is_seen(line: str) -> None:
    assert len(_looks_modules(line)) == 1
