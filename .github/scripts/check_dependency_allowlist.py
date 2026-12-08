"""The direct-dependency allowlist gate (#16448): the list only shrinks.

``.github/dependency_allowlist.json`` names every direct dependency of every
``pyproject.toml`` and ``package.json`` in the tree, by manifest and group. This
script derives the same data from the tree and refuses:

- (a) a dependency a manifest declares that the list does not name;
- a stale entry (on the list, in no manifest), so the list always equals the
  manifests;
- with ``--base-root`` (the tree at the PR's base): (b) an entry the base's list
  did not have, and (c) an entry count above the base's, a ``uv.lock`` or
  ``package-lock.json`` with more packages than the base's, or a deployed runtime
  count above the base's, unless ``--labels`` holds ``dependency-approved``, the
  maintainer's approval.

In a tree that holds the deployed packages the summary splits each lock into
``runtime``, the closure a customer deploys (the headline, #16710), and ``dev``,
the build, CI and dev packages.

A lock's packages are counted from the two trees, never recorded in the list: a
recorded total is right only for the lock it was counted from, so another PR's
merge makes it wrong with no conflict (#16760); the runtime and dev counts are
derived the same way.

A list may be split (#16835): beside ``X.json`` the directory ``X/`` holds one
file per manifest, named by its path with ``/`` written ``__``
(``packages__prism-engine__pyproject.toml.json``), and ``about.json``. Where
the directory exists it is the list, read in name order, so two pull requests
that change different manifests change different files. elastic/prism's list is
split; a sister's, and the generator's, may stay one file.

Every refusal names the dependency (or lock) and what to do. ``--write``
rewrites the list from the tree, in the form it has. Standard library only, so the CI job installs
nothing. The rule and how to clear a red: Docs: dependency-allowlist.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tomllib
from collections.abc import Iterator, Sequence
from pathlib import Path

ALLOWLIST = ".github/dependency_allowlist.json"
APPROVAL_LABEL = "dependency-approved"
# This script's path in elastic/prism, and in the generator's byte-for-byte copy.
SCRIPT = ".github/scripts/check_dependency_allowlist.py"
WRITE_COMMAND = f"python3 {SCRIPT} --write"


def about(command: str) -> str:
    """The list's ``about`` line, naming the command that regenerates it."""
    return (
        "Every direct dependency of this repo by manifest and group (#16448). CI "
        "refuses a manifest entry not listed here, a stale one, and a new entry or a "
        f"lock with more packages without the PR label {APPROVAL_LABEL}. "
        f"Regenerate: {command}. "
        "Rule: contributing/dependency-allowlist.md."
    )


ABOUT = about(WRITE_COMMAND)


def write_command(root: Path, allowlist: str) -> str:
    """The command that rewrites ``allowlist`` from ``root``'s tree.

    A tree that holds this script (elastic/prism, the generator's copy) runs its
    own; a sister calling the reusable workflow holds none, so it runs core's
    from a checkout of elastic/prism, on its own root.
    """
    flag = "" if allowlist == ALLOWLIST else f" --allowlist {allowlist}"
    if (root / SCRIPT).is_file():
        return f"python3 {SCRIPT}{flag} --write"
    return f"python3 <a checkout of elastic/prism>/{SCRIPT} --root .{flag} --write"


# Tool state, never a manifest of the repo's own: a clone's history, a
# virtualenv, an agent's scratch and installed packages. Every other directory,
# hidden or not (.github, .devcontainer, .tools), is read: CI can install from it.
PRUNED = frozenset({".git", ".venv", ".agent", "node_modules"})
MANIFESTS = frozenset({"pyproject.toml", "package.json"})
LOCKS = frozenset({"uv.lock", "package-lock.json"})
NPM_GROUPS = (
    "dependencies",
    "devDependencies",
    "optionalDependencies",
    "peerDependencies",
)
# What a customer deploys (the 2026-11-23 ruling on #16284): the workspace packages
# of the root ``uv.lock`` as ``uv sync --no-dev`` installs them, and the runtime
# packages of the Studio UI's lock.
DEPLOYED_UV_LOCK = "uv.lock"
DEPLOYED_PACKAGES = (
    "prism-analytics",
    "prism-app-server",
    "prism-engine",
    "prism-studio",
)
DEPLOYED_NPM_LOCK = "search-ui/package-lock.json"
_NAME = re.compile(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)")

# (manifest, group, name): one entry of the list.
Entry = tuple[str, str, str]

# A split list's files (#16835): the ``about`` line, and a manifest's path with ``/`` so written.
ABOUT_FILE = "about.json"
_SLASH = "__"


def split_dir(root: Path, allowlist: str) -> Path:
    """Where ``allowlist``'s split form lives: ``X.json``'s is the directory ``X/`` beside it."""
    return root / allowlist.removesuffix(".json")


