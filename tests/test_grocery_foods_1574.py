"""A food's ingredients are rows of its family's module, found by walking a package (#1574).

``grocery_ingredients.py`` held the recipes, the small print, the families with no list and the base
ingredient of every label value in four shared tables. The last had one line per base ingredient
that listed every form of it, so two features that each wrote a new form of wheat rewrote the same
line. Each family is now ``grocery_foods/<family>.py``, and may name a base another module names.
The tests plant a probe module on the package path, then hold the contract on the real modules.
"""

from __future__ import annotations

import ast
import importlib
import json
import pkgutil
import subprocess
import sys
from collections.abc import Iterable
from pathlib import Path

import pytest

from synthetic_ecommerce_data.domains.retail import grocery_foods, grocery_ingredients
from synthetic_ecommerce_data.domains.retail.grocery_families import FAMILIES

PACKAGE = Path(grocery_foods.__file__).parent
MODULES = sorted(info.name for info in pkgutil.iter_modules(grocery_foods.__path__))
#: The package's modules, and the modules that keep a recipe table beside its families.
SOURCES = sorted([*PACKAGE.glob("*.py"), *PACKAGE.parent.glob("grocery_*_families.py")])

FOODS = {(fam.code, flavor.name) for fam in FAMILIES for flavor in fam.flavors if fam.food}
CODES = {fam.code for fam in FAMILIES}

REPORT = """
import json
from synthetic_ecommerce_data.domains.retail import grocery_foods
grocery_foods.__path__.append({extra!r})
from synthetic_ecommerce_data.domains.retail import grocery_ingredients as gi
print(json.dumps({{
    "listed": gi.ingredients("ZZP", "Probe Naan", "p1"),
    "bare": gi.ingredients("ZZN", "Probe Fig", "p1"),
    "bases": [gi.base_value(v) for v in ("probe naan", "wheat flour", "salt")],
    "kept": ["EGG" in gi.NO_LIST, "SWT" in gi.TAIL, ("CRK", "Cheddar Crackers") in gi.HEAD],
}}))
"""
PROBE = '''
HEAD = {("ZZP", "Probe Naan"): "probe naan, salt"}
TAIL = {"ZZP": "yeast"}
NO_LIST = frozenset({"ZZN"})
BASE_ROWS = """
wheat: probe naan; wheat flour
salt: salt
"""
'''


def _plant(tmp_path: Path, modules: dict[str, str]) -> str:
    for name, text in modules.items():
        (tmp_path / f"{name}.py").write_text(text, encoding="utf-8")
    return str(tmp_path)


def test_a_new_food_is_one_new_file_even_when_it_adds_a_form_of_a_shared_base(tmp_path) -> None:
    code = REPORT.format(extra=_plant(tmp_path, {"zz_probe": PROBE}))
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    got = json.loads(done.stdout)
    assert got["listed"] == ["probe naan", "salt", "yeast"] and got["bare"] is None
    assert got["bases"] == ["wheat", "wheat", "salt"]
    assert got["kept"] == [True, True, True], "the shipped families are still read"


def _read_all() -> None:
    grocery_foods.merged("HEAD")
    grocery_foods.merged("TAIL")
    grocery_foods.codes("NO_LIST")
    grocery_foods.base_rows()


@pytest.mark.parametrize(
    ("text", "words"),
    [
        ("X = 1\n", ("zz_bad", "no rows", "HEAD")),
        ('HEAD = {}\nBASE_ROWS = ""\n', ("zz_bad", "no rows")),
        ('HEAD = {("CRK", "Cheddar Crackers"): "salt"}\n', ("Cheddar Crackers", "snack_gaps")),
        ('TAIL = {"SWT": "salt"}\n', ("SWT", "zz_bad", "grocery_foods.sweets")),
        ('NO_LIST = frozenset({"EGG"})\n', ("EGG", "zz_bad", "grocery_foods.bakery_chilled")),
        ('BASE_ROWS = "barley: wheat flour"\n', ("wheat flour", "'wheat'", "'barley'")),
        ('BASE_ROWS = "figs: fig; dried fig; fig"\n', ("zz_bad", "'fig' twice")),
        ('BASE_ROWS = "figs fig"\n', ("zz_bad", "figs fig")),
        ('BASE_ROWS = "figs: fig; "\n', ("zz_bad", "figs: fig; ")),
    ],
    ids=["no-table", "empty-tables", "food-twice", "small-print-twice", "no-list-twice",
         "label-with-two-bases", "label-twice-in-a-module", "row-with-no-label", "row-open-ended"],
)  # fmt: skip
def test_a_bad_module_stops_the_load_and_is_named(tmp_path, monkeypatch, text, words) -> None:
    extra = _plant(tmp_path, {"zz_bad": text})
    monkeypatch.setattr(grocery_foods, "__path__", [*grocery_foods.__path__, extra])
    try:
        with pytest.raises(ValueError) as caught:
            _read_all()
    finally:
        sys.modules.pop(f"{grocery_foods.__name__}.zz_bad", None)
    assert [w for w in words if w not in str(caught.value)] == [], str(caught.value)


