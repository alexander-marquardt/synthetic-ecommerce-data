"""A feature PR adds a file; it never appends a line to a shared registry (gen#513).

On 2026-10-18, 16 of the 21 open PRs conflicted with main. Once the rolled stats files stopped
being committed (#373), what conflicted was a set of registries that each feature appended one
entry to: an import line and an id set in ``scale.py``, a row and a kind in the decoy tables, a
line in a legacy type list (gone since #537). ``scripts/check_no_registry_append.py`` (the
``no-derived-files`` job) refuses a diff that nets a line of one of those shapes and names the
new-file form that replaces it. A registry is in its table only while it has such a form, so the
check never refuses what has no alternative. These tests plant the appended line in a throwaway
repository, hold the table to its own examples, and read the workflow and the guide that name the
form.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
WORKFLOW = ROOT / ".github" / "workflows" / "ci.yaml"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import check_no_registry_append as guard  # noqa: E402

RD = "src/synthetic_ecommerce_data/domains/retail"
SCALE = f"{RD}/scale.py"
DECOY_ROWS = f"{RD}/decoy_rows.py"
WORDS = f"{RD}/decoy_product_words.py"
WORD_TABLE = f"{RD}/decoy_word_table.py"
WORD_KINDS = f"{RD}/decoy_word_kinds.py"
HARNESS = "scripts/mutation_check.py"
PROTO = "docs/retail-prototype.md"
WORD_DOC = "docs/retail-product-word-decoys.md"
CLASS8 = "tests/test_retail_product_word_decoys_326.py"
GRAMMAR = f"{RD}/line_grammar.py"
SCALE_TESTS = "tests/test_retail_scale.py"
TYPE_GUIDE = "docs/adding-a-type.md"
BATCH_DOC = "docs/retail-catalog-batch-1.md"
APPAREL_TESTS = "tests/test_retail_apparel_decoys_311.py"
DETAILS = f"{RD}/details.py"
FIGURES = f"{RD}/retail_figures.py"
REGISTRY = f"{RD}/type_registry.py"
ORIENT = f"{RD}/orientation.py"
SPEC_OPTIONS = "tests/test_retail_type_options_413.py"
FOODS = f"{RD}/grocery_ingredients.py"
SHARED_LABELS = f"{RD}/grocery_foods/shared_labels.py"

#: (registry file, the line a feature used to append there, a word of the new-file form refusal)
APPENDS = {
    "harness-import": (HARNESS, "import mutation_rows_probe_513  # noqa: E402", "mutation_rows_"),
    "harness-wrapper": (HARNESS, "    *_wrap(mutation_rows_probe_513.ROWS),", "mutation_rows_"),
    "scale-import": (SCALE, "import probe_rows  # noqa: E402", "type_specs"),
    "scale-family-import": (SCALE, "    probe_rows,", "type_specs"),
    "scale-family-docs": (SCALE, "        *probe_rows.docs(),", "type_specs"),
    "figures-import": (FIGURES, "import probe_rows", "BUILD_SOURCES"),
    "figures-family-import": (FIGURES, "    probe_rows,", "BUILD_SOURCES"),
    "figures-family-docs": (FIGURES, '        "probe_rows": probe_rows.docs(),', "BUILD_SOURCES"),
    "build-source": (REGISTRY, '    "probe_rows",', "type_specs"),
    "scale-ids": (SCALE, "PROBE_IDS = frozenset(r.code for r in probe_rows.ROWS)", "type_specs"),
    "scale-rate-row": (SCALE, '    "Pets": 0.004, "Electronics": 0.001461,', "department_rates/"),
    "scale-rate-table": (SCALE, '_EXTRA_RATE = {"Pets": 4e-3}', "department_rates/"),
    "scale-rate-rebound": (
        SCALE,
        "DEPARTMENT_RATE = {**department_rates.rates(), **_PETS}",
        "department_rates/",
    ),
    "scale-rate-set": (SCALE, 'DEPARTMENT_RATE["Electronics"] = 0.002', "department_rates/"),
    "scale-rate-update": (SCALE, "DEPARTMENT_RATE.update(_PETS)", "department_rates/"),
    "scale-rate-merge": (SCALE, "DEPARTMENT_RATE |= _PETS", "department_rates/"),
    "scale-rate-annotated": (
        SCALE,
        "DEPARTMENT_RATE: dict[str, float] = dict(Home=0.009)",
        "department_rates/",
    ),
    "decoy-row": (
        DECOY_ROWS,
        '    _d("XZ01", "sofa", "Title", "Desc", "Red", 1, "red sofa", 720),',
        "feature_decoys",
    ),
    "decoy-kind": (
        DECOY_ROWS,
        '    "probe": Kind("Home", ("Home", "Soft"), "Cushion", "cushion", "Brand", 1.0),',
        "feature_decoys",
    ),
    "word-row": (
        WORDS,
        '    _s(99, "s_probe", "Title", "Desc", "Brown", "block", "Yoga Block"),',
        "feature_decoys",
    ),
    "decoy-import": (
        DECOY_ROWS,
        "from decoy_plural_rows import ROWS as PLURAL_ROWS",
        "feature_decoys",
    ),
    "decoy-splat": (
        DECOY_ROWS,
        "    *(_d(code, kind, title, desc, color, 9, plural, sold, ingredients=ing)",
        "feature_decoys",
    ),
    "word-table": (WORDS, "TABLE = (*TABLE, *_PROBE)", "feature_decoys"),
    "word-kinds": (WORDS, "NEW_KINDS.update(_PROBE_KINDS)", "feature_decoys"),
    "word-kind": (
        WORDS,
        '    "probe": Kind("Home", ("Home",), "Cushion", "cushion", "B", 1.0),',
        "feature_decoys",
    ),
    "word-d-open": (WORDS, "    _d(", "feature_decoys"),
    "word-table-row": (
        WORD_TABLE,
        '    _d(99, "s_probe", "Title", "Desc", "Brown", "block", "Yoga Block", _CAT),',
        "feature_decoys",
    ),
    "word-table-open": (WORD_TABLE, "    _d(", "feature_decoys"),
    "word-kinds-update": (WORD_KINDS, "NEW_KINDS.update(_PROBE_KINDS)", "feature_decoys"),
    "word-kinds-row": (
        WORD_KINDS,
        '    "probe": Kind("Home", ("Home",), "Cushion", "cushion", "B", 1.0),',
        "feature_decoys",
    ),
    "prototype-section": (PROTO, "### Probe feature (gen#999)", "docs/retail-prototype/"),
    "prototype-subsection": (PROTO, "#### A probe detail", "docs/retail-prototype/"),
    "word-doc-row": (
        WORD_DOC,
        "| red sofa | sofa | PLT-XZ01 | Sofa Throw | Throw | category |",
        "build_derived",
    ),
    "word-doc-section": (
        WORD_DOC,
        "**A probe feature (gen#999).** Text of the section.",
        "retail-product-word-decoys/<topic>",
    ),
    "true-node-row": (CLASS8, '    "probe": "Probes",', "decoy_true_nodes"),
    "grammar-family-row": (GRAMMAR, '    "Kettle": "appliance",', "line_grammar_families"),
    "grammar-family-group": (GRAMMAR, "    **dict.fromkeys(", "line_grammar_families"),
    "grammar-vocabulary": (GRAMMAR, 'CLEAN_LEADS = ("Gentle", "Total")', "line_grammar_families"),
    "grammar-branch": (GRAMMAR, '    elif fam == "cleaning":', "line_grammar_families"),
    "grammar-doc-bullet": (
        GRAMMAR,
        "- cleaning (floor cleaner): the brand, a plain word and a number.",
        "line_grammar_families",
    ),
    "scale-test": (
        SCALE_TESTS,
        "def test_a_cleaning_model_is_numbered(ceiling):",
        "test_retail_scale_",
    ),
    "type-guide-section": (TYPE_GUIDE, "## Nuts by the box (#999)", "docs/industrial-types/"),
    "batch-doc-section": (BATCH_DOC, "## A probe feature (gen#999)", "docs/retail-prototype/"),
    "batch-doc-row": (
        BATCH_DOC,
        "| red sofa | 1 color names a part | PLT-DXZ01 | Blue Sofa with Red Piping | decoy |",
        "build_derived",
    ),
    "apparel-test": (
        APPAREL_TESTS,
        "def test_a_probe_decoy_says_what_it_is(rows):",
        "test_retail_apparel_decoys_",
    ),
    "apparel-compound": (
        APPAREL_TESTS,
        '    "Probe Slippers", "Probe Clogs",',
        "decoy_real_compounds",
    ),
    "parts-entry": (DETAILS, '    "probe_coat": {"hem": TORSO_HEM},', "register_parts"),
    "parts-open": (DETAILS, '    "probe_coat": {', "register_parts"),
    "orientation-shape": (ORIENT, '    "kayak",', "orientations/<owner>.py"),
    "orientation-tuple": (
        ORIENT,
        'UPRIGHT: tuple[str, ...] = ("kayak",)',
        "orientations/<owner>.py",
    ),
    "orientation-entry": (ORIENT, '    "kayak": "upright",', "orientations/<owner>.py"),
    "spec-options-row": (
        SPEC_OPTIONS,
        '    "probe_mat": [Option("probe_mm", "probe", "Probe", "MMT")],',
        "tests/spec_options/<family>.py",
    ),
    "food-recipe": (FOODS, '    ("PIE", "Apple Pie"): "flour, apples",', "grocery_foods/<family>"),
    "food-small-print": (FOODS, '    "PIE": "salt, natural flavoring",', "grocery_foods/<family>"),
    "food-no-list": (FOODS, '                     "FIG", "KIW"})', "grocery_foods/<family>"),
    "food-merge": (FOODS, "HEAD |= PIE_INGREDIENTS", "grocery_foods/<family>"),
    "food-import": (
        FOODS,
        "from synthetic_ecommerce_data.domains.retail.grocery_pie_families import PIE_INGREDIENTS",
        "grocery_foods/<family>",
    ),
    "food-base-row": (FOODS, "blackberries: blackberry", "grocery_foods/<family>"),
    "shared-label-row": (SHARED_LABELS, "goat's milk: goat's milk", "grocery_foods/<family>"),
}

#: The registry files as they stand on main, each with a row an edit may change.
BASE = {
    HARNESS: "import argparse\n\nMUTATIONS = []\n",
    SCALE: "import json  # noqa: E402\nimport foo_rows  # noqa: E402\n",
    DECOY_ROWS: 'TABLE = (\n    _d("XS01", "sofa", "Sofa", "Desc", "Blue", 1, "red sofa"),\n)\n',
    WORDS: 'TABLE = (\n    _s(43, "s_x", "Block Heel", "Desc", "Brown", "block", "Yoga"),\n)\n',
    WORD_TABLE: 'TABLE = (\n    _d(1, "x", "T", "D", "Red", "q", "n", _CAT),\n)\n',
    WORD_KINDS: 'NEW_KINDS = {\n    "x": Kind("Home", ("Home",), "C", "c", "B", 1.0),\n}\n',
    PROTO: "# The retail prototype\n\n### Footwear\n\nA line of prose.\n",
    WORD_DOC: "# Decoys\n\nThe table is built.\n",
    CLASS8: "from decoy_true_nodes import TRUE_NODE\n\n\ndef test_x():\n    assert TRUE_NODE\n",
    GRAMMAR: 'FAMILIES = {\n    "Dishwasher": "appliance",\n}\n\n- sport: a lead word.\n',
    SCALE_TESTS: "def test_x(ceiling):\n    assert ceiling\n",
    TYPE_GUIDE: "# Adding a type\n\n## The steps\n\nA line of prose.\n",
    BATCH_DOC: "# Batch 1\n\n## Decoys\n\nA line of prose.\n",
    APPAREL_TESTS: (
        'WORDS = frozenset({\n    "Cami Bra",\n})\n\n\ndef test_x(rows):\n    assert rows\n'
    ),
    DETAILS: 'PARTS = {\n    "raincoat": {"hem": TORSO_HEM},\n}\n',
    ORIENT: 'ORIENTATION = {\n    **dict.fromkeys(ANY, "any"),\n}\n',
    FIGURES: "from x import (\n    export,\n)\n",
    REGISTRY: 'BUILD_SOURCES = (\n    "samples",\n    "foo_rows",\n)\n',
    SPEC_OPTIONS: "from spec_options import MOVED\n\n\ndef test_x():\n    assert MOVED\n",
    FOODS: "HEAD = grocery_foods.merged('HEAD')\n",
    SHARED_LABELS: 'BASE_ROWS = """\nsalt: salt\n"""\n',
}


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
         "-c", "commit.gpgsign=false", *args],
        capture_output=True,
        text=True,
    )  # fmt: skip
    assert done.returncode == 0, f"git {args}: {done.stderr}"
    return done.stdout.strip()


def _commit(repo: Path, message: str, files: dict[str, str]) -> str:
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "--allow-empty", "-m", message)
    return _git(repo, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path: Path) -> tuple[Path, str]:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-q", "-b", "main")
    base = _commit(root, "base", BASE)
    _git(root, "switch", "-q", "-c", "feature")
    return root, base


def _run(root: Path, base: str, capsys) -> tuple[int, str]:
    head = _git(root, "rev-parse", "HEAD")
    code = guard.main(["--root", str(root), "--base", base, "--head", head])
    return code, capsys.readouterr().out


def _append(root: Path, path: str, line: str, message: str = "feature") -> None:
    text = (root / path).read_text(encoding="utf-8")
    _commit(root, message, {path: text + line + "\n"})


@pytest.mark.parametrize("name", APPENDS)
def test_an_appended_registry_line_is_refused_and_names_the_new_file_form(repo, capsys, name):
    root, base = repo
    path, line, word = APPENDS[name]
    _append(root, path, line)
    code, out = _run(root, base, capsys)
    assert code == 1, f"{path}: {line!r} was let by"
    assert path in out
    assert word in out, f"the refusal does not name the new-file form ({word!r}):\n{out}"


def test_a_new_file_and_no_shared_line_is_let_by(repo, capsys):
    root, base = repo
    _commit(root, "feature", {f"{RD}/type_specs/probe.py": "SPEC = 1\n",
                              "scripts/mutation_rows_probe_513.py": "PREFIX = 'p'\n"})  # fmt: skip
    assert _run(root, base, capsys)[0] == 0


def test_the_hook_lines_of_the_new_file_form_are_not_an_append(repo, capsys):
    root, base = repo
    hooks = {
        DECOY_ROWS: [
            "KINDS = feature_decoys.kinds(KINDS)",
            "TABLE = (*TABLE, *feature_decoys.decoy_rows(_d))",
        ],
        WORDS: ["TABLE = (*TABLE, *feature_decoys.word_rows(_d))"],
    }
    _commit(root, "feature", {path: BASE[path] + "\n".join(lines) + "\n"
                              for path, lines in hooks.items()})  # fmt: skip
    code, out = _run(root, base, capsys)
    assert code == 0, out


def test_a_row_edited_in_place_is_not_an_append(repo, capsys):
    root, base = repo
    text = BASE[WORDS].replace("Block Heel", "Block Heel Shoes")
    _commit(root, "feature", {WORDS: text})
    assert _run(root, base, capsys)[0] == 0


def test_the_rate_built_from_its_package_and_a_share_are_not_a_rate_line(repo, capsys):
    """Only a department's rate has a module of its own (gen#1044): building ``DEPARTMENT_RATE``
    from the package, a ``DEPARTMENT_SHARE`` entry and a read of the table stay in ``scale.py``."""
    root, base = repo
    lines = [
        "DEPARTMENT_RATE = department_rates.rates()",
        "DEPARTMENT_RATE: dict[str, float] = department_rates.rates()  # gen#1044",
        '    "Pets": 0.05, "Home": 0.20,',
        "    rate = DEPARTMENT_RATE[department]",
    ]
    _commit(root, "feature", {SCALE: BASE[SCALE] + "\n".join(lines) + "\n"})
    code, out = _run(root, base, capsys)
    assert code == 0, out


def test_no_line_of_scale_on_main_is_a_department_rate():
    """The rates left ``scale.py`` in gen#1044 slice 1; the row's shapes find none there now, so
    the guard refuses only a rate added back."""
    rate_rows = [r for r in guard.REGISTRIES if r.path == SCALE and "department_rates" in r.form]
    assert len(rate_rows) == 1
    lines = (ROOT / SCALE).read_text(encoding="utf-8").splitlines()
    hits = [ln for ln in lines if any(s.search(ln) for s in rate_rows[0].shapes)]
    assert hits == []


def test_a_line_removed_is_not_an_append(repo, capsys):
    root, base = repo
    _commit(root, "migrate", {SCALE: "import json  # noqa: E402\n"})
    assert _run(root, base, capsys)[0] == 0


def test_a_registry_line_replaced_by_another_is_not_an_append(repo, capsys):
    root, base = repo
    _commit(root, "migrate", {SCALE: "import json  # noqa: E402\nimport bar_rows  # noqa: E402\n"})
    assert _run(root, base, capsys)[0] == 0


def test_every_append_in_one_diff_is_named(repo, capsys):
    root, base = repo
    _append(root, SCALE, "import probe_rows  # noqa: E402")
    _append(root, HARNESS, "import mutation_rows_probe_513  # noqa: E402")
    code, out = _run(root, base, capsys)
    assert code == 1
    assert SCALE in out and HARNESS in out


def test_a_reasoned_trailer_on_the_tip_lets_an_append_by(repo, capsys):
    root, base = repo
    _append(root, SCALE, "import probe_rows  # noqa: E402",
            "feature\n\nRegistry-Append: a helper module, not a feature")  # fmt: skip
    assert _run(root, base, capsys)[0] == 0


def test_a_trailer_with_no_reason_does_not_let_an_append_by(repo, capsys):
    root, base = repo
    _append(root, SCALE, "import probe_rows  # noqa: E402", "feature\n\nRegistry-Append:")
    assert _run(root, base, capsys)[0] == 1


def test_a_trailer_on_an_earlier_commit_of_the_branch_lets_the_append_by(repo, capsys):
    root, base = repo
    _append(root, SCALE, "import probe_rows  # noqa: E402",
            "feature\n\nRegistry-Append: first")  # fmt: skip
    _commit(root, "a second commit", {"notes.txt": "x\n"})
    assert _run(root, base, capsys)[0] == 0


def _merge_main_into_feature(root: Path, message: str = "Merge main into feature") -> str:
    """Advance main by a commit and merge it into ``feature``; return main's new tip."""
    _git(root, "switch", "-q", "main")
    tip = _commit(root, "main moves on", {"elsewhere.txt": "y\n"})
    _git(root, "switch", "-q", "feature")
    _git(root, "merge", "-q", "--no-ff", "-m", message, "main")
    assert len(_git(root, "rev-list", "--parents", "-n1", "HEAD").split()) == 3
    return tip


