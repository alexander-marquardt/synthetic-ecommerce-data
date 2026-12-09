"""Check, or renew, the pinned copy of core's mypy ratchet and changed-line mutants (#1181).

elastic/prism is private and this public repository cannot call its reusable workflow
(`reusable-pr-quality.yaml`), so the `mypy` and `mutants` jobs run a copy of the scripts behind
it, under `.github/pr-checks/`, pinned by `PIN.json` beside this file. The layout keeps core's:
`pr_quality.py` finds its tool pins by its own place in it.

    python3 .github/pr-checks/verify_pin.py                    # check the copy
    python3 .github/pr-checks/verify_pin.py --update ../prism  # copy core's HEAD, re-pin

`tool-pins.lock` is the one file that is not core's bytes: the mypy version of core's `uv.lock`,
in that file's own form, which `pr_quality.py` reads in a copy. `--update` writes and pins it too.
The check and the copying are those of `.github/dependency-review/verify_pin.py`.
Standard library only: it runs before anything is installed. Docs: docs/type-and-mutant-gates.md.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).resolve().parent
#: Each copied file: the same path here and in core.
FILES = (
    ".github/scripts/pr_quality.py",
    "scripts/added_lines.py",
    "scripts/changed_line_mutants.py",
    "scripts/working_tree_subject.py",
)
TOOL_PINS = "tool-pins.lock"
MYPY = re.compile(r'^\[\[package\]\]\nname = "mypy"\nversion = "[^"]+"\n', re.M)


def _copier() -> ModuleType:
    path = HERE.parent / "dependency-review" / "verify_pin.py"
    spec = importlib.util.spec_from_file_location("dependency_review_verify_pin", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.FILES = {rel: rel for rel in FILES}
    module.COPIED_DIRS = ("scripts", ".github")
    return module


def problems(here: Path = HERE) -> list[str]:
    found: list[str] = _copier().problems(here)
    return found


def update(core: Path, commit: str, here: Path = HERE) -> str:
    """Copy FILES and core's mypy pin at ``commit`` and rewrite PIN.json; returns the full sha."""
    sha: str = _copier().update(core, commit, here)
    lock = subprocess.run(
        ["git", "-C", str(core), "show", f"{sha}:uv.lock"], check=True, capture_output=True
    ).stdout.decode()
    match = MYPY.search(lock)
    if match is None:
        raise SystemExit(f"{core} at {sha}: uv.lock pins no mypy")
    (here / TOOL_PINS).write_text(match[0], encoding="utf-8")
    pin_file = here / "PIN.json"
    pin = json.loads(pin_file.read_text(encoding="utf-8"))
    pin["sha256"][TOOL_PINS] = hashlib.sha256((here / TOOL_PINS).read_bytes()).hexdigest()
    pin_file.write_text(json.dumps(pin, indent=2) + "\n", encoding="utf-8")
    return sha


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--update", type=Path, metavar="CORE", help="a checkout of elastic/prism")
    parser.add_argument("--commit", default="HEAD", help="the core revision to copy (--update)")
    args = parser.parse_args(argv)
    if args.update:
        print(f"copied {len(FILES)} files of elastic/prism at {update(args.update, args.commit)}")
        return 0
    found = problems()
    for line in found:
        print(line)
    if found:
        print(
            "The copy of core's pull-request checks was edited by hand or only partly updated. Run "
            "`python3 .github/pr-checks/verify_pin.py --update <a core checkout>` and commit it."
        )
        return 1
    print("pr-checks copy: every pinned file matches its pin")
    return 0


if __name__ == "__main__":
    sys.exit(main())
