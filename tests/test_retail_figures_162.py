"""The retail build's measured totals are build output, not prose (gen#162, as #115 did for #103).

The styles, SKUs, per-department and per-grocery-family counts, the grocery attribute-value
counts and the near-duplicate rate move with every grocery or type pull request. Typed into
a test, the README or a docstring, each such PR restated them in about ten places and
conflicted with its siblings on every one.

``domains/retail/retail_figures.py`` measures them from the tree (gen#536: nothing
is committed, ``figures()`` is measured once per test run). These tests hold the two ends: the
measurement is shared by a run's workers, and no test, doc or source comment restates a total in
it. Invariants keep their own asserts elsewhere: no twins in a family, every allergen derived
from the ingredients, and the caps.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import retail_figures

ROOT = Path(__file__).resolve().parents[1]


#: A retail feature's own reference page (gen#513), read like the page it left.
PROTOTYPE_PAGES = tuple(
    f"docs/retail-prototype/{page.name}"
    for page in sorted((ROOT / "docs" / "retail-prototype").glob("*.md"))
)

#: Where the totals used to be typed. A file that quotes one again conflicts with every
#: grocery or type PR again. This module and ``retail_figures.py`` are the only places a
#: total may be named, and they name none.
QUOTING = (
    "README.md",
    "docs/data-model.md",
    "docs/retail-prototype.md",
    *PROTOTYPE_PAGES,
    "src/synthetic_ecommerce_data/domains/retail/scale.py",
    "src/synthetic_ecommerce_data/domains/retail/grocery.py",
    "tests/test_grocery_154.py",
    "tests/test_grocery_beer_oranges_161.py",
    "tests/test_grocery_ingredients_154.py",
    "tests/test_output_standard.py",
    "tests/test_retail_color_words.py",
    "tests/test_retail_distractors.py",
    "tests/test_retail_drawing_honesty.py",
    "tests/test_retail_grocery_in_scale_154.py",
    "tests/test_retail_image_release.py",
    "tests/test_retail_scale.py",
)

#: Constants that tune the build, not totals it measures: a small total that happens to equal
#: one (gen#200's 40 household styles and ``ATTEMPTS = 40``, gen#626's ``LEAF_RANKS = 40`` and
#: ``RETRIES = 4``, gen#956's 13 departments and the 13 cups-plural styles) is a collision, not
#: a quotation.
TUNING = ("ATTEMPTS", "DEPARTMENTS", "LEAF_RANKS", "RETRIES")


#: Sections of a quoting file that report the INDUSTRIAL build. Their figures (a bearing count of
#: 11,340) are not retail totals and may equal one by chance, so the guard does not read them;
#: a retail PR must never bend its data to dodge such a collision. Keyed by file, by heading line.
INDUSTRIAL_SECTIONS = {"README.md": ("### The 100K catalog",)}

#: Phrases of a quoting file that state a figure of the reference CORPUS, not of the build. The
#: build's rates move with every catalogue slice and may round to the same percentage by chance
#: (the grid-clone rate reached 10.89%, #956; the non-grocery near-duplicate rate 0.43%, #1170),
#: so each phrase is blanked; a retail PR must never bend its data or the corpus's measured
#: figure to dodge such a collision. Keyed by file.
CORPUS_FIGURES = {
    "README.md": (
        "The corpus measures 10.89% of records",
        "parents (about 0.43%) matches the 87 in 20,000 documents",
    ),
    # A picture's painted share of the product area (picture_fill_1129.measure), not a build
    # rate: the hangers' 0.0% and the coat stand's 0.4% before #1212 rounded to the grocery and
    # non-grocery near-duplicate rates.
    "docs/retail-prototype/goods-fill-1212.md": (
        "| hangers | 12 | 0.0% |",
        "| coat_stand | 6 | 0.4% |",
    ),
    # The same painted share (gen#1209): the 3-tier marble run's 15.5% before rounds to the
    # derivable styles' picture-sharing rate once gen#1023 folds one range's styles together.
    "docs/retail-prototype/toys-fill-1209.md": (
        "| Marble Run | marble_run | 3 tiers | 8 | 15.5% |",
    ),
    # The same painted share (gen#1210): the soundbar's 15.7% rounds to the derivable rate, and
    # the two chargers' 15.7% before to the non-grocery picture-sharing rate.
    "docs/retail-prototype/electronics-fill-1210.md": (
        "| Soundbar | 50 | 15.7% / 23.6% / 23.6% | 34.8% / 56.2% / 72.8% |",
        "| Charger | 98 | 15.7% / 16.3% / 30.8% | 54.8% / 57.1% / 60.8% |",
        "| Car Charger | 52 | 15.7% / 17.7% / 19.7% | 54.8% / 58.2% / 61.5% |",
    ),
    # The same painted share (gen#1372): champagne's 15.7% rounds to that sharing rate too.
    "docs/retail-prototype/home-furniture-fill-1372.md": (
        "| Champagne | 36 | 15.7%, 17.2% | 15.7%, 17.2% |",
    ),
    # The range the derivable styles' picture sharing took over six seeds (gen#1023), beside its
    # ceiling: the redrawn tops (gen#1189) moved the non-grocery rate at seed 0 to its upper end.
    "tests/test_retail_scale.py": ("most it reached at seeds 0 to 5 (from 15.4% to 15.6%) once",),
    # A count of the industrial catalogue; the grocery styles that share a picture are four too.
    "docs/retail-prototype/misspelled-words-944.md": ("titles only 4 SKUs with `pliers`",),
    # A test's floor on the jewellery range, not a build total: Automotive reached exactly 2,300
    # SKUs with gen#1450's car accessories.
    "docs/retail-prototype/jewellery-1113.md": ("holds a floor of 2,300 SKUs on the range",),
    # The party games that hold the word (#1120), not the foods that hold "vanilla", which the snack
    # kinds of gen#1517 brought to the same count.
    "docs/retail-prototype/video-games-1120.md": ('(101 and 87 styles hold "party")',),
}


def _scoped(path: str, text: str) -> str:
    """``text`` with each industrial section and corpus phrase blanked, so a line number stays true.

    A section runs from its heading to the next heading of any level. A heading or phrase that is
    no longer there fails, so a reworded one cannot silently widen or narrow what the guard reads.
    """
    for phrase in CORPUS_FIGURES.get(path, ()):
        assert phrase in text, f"{path}: the corpus phrase {phrase!r} is gone; update it"
        text = text.replace(phrase, " " * len(phrase))
    lines = text.split("\n")
    for heading in INDUSTRIAL_SECTIONS.get(path, ()):
        assert heading in lines, f"{path}: the industrial section {heading!r} is gone; update it"
        start = lines.index(heading)
        after = range(start + 1, len(lines))
        end = next((i for i in after if lines[i].startswith("#")), len(lines))
        lines[start:end] = [""] * (end - start)
    return "\n".join(lines)


@pytest.fixture(scope="module")
def stats(retail_figures_measured: dict) -> dict:
    return retail_figures_measured


def _numbers(node: object, path: str = "") -> dict[str, int | float]:
    """Every leaf of the figures by its dotted path (a department or a family is a key)."""
    if isinstance(node, dict):
        found: dict[str, int | float] = {}
        for name, child in node.items():
            found.update(_numbers(child, f"{path}.{name}"))
        return found
    return {path.lstrip("."): node}  # type: ignore[dict-item]


def _quotations(stats: dict) -> dict[str, str]:
    """Each measured total as a test or prose would spell it, by the figure it quotes.

    A number of four digits or more is refused anywhere (``90071``, ``90_071``, ``90,071``).
    A shorter one collides with ordinary numbers, so it is refused only as the value of a
    constant (``AUTHORED = 328``) or in front of the noun it counts (``328 authored styles``).
    A rate is refused as a percentage (``3.5%``).
    """
    patterns: dict[str, str] = {}
    for name, value in _numbers(stats).items():
        if name.startswith(
            (
                "departments.",
                "grocery_families.",
                "grocery_tier_50k.families.",
                "templates.type_specs.",
            )
        ):
            # Read at run time, never typed (see test_the_per_family_counts_add_up). The type
            # specs' own total (gen#351) moves with every type added, so a prose number that
            # happens to equal it is a collision, not a quotation.
            continue
        if isinstance(value, float):
            for places in (1, 2):
                text = f"{value * 100:.{places}f}"
                patterns[f"{name}@{places}"] = rf"(?<![\d.]){re.escape(text)}\s*%"
        elif value >= 1000:
            # A standard's number is not a total: "ISO 4014" is a bolt standard (the README),
            # and so is "ASTM F2329" (a total of 2329 styles collided with it, gen#510).
            # A date is not a total either: a count that reaches 2026 collided with every
            # ISO date of the README ("2026-09-28"), so a figure followed by "-MM-DD" is skipped.
            # A figure glued to a letter is part of a name, "iso4035def.csv" (a total of 4035
            # derived styles collided with it, #851). A figure after a host and a colon is a
            # port, "http://127.0.0.1:9201" (a total of 9201 styles collided with it, gen#965).
            # A signed figure is a slice's delta, not a total: "slice 2b (+1,052)" (a total of
            # 1052 Garden styles collided with it, gen#961).
            # A figure after "#" is a hex color, "#34466e" (a total of 34466 styles collided
            # with it, gen#1130). A figure hyphenated to a word ends a name, the issue number of a
            # doc's "pouches-fill-1194.md" (a total of 1194 Office & School styles collided with
            # it, #1450).
            plain = (
                rf"(?<!#)(?<!ISO )(?<!DIN )(?<!ASTM F)(?<!\d:)(?<![\d.,_+A-Za-z])(?<![A-Za-z]-)"
                rf"{value}(?![\d,_])"
                r"(?!-\d{2}-\d{2})"
            )
            grouped = rf"(?<![\d.,_+]){value:,}(?!\d)|(?<![\d.,_+]){value:_}(?!\d)"
            patterns[name] = f"{plain}|{grouped}"
        else:
            noun = r"(?:authored\s+|deep-SKU\s+|grocery\s+)?(?:styles?|SKUs?|images?)\b"
            patterns[name] = (
                rf"^(?!(?:{'|'.join(TUNING)})\b)[A-Z][A-Z_]+\s*=\s*{value}\b(?!\.\d)"
                rf"|(?<![\d.,_]){value}\s+{noun}"
            )
    return patterns


def test_the_per_type_spec_aggregate_is_not_a_quoted_total(stats: dict) -> None:
    """``templates.type_specs`` moves with every type added (gen#351), so a prose number that
    happens to equal it is a collision. It is read at run time, never typed."""
    assert not [n for n in _quotations(stats) if n.startswith("templates.type_specs")]


def test_one_measurement_is_shared_through_the_cache_directory(tmp_path, monkeypatch) -> None:
    """A worker that finds the run's ``figures.json`` reads it; the first one writes it."""
    calls = []

    def measured() -> dict:
        calls.append(1)
        return {"ceiling": {"skus": 7}}

    monkeypatch.setenv(retail_figures.CACHE_ENV, str(tmp_path))
    monkeypatch.setattr(retail_figures, "measure", measured)
    for _ in range(2):
        monkeypatch.setattr(retail_figures, "_MEMO", {})
        assert retail_figures.figures() == {"ceiling": {"skus": 7}}
    assert len(calls) == 1
    assert json.loads((tmp_path / "figures.json").read_text("utf-8")) == {"ceiling": {"skus": 7}}


def test_without_a_cache_directory_the_figures_are_measured_in_process(monkeypatch) -> None:
    monkeypatch.delenv(retail_figures.CACHE_ENV, raising=False)
    monkeypatch.setattr(retail_figures, "_MEMO", {})
    monkeypatch.setattr(retail_figures, "measure", lambda: {"ceiling": {"skus": 3}})
    assert retail_figures.figures() == {"ceiling": {"skus": 3}}


def test_the_per_family_counts_add_up(stats: dict) -> None:
    """The family and department counts are read from the file, so they must cover the build."""
    groc = stats["ceiling"]["grocery"]
    families = stats["grocery_families"].values()
    assert sum(f["styles"] for f in families) == groc["styles"]
    assert sum(f["skus"] for f in families) == groc["skus"]
    assert groc == stats["templates"]["grocery"]
    assert sum(stats["departments"].values()) == stats["ceiling"]["non_grocery"]["styles"]


@pytest.mark.parametrize("path", QUOTING)
def test_no_test_or_doc_restates_a_total_the_build_measures(stats: dict, path: str) -> None:
    text = _scoped(path, (ROOT / path).read_text("utf-8"))
    quoted = sorted(
        f"{figure} ({match.group(0)!r}, line {text.count(chr(10), 0, match.start()) + 1})"
        for figure, pattern in _quotations(stats).items()
        for match in re.finditer(pattern, text, re.MULTILINE)
    )
    assert quoted == [], (
        f"{path} restates totals the retail build measures: {quoted}. Read them with "
        f"retail_figures.figures() (or the retail_figures_measured fixture) instead"
    )


def test_an_iso_date_is_not_a_restated_total() -> None:
    """A measured total that equals a year (2026) is not found in "2026-09-28", yet is still
    found when typed as a count."""
    pattern = _quotations({"ceiling": {"styles": 2026}})["ceiling.styles"]
    assert not re.search(pattern, "(maintainer ruling, 2026-09-28) and 2026-10-07")
    assert re.search(pattern, "The ceiling is 2026 styles")
    assert re.search(pattern, "CAPACITY = 2026-")  # a bare figure is still a figure
    assert not re.search(pattern, "the records (`iso2026def.csv`)")  # a name, not a figure


def test_a_doc_name_ending_in_its_issue_number_is_not_a_restated_total() -> None:
    pattern = _quotations({"ceiling": {"styles": 1194}})["ceiling.styles"]
    assert not re.search(pattern, "([pouches-fill-1194](retail-prototype/pouches-fill-1194.md))")
    assert re.search(pattern, "Office & School holds 1194 styles")
    assert re.search(pattern, "styles - 1194")


def test_the_guard_catches_a_restated_total(stats: dict) -> None:
    """Plants: each way a total was typed before is found by the patterns above."""
    plants = {
        "ceiling.skus": f"CAPACITY = (6_904, {stats['ceiling']['skus']:_})",
        "ceiling.styles": f"The ceiling is {stats['ceiling']['styles']:,} styles",
        "templates.authored.styles": f"AUTHORED = {stats['templates']['authored']['styles']}",
        "templates.main_food.styles": f"keeps {stats['templates']['main_food']['styles']} styles",
        "near_duplicates.grocery@1": f"(measured {stats['near_duplicates']['grocery'] * 100:.1f}%)",
    }
    patterns = _quotations(stats)
    missed = [
        name
        for name, text in plants.items()
        if not any(
            re.search(p, text, re.MULTILINE) for key, p in patterns.items() if key.startswith(name)
        )
    ]
    assert missed == []


def test_an_industrial_section_is_not_read_but_a_retail_figure_still_is(stats: dict) -> None:
    """An industrial figure equal to a retail total is let through; a stale retail one is not."""
    total = f"{stats['ceiling']['skus']:,}"
    corpus = ". ".join(CORPUS_FIGURES["README.md"])  # the file's corpus phrases must be there too
    doc = f"# R\n\n{corpus}.\n\n### The 100K catalog\n\n{total} bearings\n\n## Brands\n\n"
    patterns = _quotations(stats)

    def hits(text: str) -> list[str]:
        return [k for k, p in patterns.items() if re.search(p, text, re.MULTILINE)]

    scoped = _scoped("README.md", doc)
    assert hits(doc) and hits(scoped) == []
    assert scoped.count("\n") == doc.count("\n")
    assert hits(_scoped("README.md", doc + f"The ceiling is {total} SKUs.")) != []


def test_an_astm_standard_number_is_not_a_quoted_total(stats: dict) -> None:
    """``ASTM F2329`` is a galvanizing standard, not the count of styles that once equalled it
    (gen#510); the same number typed on its own is still refused."""
    number = stats["ceiling"]["styles"]
    pattern = _quotations(stats)["ceiling.styles"]
    assert re.search(pattern, f"hot-dip galvanizing (ASTM F{number})", re.MULTILINE) is None
    assert re.search(pattern, f"the ceiling is {number} styles", re.MULTILINE)


@pytest.mark.parametrize("phrase", CORPUS_FIGURES["README.md"])
def test_a_corpus_figure_is_not_read_but_the_same_rate_elsewhere_still_is(phrase: str) -> None:
    """The README's corpus sentence is let through when a build rate rounds to its figure (#956,
    #1170); the same percentage typed anywhere else in the file is still refused."""
    others = ". ".join(p for p in CORPUS_FIGURES["README.md"] if p != phrase)
    figure = re.search(r"\d+\.\d+(?=%)", phrase).group(0)  # type: ignore[union-attr]
    patterns = _quotations({"near_duplicates": {"rate": float(figure) / 100}})

    def hits(text: str) -> list[str]:
        return [k for k, p in patterns.items() if re.search(p, text, re.MULTILINE)]

    industrial = INDUSTRIAL_SECTIONS["README.md"][0]  # the file's section heading must be there
    doc = f"# R\n\n{phrase} carrying no image.\n\n{others}.\n\n{industrial}\n\n## Brands\n"
    scoped = _scoped("README.md", doc)
    assert hits(doc) and hits(scoped) == []
    assert scoped.count("\n") == doc.count("\n")
    assert scoped.index("carrying") == doc.index("carrying")  # blanked in place, same columns
    assert hits(_scoped("README.md", doc + f"The build measures {figure}% grid clones.\n")) != []
    with pytest.raises(AssertionError, match="corpus phrase"):
        _scoped("README.md", f"# R\n\nReworded.\n\n{others}.\n\n{industrial}\n")