def test_a_trailer_survives_a_merge_of_main_at_the_tip(repo, capsys):
    root, _ = repo
    _append(root, SCALE, "import probe_rows  # noqa: E402",
            "feature\n\nRegistry-Append: a helper module, not a feature")  # fmt: skip
    _commit(root, "a second commit", {"notes.txt": "x\n"})
    main_tip = _merge_main_into_feature(root)
    assert _run(root, main_tip, capsys)[0] == 0


def test_the_same_branch_with_no_trailer_anywhere_is_refused(repo, capsys):
    root, _ = repo
    _append(root, SCALE, "import probe_rows  # noqa: E402")
    _commit(root, "a second commit", {"notes.txt": "x\n"})
    main_tip = _merge_main_into_feature(root)
    code, out = _run(root, main_tip, capsys)
    assert code == 1 and SCALE in out


def test_a_trailer_in_the_message_of_the_merge_alone_does_not_let_an_append_by(repo, capsys):
    root, _ = repo
    _append(root, SCALE, "import probe_rows  # noqa: E402")
    main_tip = _merge_main_into_feature(root, "Merge main\n\nRegistry-Append: on the merge")
    assert _run(root, main_tip, capsys)[0] == 1


def test_the_table_holds_exactly_the_registries_that_have_a_new_file_form():
    # A PR that adds a Registry entry adds its planted append to APPENDS in this file too: two
    # such PRs conflict here, by design, so the second one sees the first's row.
    assert {r.path for r in guard.REGISTRIES} == {path for path, _, _ in APPENDS.values()}


