# The `mypy` and `mutants` checks

Two required checks run on every pull request (#1181). Both stand on scripts of elastic/prism,
which is private: this public repository cannot call its reusable workflow, so it holds a pinned
copy under `.github/pr-checks/`.

## `mypy`: no new type error

The job runs mypy over `src/`, `scripts/` and `tests/` with `mypy.ini`. A type error that
`.github/mypy-baseline.json` lists passes; any other is red. An entry names the file, the rule,
the message and a hash of the source line, so a listed error may move to another line. The
baseline only shrinks: a pull request that adds an entry to it is red.

Run it as the job does, which needs Python 3.12 (the version is the one `pr_quality.py pin mypy`
prints):

```sh
uv run --isolated --locked --python 3.12 --with "mypy==1.19.1" \
  python .github/pr-checks/.github/scripts/pr_quality.py run mypy --range origin/main..HEAD \
  --baseline .github/mypy-baseline.json --path src --path scripts --path tests
```

After fixing listed errors, shrink the baseline by the same command with
`baseline mypy --baseline .github/mypy-baseline.json` and the three `--path` options in place of
`run mypy ...`.

mypy is not in the dev group, because the [dependency allowlist](dependency-allowlist.md) only
shrinks: the job adds it to its own environment.

## `mutants`: a test notices a defect in each added line

`scripts/changed_line_mutants_gate.py` plans small defects (a comparison turned round, a dropped
`not`, a number raised by one, a `return` of `None`) on the Python lines the pull request adds
under `scripts/` and `src/`. The vendored `mutant_run.py`
([Mutants on the changed lines](red-commit-and-mutants.md#mutants-on-the-changed-lines)) plants
them one at a time and runs the test files that name the module.

```sh
uv run python scripts/changed_line_mutants_gate.py --base origin/main
```

| Line | Meaning | The check |
| --- | --- | --- |
| `SURVIVED <id> <place>` | Every covering test passed with the defect planted. | red |
| `FAILED <file>` | Its tests fail with nothing planted, or the runner crashed. | red |
| `WAIVED <id> <place>` | It survived, and the body gives a reason. | passes |
| `LISTED <place>` | It survived, but some test files that name the module did not run. | passes |
| `NOT RUN <file>` | No test that runs here names the module, or the mutants are past the budget. | passes |
| `NOT JUDGED <place>` | Its run ended on no assertion: a crash, a skip, the time cap. | passes |
| `LEFT OUT <file>` | How many number and sign mutants of the file were not planted. | passes |

The closing `mutants:` line counts the mutants run, killed, survived and left out.

What it leaves out:

- In a drawing file under `src/`, a number and a `+` or `-`: a drawing is coordinates, and no test
  holds each one. The `LEFT OUT` lines count them. `DRAWINGS` in the gate names every drawing file;
  a module that also holds prices, counts, rows or rules is not one, so its numbers are mutated.
  A new `*_brand_styles.py` is one by its name, and so is a new `kit_*.py` that only draws; any
  other drawing gets a line there. A kit that caps, defaults, limits or branches on how many items
  a pack or set holds or shows (`kit_luggage.py`), or reads a pack size as a count, weight or volume
  (`kit_beer.py`), gets a line in `JUDGED_KITS`, and its numbers are mutated. One that draws exactly
  the record's count (`kit_plain_goods.py`), the same items every time, or only the parts of a
  single item stays a drawing.
- A test file that reads a shared build (`scripts/ci_shared_builds.py`), which this job does not
  have, and one that takes a mutant's tests past 60 seconds (`scripts/ci_shard_weights.json`).
- Mutants past 600 planned seconds in all. A run past 1,200 seconds is stopped.

### A mutant no test can notice

Add a test first. When the defect changes nothing a test could see, put a line in the pull
request's body and re-run the run's failed and cancelled jobs:

```text
Mutant-Survivor: <id> - <reason>
```

The id is the one the job printed. It comes from the file, the source line and the defect, so it
stays the same when the line moves.

## Renewing the copy

```sh
python3 .github/pr-checks/verify_pin.py                    # check it
python3 .github/pr-checks/verify_pin.py --update ../prism  # copy core's HEAD and re-pin
```

The `mypy` job checks the pin before it runs anything. `tool-pins.lock` holds core's mypy version;
a renewal that changes it needs a new baseline from the new version.
