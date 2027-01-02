"""A family with a narrower size ladder is a module, found by walking its package (#1202).

The tests plant a probe module in a throwaway directory put on the package path, in a subprocess
so the import-time table is built fresh, then hold the contract. ``size_ladder.py`` itself holds no
row (#1672), so two features that redraw two families edit no common line.
"""

from __future__ import annotations

import ast
import importlib
import json
import pkgutil
import subprocess
import sys
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import kit, size_ladder, size_ladder_families

#: One shape of each family that left ``size_ladder.py`` (#1672), with the scale it had there. A new
#: family adds no row here: the other tests read every module of the package.
MOVED = [
    ("basic_clothing", "romper", 0.86),
    ("bicycles_mats", "bicycle", 0.74),
    ("carry_bags", "laptop_bag", 0.86),
    ("cookware_tableware", "saucepan", 0.86),
    ("costumes", "costume", 0.86),
    ("garden_gear", "bbq", 0.86),
    ("hairbrushes", "hairbrush", 0.86),
    ("home_appliances", "kettle", 0.86),
    ("home_furniture", "sofa_bed", 0.84),
    ("lighting_decor", "clock", 0.86),
    ("lowerbody_dresses", "dress", 0.86),
    ("outdoor_winter", "snowboard", 0.86),
    ("plants_pots", "plant_pot", 0.84),
    ("ride_on_toys", "ride_on", 0.86),
    ("screens_cables", "tv", 0.86),
    ("sewing_tools", "crochet_hook", 0.86),
    ("swimwear", "tankini", 0.88),
]
LOAD = """
import json
from synthetic_ecommerce_data.domains.retail import size_ladder_families
size_ladder_families.__path__.append({extra!r})
from synthetic_ecommerce_data.domains.retail import size_ladder
shapes = ("zz_ball", "basketball", "bicycle", "zz_none")
print(json.dumps([size_ladder.bottom({{"drawing": {{"shape": s}}}}) for s in shapes]))
"""


def _run(tmp_path: Path, name: str, text: str) -> subprocess.CompletedProcess[str]:
    (tmp_path / f"{name}.py").write_text(text, encoding="utf-8")
    code = LOAD.format(extra=str(tmp_path))
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)


def test_a_family_module_sets_its_shapes_bottom_with_no_shared_file_edited(tmp_path: Path) -> None:
    done = _run(tmp_path, "zz_probe", 'BOTTOMS = {"zz_ball": 0.8}\n')
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == [0.8, 0.86, 0.74, size_ladder.BOTTOM]


def test_a_module_that_defines_no_table_is_refused(tmp_path: Path) -> None:
    done = _run(tmp_path, "zz_empty", "X = 1\n")
    assert done.returncode != 0
    assert "zz_empty defines no BOTTOMS" in done.stderr


def test_a_shape_two_modules_claim_is_refused(tmp_path: Path) -> None:
    done = _run(tmp_path, "zz_twin", 'BOTTOMS = {"basketball": 0.7}\n')
    assert done.returncode != 0
    assert "'basketball'" in done.stderr and "size_ladder_families.fitness" in done.stderr


def test_the_shared_table_holds_no_row_of_its_own() -> None:
    """A row in ``size_ladder.py`` is the line two open PRs conflict on, and would silently win
    over the family's own."""
    text = Path(size_ladder.__file__).read_text(encoding="utf-8")
    shapes = size_ladder_families.bottoms()
    assert "basketball" in shapes
    assert [shape for shape in shapes if f'"{shape}"' in text] == []
    extra = sorted(size_ladder.BOTTOMS.keys() - shapes.keys())
    assert extra == [], "move these rows to size_ladder_families/<family>.py"


@pytest.mark.parametrize(("family", "shape", "scale"), MOVED)
def test_a_family_that_left_the_shared_table_keeps_its_scale(family, shape, scale) -> None:
    names = {info.name for info in pkgutil.iter_modules(size_ladder_families.__path__)}
    assert family in names
    module = importlib.import_module(f"{size_ladder_families.__name__}.{family}")
    assert module.BOTTOMS[shape] == scale
    assert size_ladder.bottom({"drawing": {"shape": shape}}) == scale


def _unknown(table: dict[str, float]) -> list[str]:
    """The shapes of ``table`` the kit does not draw: a typo would leave the real one at 0.55."""
    return sorted(table.keys() - kit.shapes().keys())


def test_a_family_names_only_shapes_the_kit_draws() -> None:
    assert _unknown({"bicycle": 0.74, "bicylce": 0.74}) == ["bicylce"]
    assert _unknown(size_ladder_families.bottoms()) == []


def test_every_smallest_scale_is_narrower_than_the_shared_ladder_and_at_most_full_size() -> None:
    table = size_ladder_families.bottoms()
    assert table
    wrong = {s: v for s, v in table.items() if not size_ladder.BOTTOM < v <= size_ladder.TOP}
    assert wrong == {}


def _repeated(source: str) -> list[str]:
    """The keys a dict of ``source`` writes twice: Python keeps the last and says nothing."""
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Dict):
            keys = [key.value for key in node.keys if isinstance(key, ast.Constant)]
            found += sorted({str(key) for key in keys if keys.count(key) > 1})
    return found


def test_no_family_writes_a_shape_twice() -> None:
    assert _repeated('BOTTOMS = {"bbq": 0.86, "tv": 0.86, "bbq": 0.8}') == ["bbq"]
    files = sorted(Path(size_ladder_families.__file__).parent.glob("*.py"))
    assert len(files) > 1
    assert {f.name: r for f in files if (r := _repeated(f.read_text(encoding="utf-8")))} == {}
