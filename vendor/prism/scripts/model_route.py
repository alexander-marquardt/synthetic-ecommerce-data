"""Print the model tier a dispatched task should run on, and why (#10132).

A task goes to a cheaper tier only where a gate detects THAT task's failure
mode (Docs: model-routing-gate-must-detect "Model routing"). The facts a gate
can read decide it: the task kind, the touched paths, the labels, the review
findings tagged ``(mechanical)`` or ``(judgment)``, and the added diff lines.
A fact this script cannot read (no diff, no findings, a path list that may be
cut short) never earns a downgrade, so the default answer is the strongest tier.

Tiers:

* ``none``: no model; a deterministic step or a carried-forward verdict.
* ``cheaper``: the cheaper model.
* ``strongest``: the strongest model.

It reads and prints only; nothing dispatches from it.

    python3 scripts/model_route.py --kind fix-round --path a.py --findings review.md
    python3 scripts/model_route.py --kind review --pr 123 -R elastic/prism

Prints one line: ``tier=<tier> kind=<kind> reason=<why>``.
"""

# walks: .github/workflows/
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generated_paths  # noqa: E402  (path set up just above)
import token_baseline as tb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TIERS = ("none", "cheaper", "strongest")
KINDS = (
    "rebase",  # resolve a rebase
    "pr-body",  # correct a PR title or body
    "ci-triage",  # read a red CI run and name the failing step
    "mechanical",  # rename, version bump, ratchet refresh
    "test-fix",  # a narrow fix confined to test files
    "fix-round",  # apply a review's findings
    "review",  # review a PR (round 1, or a later round)
    "implement",  # first implementation of a change
    "design",  # design judgment
)
# Path classes whose failure a green CI run shows: nothing served, no gate and
# no test logic changes, so a wrong edit breaks a build or reads wrong.
MECHANICAL_CLASSES = frozenset({"generated", "docs", "manifest", "script"})
GATE_PREFIXES = (".github/", ".claude/", "scripts/process_guards.d/")
GATE_FILES = frozenset({".pre-commit-config.yaml", "scripts/process_guards.json"})
GATE_NAME = re.compile(r"^check_|guard|gate|hook")
DOCS_PREFIXES = ("docs/", "contributing/", "changelog.d/", "specs/")
MANIFESTS = frozenset(
    {"pyproject.toml", "uv.lock", "package.json", "package-lock.json"}
)
TEST_SUFFIXES = (".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx")
# A task that kills processes or deletes stored data fails in a way no gate
# sees until it has happened, so it never routes below the strongest tier.
SAFETY_NAME = re.compile(
    r"kill|reap|watchdog|heavy_lock|migrat|purge|prune|cleanup|delete|load_data"
)
SAFETY_ADDED = re.compile(
    r"\bkill\b|\bkillall\b|\bkillpg\b|\bpkill\b|\bSIGKILL\b|\bSIGTERM\b"
    r"|\.terminate\("
    r"|\brm\s+-\w*[rf]|\bunlink\b|\bos\.remove\b|\brmtree\b"
    r"|\bdelete_by_query\b|\bdelete_index\b|\bindices\.delete\b|\.delete\("
    r"|\bdrop\s+(?:table|index|database)\b|-X\s+DELETE\b",
    re.IGNORECASE,
)
# The pulls/files endpoint stops at this many files, so a list this long may be cut.
PR_FILES_LIMIT = 3000
# A doc line that claims a gate enforces something is a gate claim, and only
# the strongest tier checks that the named gate exists and bites.
GATE_CLAIM = re.compile(r"\b(?:Gate|enforced)\s*:", re.IGNORECASE)
STAKES_LABELS = frozenset(
    {
        "sev:1-critical",
        "class:8-gate-absent",
        "class:8-gate-wrong",
        "class:1-shopper-bug",
    }
)


@dataclass(frozen=True)
class Context:
    generated: frozenset[str]
    gate_text: str


@dataclass(frozen=True)
class Facts:
    paths: tuple[str, ...] = ()
    labels: tuple[str, ...] = ()
    findings: str | None = None
    diff: str | None = None
    review_round: int = 1


@dataclass(frozen=True)
class Route:
    tier: str
    reason: str


