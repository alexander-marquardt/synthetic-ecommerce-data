"""The type seam: adding a product type is a new file, and its output is its own.

Several builders add types in parallel pull requests (#34), so a type must
not depend on any other type: not on a shared random stream walked in type
order, not on a shared sequence for part numbers or product ids, not on a
hand-listed registry. Each test here pins one half of that promise
(#48, #27).
"""

from __future__ import annotations

import ast
import dataclasses
import functools
import json
import random
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

import type_gates
from synthetic_ecommerce_data.core import emit, typespec
from synthetic_ecommerce_data.core.config import SMALL, GeneratorConfig, small
from synthetic_ecommerce_data.core.model import Catalog
from synthetic_ecommerce_data.domains.industrial import DOMAIN, TYPES_PACKAGE, breadth, generate

#: Spread over the xdist workers (tests/xdist_groups.py, #1035): its 11 slow cases (18 to 43 s
#: each) are independent and share only the per-process ``_small_build()``, so on one worker
#: they were 300 s of ``main-merged-tree``'s check step, and the shard waiting for its runner
#: slot ended the push run (docs/ci-sharding.md, tests/test_ci_merged_tree_1035.py).
XDIST_SPREAD = True

#: The two types this seam was proven on: a depth type with its own figure,
#: and a breadth type.
MIGRATED = {
    "screw_socket_head": "fasteners",
    "ball_stock_precision": "raw_materials",
}

#: A type that used to be built from the shared tables (#61): removing a type
#: must leave it unchanged too, or a migration PR would move every other type.
UNMIGRATED = "end_mill_square"


def _by_type(lines) -> dict[str, list[str]]:
    """Each type's records, serialised exactly as the nested shape publishes them."""
    out: dict[str, list[str]] = {}
    for line in lines:
        docs = emit.iter_nested(Catalog(lines=(line,)), emit.DEFAULT_IMAGE_BASE_URL)
        out.setdefault(line.type_key, []).extend(json.dumps(d, sort_keys=True) for d in docs)
    return out


@functools.cache
def _small_build() -> Catalog:
    """The whole build from its own ``small()``, made once per process (#1035).

    The full side of :func:`_moved_by_removing`, the unedited side of each edit below and the
    whole side of the small built-alone test are this one build; before #1035 each test built it
    again, about half its time. The other side is still built in the test, after it, so a
    build that leaves state behind for the next one still differs here. A caller reads it and
    never edits it.
    """
    return generate.generate(small())


@functools.cache
def _small_by_type() -> dict[str, list[str]]:
    """:func:`_small_build`, serialised by type, once per process (#1035)."""
    return _by_type(_small_build().lines)


def _moved_by_removing(removed: str) -> list[str]:
    """Every type whose records change when ``removed`` is left out of the build.

    Each side is built from its own ``small()``: from one shared config, a
    write ``removed`` makes into it reaches both sides and they agree.
    """
    keys = generate.all_type_keys()
    full = _small_by_type()
    reduced = _by_type(generate.generate(small(), types=[k for k in keys if k != removed]).lines)
    assert removed in full, f"{removed} built nothing at all"
    assert removed not in reduced, f"{removed} was still built after it was removed"
    return sorted(k for k in full if k != removed and full[k] != reduced.get(k))


def _moved_by_changing(changed: str, before: Catalog, after: Catalog) -> list[str]:
    """Every type other than ``changed`` whose records differ between two builds.

    ``changed`` itself must differ, or the edit under test did nothing and the
    empty answer would prove nothing.
    """
    full = _small_by_type() if before is _small_build() else _by_type(before.lines)
    edited = _by_type(after.lines)
    assert full.get(changed) != edited.get(changed), f"the edit did not change {changed}"
    assert set(full) == set(edited), "an edit to one type added or removed another"
    return sorted(k for k in full if k != changed and full[k] != edited[k])


# -- discovery ---------------------------------------------------------------


def _plant(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, files: dict[str, str]) -> None:
    """A throwaway type package ``planted_types`` with one family, ``widgets``."""
    family = tmp_path / "planted_types" / "widgets"
    family.mkdir(parents=True)
    (tmp_path / "planted_types" / "__init__.py").write_text("")
    (family / "__init__.py").write_text("")
    for name, text in files.items():
        (family / name).write_text(text)
    monkeypatch.syspath_prepend(str(tmp_path))
    for name in [m for m in sys.modules if m.split(".")[0] == "planted_types"]:
        monkeypatch.delitem(sys.modules, name)


_SPEC = "from synthetic_ecommerce_data.core.typespec import TypeSpec\n"


