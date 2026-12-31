"""Refuse a PR that adds a dependency or changes a base image without a ``Dependency:`` line (#16294).

Each package a PR adds, and each base image it changes, names in its body the import-vs-build rule it meets
(contributing/dependencies.md, ruled on #16293):

    Dependency: <name> — <rule-name> — <one-line reason>

The separators may be an em dash, an en dash or ``--``; backticks around the
name or the rule are allowed. The label is read in any case and as a
list item (``- Dependency: ...``), so a line spelled so is checked, not skipped. ``<rule-name>`` is one of the names in the page's
table under "The rules, by the name a PR cites"; for a base image it is one of
the ``base-*`` names the page lists under "Container images". This script reads
both lists and keeps no copy; tests/test_dependency_line_gate_16294.py pins them
to ``RULES`` in scripts/dependency_thresholds.py and scripts/container_images.py.

What counts as added: a name a changed ``pyproject.toml`` or ``package.json``
declares at the PR's head (every group check_dependency_allowlist.py reads)
that no manifest of the same kind declared at the merge base. A version bump,
a name moved between groups and a name another manifest already declares need
no line. ``uv.lock``'s direct set is its ``pyproject.toml``'s, so the lock is not
read. Manifests under ``node_modules``, ``.venv`` and the other pruned
directories are not read.

In a Dockerfile (read by scripts/dockerfile_lines.py) what counts is a ``FROM``
image, an ``ARG`` default resolved, and a package a ``RUN`` line installs by
name. Each is compared with the same file at the merge base, so a swap to an
image another Dockerfile uses needs a line; a file new at that path is compared
with every Dockerfile there, so a moved one needs none. A change of version
alone (``python:3.12-slim`` to ``3.13-slim``, or a digest) is a bump.

A ``Dependency:`` line the body holds is checked even when nothing is added: a
line that cannot be read, an unknown rule name or a placeholder reason is
refused. A line in an HTML comment or a fenced block is not read. Whether the
cited rule really holds is the reviewer's call (contributing/review.md).

Every manifest is read out of git at the merge base and the head, never off
the disk, so the verdict is the range's. Exit 0 passes, 1 refuses, 3 means
nothing was judged (a range git cannot read, a manifest that does not parse,
a page without the table).

The repository judged is this script's own, from any working directory, unless
``--tree`` names another: a sister's ``dependency-lines`` leg
(reusable-pr-quality.yaml) passes the caller's.

Usage: check_dependency_lines.py --diff-range BASE...HEAD --pr-body-file FILE [--tree DIR]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from check_could_break import readable
from check_dependency_allowlist import MANIFESTS, PRUNED, declared_groups
from check_docs_impact import (
    CouldNotJudge,
    GitRunner,
    could_not_judge,
    read_gate_inputs,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from dockerfile_lines import (  # noqa: E402  # the sys.path insert above is what makes this import resolvable
    base_image,
    installed,
    is_dockerfile,
    language_installed,
    name_tag,
    stages,
)

__all__ = [
    "CouldNotJudge",
    "GitRunner",
    "RULE_PAGE",
    "base_rule_names",
    "main",
    "rule_names",
]

GATE = "dependency-lines"
RULE_PAGE = Path(__file__).resolve().parents[2] / "contributing" / "dependencies.md"
RULE_HEADING = "## The rules, by the name a PR cites"
BASE_HEADING = "## Container images"
FORM = "Dependency: <name> — <rule-name> — <one-line reason>"
KIND = {"pyproject.toml": "python", "package.json": "npm"}

_ROW_RE = re.compile(r"^\|\s*`([a-z][a-z0-9-]*)`\s*\|")
_BASE_RE = re.compile(r"^- `(base-[a-z-]+)`:")
_LINE_RE = re.compile(r"^[ \t]*(?:[-*+][ \t]+)?Dependency:(?P<rest>.*)$", re.M | re.I)
_SEP = r"[ \t]+(?:—|–|--?)[ \t]+"
_PARTS_RE = re.compile(
    rf"^[ \t]*(?P<name>\S+){_SEP}(?P<rule>\S+){_SEP}(?P<reason>\S.*?)[ \t]*$"
)
_PLACEHOLDER_RE = re.compile(r"<[^<>\n]+>")
_MISSING = ("does not exist", "exists on disk, but not in")


@dataclass(frozen=True)
class Added:
    name: str
    manifest: str
    group: str
    image: bool = False


def _key(name: str) -> str:
    """One spelling per package: PEP 503's, which npm's lower-case names keep; an image's digest is dropped."""
    return re.sub(r"[-_.]+", "-", name.strip("`").split("@sha256:")[0]).lower()