def load_context(root: Path) -> Context:
    """The generated set, and the text of every config that runs a gate."""
    configs = [root / ".pre-commit-config.yaml"]
    configs += sorted((root / ".github" / "workflows").glob("*.y*ml"))
    text = "\n".join(p.read_text(encoding="utf-8") for p in configs if p.is_file())
    return Context(frozenset(generated_paths.generated_paths(root)), text)


def path_class(path: str, ctx: Context) -> str:
    """One of generated, gate, docs, tests, manifest, script, served."""
    name = path.rsplit("/", 1)[-1]
    if path in ctx.generated:
        return "generated"
    if path.startswith(GATE_PREFIXES) or path in GATE_FILES:
        return "gate"
    if path.startswith(DOCS_PREFIXES) or path.endswith(".md"):
        return "docs"
    if (
        path.startswith(("tests/", "search-ui/test/"))
        or "/tests/" in path
        or path.endswith(TEST_SUFFIXES)
    ):
        return "tests"
    if name in MANIFESTS:
        return "manifest"
    if path.startswith(("scripts/", "tools/")):
        return "gate" if GATE_NAME.search(name) or path in ctx.gate_text else "script"
    # Anything unnamed above may be served; it gets no downgrade.
    return "served"


FINDING_ITEM = re.compile(
    r"^[ \t]*(?:[-*+][ \t]+|\d+[.)][ \t]+|\*\*F\d+\b).*$", re.MULTILINE
)


def finding_tags(text: str) -> tuple[int, int, int]:
    """Count the review's findings as (mechanical, judgment, untagged).

    A finding is a ``**F<n>`` line or any bullet or numbered item; one with no
    tag counts as untagged, so it is never read as mechanical.
    """
    mechanical = judgment = untagged = 0
    for line in FINDING_ITEM.findall(text):
        if tb.JUDGMENT.search(line):
            judgment += 1
        elif tb.MECHANICAL.search(line):
            mechanical += 1
        else:
            untagged += 1
    return mechanical, judgment, untagged


def _added(diff: str) -> Iterable[str]:
    return (
        line
        for line in diff.splitlines()
        if line.startswith("+") and not line.startswith("+++")
    )


def _safety(facts: Facts) -> str | None:
    for path in facts.paths:
        if SAFETY_NAME.search(path):
            return f"{path} kills processes or touches stored data"
    for line in _added(facts.diff or ""):
        if SAFETY_ADDED.search(line):
            return f"an added line kills processes or deletes data: {line[1:].strip()[:60]}"
    return None


def _all_mechanical(findings: str | None) -> str | None:
    """None when every finding is tagged mechanical, else why not."""
    if findings is None:
        return "no review findings were supplied"
    mechanical, judgment, untagged = finding_tags(findings)
    if judgment or untagged:
        return f"{judgment} judgment and {untagged} untagged finding(s)"
    if not mechanical:
        return "the review has no tagged finding"
    return None


def _outside(facts: Facts, ctx: Context, classes: frozenset[str]) -> str | None:
    """None when there are paths and each is in ``classes``, else why not."""
    if not facts.paths:
        return "no touched paths were supplied"
    for path in facts.paths:
        cls = path_class(path, ctx)
        if cls not in classes:
            return f"{path} is {cls}"
    return None