def shown(root: Path, allowlist: str) -> str:
    """The list's path as the messages name it: the directory where the list is split."""
    folder = split_dir(root, allowlist)
    return f"{folder.relative_to(root).as_posix()}/" if folder.is_dir() else allowlist


def _manifest_file(manifest: str) -> str:
    if _SLASH in manifest:
        raise ValueError(
            f"manifest {manifest!r} holds {_SLASH!r}, which a split list's file name "
            f"writes for '/': rename the directory, or keep the list one file"
        )
    return manifest.replace("/", _SLASH) + ".json"


def has_list(root: Path, allowlist: str) -> bool:
    return split_dir(root, allowlist).is_dir() or (root / allowlist).is_file()


def load(root: Path, allowlist: str) -> dict:
    """The list under ``root``: its split directory where that exists, else the one file."""
    folder = split_dir(root, allowlist)
    if not folder.is_dir():
        return json.loads((root / allowlist).read_text())
    listed: dict = {"manifests": {}}
    for path in sorted(folder.glob("*.json")):
        data = json.loads(path.read_text())
        if path.name == ABOUT_FILE:
            listed["about"] = data["about"]
        else:
            manifest = path.name.removesuffix(".json").replace(_SLASH, "/")
            listed["manifests"][manifest] = data
    return listed


def write(root: Path, allowlist: str, tree: dict) -> str:
    """Write ``tree`` in the list's form; the path written.

    A split list is written whole, so a manifest that left the tree leaves its
    file, and the single file a rebase kept beside the directory is deleted.
    """
    folder = split_dir(root, allowlist)
    if not folder.is_dir():
        (root / allowlist).write_text(json.dumps(tree, indent=2) + "\n")
        return allowlist
    files = {_manifest_file(m): groups for m, groups in tree["manifests"].items()}
    for old in folder.glob("*.json"):
        old.unlink()
    for name, data in {ABOUT_FILE: {"about": tree["about"]}, **files}.items():
        (folder / name).write_text(json.dumps(data, indent=2) + "\n")
    if folder != root / allowlist:
        (root / allowlist).unlink(missing_ok=True)
    return shown(root, allowlist)


def leftover(root: Path, allowlist: str, command: str = WRITE_COMMAND) -> list[str]:
    """The refusal of a single file left beside its split form, as a rebase may leave it."""
    folder = split_dir(root, allowlist)
    if (
        folder == root / allowlist
        or not folder.is_dir()
        or not (root / allowlist).exists()
    ):
        return []
    return [
        f"{allowlist} is left beside its split form {shown(root, allowlist)}, which is the list "
        f"(#16835): an edit to it is not read. Delete it and run `{command}`."
    ]


def _files(root: Path) -> Iterator[Path]:
    """Every manifest and lock under ``root``, outside the ``PRUNED`` directories."""
    for here, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in PRUNED)
        for name in sorted(names):
            if name in MANIFESTS or name in LOCKS:
                yield Path(here) / name


def _pep503(requirement: str) -> str:
    match = _NAME.match(requirement)
    if match is None:
        raise ValueError(f"cannot read a package name from requirement {requirement!r}")
    return re.sub(r"[-_.]+", "-", match.group(1)).lower()


def _python_groups(data: dict) -> dict[str, list[str]]:
    project = data.get("project", {})
    groups: dict[str, list] = {
        "build-system.requires": data.get("build-system", {}).get("requires", []),
        "project.dependencies": project.get("dependencies", []),
        "tool.uv.dev-dependencies": data.get("tool", {})
        .get("uv", {})
        .get("dev-dependencies", []),
    }
    for extra, requirements in project.get("optional-dependencies", {}).items():
        groups[f"project.optional-dependencies.{extra}"] = requirements
    for group, requirements in data.get("dependency-groups", {}).items():
        groups[f"dependency-groups.{group}"] = requirements
    # A ``{include-group = ...}`` table names another group, not a package.
    return {
        g: sorted({_pep503(r) for r in reqs if isinstance(r, str)})
        for g, reqs in groups.items()
    }


def _npm_groups(data: dict) -> dict[str, list[str]]:
    return {group: sorted(data.get(group, {})) for group in NPM_GROUPS}


def _lock_count(path: Path) -> int:
    if path.name == "uv.lock":
        return len(tomllib.loads(path.read_text()).get("package", []))
    # The "" key of a v2/v3 package-lock is the root project itself.
    return len([key for key in json.loads(path.read_text()).get("packages", {}) if key])


