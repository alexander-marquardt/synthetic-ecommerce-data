# File-size budget

A code or prose file may hold at most **1,750 lines**, the one number in
[`scripts/file_size_cap.txt`](../scripts/file_size_cap.txt). The rule is
elastic/prism's (`contributing/file-size-budget.md` there), run on this tree
(elastic/prism#11683):

**A file over the cap may not have more lines than it had at the merge base.**

- A new file counts as zero lines at the merge base, so a new file over the
  cap is refused, and so is a file a change pushes across it.
- A file `main` already holds over the cap passes until a change grows it. No
  per-file size is checked in: the merge base records each one. On the day the
  gate landed three files were over it: `scripts/mutation_check.py` (3,468
  lines), `src/synthetic_ecommerce_data/domains/industrial/generate.py` (2,295)
  and `README.md` (2,095). `generate.py` is no longer one of them: it was
  split by concern (#266) into `generate.py` (the builders and the build loop,
  about 1,260 lines), `finishing.py` (line finishing and attribute assembly),
  `defects.py` (defect injection), `titles.py` (titles and descriptions) and
  `drafts.py` (the draft shapes and the tables they share). `Generator`
  inherits one mixin from each of the first three, so every method keeps its
  name and every importer keeps `from ...industrial.generate import ...`.
  `README.md` is now under the cap: its retail
  prototype reference moved to [`retail-prototype.md`](retail-prototype.md) (#240),
  and a feature's section is a page in `docs/retail-prototype/`. When it nears the cap again the
  README is split by section: the Images section moved to [`images.md`](images.md)
  (#701), and `tests/test_readme_split_images.py` holds 200 lines of headroom. The data
  model moved to [`data-model.md`](data-model.md) (#1034) once two README-touching pull
  requests went red together, and `tests/test_readme_headroom_1034.py` fails while the README
  is within 50 lines of that bound: file the next split then, before pull requests collide.

Why: an agent looking for one spot in a big file reads a large part of it, and
what it reads stays in its context for every later step.

Retail source holds a tighter limit: no `.py` file under
`src/synthetic_ecommerce_data/domains/retail/` over **1,000 lines**, held by
`tests/test_retail_source_lines_455.py` and not by this gate, so no exception
line lifts it. Nine files were over it when #455 split them by moving code into
siblings: `breadth_rows.py` into one module per department, `breadth_row.py` for
the `Row`; `decoy_product_words.py` into `decoy_word_kinds.py` and
`decoy_word_table.py`; `house_styles.py` into `house_marks.py`; `kit_toys.py`
into `kit_toy_parts.py` and `kit_toys_craft.py`; `kit_footwear.py` into
`kit_footwear_last.py`; `grocery_rows.py` into `grocery_model.py` and
`grocery_families.py`; `decoy_apparel.py` into `decoy_apparel_words.py`;
`class_rows.py` into `class_rows_apparel.py`; `scale.py` into `scale_text.py`
and `scale_measures.py`. Every importer keeps reading the original module.

## What it measures

Every tracked file, and every untracked one `.gitignore` does not hide, with a
code or prose suffix (`.py`, `.sh`, `.md`, `.js`, `.ts`, `.css` and their
kin), anywhere in the tree but `vendor/`. Data files (JSON, YAML, CSV, NDJSON)
are outside it. Lines are counted as `bytes.splitlines` counts them.

## When it reds

1. **Split the file** along a real seam, so it is no bigger than at the merge
   base. Split by responsibility, not by line count: a task should read an
   overview plus one part.
   No line in the PR body clears a file's growth (elastic/prism#15405, in
   core's gate since its commit `fc972446dcce`): a change that adds lines to
   an over-cap file moves at least as many out of it in the same change. The
   ``File-Size-Exception: `<path>` - <reason>`` line that waived it before is
   no longer read.
2. **Raising the cap** needs `File-Size-Exception: cap - <reason>` in the PR
   body, a choice the maintainer makes. The body is read as GitHub renders
   it, so a line in a code block or an HTML comment does not count.

Where it runs:

- `python3 scripts/file_size_gate.py` measures from `origin/main`; `--list`
  prints every file over the cap. Its first line ends with core's "Reported,
  not gated" sizes of `CONTRIBUTING.md` and `contributing/`, which this
  repository does not have, so they read as 0 lines; nothing is gated on them.
- The `file-size-warning` commit hook (`scripts/hooks.py`) names, at commit time, each over-cap
  file that grew and the move it needs. It refuses an agent commit
  (`AGENT_TMP` set) that grows an over-cap file. During a merge
  that stops before its commit (a conflict, `--no-commit`) it measures from the
  base the merge commit will have, the later of the merge bases of
  `origin/main` with `HEAD` and with `MERGE_HEAD`, so main's growth is not the
  branch's. Its refusal names that commit and `origin/main`
  (`scripts/file_size_gate.py`, `merge_base`; core's own hook still measures
  from the base the branch left).
- The `file-size` job in `.github/workflows/ci.yaml`, which
  `scripts/merge_pr.sh --local-ci` runs before a merge. It reads the PR body
  (`gh pr view`) only when something grew, and is red when the gate cannot
  judge (exit 3), for example with the cap file missing. It measures each file
  against the merge base at the time it runs, so two PRs that each stay under
  the cap can sum to more than it.
- The README cap is also measured on the merged tree: `tests/test_readme_split_240.py`
  is in `CHECKS` in `scripts/merge_pr/config.sh` (`--print-checks`), which step 3 runs
  on the tree about to merge and the `main-merged-tree` job runs on every push
  to `main` (#700). A merge whose README is over the cap is refused there, not
  found fourteen minutes later in shard 9.

## Why a vendored copy

`scripts/file_size_gate.py` runs core's `scripts/check_file_size.py`; it sets
only the measured scope, since this tree's layout is not core's. Core is a
private repository that this repository's CI cannot read, so the gate cannot be
fetched at run time. It sits under `vendor/prism/` with the core modules it
imports, byte for byte, at the commit `vendor/prism/PIN.txt` names.
`tests/test_vendored_core_pin_11683.py` refuses a vendored file whose git blob
id differs from the pinned one, so the copy cannot drift from core in place.
The same directory holds the customer-name list the
[customer-name check](customer-name-check.md) reads
(`.github/scripts/audit_grep_diff.py` and `scripts/invisible_characters.py`),
and the detector the [empty-iterable gate](empty-iterable-asserts.md) runs
(`scripts/census_empty_iterable_asserts.py`).
`.ignore` hides `vendor/` from search.

## Resync the vendored gate

From a core clone at the new commit `C`, with `FILES` the paths `PIN.txt`
lists (add any module core's gate newly imports):

```sh
for f in $FILES; do mkdir -p "vendor/prism/$(dirname "$f")"; cp "<core>/$f" "vendor/prism/$f"; done
```

Then set `commit C` in `PIN.txt` and replace its listing with
`git -C <core> ls-tree C -- $FILES`, and run
`PRISM_CORE_CHECKOUT=<core> uv run pytest tests/test_vendored_core_pin_11683.py tests/test_file_size_gate_11683.py`.