def test_every_registry_names_a_form_that_exists_and_matches_its_own_example():
    assert guard.REGISTRIES
    for reg in guard.REGISTRIES:
        assert (ROOT / reg.path).exists(), reg.path
        assert reg.form.strip(), reg.path
        assert reg.exists, f"{reg.path} names no path of its new-file form"
        for form_path in reg.exists:
            assert (ROOT / form_path).exists(), f"{reg.path}: the form {form_path} is not there"
        assert any(shape.search(reg.example) for shape in reg.shapes), (
            f"{reg.path}: the example {reg.example!r} matches none of its shapes"
        )


def test_no_current_registry_line_is_a_dead_shape():
    """A shape that matches no line of the planted appends is a pattern nobody exercises."""
    for reg in guard.REGISTRIES:
        planted = [line for path, line, _ in APPENDS.values() if path == reg.path]
        for shape in reg.shapes:
            assert any(shape.search(line) for line in planted), f"{reg.path}: {shape.pattern}"


def test_the_no_derived_files_job_runs_the_registry_guard():
    jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
    steps = jobs["no-derived-files"]["steps"]
    runs = " ".join(str(step.get("run", "")) for step in steps)
    assert "scripts/check_no_registry_append.py" in runs
    assert "--base" in runs and "--head" in runs