def _uv_split(lock: dict) -> tuple[int, int, bool]:
    """``(runtime, dev, deployed)``: a uv lock's third-party packages, by who needs them.

    A workspace member is our own code, so it is in neither count. ``deployed`` is
    false for a lock whose workspace holds none of ``DEPLOYED_PACKAGES``.
    """
    members = set(lock.get("manifest", {}).get("members", []))
    packages = {p["name"]: p for p in lock.get("package", [])}
    third_party = set(packages) - members
    roots = members.intersection(DEPLOYED_PACKAGES)
    missing = sorted(set(DEPLOYED_PACKAGES) - roots)
    if roots and missing:
        raise ValueError(
            f"{DEPLOYED_UV_LOCK} has no workspace member {', '.join(missing)}: a deployed "
            f"package was renamed or removed, so update DEPLOYED_PACKAGES in {SCRIPT}"
        )
    # An edge is followed whatever its marker, as uv resolves the lock for every platform.
    visited: set[tuple[str, tuple[str, ...]]] = set()
    stack: list[tuple[str, tuple[str, ...]]] = [(name, ()) for name in sorted(roots)]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        package = packages[node[0]]
        edges = list(package.get("dependencies", []))
        for extra in node[1]:
            edges += package.get("optional-dependencies", {}).get(extra, [])
        stack += [(edge["name"], tuple(edge.get("extra", []))) for edge in edges]
    runtime = third_party.intersection(name for name, _ in visited)
    return len(runtime), len(third_party - runtime), bool(roots)


def _split(root: Path, locks: dict[str, int]) -> tuple[dict[str, int], dict[str, int]]:
    """Each lock's ``runtime`` and ``dev`` counts; both empty in a tree that deploys nothing."""
    uv_lock = root / DEPLOYED_UV_LOCK
    if not uv_lock.is_file():
        return {}, {}
    in_uv, dev_in_uv, deployed = _uv_split(tomllib.loads(uv_lock.read_text()))
    if not deployed:
        return {}, {}
    # A lock that deploys nothing is a tool's own, so all of it is dev/CI.
    runtime, dev = {DEPLOYED_UV_LOCK: in_uv}, {**locks, DEPLOYED_UV_LOCK: dev_in_uv}
    if DEPLOYED_NPM_LOCK in locks:
        packages = json.loads((root / DEPLOYED_NPM_LOCK).read_text())["packages"]
        # npm marks what only a devDependency reaches ``dev`` or ``devOptional``.
        runtime[DEPLOYED_NPM_LOCK] = len(
            [
                key
                for key, entry in packages.items()
                if key and not (entry.get("dev") or entry.get("devOptional"))
            ]
        )
        dev[DEPLOYED_NPM_LOCK] -= runtime[DEPLOYED_NPM_LOCK]
    return dict(sorted(runtime.items())), dict(sorted(dev.items()))


def derive(root: Path, command: str = WRITE_COMMAND) -> dict:
    """The list as the tree has it: only non-empty groups and manifests."""
    manifests: dict[str, dict[str, list[str]]] = {}
    for path in _files(root):
        if path.name in LOCKS:
            continue
        rel = path.relative_to(root).as_posix()
        if path.name == "pyproject.toml":
            groups = _python_groups(tomllib.loads(path.read_text()))
        else:
            groups = _npm_groups(json.loads(path.read_text()))
        kept = {group: names for group, names in sorted(groups.items()) if names}
        if kept:
            manifests[rel] = kept
    return {"about": about(command), "manifests": manifests}


def lock_counts(root: Path) -> dict[str, int]:
    """The packages each lock of the tree holds."""
    return {
        path.relative_to(root).as_posix(): _lock_count(path)
        for path in _files(root)
        if path.name in LOCKS
    }


def entries(allowlist: dict) -> set[Entry]:
    return {
        (manifest, group, name)
        for manifest, groups in allowlist.get("manifests", {}).items()
        for group, names in groups.items()
        for name in names
    }


def _describe(entry: Entry) -> str:
    manifest, group, name = entry
    return f"`{name}` ({manifest}, {group})"


def split_counts(root: Path) -> tuple[dict[str, int], dict[str, int]]:
    """The tree's ``(runtime, dev)`` counts by lock; both empty where nothing is deployed."""
    return _split(root, lock_counts(root))


def runtime_growth(runtime: dict[str, int], base_runtime: dict[str, int]) -> list[str]:
    """Refusals of a deployed runtime closure above the base's: (c)'s runtime."""
    return [
        f"the deployed runtime closure of `{lock}` rises to {count} packages from the "
        f"base's {base_runtime[lock]}: every customer deployment would carry the new ones. "
        f"Cut the dependency that pulls them in, or ask the maintainer for the "
        f"`{APPROVAL_LABEL}` label."
        for lock, count in sorted(runtime.items())
        # A base that deploys nothing, or from before the split, has no runtime to compare.
        if lock in base_runtime and count > base_runtime[lock]
    ]