def route(kind: str, facts: Facts, ctx: Context) -> Route:
    if kind == "design":
        return Route("strongest", "design judgment: no gate checks a design")
    if facts.diff is None:
        return Route(
            "strongest",
            "the diff was not read, so no safety scan ran: no downgrade on a fact "
            "it cannot read",
        )
    safety = _safety(facts)
    if safety:
        return Route("strongest", f"safety-critical: {safety}")
    if kind == "rebase":
        why = _outside(facts, ctx, frozenset({"generated"}))
        if why is None:
            return Route("none", "every conflict is a generated file: regenerate it")
        return Route("cheaper", f"{why}; CI shows a broken merge")
    if kind == "pr-body":
        return Route("cheaper", "the body lint checks the body")
    if kind == "ci-triage":
        return Route(
            "cheaper", "a red run looks wrong; the next CI run checks the triage"
        )
    if kind == "fix-round":
        why = _all_mechanical(facts.findings)
        if why:
            return Route("strongest", f"{why}: a judgment fix needs the strongest tier")
        return Route(
            "cheaper", "every finding is mechanical; one fix round, not re-reviewed"
        )
    if kind == "test-fix":
        why = _outside(facts, ctx, frozenset({"tests"})) or _all_mechanical(
            facts.findings
        )
        if why:
            return Route("strongest", f"{why}: not a narrow test-only fix")
        return Route("cheaper", "test files only; the test run checks the fix")
    if kind == "mechanical":
        why = _outside(facts, ctx, MECHANICAL_CLASSES)
        if why:
            return Route("strongest", f"{why}: served, gate or test logic")
        return Route("cheaper", "no served, gate or test logic; CI shows a wrong edit")
    if kind == "review":
        if facts.review_round > 1:
            why = _all_mechanical(facts.findings)
            if why:
                return Route("strongest", f"round {facts.review_round - 1} had {why}")
            return Route(
                "none", "the previous round was all mechanical: its verdict carries"
            )
        return _first_review(facts, ctx)
    if kind == "implement":
        stakes = sorted(STAKES_LABELS.intersection(facts.labels))
        if stakes:
            return Route("strongest", f"labelled {', '.join(stakes)}")
        why = _outside(facts, ctx, frozenset({"docs"}))
        if why:
            return Route("strongest", f"{why}: a behaviour change")
        return Route(
            "cheaper", "docs only, on trial: keep it while rounds-to-arm do not rise"
        )
    raise ValueError(f"unknown kind {kind!r}; one of {', '.join(KINDS)}")


def _first_review(facts: Facts, ctx: Context) -> Route:
    stakes = sorted(STAKES_LABELS.intersection(facts.labels))
    if stakes:
        return Route("strongest", f"labelled {', '.join(stakes)}")
    why = _outside(facts, ctx, frozenset({"docs"}))
    if why:
        return Route("strongest", f"{why}: no gate checks this review")
    for line in _added(facts.diff or ""):
        if GATE_CLAIM.search(line):
            return Route("strongest", "the docs add a gate claim, which needs checking")
    return Route(
        "cheaper", "docs only, with no new gate claim; the citation lint checks it"
    )


def _gh(*args: str) -> str:
    result = subprocess.run(  # noqa: S603  (runs "gh", read-only)
        ["gh", *args],  # noqa: S607  ("gh" is resolved on PATH)
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def _read(path: str | None) -> str | None:
    return None if path is None else Path(path).read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--kind", choices=KINDS, required=True)
    parser.add_argument(
        "--pr", help="read the paths, labels and diff of this PR with gh"
    )
    parser.add_argument("-R", "--repo", default="elastic/prism")
    parser.add_argument("--path", action="append", default=[], help="a touched path")
    parser.add_argument("--label", action="append", default=[])
    parser.add_argument("--findings", help="a file holding the review's text")
    parser.add_argument("--diff", help="a file holding the unified diff")
    parser.add_argument("--round", type=int, default=1, help="the review round")
    args = parser.parse_args(argv)
    paths, labels, diff = list(args.path), list(args.label), _read(args.diff)
    if args.pr:
        try:
            view = json.loads(
                _gh("pr", "view", args.pr, "-R", args.repo, "--json", "labels")
            )
            files = _gh(
                "api",
                "--paginate",
                f"repos/{args.repo}/pulls/{args.pr}/files",
                "--jq",
                ".[].filename",
            ).splitlines()
            diff = _gh("pr", "diff", args.pr, "-R", args.repo)
            if len(files) >= PR_FILES_LIMIT:
                diff = None  # the list may be cut short: read nothing as proof
            paths += files
            labels += [lab["name"] for lab in view["labels"]]
        except (subprocess.CalledProcessError, json.JSONDecodeError, KeyError):
            diff = None  # a read that failed earns no downgrade
    facts = Facts(tuple(paths), tuple(labels), _read(args.findings), diff, args.round)
    chosen = route(args.kind, facts, load_context(ROOT))
    print(f"tier={chosen.tier} kind={args.kind} reason={chosen.reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