@pytest.mark.parametrize(
    ("doc", "named"),
    [
        (
            "docs/new-type-quick-path.md",
            (
                "line_grammar_families",
                "retail_ceiling",
                "register_parts",
                "decoy_real_compounds",
                "docs/retail-text-match-decoys-table.md",
                "docs/industrial-types/",
            ),
        ),
        (
            "docs/adding-a-retail-type.md",
            ("line_grammar_families", "check_no_registry_append", "register_parts"),
        ),
        (
            "docs/adding-a-type.md",
            ("line_grammar.py", "check_no_registry_append", "docs/industrial-types/"),
        ),
    ],
)
def test_the_guide_names_the_new_file_form_and_not_a_line_to_append(doc, named):
    text = (ROOT / doc).read_text(encoding="utf-8")
    assert [n for n in named if n not in text] == [], doc


@pytest.mark.parametrize(
    "doc", ["CLAUDE.md", "docs/file-size-budget.md", "docs/retail-prototype.md"]
)
def test_no_page_tells_a_batch_to_add_its_listing_line_to_the_prototype_page(doc):
    assert "listing line" not in (ROOT / doc).read_text(encoding="utf-8")


def test_the_issue_pairwise_check_is_a_script_of_the_repository():
    assert (SCRIPTS / "pair_conflicts.py").is_file()


def test_the_quick_path_does_not_tell_a_contributor_to_paste_the_decoy_table():
    text = (ROOT / "docs" / "new-type-quick-path.md").read_text(encoding="utf-8")
    assert "table_markdown" not in text
    assert "retail-product-word-decoys-table.md" in text
