# Dependency review

<!-- audience: internals -->

What this repository's direct dependencies are for, and whether each is kept (#1180). The rows are in [the table](appendix/dependency-review-table.md), which core's `scripts/dependency_review.py` renders. The use, verdict and rule of a row are review, in `scripts/dependency_review_data.json`. The columns and the verdict rules are core's: `docs/internals/dependency-review.md` and `contributing/dependencies.md` in elastic/prism.

This repository has no Dockerfile, so it has no images page. The verdicts are those of 2026-11-25, when the table was first written.

## CI checks it

The `dependency-review` job of `.github/workflows/ci.yaml` is a required check. It installs the dev group and every extra `--extras` lists, then runs `--check`, which exits 1 when the committed table differs from what the tree renders. Core is private and this repository holds no secret that reads it, so CI cannot check core out as `../prism`. The job runs a copy of the review's scripts under `.github/dependency-review/` instead, pinned by its `PIN.json` (the core commit and each file's SHA-256), and checks the pin first, as `.github/vuln-gate/` does for the vulnerability gate.

The check reads what a review depends on: each row's use, verdict, rule, versions and network columns, and whether the dependency is imported at all. It goes red on a dependency added or dropped, a version bump, a first import and a last import lost. It ignores a call-site count that only moves (elastic/prism#17274), so a PR that adds a test file or one more import of a dependency already imported leaves the page alone (#1434). The counts on the page are those of the last `--write`. Only when the check is red, rerun `--write` and commit the page:

```bash
uv run python .github/dependency-review/scripts/dependency_review.py --root . --write
```

The copy's `--check` prints core's `../prism` command; the line above is the same render. The copy is never edited here. To take a newer core, run `python3 .github/dependency-review/verify_pin.py --update <a core checkout>` (add `--commit <rev>` for one revision), rerun `--write` and commit both.

### A table rendered on an older base

The check runs on the PR's head, but the tree that lands is main plus that head. So a PR's committed table can still be stale when it merges, if main changed a review input meanwhile: a first import of a dependency, say. (Until #1434 a moved count did it too: #1263's table turned main red behind #1260's new test file, #1266 and #1268.) `.github/whole-tree-renders.json` lists the table as a render of the whole tree. agentops' optimistic merge gate reads that list on main (agentops#3189, the 2026-12-02 ruling). If a PR changes a listed file and main has changed a `.py` file, `pyproject.toml` or `uv.lock` since the PR's CI ran, the gate sends the PR back once. Main is then merged in, and this check runs again on the tree that lands. A new render of the whole tree goes on that list. `tests/test_whole_tree_renders_1268.py` holds the list, and which imports make the table stale.

A conflict on the table is never merged by hand: take main's side, then run `--check`, and `--write` only if it is red.

## Rerun it

From this repository's root, with core checked out beside it as `../prism`:

```bash
uv sync --all-extras
uv run --project ../prism python ../prism/scripts/dependency_review.py --root . --refresh
uv run --project ../prism python ../prism/scripts/dependency_review.py --root . --images
uv run --project ../prism python ../prism/scripts/dependency_review.py --root . --write
uv run --project ../prism python ../prism/scripts/dependency_review.py --root . --check
```

`--refresh`, `--images`, `--write` and `--check` are one mode each. `--refresh` asks the OSV database and the package index, and `--images` builds each Dockerfile's image, so both need the network; `--write` and `--check` read only what is committed.

Rerun `--write` after a change to `pyproject.toml` or `uv.lock`, or a first or last import of a dependency; one more import of it needs no rerun. A new dependency also gets its use, verdict and rule in the data file first, and a version bump needs `--refresh`.