def test_a_type_module_is_discovered_by_its_dotted_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _plant(tmp_path, monkeypatch, {"blue_widget.py": _SPEC + "SPEC = TypeSpec('blue_widget')\n"})
    specs = typespec.discover("planted_types")
    assert list(specs) == ["blue_widget"]
    assert specs["blue_widget"].module == "planted_types.widgets.blue_widget"


@pytest.mark.parametrize(
    ("text", "refusal"),
    [
        ("X = 1\n", r"planted_types\.widgets\.blue_widget declares no SPEC"),
        (_SPEC + "SPEC = TypeSpec('red_widget')\n", r"blue_widget declares 'red_widget'"),
    ],
)
def test_a_type_module_without_its_own_spec_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str, refusal: str
) -> None:
    _plant(tmp_path, monkeypatch, {"blue_widget.py": text})
    with pytest.raises(typespec.TypeModuleError, match=refusal):
        typespec.discover("planted_types")


#: Every type module, discovered: a new or moved type is covered by the
#: discovery and fresh-reader tests below without an entry in any test table.
DISCOVERED = typespec.discover()


@pytest.mark.parametrize("key", sorted(DISCOVERED))
def test_a_type_module_is_its_types_only_declaration(key: str) -> None:
    module = DISCOVERED[key].module
    family = module.removeprefix(f"{TYPES_PACKAGE}.").split(".")
    assert len(family) == 2 and family[1] == key, f"{module} is not <family>.{key}"
    # Declared once: its module is the only declaration, not a second copy.
    assert key not in {row.key for row in breadth.load_rows()}, f"{key} is still a YAML row"


#: Modules that used to register the type modules for every reader after them;
#: a fresh reader that imports none of them must still see a migrated type.
_REGISTERING_CALLERS = (
    "synthetic_ecommerce_data.domains.industrial.generate",
    "synthetic_ecommerce_data.core.bundle",
)

_FRESH_READER = """
import sys
from synthetic_ecommerce_data.domains.industrial.taxonomy import LEAVES, drawing_for
from synthetic_ecommerce_data.domains.industrial.vocab import VOCAB
from synthetic_ecommerce_data.domains.industrial.drawing.figures import FIGURES
key, callers = sys.argv[1], sys.argv[2:]
drawing_for(key), FIGURES[key], LEAVES[key], VOCAB[key]
print([name for name in callers if name in sys.modules])
"""


def _run(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-c", script, *args], capture_output=True, text=True, check=False
    )


@pytest.mark.parametrize("key", sorted(DISCOVERED))
def test_a_fresh_reader_sees_a_migrated_type_without_registering_it(key: str) -> None:
    """The tables register the type modules on their first read, so no caller must.

    Run in a subprocess: in this process something has already read the tables.
    The script imports no caller that used to register (the generator, the image
    bundle; the contact-sheet script is not importable), and checks it did not.
    """
    result = _run(_FRESH_READER, key, *_REGISTERING_CALLERS)
    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout.strip() == "[]", "the fresh reader imported a registering caller"


#: Each way to read a table, as the FIRST read in a fresh process. A read
#: that skips registration answers from the tables without the type modules.
_READS = {
    "__getitem__": "[LEAVES[k] for k in keys]",
    "get": "[LEAVES.get(k) for k in keys]",
    "__contains__": "[k in LEAVES for k in keys]",
    "__iter__": "sorted(iter(LEAVES))",
    "__len__": "len(LEAVES)",
    "keys": "sorted(LEAVES.keys())",
    "values": "sorted(map(repr, LEAVES.values()))",
    "items": "sorted(map(repr, LEAVES.items()))",
}

_FIRST_READ = """
import sys
from synthetic_ecommerce_data.core import typespec
from synthetic_ecommerce_data.domains.industrial.taxonomy import LEAVES
keys = sys.argv[2:]
assert not typespec._REGISTRATION["done"], "importing the table registered already"
first = eval(sys.argv[1])
typespec.registered()
assert first == eval(sys.argv[1]), "the first read answered before registering"
"""


@pytest.mark.parametrize("method", sorted(_READS))
def test_every_read_of_a_table_registers_before_it_answers(method: str) -> None:
    result = _run(_FIRST_READ, _READS[method], *sorted(DISCOVERED))
    assert result.returncode == 0, f"{method}: {result.stderr[-1500:]}"


def test_every_read_method_of_a_table_is_one_the_first_read_test_covers() -> None:
    """A read method added to RegistryTable without a hook, or without a case above."""
    overridden = {
        name for name in vars(typespec.RegistryTable) if callable(getattr(dict, name, None))
    }
    assert overridden == set(_READS)