def rule_names(page: str) -> list[str]:
    """The rule names the page's table lists, in its order."""
    return _names(page, RULE_HEADING, _ROW_RE)


def base_rule_names(page: str) -> list[str]:
    """The ``base-*`` rule names the page lists for an image, in its order."""
    return _names(page, BASE_HEADING, _BASE_RE)


def _names(page: str, heading: str, row: re.Pattern[str]) -> list[str]:
    names: list[str] = []
    inside = seen = False
    for line in page.splitlines():
        if line == heading:
            inside = seen = True
        elif line.startswith("## "):
            inside = False
        elif inside:
            names.extend(row.findall(line))
    if not seen:
        raise CouldNotJudge(f"{RULE_PAGE.name} has no {heading!r} section")
    if not names:
        raise CouldNotJudge(f"the {heading!r} section holds no rule rows")
    return names


def _run_in(tree: Path) -> GitRunner:
    """Run git in ``tree``: a sister's checkout, when core's script judges one."""

    def run(argv: list[str]) -> tuple[int, str, str]:
        done = subprocess.run(  # noqa: S603  # argv is this module's and changed_paths' literal git argv, its range refused when it opens with a dash
            argv, capture_output=True, text=True, check=False, cwd=tree
        )
        return done.returncode, done.stdout, done.stderr

    return run


def _git(run: GitRunner, *argv: str) -> str:
    code, stdout, stderr = run(["git", *argv])
    if code != 0:
        raise CouldNotJudge(
            f"git {argv[0]} failed ({stderr.strip() or f'exit {code}'})"
        )
    return stdout


def _show(run: GitRunner, rev: str, path: str) -> str | None:
    """``path``'s text at ``rev``, or None when ``rev`` does not hold it."""
    code, stdout, stderr = run(["git", "show", f"{rev}:{path}"])
    if code == 0:
        return stdout
    if any(marker in stderr for marker in _MISSING):
        return None
    raise CouldNotJudge(
        f"git show {rev}:{path} failed ({stderr.strip() or f'exit {code}'})"
    )


def _is_manifest(path: str) -> bool:
    parts = PurePosixPath(path).parts
    return bool(parts) and parts[-1] in MANIFESTS and not PRUNED.intersection(parts)


def _groups(path: str, text: str) -> dict[str, list[str]]:
    try:
        return declared_groups(PurePosixPath(path).name, text)
    except ValueError as error:
        raise CouldNotJudge(f"{path} does not parse ({error})") from error


def _is_dockerfile(path: str) -> bool:
    parts = PurePosixPath(path).parts
    return is_dockerfile(parts[-1]) and not PRUNED.intersection(parts)


def _ends(diff_range: str, run: GitRunner) -> tuple[str, str]:
    """The range's merge base and head."""
    base, sep, head = diff_range.partition("...")
    if not sep or not base or not head:
        raise CouldNotJudge(f"{diff_range!r} is not a BASE...HEAD range")
    return _git(run, "merge-base", base, head).strip(), head


def _at_base(
    run: GitRunner, merge_base: str, wanted: Callable[[str], bool]
) -> Iterator[tuple[str, str]]:
    """Each ``wanted`` file the merge base holds, with its text, in path order."""
    listed = _git(run, "ls-tree", "-r", "-z", "--name-only", merge_base)
    for path in sorted(p for p in listed.split("\0") if p and wanted(p)):
        text = _show(run, merge_base, path)
        if text is None:
            raise CouldNotJudge(
                f"{path} is listed at the merge base but cannot be read"
            )
        yield path, text


def _held(path: str, text: str) -> dict[tuple[str, str], Added]:
    """What a Dockerfile holds, by what a version bump leaves alone."""
    held: dict[tuple[str, str], Added] = {}
    for stage in stages(text):
        # With its tag spelled out, so no package shares an image's name.
        ref = ":".join(name_tag(stage.ref))
        held.setdefault(("image", base_image(ref)), Added(ref, path, "FROM", True))
        for command, _comments in stage.runs:
            for name in installed(command) + language_installed(command):
                held.setdefault(
                    ("package", _key(name)), Added(name, path, "RUN install")
                )
    return held


def added_to_dockerfiles(
    diff_range: str, paths: list[str], run: GitRunner
) -> list[Added]:
    """The base images and packages the range's changed Dockerfiles add, in path order."""
    changed = sorted(path for path in paths if _is_dockerfile(path))
    if not changed:
        return []
    merge_base, head = _ends(diff_range, run)
    added: list[Added] = []
    for path in changed:
        text = _show(run, head, path)
        if text is None:
            continue  # deleted: it adds nothing
        before = _show(run, merge_base, path)
        known: set[tuple[str, str]] = set()
        if before is not None:
            known.update(_held(path, before))
        else:  # new at this path, perhaps moved here
            for other, held in _at_base(run, merge_base, _is_dockerfile):
                known.update(_held(other, held))
        added += [dep for key, dep in _held(path, text).items() if key not in known]
    return added