def consistency(
    listed: dict,
    tree: dict,
    allowlist: str = ALLOWLIST,
    command: str = WRITE_COMMAND,
) -> list[str]:
    """Refusals where the list and the tree differ: (a) and stale entries."""
    problems: list[str] = []
    on_list, in_tree = entries(listed), entries(tree)
    for entry in sorted(in_tree - on_list):
        problems.append(
            f"{_describe(entry)} is a direct dependency that {allowlist} does not list. "
            f"Remove it from the manifest, or add it with `{command}` and ask the "
            f"maintainer for the `{APPROVAL_LABEL}` label on this PR."
        )
    for entry in sorted(on_list - in_tree):
        problems.append(
            f"{_describe(entry)} is on {allowlist} but in no manifest: a stale entry. "
            f"Remove it from the list (`{command}`), so the count goes down."
        )
    return problems


def growth(listed: dict, base: dict, allowlist: str = ALLOWLIST) -> list[str]:
    """Refusals of what the list gained over the base's list: (b) and (c)'s entries."""
    problems: list[str] = []
    for entry in sorted(entries(listed) - entries(base)):
        problems.append(
            f"{_describe(entry)} is a new entry on {allowlist}, and this PR has no "
            f"`{APPROVAL_LABEL}` label. Drop the dependency, or ask the maintainer to add the label."
        )
    head_total, base_total = len(entries(listed)), len(entries(base))
    if head_total > base_total:
        problems.append(
            f"{allowlist} names {head_total} direct dependencies, up from the base's {base_total}; "
            f"the count only goes down without the `{APPROVAL_LABEL}` label."
        )
    return problems


def lock_growth(locks: dict[str, int], base_locks: dict[str, int]) -> list[str]:
    """Refusals of a lock that holds more packages than the base's: (c)'s locks."""
    return [
        f"lock `{lock}` rises to {count} packages from the base's {base_locks.get(lock, 0)}; "
        f"cut the dependency that pulls the new packages in, or ask the maintainer for the "
        f"`{APPROVAL_LABEL}` label."
        for lock, count in sorted(locks.items())
        if count > base_locks.get(lock, 0)
    ]


def summary(
    listed: dict,
    locks: dict[str, int],
    compared: bool,
    split: tuple[dict[str, int], dict[str, int]] = ({}, {}),
) -> str:
    runtime, dev = split
    lines = ["## Direct-dependency allowlist (#16448)", ""]
    if runtime:
        lines += [
            f"**Deployed runtime closure: {sum(runtime.values())} packages** "
            "(the headline, #16710).",
            f"Dev, build and CI packages: {sum(dev.values())}.",
            "",
            "| lock | packages | deployed runtime | dev/CI |",
            "| --- | --- | --- | --- |",
        ]
        lines += [
            f"| `{lock}` | {count} | {runtime.get(lock, 0)} | {dev.get(lock, 0)} |"
            for lock, count in sorted(locks.items())
        ]
    else:
        lines += ["| lock | packages |", "| --- | --- |"]
        lines += [f"| `{lock}` | {count} |" for lock, count in sorted(locks.items())]
    lines += ["", f"Direct dependencies on the list: {len(entries(listed))}."]
    if not compared:
        lines.append(
            "No base tree with a list was given, so new entries and raised counts were not compared "
            "(only a pull_request run, which can read the PR's labels, compares them)."
        )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--base-root", type=Path, help="the tree at the PR's base")
    parser.add_argument("--labels", default="", help="the PR's labels, comma-separated")
    parser.add_argument(
        "--allowlist",
        default=ALLOWLIST,
        help="the list's path under --root (a sister names its own)",
    )
    parser.add_argument(
        "--write", action="store_true", help="rewrite the list from the tree"
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()
    command = write_command(root, args.allowlist)
    tree = derive(root, command)
    if args.write:
        written = write(root, args.allowlist, tree)
        print(
            f"wrote {written}: {len(entries(tree))} entries, locks {lock_counts(root)}"
        )
        return 0
    listed = load(root, args.allowlist)
    named = shown(root, args.allowlist)
    problems = leftover(root, args.allowlist, command)
    problems += consistency(listed, tree, named, command)
    locks = lock_counts(root)
    split = _split(root, locks)
    labels = {label.strip() for label in args.labels.split(",")}
    # A base with no list is the PR that adds it: there is nothing to compare.
    # A base from before the split holds the one file: either form is compared.
    compared = args.base_root is not None and has_list(args.base_root, args.allowlist)
    if compared and APPROVAL_LABEL not in labels:
        base = load(args.base_root, args.allowlist)
        problems += growth(listed, base, named)
        problems += lock_growth(locks, lock_counts(args.base_root))
        problems += runtime_growth(split[0], split_counts(args.base_root)[0])
    print(summary(listed, locks, compared, split))
    for problem in problems:
        print(f"::error::{problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