def _unknown(foods: Iterable[tuple[str, str]], codes: Iterable[str]) -> list[object]:
    """The foods and the family codes that no family of the grocery build sells."""
    return [*sorted(set(foods) - FOODS), *sorted(set(codes) - CODES)]


def test_no_module_names_an_unknown_food() -> None:
    assert _unknown([("CRK", "Cheddar Crakers")], ["CRK", "ZZZ"]) == [
        ("CRK", "Cheddar Crakers"),
        "ZZZ",
    ]
    gi = grocery_ingredients
    assert len(gi.HEAD) > 500
    assert _unknown(gi.HEAD, {*gi.TAIL, *gi.NO_LIST}) == []


def test_every_food_has_a_recipe_or_a_family_with_no_list_and_never_both() -> None:
    gi = grocery_ingredients
    assert sorted(food for food in FOODS if food[0] not in gi.NO_LIST and food not in gi.HEAD) == []
    assert sorted({code for code, _ in gi.HEAD} & gi.NO_LIST) == []
    assert sorted(gi.TAIL.keys() - {code for code, _ in gi.HEAD}) == []


def _repeated_keys(text: str) -> list[object]:
    """The literal keys a dict display of ``text`` states twice: python keeps the last one."""
    out: list[object] = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Dict):
            keys = [ast.unparse(k) for k in node.keys if k is not None]
            out += sorted({k for k in keys if keys.count(k) > 1})
    return out


def test_no_module_states_a_food_twice() -> None:
    twice = 'HEAD = {("A", "b"): "x", ("A", "c"): "y", ("A", "b"): "z"}'
    assert _repeated_keys(twice) == ["('A', 'b')"]
    assert len(SOURCES) > len(MODULES)
    assert {p.name: k for p in SOURCES if (k := _repeated_keys(p.read_text("utf-8")))} == {}


def test_a_module_defines_no_public_name_the_walk_would_not_read() -> None:
    """A misspelled ``TAIL`` beside a good ``HEAD`` would leave a food without its small print."""
    assert MODULES, "the package has families"
    stray = {}
    for name in MODULES:
        tree = ast.parse((PACKAGE / f"{name}.py").read_text(encoding="utf-8"))
        targets = [t for n in tree.body if isinstance(n, ast.Assign) for t in n.targets]
        targets += [n.target for n in tree.body if isinstance(n, ast.AnnAssign)]
        names = [ast.unparse(t) for t in targets]
        assert names, name
        if extra := [n for n in names if n[0] != "_" and n not in grocery_foods.TABLES]:
            stray[name] = extra
    assert stray == {}


def test_grocery_ingredients_names_no_food() -> None:
    """A row there is the line two open PRs conflict on."""
    tree = ast.parse(Path(grocery_ingredients.__file__).read_text(encoding="utf-8"))
    constants = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant)]
    words = {value for value in constants if isinstance(value, str)}
    assert sorted(words & CODES) == [], "move these rows to grocery_foods/<family>.py"
    assert grocery_foods.base_rows() == grocery_ingredients.BASE
    assert grocery_foods.merged("HEAD") == grocery_ingredients.HEAD


@pytest.mark.parametrize(
    ("family", "food"),
    [
        ("sweets", ("WGM", "Wine Gums")),
        ("sweets", ("GCH", "Grape Fruit Chews")),
        ("chocolate", ("CHB", "Milk")),
        ("colas", ("GGC", "Zero Sugar")),
        ("snack_gaps", ("JRK", "Maple Bacon Jerky")),
        ("lunch", ("SOU", "Tomato & Basil Soup")),
    ],
)
def test_a_food_is_a_row_of_its_familys_module(family: str, food: tuple[str, str]) -> None:
    module = importlib.import_module(f"{grocery_foods.__name__}.{family}")
    assert module.HEAD[food] == grocery_ingredients.HEAD[food]