def added_dependencies(
    diff_range: str, paths: list[str], run: GitRunner
) -> list[Added]:
    """The direct dependencies the range's changed manifests add, in path order."""
    changed = sorted(path for path in paths if _is_manifest(path))
    if not changed:
        return []
    merge_base, head = _ends(diff_range, run)
    known: dict[str, set[str]] = {kind: set() for kind in KIND.values()}
    for path, text in _at_base(run, merge_base, _is_manifest):
        kind = KIND[PurePosixPath(path).name]
        for names in _groups(path, text).values():
            known[kind].update(_key(name) for name in names)
    added: list[Added] = []
    for path in changed:
        text = _show(run, head, path)
        if text is None:
            continue  # deleted: it adds nothing
        kind = KIND[PurePosixPath(path).name]
        for group, names in sorted(_groups(path, text).items()):
            for name in names:
                if _key(name) not in known[kind]:
                    known[kind].add(_key(name))
                    added.append(Added(name, path, group))
    return added


def body_lines(body: str, rules: list[str]) -> tuple[dict[str, str], list[str]]:
    """The body's readable ``Dependency:`` lines by package, and the problems."""
    cited: dict[str, str] = {}
    problems: list[str] = []
    for found in _LINE_RE.finditer(readable(body)):
        line = found.group(0).strip()
        parts = _PARTS_RE.match(found.group("rest"))
        if parts is None:
            problems.append(f"this line cannot be read, the form is `{FORM}`: {line}")
            continue
        name, rule = parts.group("name").strip("`"), parts.group("rule").strip("`")
        if rule not in rules:
            problems.append(
                f"`{name}` cites {rule!r}, which is not a ruled name: {line}"
            )
        elif _PLACEHOLDER_RE.search(name) or _PLACEHOLDER_RE.search(
            parts.group("reason")
        ):
            problems.append(
                f"`{name}`'s line still holds a template placeholder for its reason: {line}"
            )
        else:
            cited[_key(name)] = rule
    return cited, problems


def main(argv: list[str] | None = None, run: GitRunner | None = None) -> int:
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--tree", type=Path)
    own, rest = parser.parse_known_args(argv)
    runner_for_tree = _run_in(own.tree) if own.tree else None
    inputs = read_gate_inputs(
        GATE, __doc__.splitlines()[0], rest, run or runner_for_tree, None
    )
    if isinstance(inputs, int):
        return inputs
    args, runner, _tree, paths = inputs
    try:
        page = RULE_PAGE.read_text(encoding="utf-8")
        rules, base_rules = rule_names(page), base_rule_names(page)
        added = added_dependencies(args.diff_range, paths, runner)
        added += added_to_dockerfiles(args.diff_range, paths, runner)
        body = Path(args.pr_body_file).read_text(encoding="utf-8")
    except (CouldNotJudge, OSError) as error:
        return could_not_judge(GATE, str(error))
    cited, problems = body_lines(body, rules + base_rules)
    for dep in added:
        rule = cited.get(_key(dep.name))
        if rule is None:
            problems.append(
                f"`{dep.name}` ({dep.manifest}, {dep.group}) is added with no `Dependency:` line"
            )
        elif (rule in base_rules) != dep.image:
            problems.append(
                f"`{dep.name}` ({dep.manifest}, {dep.group}) cites {rule}, a rule for "
                f"{'a package' if dep.image else 'a base image'}"
            )
    if problems:
        sys.stderr.write(
            f"{GATE}: the PR body does not name a ruled rule for each added "
            "dependency and changed base image (#16294):\n"
            + "".join(f"  - {problem}\n" for problem in problems)
            + f"\nEach needs one line: {FORM}\n"
            f"The ruled names ({RULE_PAGE.name}, {RULE_HEADING[3:]!r}): "
            f"{', '.join(rules)}\n"
            f"For a base image ({BASE_HEADING[3:]!r}): {', '.join(base_rules)}\n"
            "A version bump needs no line. Edit the body: elastic/prism's check re-runs on the "
            "edit; in another repository re-run the failed job, which reads the body again.\n"
        )
        return 1
    if not added:
        print(
            f"{GATE}: no direct dependency added and no base image changed over {args.diff_range}"
        )
        return 0
    for dep in added:
        print(f"{GATE}: `{dep.name}` ({dep.manifest}) cites {cited[_key(dep.name)]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
