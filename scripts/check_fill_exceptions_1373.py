#!/usr/bin/env python3
"""Refuse a fill-floor exception whose redraw issue is no longer open (gen#1373).

    python3 scripts/check_fill_exceptions_1373.py    # daily: .github/workflows/fill-exceptions.yaml

``tests/data/picture_fill_exceptions_1373.json`` excuses a retail type drawn under half of the
product area while an open issue owns its redraw. When that issue closes with the entry still in
the file, nobody owns the redraw. The test that reads the file runs without the network, so this
asks GitHub, in one ``gh api graphql`` call.

Exit 0: every issue named is open, or the list is empty. Exit 1: the issues that are closed or are
not issues, each with the types that name it. Exit 2: GitHub's answer could not be read, which says
nothing of the file.
"""

from __future__ import annotations

import argparse
import collections
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCEPTIONS = ROOT / "tests" / "data" / "picture_fill_exceptions_1373.json"
REPO = "alexander-marquardt/synthetic-ecommerce-data"


def named_issues(path: Path) -> dict[int, list[str]]:
    """Each issue the file's ``redraw`` list names, with the types that name it."""
    out: dict[int, list[str]] = collections.defaultdict(list)
    for entry in json.loads(path.read_text(encoding="utf-8"))["redraw"]:
        out[entry["issue"]].append(f"{entry['type']} ({entry['shape']})")
    return dict(sorted(out.items()))


def issue_states(numbers: list[int], repo: str) -> dict[int, str | None]:
    """Each number's state, ``OPEN`` or ``CLOSED``; None for a number that is not an issue."""
    owner, name = repo.split("/")
    fields = " ".join(f"i{n}: issue(number: {n}) {{ state }}" for n in numbers)
    query = f'{{ repository(owner: "{owner}", name: "{name}") {{ {fields} }} }}'
    done = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={query}"],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        body = json.loads(done.stdout)
    except ValueError:
        body = {}
    errors = body.get("errors", [])
    found = (body.get("data") or {}).get("repository")
    # ``gh`` exits 1 on a number that is not an issue too, and still prints the other states.
    missing = bool(errors) and all(e.get("type") == "NOT_FOUND" for e in errors)
    if not found or (done.returncode != 0 and not missing):
        raise RuntimeError(done.stderr.strip() or "no answer")
    return {n: (found[f"i{n}"] or {}).get("state") for n in numbers}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--file", type=Path, default=EXCEPTIONS)
    parser.add_argument("--repo", default=REPO, help="owner/name")
    args = parser.parse_args(argv)
    named = named_issues(args.file)
    try:
        # GitHub refuses a query that asks for no issue.
        states = issue_states(list(named), args.repo) if named else {}
    except RuntimeError as err:
        print(f"fill-exceptions: could not read the issues' states from GitHub: {err}")
        return 2
    bad = [n for n in named if states[n] != "OPEN"]
    if not bad:
        print(f"fill-exceptions: all {len(named)} issues the file names are open")
        return 0
    print(f"fill-exceptions: {args.file.name} names issues that own no redraw now:")
    for n in bad:
        says = "is closed" if states[n] else "is not an issue"
        print(f"  #{n} {says}: {', '.join(named[n])}")
    print(
        "Reopen the issue, or give each type listed an open issue that owns its redraw."
        " A type that fills half of its area now leaves the file."
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
