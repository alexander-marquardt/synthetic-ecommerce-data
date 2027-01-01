"""A family with a narrower size ladder is a module, found by walking its package (#1202).

The tests plant a probe module in a throwaway directory put on the package path, in a subprocess
so the import-time table is built fresh, then hold the contract.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from synthetic_ecommerce_data.domains.retail import size_ladder, size_ladder_families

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


def test_the_shared_table_repeats_no_family_shape() -> None:
    """A row in ``size_ladder.py`` would silently win over the family's own."""
    text = Path(size_ladder.__file__).read_text(encoding="utf-8")
    shapes = size_ladder_families.bottoms()
    assert "basketball" in shapes
    assert [shape for shape in shapes if f'"{shape}"' in text] == []
