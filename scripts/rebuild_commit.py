"""The two ends of .github/workflows/rebuild-generated.yaml (#1576).

    python3 scripts/rebuild_commit.py collect <clone> <dir>
    python3 scripts/rebuild_commit.py commit <dir> wip/rebuild-<job id> <sha>

``collect`` runs after the rebuild commands: it copies every ``GENERATED`` file of the rebuilt
tree to ``<dir>`` and refuses a tree in which anything else changed. ``commit`` runs in the job
that can write: it puts those files on ``<sha>`` as one commit and pushes it to the branch, only
while the branch is still at ``<sha>``. The commit is empty when no file changed. It works on git
objects and never checks the branch out, so nothing of the branch is run or written through.

``GENERATED`` is that of the checkout this file is in, main's in the workflow. A branch that adds
a generated file is therefore refused until main lists it: rebuild that one by hand.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BRANCH = re.compile(r"wip/rebuild-[A-Za-z0-9_-]+")
SHA = re.compile(r"[0-9a-f]{40}")

BUILD = "uv run --locked ecom-generate build --out golden-catalog"
BUILDS = "uv run --locked python -m synthetic_ecommerce_data.domains.industrial.measured_builds"
PINS = "uv run --locked python scripts/measure_pins.py"
#: Each generated file (a name ending ``/``: every one under it) and the command that writes it.
WRITTEN_BY = {
    "golden-catalog/": BUILD,
    "src/prism_synthetic_industrial/data/field_weights/synthetic_industrial_flat.yaml": BUILD,
    "src/synthetic_ecommerce_data/core/data/measured_builds.json": BUILDS,
    "tests/data/golden_pins.json": PINS,
}


class Refused(Exception):
    """The run ends here and pushes nothing."""


def git(root: Path, *args: str, env: dict[str, str] | None = None) -> str:
    done = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True, text=True, check=False, env={**os.environ, **(env or {})},
    )  # fmt: skip
    if done.returncode:
        raise Refused(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def generated() -> list[str]:
    script = REPO / "scripts" / "merge_pr.sh"
    return subprocess.run(
        ["bash", str(script), "--print-generated"], capture_output=True, text=True, check=True
    ).stdout.split()


def written_by(path: str) -> str:
    for name, command in WRITTEN_BY.items():
        if path == name or (name.endswith("/") and path.startswith(name)):
            return command
    raise Refused(f"no command in WRITTEN_BY writes {path}")


def regular(root: Path, path: str) -> Path:
    found = root / path
    if found.is_symlink() or not found.is_file():
        raise Refused(f"the rebuild left no regular file {path}")
    return found


def collect(tree: Path, out: Path) -> None:
    paths = generated()
    # -z: a name git would quote is compared as it is. --no-renames: one path per entry.
    status = git(tree, "status", "--porcelain", "-z", "--no-renames", "--untracked-files=all")
    stray = [row for row in status.split("\0") if row and row[3:] not in paths]
    if stray:
        raise Refused("the rebuild changed files outside GENERATED:\n" + "\n".join(stray))
    for path in paths:
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(regular(tree, path), target)
    print(f"collected {len(paths)} generated files")


def commit(root: Path, files: Path, branch: str, sha: str) -> str:
    if not BRANCH.fullmatch(branch):
        raise Refused(f"{branch!r} is not wip/rebuild-<job id>")
    if not SHA.fullmatch(sha):
        raise Refused(f"{sha!r} is not a commit sha")
    ref = f"refs/heads/{branch}"
    git(root, "fetch", "-q", "--no-tags", "--depth=1", "origin", ref)
    tip = git(root, "rev-parse", "FETCH_HEAD").strip()
    if tip != sha:
        raise Refused(f"{branch} moved from {sha} to {tip} during the run")
    paths = generated()
    with tempfile.TemporaryDirectory() as scratch:
        index = {"GIT_INDEX_FILE": str(Path(scratch) / "index")}
        git(root, "read-tree", sha, env=index)
        for path in paths:
            source = str(regular(files, path).resolve())
            blob = git(root, "hash-object", "-w", "--no-filters", "--", source).strip()
            git(root, "update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", env=index)
        tree = git(root, "write-tree", env=index).strip()
    message = f"chore(golden): the generated files rebuilt on {sha[:12]}\n\n" + "".join(
        f"Regenerated: {path} by {written_by(path)}\n" for path in paths
    )
    # The author is the one of the commit it rebuilds: no bot account enters the history.
    name, email = git(root, "log", "-1", "--format=%an%n%ae", sha).splitlines()
    who = {f"GIT_{role}_{k}": v for role in ("AUTHOR", "COMMITTER")
           for k, v in (("NAME", name), ("EMAIL", email))}  # fmt: skip
    new = git(root, "commit-tree", tree, "-p", sha, "-m", message, env=who).strip()
    # The lease refuses a branch that moved, or was deleted, since the fetch.
    git(root, "push", "-q", f"--force-with-lease={ref}:{sha}", "origin", f"{new}:{ref}")
    print(f"pushed {new} to {branch}")
    return new


def main(argv: list[str]) -> int:
    try:
        match argv:
            case ["collect", tree, out]:
                collect(Path(tree), Path(out))
            case ["commit", files, branch, sha]:
                commit(REPO, Path(files), branch, sha)
            case _:
                raise Refused("usage: collect <clone> <dir> | commit <dir> <branch> <sha>")
    except Refused as why:
        print(f"::error::rebuild_commit.py: {why}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