def test_every_shared_type_table_registers_on_read() -> None:
    from synthetic_ecommerce_data.core import voice
    from synthetic_ecommerce_data.domains.industrial import taxonomy, vocab
    from synthetic_ecommerce_data.domains.industrial.drawing.figures import FIGURES

    tables = {
        "LEAVES": taxonomy.LEAVES,
        "DRAWING": taxonomy.DRAWING,
        "VOCAB": vocab.VOCAB,
        "STANDARDS_FAMILY": vocab.STANDARDS_FAMILY,
        "USE_LINES": voice.USE_LINES,
        "FIGURES": FIGURES,
        "DECLARED_BLOCKS": typespec.DECLARED_BLOCKS,
    }
    plain = [
        name for name, table in tables.items() if not isinstance(table, typespec.RegistryTable)
    ]
    assert not plain, f"tables a reader can read before registration: {plain}"


_ROWS_FIRST = """
import sys
from synthetic_ecommerce_data.domains.industrial import breadth
from synthetic_ecommerce_data.core import typespec
assert not typespec._REGISTRATION["done"], "importing breadth registered already"
missing = set(sys.argv[1:]) - {row.key for row in breadth.rows()}
assert not missing, f"rows() missed the type modules' rows: {sorted(missing)}"
"""


def test_the_breadth_rows_include_the_type_modules_rows_on_a_first_read() -> None:
    modules = [key for key, spec in DISCOVERED.items() if spec.breadth is not None]
    assert modules, "no breadth type module to read"
    result = _run(_ROWS_FIRST, *modules)
    assert result.returncode == 0, result.stderr[-1500:]


_YAML_ROWS_FIRST = """
import sys
from synthetic_ecommerce_data.core import typespec
# No type module at all, so none imports breadth on registration's behalf.
typespec.discover = lambda package=None: {}
from synthetic_ecommerce_data.domains.industrial.taxonomy import LEAVES
assert "synthetic_ecommerce_data.domains.industrial.breadth" not in sys.modules
assert sys.argv[1] in LEAVES, "a YAML breadth row is missing from a fresh read"
"""


def test_registration_brings_in_the_yaml_rows_without_any_type_module() -> None:
    result = _run(_YAML_ROWS_FIRST, breadth.load_rows()[0].key)
    assert result.returncode == 0, result.stderr[-1500:]


_READ_DURING_REGISTRATION = """
import sys
from synthetic_ecommerce_data.core import typespec
from synthetic_ecommerce_data.domains.industrial.taxonomy import LEAVES
found = typespec.discover
def discover(package=None):
    # What a type module that reads a shared table at import (a sibling
    # type's vocabulary, say) does while registration is importing it.
    len(LEAVES)
    return found(package)
typespec.discover = discover
LEAVES[sys.argv[1]]
"""


def test_a_table_read_while_registration_runs_is_refused_naming_the_reader() -> None:
    """Mid-registration a table holds only the types registered so far.

    Answering would hand the reader an answer that depends on import order
    (a sibling type's vocabulary missing, a derived block instead of the
    declared one), so the read is refused, naming the line that made it, and
    registration is not started a second time.
    """
    result = _run(_READ_DURING_REGISTRATION, sorted(DISCOVERED)[0])
    assert result.returncode != 0
    assert "RegistrationReadError" in result.stderr, result.stderr[-1500:]
    assert "while the type modules are being registered" in result.stderr
    assert "read at <string>:9" in result.stderr, result.stderr[-1500:]
    assert "RecursionError" not in result.stderr


#: A sibling type module that reads a block at import, as discover imports it
#: (the round-3 review of #54 got 6675 here during registration, 1234 after).
_BLOCK_OF_DURING_REGISTRATION = """
import dataclasses
from synthetic_ecommerce_data.domains.industrial import breadth
from synthetic_ecommerce_data.core import typespec
row = dataclasses.replace(breadth.load_rows()[0], key="planted_rod", part_number_block=None)
spec = typespec.TypeSpec("planted_rod", breadth=row, module="x.planted_rod", part_number_block=1234)
seen = []
def discover(package=None):
    try:
        seen.append(typespec.block_of("planted_rod"))
    except Exception as refused:
        seen.append(f"{type(refused).__name__}: {refused}")
    return {"planted_rod": spec}
typespec.discover = discover
seen.append(typespec.block_of("planted_rod"))
print(repr(seen))
"""


def test_block_of_read_during_registration_is_refused_not_answered_by_import_order() -> None:
    assert typespec.part_number_block("planted_rod") != 1234
    result = _run(_BLOCK_OF_DURING_REGISTRATION)
    assert result.returncode == 0, result.stderr[-1500:]
    during, after = eval(result.stdout)  # noqa: S307 - our own repr of two values
    assert isinstance(during, str) and during.startswith("RegistrationReadError"), (
        f"block_of answered {during!r} during registration"
    )
    assert after == 1234


