"""The direct-dependency allowlist gate (#16448): the list only shrinks.

``.github/dependency_allowlist.json`` names every direct dependency of every
``pyproject.toml`` and ``package.json`` in the tree, by manifest and group. This
script derives the same data from the tree and refuses:

- (a) a dependency a manifest declares that the list does not name;
- a stale entry (on the list, in no manifest), so the list always equals the
  manifests;
- with ``--base-root`` (the tree at the PR's base): (b) an entry the base's list
  did not have (a hard dependency moved into an extra of its own manifest is no
  new entry: it narrows what every install carries, #18027; nor is an extra
  naming a hard dependency of its own manifest, which only re-exports that
  package's extra), and (c) a direct-dependency count above the base's (such a
  re-export counted once), a ``uv.lock`` or
  ``package-lock.json`` with more packages than the base's, or a deployed runtime
  count above the base's, unless ``--labels`` holds ``dependency-approved``, the
  maintainer's approval.

A new ``pyproject.toml`` entry whose package a ``uv.lock`` of the base tree (or
core's, with ``--core-lock``) already holds enters no install, so it needs no
label (#18031): the summary names the lock and the packages that pull it in.

With ``--core-lock`` (core's ``uv.lock``, which a sister's run checks out), a
``uv.lock`` whose every added package core's lock already holds inherits core's
approval and needs no label (#18139); the summary names the core commit, and a
refusal names each added package core's lock does not hold.

A package on ``OFFICIAL_ELASTIC``, an official, supported Elastic library named
exactly, needs no label (#18421): neither a new entry naming one nor a lock or
deployed runtime rise made only of them. The packages such a library pulls in
are judged as any other, so a rise they make is refused. The set lives here, so
every sister (which runs this script) and the generator (a byte-for-byte copy)
read the same one.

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
from collections.abc import Collection, Iterator, Sequence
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
    "prism-connect",
    "prism-engine",
    "prism-studio",
)
DEPLOYED_NPM_LOCK = "search-ui/package-lock.json"
# Official, supported Elastic libraries, by the exact name each registry publishes
# them under (#18421). The maintainer, 2026-12-10: "Any official / supported
# Elastic libraries can be used without approval." Names, never a pattern: a name
# such as ``elastic-*`` can be squatted by anyone. A PyPI name is in its PEP 503
# form. A package joins by a PR naming its Elastic publisher page.
OFFICIAL_ELASTIC: dict[str, frozenset[str]] = {
    "pypi": frozenset(
        {
            "ecs-logging",
            "eland",
            "elastic-apm",
            "elastic-opentelemetry",
            "elastic-transport",
            "elasticsearch",
            "elasticsearch-dsl",
        }
    ),
    "npm": frozenset(
        {
            "@elastic/apm-rum",
            "@elastic/apm-rum-react",
            "@elastic/charts",
            "@elastic/datemath",
            "@elastic/ecs-pino-format",
            "@elastic/ecs-winston-format",
            "@elastic/elasticsearch",
            "@elastic/eui",
            "@elastic/eui-theme-borealis",
            "@elastic/eui-theme-common",
            "@elastic/prismjs-esql",
            "@elastic/react-search-ui",
            "@elastic/react-search-ui-views",
            "@elastic/search-ui",
            "@elastic/search-ui-elasticsearch-connector",
            "@elastic/transport",
            "elastic-apm-node",
        }
    ),
}
_NAME = re.compile(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
# The core PR a relock's title names: ``chore(lock): uv lock after elastic/prism#<n>``.
_CORE_PR = re.compile(r"\belastic/prism#\d+\b")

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


def official(path: str, name: str) -> bool:
    """Whether ``name``, in the manifest or lock at ``path``, is an official Elastic library.

    A ``pyproject.toml`` or ``uv.lock`` reads the PyPI set, any other file the npm
    one, so an npm package named like a PyPI library is judged (#18421).
    """
    registry = "pypi" if Path(path).name in {"pyproject.toml", "uv.lock"} else "npm"
    return name in OFFICIAL_ELASTIC[registry]


def _npm_name(key: str) -> str:
    """The package a ``package-lock.json`` key installs (``node_modules/a/node_modules/@b/c``: ``@b/c``)."""
    return key.rsplit("node_modules/", 1)[-1]


def _lock_packages(path: Path) -> list[str]:
    """The name of each package a lock holds, a second copy again; none where there is no lock."""
    if not path.is_file():
        return []
    if path.name == "uv.lock":
        return [p["name"] for p in tomllib.loads(path.read_text()).get("package", [])]
    # The "" key of a v2/v3 package-lock is the root project itself.
    return [
        _npm_name(key)
        for key in json.loads(path.read_text()).get("packages", {})
        if key
    ]


def _lock_count(path: Path, plain: bool = False) -> int:
    """The packages a lock holds; with ``plain``, those that are no official Elastic library."""
    names = _lock_packages(path)
    return len([n for n in names if not official(path.name, n)] if plain else names)


def _uv_split(
    lock: dict, skip: Collection[str] = (), is_base: bool = False
) -> tuple[int, int, bool]:
    """``(runtime, dev, deployed)``: a uv lock's third-party packages, by who needs them.

    A workspace member is our own code, so it is in neither count, and nor is a
    package of ``skip``. ``deployed`` is false for a lock whose workspace holds
    none of ``DEPLOYED_PACKAGES``. A deployed package missing from the workspace is
    refused, except with ``is_base``: the tree before a rename holds the package under
    its earlier name, which the packages that need it still reach. One that nothing
    needs is left out, so the base counts fewer and a rise is refused, never missed.
    """
    members = set(lock.get("manifest", {}).get("members", []))
    packages = {p["name"]: p for p in lock.get("package", [])}
    third_party = set(packages) - members
    third_party -= set(skip)
    roots = members.intersection(DEPLOYED_PACKAGES)
    missing = sorted(set(DEPLOYED_PACKAGES) - roots)
    if roots and missing and not is_base:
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


def _split(
    root: Path, locks: dict[str, int], plain: bool = False, is_base: bool = False
) -> tuple[dict[str, int], dict[str, int]]:
    """Each lock's ``runtime`` and ``dev`` counts; both empty in a tree that deploys nothing.

    With ``plain``, ``locks`` are :func:`lock_counts`' plain counts and an official
    Elastic library is in neither count (#18421).
    """
    uv_lock = root / DEPLOYED_UV_LOCK
    if not uv_lock.is_file():
        return {}, {}
    skip = OFFICIAL_ELASTIC["pypi"] if plain else ()
    lock = tomllib.loads(uv_lock.read_text())
    in_uv, dev_in_uv, deployed = _uv_split(lock, skip, is_base)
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
                if key
                and not (entry.get("dev") or entry.get("devOptional"))
                and not (plain and official(DEPLOYED_NPM_LOCK, _npm_name(key)))
            ]
        )
        dev[DEPLOYED_NPM_LOCK] -= runtime[DEPLOYED_NPM_LOCK]
    return dict(sorted(runtime.items())), dict(sorted(dev.items()))


def declared_groups(name: str, text: str) -> dict[str, list[str]]:
    """The names each group of manifest ``name`` (one of ``MANIFESTS``) declares.

    Shared with check_dependency_lines.py, which reads a manifest's text out of
    git at a PR's base and head (#16294).
    """
    if name == "pyproject.toml":
        return _python_groups(tomllib.loads(text))
    return _npm_groups(json.loads(text))


def derive(root: Path, command: str = WRITE_COMMAND) -> dict:
    """The list as the tree has it: only non-empty groups and manifests."""
    manifests: dict[str, dict[str, list[str]]] = {}
    for path in _files(root):
        if path.name in LOCKS:
            continue
        rel = path.relative_to(root).as_posix()
        groups = declared_groups(path.name, path.read_text())
        kept = {group: names for group, names in sorted(groups.items()) if names}
        if kept:
            manifests[rel] = kept
    return {"about": about(command), "manifests": manifests}


def lock_counts(root: Path, plain: bool = False) -> dict[str, int]:
    """The packages each lock of the tree holds; with ``plain``, no official Elastic library."""
    return {
        path.relative_to(root).as_posix(): _lock_count(path, plain)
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


def split_counts(
    root: Path, plain: bool = False, is_base: bool = False
) -> tuple[dict[str, int], dict[str, int]]:
    """The tree's ``(runtime, dev)`` counts by lock; both empty where nothing is deployed.

    With ``plain``, no official Elastic library is counted (#18421). ``is_base`` is for
    the tree at the PR's base, where a package the PR renames has its earlier name.
    """
    return _split(root, lock_counts(root, plain), plain, is_base)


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


def _made_optional(entry: Entry, base: set[Entry]) -> bool:
    """An extra's entry that the base held as a hard dependency of the same manifest."""
    manifest, group, name = entry
    return (
        group.startswith("project.optional-dependencies.")
        and (manifest, "project.dependencies", name) in base
    )


def _re_exported(entry: Entry, listed: set[Entry]) -> bool:
    """An extra's entry its own manifest also requires as a hard dependency.

    The extra only selects that package's own extra (``prism-studio[analytics-export]``
    asks for ``prism-analytics[otlp-export]``), so it adds no direct dependency to the
    count (#18027). As an entry it is no new one: :func:`_made_optional` reads it so,
    the hard dependency being on the base already, or new and refused itself.
    """
    manifest, group, name = entry
    return (
        group.startswith("project.optional-dependencies.")
        and (manifest, "project.dependencies", name) in listed
    )


def _direct_count(listed: set[Entry]) -> int:
    """The direct dependencies on a list: a re-exported hard dependency counts once."""
    return sum(1 for entry in listed if not _re_exported(entry, listed))


def growth(
    listed: dict,
    base: dict,
    allowlist: str = ALLOWLIST,
    held: Collection[Entry] = (),
    elastic: Collection[Entry] = (),
) -> list[str]:
    """Refusals of what the list gained over the base's list: (b) and (c)'s entries.

    ``held`` are the new entries a lock already holds (#18031), ``elastic`` those
    naming an official Elastic library (#18421): none is refused or counted.
    """
    problems: list[str] = []
    base_entries = entries(base)
    for entry in sorted(entries(listed) - base_entries - set(held) - set(elastic)):
        if _made_optional(entry, base_entries):
            continue
        problems.append(
            f"{_describe(entry)} is a new entry on {allowlist}, and this PR has no "
            f"`{APPROVAL_LABEL}` label. Drop the dependency, or ask the maintainer to add the label."
        )
    head_total, base_total = _direct_count(entries(listed)), _direct_count(base_entries)
    if head_total - len(held) - len(elastic) > base_total:
        problems.append(
            f"{allowlist} names {head_total} direct dependencies, up from the base's {base_total}"
            + (f" ({len(held)} of them already locked)" if held else "")
            + (
                f" ({len(elastic)} of them official Elastic libraries)"
                if elastic
                else ""
            )
            + f"; the count only goes down without the `{APPROVAL_LABEL}` label."
        )
    return problems


def _locked_through(where: str, path: Path) -> dict[str, str]:
    """Each package the ``uv.lock`` at ``path`` holds: ``where``, and what pulls it in."""
    packages = tomllib.loads(path.read_text()).get("package", [])
    parents: dict[str, set[str]] = {p["name"]: set() for p in packages}
    for package in packages:
        groups = [package.get("dependencies", [])]
        groups += package.get("optional-dependencies", {}).values()
        groups += package.get("dev-dependencies", {}).values()
        # uv locks every package an edge names, so each edge is a key.
        for edge in (edge for group in groups for edge in group):
            parents[edge["name"]].add(package["name"])
    return {
        name: f"{where} locks it"
        + (" through " + ", ".join(f"`{p}`" for p in sorted(ps)) if ps else "")
        for name, ps in parents.items()
    }


def locked(root: Path, core_lock: Path | None = None) -> dict[str, list[str]]:
    """Every package a ``uv.lock`` of ``root``, or core's, holds, with where (#18031)."""
    sources = [
        (f"`{path.relative_to(root).as_posix()}`", path)
        for path in _files(root)
        if path.name == DEPLOYED_UV_LOCK
    ]
    if core_lock is not None and core_lock.is_file():
        sources.append(("core's `uv.lock`", core_lock))
    found: dict[str, list[str]] = {}
    for where, path in sources:
        for name, how in _locked_through(where, path).items():
            found.setdefault(name, []).append(how)
    return found


def already_locked(
    listed: dict, base: dict, held: dict[str, list[str]]
) -> dict[Entry, list[str]]:
    """The new Python entries a base lock holds, so every install has them (#18031).

    An npm entry is judged on its own: a ``uv.lock`` name is no npm package.
    """
    return {
        entry: held[entry[2]]
        for entry in sorted(entries(listed) - entries(base))
        if Path(entry[0]).name == "pyproject.toml" and entry[2] in held
    }


def locked_lines(held: dict[Entry, list[str]], allowlist: str) -> list[str]:
    """The summary's line for each new entry a lock already holds (#18031)."""
    return [
        f"{_describe(entry)} is a new entry on {allowlist}, already installed: "
        + "; ".join(where)
        + f". It enters no install, so it needs no `{APPROVAL_LABEL}` label (#18031)."
        for entry, where in held.items()
    ]


def official_entries(
    listed: dict, base: dict, held: Collection[Entry] = ()
) -> list[Entry]:
    """The new entries naming an official Elastic library that :func:`growth` would count (#18421).

    An entry a base lock holds is ``held``'s, a hard dependency made optional
    among them; one an extra re-exports is not counted: none is counted twice.
    """
    on_list = entries(listed)
    return [
        entry
        for entry in sorted(on_list - entries(base))
        if official(entry[0], entry[2])
        and entry not in held
        and not _re_exported(entry, on_list)
    ]


def official_entry_lines(elastic: Collection[Entry], allowlist: str) -> list[str]:
    """The summary's line for each new entry naming an official Elastic library (#18421)."""
    return [
        f"{_describe(entry)} is a new entry on {allowlist}, an official Elastic library on "
        f"`OFFICIAL_ELASTIC` in the script: it needs no `{APPROVAL_LABEL}` label (#18421); "
        "the packages it pulls in are judged as any other."
        for entry in elastic
    ]


def official_only(
    counts: dict[str, int],
    base: dict[str, int],
    plain: dict[str, int],
    base_plain: dict[str, int],
) -> set[str]:
    """The locks whose count rose while their plain count, no official Elastic library, did not (#18421)."""
    return {
        lock
        for lock, count in counts.items()
        if count > base.get(lock, 0) and plain.get(lock, 0) <= base_plain.get(lock, 0)
    }


def official_lock_lines(
    root: Path,
    base_root: Path,
    rose: Collection[str],
    locks: dict[str, int],
    base_locks: dict[str, int],
) -> list[str]:
    """The summary's line for each lock that rose only by official Elastic libraries (#18421)."""
    lines = []
    for lock in sorted(rose):
        base_names = set(_lock_packages(base_root / lock))
        added = sorted(
            {n for n in _lock_packages(root / lock) if official(lock, n)} - base_names
        )
        lines.append(
            f"Lock `{lock}` rises from {base_locks.get(lock, 0)} to {locks[lock]} packages, "
            "and only by official Elastic libraries ("
            + (", ".join(f"`{n}`" for n in added) or "another copy of one")
            + f"): it needs no `{APPROVAL_LABEL}` label (#18421)."
        )
    return lines


def lock_growth(
    locks: dict[str, int],
    base_locks: dict[str, int],
    beyond: dict[str, list[str]] | None = None,
) -> list[str]:
    """Refusals of a lock that holds more packages than the base's: (c)'s locks.

    ``beyond`` names, by lock, the added packages core's lock does not hold (#18139).
    """
    beyond = beyond or {}
    return [
        f"lock `{lock}` rises to {count} packages from the base's {base_locks.get(lock, 0)}"
        + "".join(
            f"; `{name}` is not in core's `uv.lock`" for name in beyond.get(lock, [])
        )
        + "; cut the dependency that pulls the new packages in, or ask the maintainer for the "
        f"`{APPROVAL_LABEL}` label."
        for lock, count in sorted(locks.items())
        if count > base_locks.get(lock, 0)
    ]


def lock_names(path: Path) -> set[str]:
    """The package names a ``uv.lock`` holds; none where there is no such file."""
    if not path.is_file():
        return set()
    return {p["name"] for p in tomllib.loads(path.read_text()).get("package", [])}


def core_inherited(
    root: Path,
    base_root: Path,
    risen: list[str],
    core_names: set[str],
) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Split each risen ``uv.lock`` by core's approval (#18139).

    The first map holds each lock whose every added package core's lock holds,
    with those packages: it inherits core's approval. The second holds, for each
    other risen ``uv.lock``, the added packages core's lock does not hold.
    """
    inherited: dict[str, list[str]] = {}
    beyond: dict[str, list[str]] = {}
    for lock in risen:
        if Path(lock).name != DEPLOYED_UV_LOCK:
            continue
        added = lock_names(root / lock) - lock_names(base_root / lock)
        if added <= core_names:
            inherited[lock] = sorted(added)
        else:
            beyond[lock] = sorted(added - core_names)
    return inherited, beyond


def inherited_lines(
    inherited: dict[str, list[str]],
    locks: dict[str, int],
    base_locks: dict[str, int],
    core_commit: str,
    pr_title: str,
) -> list[str]:
    """The summary's line for each lock whose rise inherits core's approval (#18139)."""
    pr = _CORE_PR.search(pr_title)
    source = f"elastic/prism@{core_commit[:12]}" + (f" ({pr.group(0)})" if pr else "")
    return [
        f"Lock `{lock}` rises from {base_locks[lock]} to {locks[lock]} packages, and every "
        f"package it adds is in core's `uv.lock` at {source}, so the rise inherits core's "
        "approval (#18139): "
        + (", ".join(f"`{n}`" for n in added) or "no new name")
        + "."
        for lock, added in sorted(inherited.items())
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
    parser.add_argument(
        "--core-lock",
        type=Path,
        help="core's uv.lock: a package it holds is approved in a sister's lock (#18139)",
    )
    parser.add_argument(
        "--core-commit", default="", help="the core commit --core-lock is at"
    )
    parser.add_argument(
        "--pr-title", default="", help="the PR's title, which may name a core PR"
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
    notes: list[str] = []
    if compared and APPROVAL_LABEL not in labels:
        base = load(args.base_root, args.allowlist)
        held = already_locked(listed, base, locked(args.base_root, args.core_lock))
        elastic = official_entries(listed, base, held)
        problems += growth(listed, base, named, held, elastic)
        notes = locked_lines(held, named) + official_entry_lines(elastic, named)
        base_locks = lock_counts(args.base_root)
        inherited: dict[str, list[str]] = {}
        beyond: dict[str, list[str]] = {}
        if args.core_lock is not None:
            risen = [lock for lock, n in locks.items() if n > base_locks.get(lock, 0)]
            core_names = lock_names(args.core_lock)
            inherited, beyond = core_inherited(root, args.base_root, risen, core_names)
            notes += inherited_lines(
                inherited, locks, base_locks, args.core_commit, args.pr_title
            )
        judged = {lock: n for lock, n in locks.items() if lock not in inherited}
        plain = (lock_counts(root, True), lock_counts(args.base_root, True))
        rose = official_only(judged, base_locks, *plain)
        notes += official_lock_lines(root, args.base_root, rose, locks, base_locks)
        judged = {lock: n for lock, n in judged.items() if lock not in rose}
        problems += lock_growth(judged, base_locks, beyond)
        runtime = {lock: n for lock, n in split[0].items() if lock not in inherited}
        base_runtime = split_counts(args.base_root, is_base=True)[0]
        base_plain = split_counts(args.base_root, True, is_base=True)[0]
        plain = (split_counts(root, True)[0], base_plain)
        rose = official_only(runtime, base_runtime, *plain)
        runtime = {lock: n for lock, n in runtime.items() if lock not in rose}
        problems += runtime_growth(runtime, base_runtime)
    print(summary(listed, locks, compared, split))
    for note in notes:
        print(f"\n{note}")
    for problem in problems:
        print(f"::error::{problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