@pytest.mark.parametrize(
    "key",
    sorted(
        key
        for key, spec in DISCOVERED.items()
        if spec.breadth is None and key not in SMALL.type_weights
    ),
)
def test_a_type_modules_share_sizes_its_type(key: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """With no ``type_weights`` entry, the module's ``share`` is the type's weight,
    and the type drafts exactly the products that share asks for.

    Without that fallback the type builds only its must-stock lines, and every
    other check still passes. Exact and per type, because a lower bound let
    52 default-build lines move from one type to another with every generator
    test green, the golden files' regeneration the only sign (#10). A type's
    size is its declared share, never a count typed by hand (#103), so moving
    one is a reviewed edit to that share. Drafts are counted where each is kept
    or dropped (``_keep``), so a draft a builder discards still counts, and with
    grouping, must-stock lines and packs off, which add lines of their own.
    """
    spec = DISCOVERED[key]
    if spec.newer:
        # A newer type is sized by ``new_type_share``, whose default is the module's share.
        assert GeneratorConfig().new_type_share[key] == spec.share
        asked = round(SMALL.lines * SMALL.new_type_share[key])
    else:
        asked = max(1, round(SMALL.lines * spec.share))
    drafted = 0
    keep = generate.Generator._keep

    def counted(self: generate.Generator, lines: list, line: object) -> None:
        nonlocal drafted
        drafted += 1
        keep(self, lines, line)

    monkeypatch.setattr(generate.Generator, "_keep", counted)
    flat = dataclasses.replace(small(), grouped=False, must_stock=False, pack_axis=False)
    generate.generate(flat, types=[key])
    assert drafted == asked, f"{key} drafted {drafted} products; its share asks for {asked}"


@pytest.mark.parametrize(
    "key", sorted(key for key, spec in DISCOVERED.items() if spec.breadth is None)
)
def test_a_modelled_module_is_registered_into_every_table(key: str) -> None:
    from synthetic_ecommerce_data.core import price, voice
    from synthetic_ecommerce_data.domains.industrial import taxonomy, vocab
    from synthetic_ecommerce_data.domains.industrial.drawing.figures import FIGURES

    spec = DISCOVERED[key]
    assert taxonomy.LEAVES[key] == (spec.category,)
    assert taxonomy.DRAWING[key] == key
    assert vocab.VOCAB[key] == spec.vocab
    assert vocab.STANDARDS_FAMILY[key] == spec.standards_family
    assert FIGURES[key] == (spec.figure, spec.extent)
    assert voice.USE_LINES.get(key) == (spec.use_lines or None)
    if spec.borrows:
        assert price.BORROWS[key] == spec.borrows
        assert key not in dict(price.MODELS.items())
    else:
        assert price.MODELS[key] == spec.price


# -- the refusals docs/adding-a-type.md promises ------------------------------


def _modelled(**changes) -> typespec.TypeSpec:
    """A complete modelled spec for a type no table holds, with ``changes``."""
    base = dataclasses.replace(
        DISCOVERED["screw_socket_head"], key="planted_widget", module="planted.planted_widget"
    )
    return dataclasses.replace(base, **changes)


@pytest.mark.parametrize(
    ("field", "unset"),
    [
        ("category", ()),
        ("standards_family", ""),
        ("vocab", ()),
        ("figure", None),
        ("extent", (0.0, 0.0)),
        # Half-zero: one unset side draws every SKU flat, as silently as both.
        ("extent", (2.75, 0.0)),
        ("extent", (0.0, 2.75)),
        ("make", None),
        ("share", 0.0),
        ("price", None),
    ],
)
def test_a_modelled_spec_missing_a_field_is_refused_naming_it(field: str, unset: object) -> None:
    with pytest.raises(typespec.TypeModuleError, match=rf"planted_widget declares no {field}\b"):
        typespec.register(_modelled(**{field: unset}), DOMAIN)


def test_a_breadth_spec_whose_row_has_another_key_is_refused() -> None:
    row = breadth.row_for("shaft_collars")
    spec = typespec.TypeSpec("planted_widget", breadth=row, module="planted.planted_widget")
    with pytest.raises(
        typespec.TypeModuleError, match=r"'planted_widget' with a breadth row for 'shaft_collars'"
    ):
        typespec.register(spec, DOMAIN)


def test_a_type_module_row_that_repeats_a_yaml_row_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(breadth, "_ROWS", breadth.rows())
    with pytest.raises(typespec.TypeCollisionError, match=r"'shaft_collars' is declared both"):
        breadth.add_row(breadth.row_for("shaft_collars"))


def test_every_type_is_built_once() -> None:
    keys = generate.all_type_keys()
    assert len(keys) == len(set(keys))
    assert set(DISCOVERED) <= set(keys)
    assert UNMIGRATED in keys


def test_a_type_module_that_fails_to_import_names_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _plant(tmp_path, monkeypatch, {"broken_widget.py": "raise RuntimeError('planted')\n"})
    with pytest.raises(typespec.TypeModuleError, match=r"planted_types\.widgets\.broken_widget"):
        typespec.discover("planted_types")


# -- per-type determinism ----------------------------------------------------


def test_part_number_block_is_a_function_of_the_type_key_alone() -> None:
    block = typespec.part_number_block("screw_socket_head")
    assert 1000 <= block <= 9999
    assert block == typespec.part_number_block("screw_socket_head")
    assert block != typespec.part_number_block("screw_flat_head")


def test_a_declared_block_replaces_the_derived_one() -> None:
    """The fix a collision refusal asks for: the type states its own block."""
    assert typespec.part_number_block("er_collets") == typespec.part_number_block(
        "tap_spiral_point"
    )
    assert typespec.block_of("er_collets") != typespec.block_of("tap_spiral_point")


_ROW_FILES = Path(breadth.__file__).parent / "data" / "breadth_categories"


def _yaml_declared_blocks() -> dict[str, int]:
    raws = [yaml.safe_load(path.read_text()) for path in sorted(_ROW_FILES.glob("*.yaml"))]
    return {raw["key"]: raw["part_number_block"] for raw in raws if "part_number_block" in raw}


_BLOCK_OF_FIRST = """
import sys
from synthetic_ecommerce_data.core import typespec
# No type module at all, so none imports breadth on block_of's behalf.
typespec.discover = lambda package=None: {}
assert "synthetic_ecommerce_data.domains.industrial.breadth" not in sys.modules
print(typespec.block_of(sys.argv[1]))
"""


@pytest.mark.parametrize("key", sorted(_yaml_declared_blocks()))
def test_block_of_as_a_first_read_sees_a_yaml_declared_block(key: str) -> None:
    """Not only when some type module happens to import ``breadth`` first."""
    result = _run(_BLOCK_OF_FIRST, key)
    assert result.returncode == 0, result.stderr[-1500:]
    assert int(result.stdout) == _yaml_declared_blocks()[key]
    assert int(result.stdout) != typespec.part_number_block(key)


_MODULE_BLOCK = """
import dataclasses, sys
from synthetic_ecommerce_data.domains.industrial import breadth
from synthetic_ecommerce_data.core import typespec
row = dataclasses.replace(breadth.load_rows()[0], key="planted_rod", part_number_block=None)
spec = typespec.TypeSpec("planted_rod", breadth=row, module="planted.planted_rod")
if sys.argv[1] == "row":
    spec = dataclasses.replace(spec, breadth=dataclasses.replace(row, part_number_block=1234))
else:
    spec = dataclasses.replace(spec, part_number_block=1234)
typespec.discover = lambda package=None: {"planted_rod": spec}
print(typespec.block_of("planted_rod"))
"""


@pytest.mark.parametrize("declared_on", ["row", "spec"])
def test_a_breadth_modules_declared_block_is_its_block(declared_on: str) -> None:
    """On its ``BreadthRow`` or on its ``TypeSpec``: both are the type's block."""
    assert typespec.part_number_block("planted_rod") != 1234
    result = _run(_MODULE_BLOCK, declared_on)
    assert result.returncode == 0, result.stderr[-1500:]
    assert result.stdout.strip() == "1234"


@pytest.mark.parametrize(
    ("start", "used", "free"),
    [
        (4321, {1000, 9999}, 4321),
        (4321, {4321, 4322}, 4323),
        (9998, {9998, 9999, 1000}, 1001),
    ],
    ids=["start-is-free", "skips-taken", "wraps-past-9999"],
)
def test_first_free_block_is_the_first_unused_block_at_or_after_start(
    start: int, used: set[int], free: int
) -> None:
    assert typespec.first_free_block(start, used) == free


def test_first_free_block_refuses_when_every_block_is_used() -> None:
    with pytest.raises(typespec.TypeCollisionError, match=r"all 9000 part-number blocks"):
        typespec.first_free_block(4321, range(1000, 10000))


def _block_command(key: str, capsys: pytest.CaptureFixture[str]) -> str:
    from synthetic_ecommerce_data import generate_cli as cli

    assert cli.main(["block", key]) == 0
    return capsys.readouterr().out.strip()


def _blocks_in_use(*, besides: str) -> set[int]:
    return {typespec.block_of(key) for key in generate.all_type_keys() if key != besides}


def test_the_block_command_says_a_free_derived_block_is_free(
    capsys: pytest.CaptureFixture[str],
) -> None:
    key = "planted_widget"
    assert typespec.part_number_block(key) not in _blocks_in_use(besides=key)
    out = _block_command(key, capsys)
    assert out == (
        f"{key}: derived block {typespec.part_number_block(key):04d} is free; "
        "leave part_number_block unset"
    )


def test_the_block_command_names_the_owner_and_a_really_free_block(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A key that collides today: its derived block is ``ball_stock_precision``'s."""
    key = "shim_stock_precision"
    derived = typespec.part_number_block(key)
    assert derived == typespec.block_of("ball_stock_precision")
    used = _blocks_in_use(besides=key)
    out = _block_command(key, capsys)
    assert f"derived block {derived:04d} is taken by ball_stock_precision;" in out
    told = int(out.split("declare part_number_block=")[1].split(",")[0])
    assert told not in used, f"told to declare {told}, which a type already uses"
    assert all(block in used for block in range(derived, told)), "not the FIRST free block"


def test_the_block_command_reports_a_block_already_declared(
    capsys: pytest.CaptureFixture[str],
) -> None:
    declared = _yaml_declared_blocks()["shaft_collars"]
    out = _block_command("shaft_collars", capsys)
    assert out == f"shaft_collars: already declares part_number_block={declared:04d}"


def test_every_types_skus_and_product_ids_carry_its_own_block() -> None:
    for line in _small_build().lines:
        block = f"{typespec.block_of(line.type_key):04d}"
        assert f"-{block}-" in line.product_id, (line.type_key, line.product_id)
        for child in line.children:
            assert child.sku.startswith(block), (line.type_key, child.sku)


# -- independence ------------------------------------------------------------


@pytest.mark.parametrize("removed", [*sorted(MIGRATED), UNMIGRATED])
def test_removing_a_type_leaves_every_other_type_byte_identical(removed: str) -> None:
    moved = _moved_by_removing(removed)
    assert not moved, f"removing {removed} changed {len(moved)} other type(s): {moved[:8]}"


@pytest.mark.parametrize("size", ["small", "default"])
def test_every_type_built_alone_is_its_slice_of_the_whole_build(size: str) -> None:
    """Every type built alone, from a fresh config and fresh counters, is byte-identical to its
    records in the whole build (#790).

    The whole build is each type's own build, in key order (``generate.generate``). So leaving a
    type out, or building it alone, moves another type only through state a build leaves behind:
    the module-level ``random``, a shared sequence, the counters dict, a write to the config. This
    test checks that once, for every type at both sizes. Before #790 each type gate file built
    the whole small catalogue less its own type, and an uncached default build beside it: 49 items
    each, 1,765 s and 801 s of push-to-main run 45957873124. Each type gets its own config, so a
    write one makes reaches no other. The types are built in reverse key order, so no type is
    built straight after the ones before it in the whole build.
    """
    fresh = small if size == "small" else GeneratorConfig
    whole = _small_by_type() if size == "small" else _by_type(generate.generate(fresh()).lines)
    keys = generate.all_type_keys()
    empty = [key for key in keys if not whole.get(key)]
    assert not empty, f"{len(empty)} type(s) built nothing in the whole {size} build: {empty[:8]}"
    moved = [
        key
        for key in reversed(keys)
        if _by_type(generate.generate_type(fresh(), key)).get(key, []) != whole[key]
    ]
    assert not moved, (
        f"{len(moved)} type(s) build differently alone than in the whole {size} build, so a"
        f" build leaves state another type reads: {moved[:8]}"
    )


def test_every_type_builds_as_the_committed_golden_has_it() -> None:
    """Every type's records in a fresh default build are those of ``golden-catalog/flat.jsonl``,
    and the failure names each type that differs (#790).

    Building a type alone cannot see a shared helper edited for one type: it moves the others in
    the whole build and alone alike. The committed golden sees it. Before #790 each type gate
    file and ``test_nails_751.py`` checked every type but its own here: 49 copies of one check,
    each a default build in a fresh worker, 491 s of push-to-main run 45957873124.
    """
    report = type_gates.moved_from_the_golden()
    if report:
        pytest.fail(report)


def test_the_golden_check_names_every_type_a_change_moves() -> None:
    """A change that moves two types, one record each, is named for both, not just the first."""
    golden = type_gates._golden_by_type()
    moved = sorted(golden)[:2]
    fresh = {k: [*lines[:-1], lines[-1].replace('"', "'", 1)] if k in moved else lines
             for k, lines in golden.items()}  # fmt: skip
    assert type_gates.golden_difference(golden, golden) is None
    report = type_gates.golden_difference(golden, fresh)
    assert report is not None and report.startswith("2 type(s) differ"), report
    assert all(repr(k) in report for k in moved), report
    assert type_gates.golden_difference(golden, fresh, besides=moved) is None


#: The tests each type gate file carried before #790. The first two rebuilt the whole catalogue
#: once per type, 2,566 s of push-to-main run 45957873124, and the test above them checks that
#: seam once; the third is one check copied 49 times, now
#: :func:`test_every_type_builds_as_the_committed_golden_has_it`.
_PER_TYPE_REBUILDS = (
    "test_every_other_type_is_byte_identical_with_this_type_left_out",
    "test_the_whole_build_carries_exactly_this_types_own_build",
    "test_every_other_type_builds_as_the_committed_golden_has_it",
)

#: The helpers whose use outside this module is one of those per-type copies: the small build
#: less one type, and the golden check.
_PER_TYPE_HELPERS = ("_moved_by_removing", "moved_from_the_golden", "others_moved_from_the_golden")


def _per_type_rebuilds(source: str) -> list[str]:
    """Each place in ``source`` that repeats a whole-catalogue check for one type (#790): a def of
    a test in :data:`_PER_TYPE_REBUILDS`, or an import or use of a :data:`_PER_TYPE_HELPERS`
    helper. ``test_type_file_72.py`` is the one other caller of the golden check: a sibling type
    that is in no golden, built in a copy of ``src``."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name in _PER_TYPE_REBUILDS:
                found.append(f"line {node.lineno}: defines {node.name}")
        elif isinstance(node, ast.ImportFrom):
            found += [
                f"line {node.lineno}: imports {alias.name}"
                for alias in node.names
                if alias.name in _PER_TYPE_HELPERS
            ]
        elif isinstance(node, ast.Attribute) and node.attr in _PER_TYPE_HELPERS:
            found.append(f"line {node.lineno}: uses {node.attr}")
    return found


#: Modules allowed one of the uses above, and why (see :func:`_per_type_rebuilds`).
_REBUILD_SCAN_EXEMPT = {"test_type_file_72.py": "its sibling type is in no golden"}


def test_no_other_test_module_rebuilds_the_catalogue_for_one_types_seam() -> None:
    """A type gate file copied from the pre-#790 template brings back a whole-catalogue build or
    the golden check per type: both are checked here, once for every type."""
    here = Path(__file__).resolve()
    found = {
        str(path.relative_to(here.parent)): hits
        for path in sorted(here.parent.rglob("test_*.py"))
        if path.resolve() != here
        and path.name not in _REBUILD_SCAN_EXEMPT
        and (hits := _per_type_rebuilds(path.read_text(encoding="utf-8")))
    }
    assert not found, (
        f"{len(found)} test module(s) repeat a whole-catalogue check for one type, which"
        f" test_every_type_built_alone_is_its_slice_of_the_whole_build and"
        f" test_every_type_builds_as_the_committed_golden_has_it check once for every"
        f" type (#790); remove them: {dict(list(found.items())[:8])}"
    )


def test_the_rebuild_scan_catches_a_gate_file_from_the_old_template() -> None:
    old = (
        "import test_type_seam\n"
        "from test_type_seam import _by_type, _moved_by_removing\n"
        "def test_every_other_type_is_byte_identical_with_this_type_left_out():\n"
        "    assert not test_type_seam._moved_by_removing(KEY)\n"
        "def test_the_whole_build_carries_exactly_this_types_own_build():\n"
        "    pass\n"
        "def test_every_other_type_builds_as_the_committed_golden_has_it():\n"
        "    assert not type_gates.others_moved_from_the_golden(KEY)\n"
        "def test_a_new_copy():\n"
        "    assert not type_gates.moved_from_the_golden(KEY)\n"
    )
    assert sorted(_per_type_rebuilds(old)) == sorted(
        [
            "line 2: imports _moved_by_removing",
            "line 3: defines test_every_other_type_is_byte_identical_with_this_type_left_out",
            "line 4: uses _moved_by_removing",
            "line 5: defines test_the_whole_build_carries_exactly_this_types_own_build",
            "line 7: defines test_every_other_type_builds_as_the_committed_golden_has_it",
            "line 8: uses others_moved_from_the_golden",
            "line 10: uses moved_from_the_golden",
        ]
    )


@pytest.mark.parametrize(
    ("resized", "knob"),
    [(UNMIGRATED, "type_weights"), ("nut_hex", "new_type_share")],
)
def test_resizing_a_type_leaves_every_other_type_byte_identical(resized: str, knob: str) -> None:
    """A type's size is its own share of ``lines``, never a share of a total
    that every other type's share is also part of (config.py)."""
    base = small()
    shares = getattr(base, knob)
    share = shares.get(resized, typespec.modelled()[resized].share)
    bigger = dataclasses.replace(base, **{knob: {**shares, resized: share * 1.3}})
    moved = _moved_by_changing(resized, _small_build(), generate.generate(bigger))
    assert not moved, f"resizing {resized} changed {len(moved)} other type(s): {moved[:8]}"


def test_editing_one_yaml_row_leaves_every_other_type_byte_identical(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A breadth row's edit is that row's alone, like a type module's."""
    edited = "shaft_collars"
    before = _small_build()  # before the patch below: the cache never holds the edited build
    rows = tuple(
        dataclasses.replace(row, price_range=(40.0, 90.0)) if row.key == edited else row
        for row in breadth.rows()
    )
    assert rows != breadth.rows(), f"no {edited} row to edit"
    monkeypatch.setattr(breadth, "_ROWS", rows)
    moved = _moved_by_changing(edited, before, generate.generate(small()))
    assert not moved, f"editing the {edited} row changed {len(moved)} other type(s): {moved[:8]}"


def test_a_planted_shared_random_stream_is_caught(monkeypatch: pytest.MonkeyPatch) -> None:
    """The independence check bites: one stream shared by every type moves them all."""
    shared = random.Random(SMALL.seed)
    # The planted stream is reseeded once per BUILD, not per type, so a type's
    # draws depend on every type built before it.
    calls = {"n": 0}

    def once_per_build(seed, key):
        if calls["n"] == 0:
            shared.seed(seed)
        calls["n"] += 1
        return shared

    monkeypatch.setattr(typespec, "type_rng", once_per_build)
    keys = generate.all_type_keys()
    assert keys, "no types to build"
    first = keys[0]
    calls["n"] = 0
    full = _by_type(generate.generate(SMALL).lines)
    calls["n"] = 0
    reduced = _by_type(generate.generate(SMALL, types=[k for k in keys if k != first]).lines)
    moved = [k for k in full if k != first and full[k] != reduced.get(k)]
    assert moved, "a stream shared across types went unnoticed by the independence check"


def test_the_whole_build_is_the_per_type_builds_concatenated() -> None:
    """Why one process per type is safe: assembling the parts gives the whole."""
    whole = _small_build().lines
    keys = generate.all_type_keys()
    parts = [line for key in keys for line in generate.generate_type(small(), key)]
    assert [line.product_id for line in whole] == [line.product_id for line in parts]
    assert _by_type(whole) == _by_type(parts)


# -- collisions --------------------------------------------------------------


def test_two_types_with_one_block_are_refused_naming_both() -> None:
    with pytest.raises(typespec.TypeCollisionError, match=r"alpha_widget.*beta_widget"):
        typespec.check_collisions({"alpha_widget": 4321, "beta_widget": 4321, "gamma": 1234})


def test_a_build_whose_types_collide_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(typespec, "block_of", lambda key: 4321)
    with pytest.raises(typespec.TypeCollisionError) as refused:
        generate.generate(SMALL)
    named = [key for key in generate.all_type_keys() if key in str(refused.value)]
    assert len(named) >= 2, f"the refusal must name both types: {refused.value}"


def test_a_collision_refusal_says_where_each_kind_of_type_is_fixed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A YAML type is re-blocked on its row, a code type in its module, and the
    refusal steers the fix onto the NEW type: re-blocking a shipped one
    renumbers every SKU it has published."""
    derived = typespec.block_of
    clash = {"shaft_collars", UNMIGRATED}
    monkeypatch.setattr(typespec, "block_of", lambda key: 4321 if key in clash else derived(key))
    with pytest.raises(typespec.TypeCollisionError) as refused:
        generate.generate(SMALL)
    text = str(refused.value)
    assert "part_number_block: <block> in " in text
    assert "data/breadth_categories/shaft_collars.yaml" in text
    assert f"TypeSpec('{UNMIGRATED}', ...) in {TYPES_PACKAGE}" in text
    assert "NEWLY ADDED" in text


def _raw_row(key: str) -> dict:
    return yaml.safe_load((_ROW_FILES / f"{key}.yaml").read_text())


def test_a_quoted_yaml_block_is_refused_naming_its_row() -> None:
    raw = {**_raw_row("shaft_collars"), "part_number_block": "4659"}
    with pytest.raises(
        typespec.TypeCollisionError, match=r"breadth_categories/shaft_collars\.yaml .*'4659'"
    ):
        breadth._row_from_dict(raw)


def test_a_non_integer_block_is_a_named_refusal_not_a_type_error() -> None:
    blocks: dict = {"alpha_widget": 4321, "beta_widget": "4659"}
    with pytest.raises(
        typespec.TypeCollisionError, match=r"beta_widget's part-number block '4659'"
    ):
        typespec.check_collisions(blocks)


def test_a_builder_needs_a_known_type() -> None:
    """No builder draws from a stream or block the collision check never saw."""
    with pytest.raises(TypeError):
        generate.Generator(SMALL)  # type: ignore[call-arg]
    for key in ("", "no_such_widget"):
        with pytest.raises(ValueError, match="no product type"):
            generate.Generator(SMALL, key)
