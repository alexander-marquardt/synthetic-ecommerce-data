# CI sharding and `merge_pr.sh --github-ci` (#348)

The merge chain is serial (each merge changes main and the generated golden files), so how
fast a pull request lands is how long one merge takes. The suite is about 27 minutes of work
on one core; this repository is public, so GitHub-hosted runners cost nothing.

## The tests job is a matrix of shards

`.github/workflows/ci.yaml` job `tests` runs `shard: [1 .. N]` on `ubuntu-latest` (or, for this repository's own branches once the repository variable `SYNTH_CI_SELF_HOSTED` is `true`, on the self-hosted `synth-ci` runner of #596, below). Each
shard runs `pytest` with `PYTEST_ADDOPTS="-n auto --dist loadgroup"` over the files
`scripts/ci_shards.py --plan K --of N` prints (a pull request's files are the selected ones, below). That script deals the collected test files (`tests/` and `src/synthetic_ecommerce_data/domains/retail/`:
`testpaths` of `pyproject.toml`, `TEST_DIRS` in the script) longest-first, each to the lightest shard, by the seconds in `scripts/ci_shard_weights.json`;
a file with no entry weighs 20 s, so a new test file needs no edit anywhere. The drawing tests run once, in the shard that is dealt them: there is no second child-process run of the same files (gen#486's test was removed for gen#362), and a test file outside the collected directories fails `tests/test_test_files_collected_362.py`.

| Change               | Where                                                                                                      |
| -------------------- | ---------------------------------------------------------------------------------------------------------- |
| more or fewer shards | the matrix list in `ci.yaml`, and `--of` in its `Plan the test shards` step (`tests/test_ci_plan_1035.py` holds the two equal; `tests/test_ci_one_wave_1035.py` holds the count to the CI host's slots, below) |
| refresh the weights  | download the `junit-*` artifacts of a green run, then `python3 scripts/ci_shards.py --refresh junit-*.xml` |
| run one shard here   | `python3 scripts/ci_shards.py --shard 3 --of 12` prints its files                                          |
| refresh the peaks    | download the `module-peaks-*` artifacts of green runs, then `python3 scripts/ci_shards.py --refresh-peaks module-peaks-*.json` |
| refresh the residue  | download the `module-residue-*` artifacts of green runs, then `python3 scripts/ci_shards.py --refresh-residue module-residue-*.json` |

A file too heavy for one shard is split: `SPLIT_FILES` in `scripts/ci_shards.py` (now
`tests/test_merge_pr.py` and `tests/test_merge_pr_github_ci_348.py`, about 75 minutes of
independent tests) is printed for every shard,
weighs a N-th of its seconds in each, and `tests/ci_shard_split.py` keeps only the tests whose
position in the file's collection order is the shard's (`CI_SHARD`/`CI_SHARDS`, set by the
workflow's tests step; unset or `CI_SHARDS=1` keeps all). Each test id runs in exactly one
shard. The junit path is added to `PYTEST_ADDOPTS` in the Tests step's own `env`: the `runner`
context is not available in a job-level `env`.

A test file outside `testpaths` is never run (the drawing tests were not, until gen#362);
`tests/test_test_files_collected_362.py` fails on a tracked `test_*.py` or `*_test.py` file
outside it. A new directory of tests goes in `testpaths`, `TEST_DIRS` and `_TEST_ROOTS` in
`scripts/ci_select.py`.

`tests/test_ci_shards_348.py` is the guard: every collected test file is in exactly one
shard (a split file's test ids are), the matrix is `1..N`, no CI job but `shuffled` (serial by design, #1051)
runs pytest on one worker, and the shards stay balanced by the weights. A module's tests stay on one worker (`--dist loadgroup`,
`tests/xdist_groups.py`), so one module is the floor of a shard's time.

## The order the files are listed in

`--dist loadgroup` gives a free worker the next module in the order pytest collected them, so
the order of the file list is the schedule. `ci_shards.py --plan` (the tests step's source of
files, in every shard and in the local run) prints the files heaviest first by the weights,
with the files whose tests xdist spreads (`XDIST_SPREAD = True`, `SPLIT_FILES`) last: they are
many small tests, the filler that levels the workers' ends. Alphabetical order left the
late-sorting heavy modules (`test_retail_scale.py` and two other retail modules, which start
at about 910-1020 s in the 13-worker replay) starting when the other workers were nearly done.
`tests/test_ci_run_order_348.py` replays xdist's rule over the committed weights (no timing):
at 8, 12, 13 and 24 workers the run ends within a tenth of perfect balance and under the
alphabetical order plus one default unit (with few workers alphabetical order is near balance
too, and the difference is how the units round). `--shard` stays alphabetical.

## A pull request runs the tests its change reaches (#495)

The runner cap is about 20 concurrent jobs and one full run of this workflow is 22 jobs, about
93 job-minutes (mean of the 6 newest pull-request runs of 2026-10-18), so runs queued behind each other
for 43 to 59 minutes on average and the merge train timed out waiting. A pull request, and a
dispatched run (`merge_pr.sh --github-ci`), now runs only the test files its change reaches;
a push to `main` runs every test file, so the whole suite still runs once after each merge.

- `scripts/ci_select.py --base B --head H [--why]` prints the selected test files (and, with
  `--why`, the changed path that reached each). `--changed PATH...` does the same for named
  paths. It reads the import and mention graph of the checkout: a test is selected when a
  changed Python file is in its import closure (an import, a script it runs by path, a console
  script of `pyproject.toml`, every module of a directory whose code imports by computed name,
  every module of a package a registry walks by dotted name), or when a changed data file is
  named in the text of its closure or is a data file of a package one of its modules belongs to.
  It over-selects on purpose: a missed test is a correctness bug, an extra test is minutes.
- A test that scans the tree (a glob, a walk, `ls-files`, in itself or a `tests/` helper it imports)
  is selected by a change its scan can read: a literal pattern (`rglob("*.py")`) reads the paths
  one of whose parts it matches, and `SCAN_SCOPES` says what any other scan reads, by its source
  line (`()` is none of the repository: it lists what the run wrote). A scan with neither, and a
  test of `READS_WHOLE_TREE`, is selected by any change, so a new or edited scan is never dropped.
  Add a row when a slow test is selected with `its scan reads ...` for a change it does not read.
- Two edges are not followed because nothing runs them (#1035): `import pickle` means the standard
  library, not the product module `type_specs/pickle.py`, and an import inside a subcommand's
  branch of a command line (`if argv[0] == "compose":`) counts only for a test whose closure under
  `tests/` or `scripts/` names the subcommand. A picture under `docs/` is a document: only a test
  or script that names it reads it.
- A script under `scripts/` imports by a computed name when its code does: a comment, a docstring or
  a pattern that says `import_module` is no edge (a product file is still read by its text, since a
  walked package's docstring is the edge to its modules). `IMPORTS_NAMED_BY` names the file whose
  strings are the modules a script imports: `golden_pins.py` depends on the test modules
  `tests/pinned.py` lists, not on every script. A retail change went from 363 files (138 min of the
  weights) to 356 (132 min), and a module of `pinned.MODULES` now selects the tests that measure it.
- A script's glob that names its files (`glob("kit_*.py")`) is an edge to the files of that name,
  wherever they are, and not to every script beside it (#1686). `picture_fill_1129.py` lists the
  retail kits that way, so each fill test that imports it was selected by every CI script and by
  this page: a documentation change crept from 2% of the suite to over the 20% limit, one fill test
  at a time, until main went red. A `*.py` glob and a computed pattern are still the whole directory.
- A string `"pkg.mod:function"` is an import of that module (#1686): `core/typespec.py` names the
  loader of its type files so, and a change to `typefile.py` now selects every test that reads them.
- A run plans its shards once (#1035). The `test-plan` job, which is all `tests` needs, runs
  `ci_shards.py --plans-out DIR --of 12` and uploads `test-plan-K.txt` for every shard as the
  `test-plans` artifact: a planner that crashes is red there, and each shard finds no plan and is
  red too (`tests` has `if: ${{ !cancelled() }}`). A shard downloads the artifact before it checks out, and its `select` and `Tests`
  steps read its own file; a file that is missing or does not start with `shards=N` is a red step,
  never an empty plan. A shard with no file checks out nothing. A local run is the shard `all` and
  plans for itself. The selector searches each text once per changed file, however many tests
  reach it.
- Measured over the 20 PRs merged up to #1173 (seconds of `ci_shard_weights.json`): the table is on
  #1035. A documentation change went from 33% of the suite to 2%, and a retail change from 80% to
  55%. What a retail change still selects is the retail tests, which import `retail/scale.py` or
  `retail/kit.py` and so all of the retail domain.
- `FULL_RUN` in the script lists the changes that select every test: `.github/workflows/`,
  `pyproject.toml`, `uv.lock`, `vendor/`, the files pytest loads before any test, and the selector
  and sharding scripts themselves. An unreadable diff selects every test. Any other file under
  `.github/` (a required-check list, an allowlist, the copies of core's gates) is read by a few
  tests, not by pytest, so the usual rules select them (#1035). #1272 changed
  `.github/required-checks.json`, its doc and its test, and ran every file for 141.1 job-minutes
  (run 45784952218). The rules now select 95 files for that change (1,564 s of the weights, two
  shards), and 53 of them (850 s) for the JSON file alone. `PINNED_COPIES` names each copy whose
  `verify_pin.py` hashes all of its files, and the test that runs that pin, which a change under
  the copy selects. `SMOKE` lists the guards of the
  selection and of the sharding, which every pull request runs. `SELECTED_ONLY_BY` lists the two
  `test_merge_pr` files (76 of the suite's 257 minutes): only a change to `scripts/merge_pr.sh`,
  `scripts/merge_pr/`, a script or module it runs, a test whose id it names, or the two files
  themselves selects them, never an import or a mention, since their closure holds nearly all of
  `src/` (#1035). The pins that hold the script to the product are in
  `tests/test_merge_pr_product_pins_1035.py`, which a product change selects.
- `python3 scripts/ci_shards.py --plan K --of N --base B --head H` prints `shards=<n>`, then shard
  K's files. A selection is dealt to as few shards as keep each under `SCOPED_SHARD_SECONDS`
  (1200 s of the weights, `SHARD_BUDGET_SECONDS`), checked against the deal itself: the
  longest-first deal can leave a shard a file over the average, so the count grows until the
  heaviest dealt shard, a split file's share included, is within the budget (#704). A shard past
  that count prints no file, and its job ends before the checkout.
  With no base and head, `--plan` is `--shard`: every file on every shard. `--plan all` prints
  every file, for a local run. A full run deals the files to 12 shards of about 960 s of the
  weights each (578 files, 192 minutes of test seconds by the table refreshed from run
  45347596547, after the memo of #1227); the counts below are by the tables of their time. At 16 the heaviest of main's 376 files was 1199.7 s, so one new test file at the
  20 s default put it at 1201.1 s, past the budget; at 17 that file dealt 1130.5 s (#852); at 17 the files of #949 put the heaviest at 1200.8 s, so it is 18 now (#949); at 18 the one test file of #1052 put it at 1200.4 s, so it is 19 now (#1052); the smart home test file (#956) deals within the 19; at 19 the two test files of #1175 put the heaviest at 1200.5 s with the next one, so it was 20 (#1175). It is 12 now, the CI host's slots, so a push run is one wave (#1035, "One wave on the runner slots" below); main's files deal 960 s a shard at 12, within the budget.
  `tests/test_ci_shard_budget_704.py` deals main's files plus one unweighted file at the matrix
  count, so the shard to add is named before the pull request that would need it.
- The budget is below the job's `timeout-minutes: 25` (1500 s) by the wall clock a weight second
  can take on a hosted runner, up to 0.99 s (measured on the 16 shards of one push run). An
  earlier 1800 s budget dealt a near-full selection to shards of 1767 s, which ran 25 minutes
  and were cancelled (#704). Do not raise the timeout: cut the budget or add shards.
  `tests/test_ci_shard_budget_704.py` holds it: no selection is dealt a shard past the budget,
  and the budget times the worst ratio fits four fifths of the timeout.
- The Tests step adds `--durations=10`, so the log of a slow or stalled shard names its ten
  slowest tests.
- The guard is `tests/test_ci_select_495.py`: each rule on a throwaway tree; every test that
  imports a module is selected when it changes (an independent oracle); every file a mutation
  row plants in selects `tests/test_mutation_bed.py`; the plan's shards are disjoint and add up
  to the selection.

To check what a change runs before pushing: `python3 scripts/ci_select.py --base origin/main --head HEAD --why`.

## A change to an industrial type (#1035)

Importing the package loads no type module: the functions of `domains/industrial/__init__.py` that
import them (`TYPE_LOADERS` in `scripts/ci_select.py`) run only when a type table is read
(`core/typespec.py`, `RegistryTable`). The import graph has those edges anyway, so a change to one
type module selected nearly every test file.

- `scripts/ci_type_free.json` lists the test files that were seen to read no type table. The
  selection does not follow a listed file into the loaders, and follows every other file as before.
  On the list refreshed from push run 45687570357 (345 files, 2026-11-25), a change to
  `product_types/fasteners/bolt_hex.py` selects 232 files and 99.7 minutes of the weights instead
  of 539 and 146.6 with no list (238 and 99.9 on the 301 files of the local runs before it).
- `tests/type_reads.py`, in every run, notes the files that call a reader of those tables. A listed
  file that does fails, and the message names its line to remove. A hit on a `functools` cache that
  a read filled counts as a read of the file that hit it, in whatever order the files run. A
  recursive cache, the `pathlib` glob cache and a cache whose earlier call raised are not charged
  for a read that happened outside their own call (each running call keeps its own start count).
- The recorder cannot see into another process, so a file that starts one, or that takes a build
  from `tests/shared_builds.py`, or that names `typespec`, is never listed. Importing a core or
  retail module, `scale.templates()` and `scale.build()` must read no table, because a read there
  would count for the first file of a worker only. Any other sharing (a module-level dict, a session
  fixture) can hide a read of a later file: a push to main runs every file whatever the list says.
- The list is refreshed from green runs, whose shards upload `type-reads-<N>`:

  ```
  gh run download <run> --pattern 'type-reads-*' --dir /tmp/reads
  python3 scripts/ci_type_free.py --refresh /tmp/reads/*/*.json
  ```

  Only a file that was seen is added, and one seen to read is dropped. A new test file is not
  listed, so it runs on every type change until a refresh. A change to the list is a full run.
- The guard is `tests/test_type_free_1035.py`.

## The ceiling catalogue is built once per run (#539)

The retail ceiling build (every template exhausted, seed 0) takes about a minute, and the retail
figures measured on it a minute or more. 45 test files built the ceiling for themselves and each
shard measured the figures, so a full run did the same work dozens of times. The job
`ceiling-catalogue` now does it once: `scripts/build_ceiling.py --out build/ceiling` writes
`ceiling.pickle` and `figures.json`, and the job uploads them. A shard with a file that reads
them fetches the artifact to `build/ceiling` once it is uploaded (below: "A shard starts before
the shared builds are there") and names that directory in `RETAIL_FIGURES_CACHE`, and `retail_figures.ceiling()` and `figures()` read the two files. A
worker loads the build in under a second.

Outside CI nothing changes for the caller: `tests/conftest.py` makes the directory for a pytest
run, the first worker to ask builds and the others load. Under `merge_pr.sh --local-ci` the
jobs run in file order in one tree, so `tests` finds the job's `build/ceiling` the same way.

The same job builds the 100K files of `tests/shared_builds.py` (#790). Each shard whose modules
read a 100K build (the price, brand-voice, plain-screw and set-screw tests) built it itself,
about two minutes a build, so a full run built the same 100K catalogs shard after shard. The job
is a matrix of two legs on two runners: `ceiling` as above, and `hundred_k`, which runs
`scripts/build_shared_100k.py --out build/hundred_k` and uploads `hundred-k-builds`. The script
runs two processes side by side: one 100K build reduced to the price, measured and flat files,
and the quiet-wheel build, whose patched price model makes a catalog of its own. A shard with a
file to run downloads the artifact to `build/hundred_k` and names it in `SHARED_BUILDS_DIR`. Each
file is named by a digest of `src/`, `uv.lock` and `shared_builds.py`: the shard's checkout is
the job's, so a test finds its file, and a tree that differs misses it and builds, never reads
it. Locally nothing changes: a test that misses builds its file on demand, and the local run
takes the matrix as the one `all` leg and builds both. A leg, not a job of its own, so the checks
a merge waits for (`REQUIRED_CI` in `scripts/merge_pr/config.sh`) are unchanged.

A test takes the build with `ceiling_build()` from `tests/retail_ceiling.py`, reads it and never
edits it: a worker's files share one object. `tests/test_ceiling_artifact_539.py` refuses a test
that builds past the ceiling itself, and holds the wiring above.

Each run on workers ends with a `peak worker memory:` line (`tests/worker_peak.py`), and on
Linux a `module peak memory:` line that names each module over 1,500 MB (#790). Before each
module the worker resets its high-water mark, so a module's figure is the worker's peak while
that module ran. That is the figure to read when you size a shard's worker count. The worker
keeps each mark before it resets it, so `peak worker memory:` gives each worker's peak over the
whole run, not just its last module's (#869). A worker the kernel kills prints neither line;
"A lost xdist worker" below names the module it died in (#845).

A self-hosted runner's 6 GB container caps `-n auto` at two workers
(`PYTEST_XDIST_AUTO_NUM_WORKERS=2`), because a few modules peak near 3 GB. A shard that runs none
of them gets three (#790): before pytest starts, `scripts/ci_shards.py --workers <files>` reads
`scripts/ci_module_peaks.json`, the recorded peak of each module in MB. When every planned file
is recorded at 1,500 MB or less, it prints `3` and the step exports it. A file over 1,500 MB, or
one with no recorded peak (a new module), keeps the runner's two. The reason goes in the log
above the run, and a hosted runner, which sets no cap, keeps `-n auto`. Each shard writes every
module's figure to `$MODULE_PEAKS_OUT` and uploads it as `module-peaks-<N>`, and
`--refresh-peaks` rebuilds the table from those files. A worker's reset keeps what is resident,
so a module that runs after a heavier one on the same worker can read high on that module's
leftovers. A figure over 1,500 MB that is below its shard's highest is therefore not counted,
while a figure at or under 1,500 MB always is. The first table came from the logs and junit
reports of the 18 push-to-main runs from 42182122044 to 42370021846. A module a shard's line
named got its figure. Any other module the shard ran got the smaller of 1,500 MB and the shard's
highest worker peak, since the line says it stayed under 1,500 MB. The table was refreshed
for #1230 from the `module-peaks-*` artifacts of main's runs 45308069902, 45316258631,
45319972788 and 45331393444. It was refreshed again for #1035 from the 60 files of main's green
push runs 45707103035, 45743453354 and 45757600755 (2026-11-25 and 26, after #1232). Before that
refresh, 33 of the 577 test files had no figure and counted as heavy, so no shard of a full run
got three workers. After it, 3 files had none, and 8 of the 20 shards got three workers. A test
file added later has no figure until the next refresh: with #1118's
`test_retail_sewing_cut3_1118` (578 files, 4 with none), 7 of the 20 shards get three; at the 12 shards of #1035, with more modules a shard, one gets three. The 3 were `test_merge_pr_red_log_453`, `test_type_bar_stock_hex` and `test_type_turnbuckles`:
each read just over 1,500 MB on an earlier module's leftovers, and never its shard's highest.
Push runs 45800458450 and 45803214136 (main 392ace80 and 76a431cb, 12 shards) measured the 7
files that had no figure by then, all under 1,500 MB, and their figures were added to the table.
A whole rewrite from those two runs alone was not committed: it left 14 heavy modules out, as
the paragraph below says one run can, and it raised `test_retail_audience` to 3,631 MB, which no
deal of main's files to 12 shards could hold.

On Linux, a shard also prints a `module over its recorded peak:` line when a module measured more
than 10% above its figure in the table (`OVER_SHARE` in `tests/worker_peak.py`, #1230); a module
with no figure is held to the 1,501 MB the deal counts for it. The deal below keeps modules apart
by the table, so a figure that is too low is a pair it no longer separates. At 10% a pair dealt
at the 4,944 MB bound is at most 5,438 MB, still inside the container. Only a figure over 1,500 MB
that is the highest of its worker is named, since a lower one can be an earlier module's leftovers:
on main's runs 45519803068, 45527704354 and 45535377381, 129 to 156 modules read more than 10%
over, and 2 to 5 of them were over 1,500 MB and the highest of their shard. The line fails
nothing. To act on it, download the `module-peaks-*` artifacts of several green runs, one directory
a run (`gh run download <run> -p 'module-peaks-*' -D <dir>`), and pass all the files to
`python3 scripts/ci_shards.py --refresh-peaks` in one call: it rewrites the whole table from them,
and a heavy module counts only where it is its shard's highest, so one run leaves some out.
Commit the table in a pull request. A peak that grew on a change of yours is first a leak to look
for (see "A lost xdist worker").

### What a module leaves resident on its worker (#1318)

A worker keeps what earlier modules left resident, so over a long shard it grows past any one
module's peak. On #1315's `tests (8)` (run 47077738266: 62 modules, none recorded over 1,443 MB,
three workers), the largest finished process reached 2,480 MB and the kernel OOM-killed workers
at the 6,144 MB limit on both attempts. The per-module peaks `--workers` reads cannot show that
growth, so each worker now also measures it: `tests/worker_peak.py` takes its `VmRSS` as a
module starts and again as the next module starts (or the run ends), and the difference, summed
over the module's stretches on that worker and never below 0, is the module's residue. Each
session writes every module's highest residue to `$MODULE_RESIDUE_OUT`, and a shard uploads its
two sessions' files (#1035) as `module-residue-<N>`. `--refresh-residue` writes
`scripts/ci_module_residue.json`, keeping each module's highest figure; every figure counts,
since no other module's leftovers are in it. The table changes no worker count yet: the check that three whole workers fit the container is
#1318's next slice, once main's runs have recorded the table. `tests/test_ci_worker_residue_1318.py`
holds the measurement, the upload and the refresh.

### What a shard's modules may peak at together (#1230)

A shard that holds a heavy module runs two workers, each on one module at a time, so its two
highest recorded peaks can meet. `deal()` in `scripts/ci_shards.py` puts a file only in a shard
where that sum stays at or under `SHARD_PEAK_MB`: the 6,144 MB container less a 1,200 MB margin
(about 360 MB for the runner and pytest's controller, read from #1172's kill, and git's cap of
about 800 MB). A file with no recorded peak counts 1,501 MB. A spread file (`XDIST_SPREAD`, and
the `SPLIT_FILES`) runs on both workers, so it counts twice. A change-scoped run takes one more
shard while its deal cannot meet the bound. When no count up to the matrix does, `--plan` and
`--shard` exit 1 and name the modules, so the step reads `the planner failed` and never an
OOM-killed worker: lower a named module's peak, or add a shard. A full run on a few shards
(`--of 3`) is refused too, since main's eight modules over 2,500 MB each need a shard of their
own. `--shard all` and `--plan all` are one local run with its own memory-capped worker count
and are not bounded. The bound holds on a hosted runner too, which has no such container.
`tests/test_ci_shard_memory_1230.py` replays #1172's plan and #839's shard 9.

What the bound does not see: memory a worker keeps from an earlier module (#839's leak, below),
unless a recorded peak shows it.

### The heavy modules go to as few shards as fit (#1035)

A shard with a heavy module runs two workers and one with none runs three, so a shard's time is
its seconds over its workers, not its seconds. Before this, a full deal weighed seconds alone and
spread main's heavy modules one or two to a shard: on push run 45800458450, 11 of the 12 shards
ran two workers. `deal()` now puts the heavy modules (over 1,500 MB, or with no figure) on the
first `k` shards only, and puts each file on the shard it would end soonest on. It tries `k` from
the shard count down and keeps the `k` whose slowest shard ends first. Two bounds stop `k` going
lower. The memory bound keeps main's eight modules over 2,472 MB in eight shards. A shard is
also not dealt past `SHARD_BUDGET_SECONDS` (1,200 s) while another shard can take the file, and
a hosted runner, which does not cap the workers, still holds that budget. On main's tables at 12
shards, the deal is 9 two-worker shards of about 1,023 s each and 3 three-worker shards of 1,200 s
each: 511 s of seconds over workers for the slowest shard. Spreading the heavy modules gave 534 s
(11 two-worker shards). A run with no heavy module, or with a heavy split file, is dealt by seconds
alone, as before. `tests/test_ci_heavy_shards_1035.py` holds this.

## Random order (#539)

An ordinary run keeps its file order. `--order-seed=<n>`, an option of `tests/conftest.py`
(#1107), shuffles the collected tests from the seed: the modules, then the classes in each
module, then the tests in each class or module, so a module's tests stay together and its
fixtures are built once. Each place comes from a hash of the seed and the test's node id, so
every xdist worker and every shard gets the same order, and the run's header says
`test order: shuffled by --order-seed=<n>`. It reorders only: `random`'s global state is not
reseeded per test, as `pytest-randomly` (the plugin this replaced) did. To put the whole suite
in a random order, dispatch the workflow with a seed; the same seed reproduces the order,
shard by shard:

```sh
gh workflow run ci.yaml --ref <branch> -f random_seed=<n>
```

Run one file the same way here with `uv run pytest --order-seed=<n> tests/<file>`.

### The `shuffled` job: a pull request's changed test files in seeded orders (#1051)

The `tests` job runs its files in one fixed order, so a test that passes only after another test
ran in its process passes on its pull request and fails on main once the shard plan or the order
changes: on 2026-11-16 `tests/test_retail_food_pantry_964.py` (#988) read an owner table only
another test filled, and main went red (#1040, fixed by #1041). The `shuffled` job runs the test
files the pull request adds, changes or renames again, alone, in one process per seed, each seed
a different random order. The pass is agent-ops' (agent-ops#1936), root-owned in the CI runner
image at `/opt/shuffled-pass/shuffled_pass.py`; this repository keeps no copy
(elastic/prism#15855). The job is a matrix of 4 legs, `shuffled (1)` to `shuffled (4)`, and each
leg runs

```sh
python3 scripts/shuffled_groups.py --base <PR base sha> --dispatched-base <inputs.base> --leg <K> --legs 4 --leave-out <over_budget>
# then, with a group to run:
uv sync --locked
# once for each group of this leg it prints:
python3 /opt/shuffled-pass/shuffled_pass.py --base <the base it prints> --key <head sha> --pytest "uv run -q --locked pytest --deselect <over_budget...> --deselect <the other groups' files...>"
```

With one group, the usual case, there is one run of the pass and no other group to deselect:
`--pytest "uv run -q --locked pytest --deselect tests/test_merge_pr.py --deselect tests/test_merge_pr_github_ci_348.py --deselect tests/test_merge_pr_local_ci_guard_366.py --deselect tests/test_merge_pr_red_log_453.py --deselect tests/test_type_seam.py --deselect tests/test_nails_751.py"`.

The `--deselect`s come from `over_budget`, the job's `SHUFFLED_OVER_BUDGET` list: the test files that take
over 1 minute alone, serially. A seed gets 10 minutes (`SEED_TIMEOUT_S` in agent-ops
`vm/shuffled_pass.py`) for every changed test file at once, and the runner runs up to 8 seeds
side by side, so one file alone is the wrong measure: on #1288 a seed holding
`tests/test_merge_pr_local_ci_guard_366.py` (356 s alone) and `tests/test_merge_pr_red_log_453.py`
(121 s) timed out. The cap is not raised to go green ("Do not raise the timeout to go green",
elastic/prism#15203). Today the list holds four of the eight merge-script test files
(`tests/test_merge_pr*.py`): `tests/test_merge_pr.py` and `tests/test_merge_pr_github_ci_348.py`
(each over 5 minutes) and the two above. The other four stay in the pass (`_shape_539` 47 s,
`_step_log_912` 26 s, `_product_pins_1035` 3 s, `_wording_700` under 1 s). The list also holds
`tests/test_type_seam.py` (254 s alone) and `tests/test_nails_751.py` (131 s alone), which #790
changed with 47 other test files. The pass starts no new round after 60 s, so such a set gets one
round of 8 seeds, and what binds is that round against the 10 minute seed timeout and the runner
container's `--cpus 4 --memory 6g`. With the nails file in, a seed peaked at 0.8 to 1 GB and the
container killed one (`pytest exited 137`); without the two, the round took 484 s a seed in those
caps (measured in a cgroup of the same limits). `tests/test_retail_stable_ids_626.py` (five full catalogue builds, 185 s alone and 327 s on a runner) is on it too: its seed was killed (`pytest exited 137`) on #1358, which changed it for a test that costs nothing. `tests/test_retail_scale.py` (176 s alone) is on it too: 8 seeds at once were killed at exit 137 on #1361; it leaves the list once the runner image starts one seed at a time (#1051). `tests/test_catalog_brands_voice.py` (the 100k catalogue, over 5 min alone, one seed peaking at 3.80 GiB) is on it too: 8 seeds at once were killed at exit 137 twice on #1362 (seed 7251239); it leaves the list on the same terms. `tests/test_flat_projections_125.py` (one test builds the ceiling catalogue, over 2 min alone) is on it too: 8 seeds at once were killed at exit 137 on #1362 (seed 3666123); same terms. Order dependence in the
listed files goes unchecked until #1035 makes them fit (or deletes them with
`scripts/merge_pr.sh`); a file leaves the list when it does. The step writes the list to the
summary and the log first:

`tests/test_carrot_computer_1376.py` is on the list for memory: it holds the ceiling catalogue and a
baseline index over it (95 s alone, 875 MB peak), and a seed was killed (`pytest exited 137`) on
#1378. It leaves the list once the runner image starts one seed at a time (#1051).

`tests/test_grocery_50k_tier_376.py` (1.38 GB peak) and `tests/test_amish_oats_1380.py` (868 MB)
are on it for memory too: with `tests/test_food_titles_729.py` (690 MB), 8 seeds at once were killed
on #1381, on a runner (seed 150378) and again under a 6 GB, 4 CPU cgroup. Without the two, the same
8 seeds passed there, peaking at 5.57 GiB. Same terms.

`tests/test_silver_chef_1380.py` (#1380, slice 2) holds the same ceiling catalogue and baseline
index (93 s alone, 864 MB peak), so it joins them before a seed holding it is killed. Same terms.
`tests/test_cotton_plant_milk_1380.py` (#1380, slice 3) holds them too, on the same terms.
`tests/test_cola_brands_1462.py` (#1462) builds the same ceiling catalogue, on the same terms.
`tests/test_letter_case_499.py` (303 MB peak alone) and `tests/test_catalog_titles.py` (130 s on a
runner, 914 MB peak with its seed's neighbours) build the catalogue too; a seed holding each was
killed at exit 137 on #1414 (seeds 886800 and 7540630). Same terms.

```
shuffled pass: left out (over the seed budget): tests/test_merge_pr.py tests/test_merge_pr_github_ci_348.py tests/test_merge_pr_local_ci_guard_366.py tests/test_merge_pr_red_log_453.py tests/test_type_seam.py tests/test_nails_751.py
```

A seed that runs out of time is red with no order dependence at all: the pass prints `shuffled
pass: error: shuffled seed <n> timed out after 10 min`, and the job's red cancels the run's
`tests` shards through `cancel-on-red-shuffled`. #1289 went red that way. It changed 42 test files,
none on the list, that weigh 1427 s by its merge's own `scripts/ci_shard_weights.json` (1357 s
by a later main's), and the pass puts every
changed file in each seed's one process. So `scripts/shuffled_groups.py` deals the changed files
into groups, longest first, each file to the lightest group, in the fewest groups that keep each
one within `GROUP_BUDGET_SECONDS` (450 s by the weights). Each group runs the pass once, in a leg
of its own, with the other groups' files deselected. Every changed file stays in the
order check, among the files of its own group. The budget comes from #790's measured round: 623.5 s
of weights took 484 s a seed in the runner's caps (0.78 s a weight second), so at that rate a full
group would take about 350 s a seed, inside the 10 minutes. A group fits by the weights, not by a
measured seed: #790's rate did not hold on #1289, whose 356 s group took 722 s for one serial seed
and timed out with 8 side by side, the fixture rebuilds below (agent-ops#3586). A file over the budget alone gets a group of its own;
the list above is for the files that do not fit even that way. On #1289's merge the 42 files come
out as 4 groups of 356 to 357 s. With more than one group, the summary has a line for each group
above that group's pass line:

```
shuffled pass: group 1 of 4, 10 test files (356 s by the weights; the other groups' files deselected): tests/test_catalog_brands_voice.py ...
shuffled pass: success: shuffled 42 test files, 8 seeds <n>..<n+7> ok (<s>s)
```

The pass counts every changed file, because it reads them from the diff itself, while the group
line counts the files the group actually ran.

Group n runs in leg (n - 1) mod 4 + 1, so each group, and each changed file, is in exactly one leg,
and the legs run side by side on the runner's slots, each within the job's `timeout-minutes: 25`.
They used to run one after another in one job. The pass fits one generator seed at a time in the
runner's 4 CPU / 6 GB: 8 seeds, then 4, were killed for memory, and 2 peaked at 5.52 GiB
(agent-ops#3610). So a group gets one seed, and #1289's 4 groups took 403 + 386 + 342 + 372 s back
to back, 1506 s against the 25 minutes. Each in its own leg, in the runner image's caps with two
legs side by side, #1289's head merged into a newer main (49 changed files, 4 groups of 375 to
376 s by the weights) took 460, 446, 416 and 441 s a leg for the pass, with no leg killed for
memory; checkout and the downloads add about 1 to 2 minutes. A plan with more than 4 groups puts two in a leg, one
after the other. A leg with no group checks out, plans, says so in its summary
(`shuffled pass: leg 3 of 4 has no group (the plan has 2)`) and passes: its plan step's
`run=false` skips the `uv` setup and the two downloads. The local run (`merge_pr.sh --local-ci`)
is the one leg `all`, every group back to back. A red group ends its leg, and that leg's later
group does not run. `tests/test_ci_shuffled_1051.py` runs each leg of the job with a planted pass
and checks that each changed file runs in exactly one group.

The job needs `ceiling-catalogue`, as `tests` did until #1035, and downloads its two artifacts to
`build/ceiling` and `build/hundred_k`; the step exports `RETAIL_FIGURES_CACHE` and
`SHARED_BUILDS_DIR` at them before the first group runs. The weights are measured in shards that
read those builds, so a seed that builds them itself does not fit the weights. Before the job
read them, #1289's first group (356 s by the weights) ran 951 s for one serial seed in the
runner's caps, and timed out at its first seed with 8 side by side. The job therefore starts after
`ceiling-catalogue` ends, not with the run.

The builds are not enough on their own. With them, that one serial seed took 722 s, and 8 side by
side still timed out. The pass's plugin shuffles a file's tests across the params of a
`scope="module"` parametrized fixture, so pytest builds that fixture again at every switch: about
16 s for the `[generated]` catalogue of `tests/test_catalog_coverage.py`, test after test. 10 of
#1289's 42 changed files have such a fixture. The weights are measured in the fixed order, where
each param's fixture is built once, so they cannot see that cost. The fix is in agent-ops' plugin
(agent-ops#3586, merged in agent-ops#3594): a seed now builds each param once.

The base is the merge's first parent. On a pull request GitHub checks out its merge of the head
into the base branch's tip, and that tip can be newer than the PR's recorded base sha
(`github.event.pull_request.base.sha`). A diff from the recorded sha counts main's newer test files
as the PR's own: 10 of the 52 files #1289's run held. When the checkout is a merge,
`scripts/shuffled_groups.py` prints its first parent (`HEAD^1`), and the pass reads the same diff.
`merge_pr.sh --github-ci`'s dispatched run merges main into the head, so there the first parent
is the head. That run names the main it merged as `inputs.base`, and `inputs.base` wins. A
checkout that is no merge keeps the recorded sha. `tests/test_shuffled_groups_1051.py` checks
the deal on #1289's recorded files and weights (`tests/data/shuffled_1289/`), checks the base on a
merge built in a throwaway repository, and runs the step there with a planted pass.

The seeds follow from the head sha, so a rerun of one head tries the same orders. Each seed's
output is in the log after the command that reproduces it, and the pass's last line (the state,
the seed or seeds, the file count) is the check's summary:

```
shuffled pass: failure: shuffled order fails at seed 2927495 (1 test file; log has the command)
shuffled pass: success: shuffled 1 test file, 8 seeds 2927495..2927502 ok (14s)
```

A red names the seed: run the reproduce line from the log to see the order fail. A runner without
the pass (a GitHub-hosted runner, a VM whose image is not yet rebuilt from an agent-ops checkout
with the pass, or `merge_pr.sh --local-ci`) prints `shuffled pass: not installed on this runner`
and passes. The job is a required check (`REQUIRED_CI`; the check that waits for `shuffled`
reads every `shuffled (N)` leg, as for `tests`), runs on a pull request and on
`merge_pr.sh --github-ci`'s dispatched run, and has its cancel-on-red job (below).
`tests/test_ci_shuffled_1051.py` runs its step with a planted pass.

#### Which files used a timed-out seed's time

The pass kills a seed at 10 min, and a killed pytest never prints its summary, so `--durations`
shows nothing. #1289's log ended in a row of dots, then `shuffled seed 13591657 timed out after
10 min`, and the slow files were found by running each one alone. The step's pytest command
therefore loads `tests/file_times.py` (`-p file_times --file-times-at=540`). The plugin adds up the
wall time of each test file's tests, fixture setup and teardown included. 540 s into the seed,
before the kill, it prints that tally into the seed's output. A seed that ends prints the same
tally at its end:

```
time per test file: seed 13591657, at 540 s, before the seed cap, 6 of 10 files started, 540 s since start, slowest first (#1051)
time per test file:    231.4 s  4/4 tests  tests/test_catalog_brands_voice.py
time per test file:     96.0 s  2/3 tests  tests/test_catalog_coverage.py
time per test file: running now: tests/test_catalog_coverage.py::test_x[generated], 41.2 s so far
```

(The figures are an example.) The plugin's timer writes to a copy of the real stdout, so a
test's output capture does not swallow the tally. On a red leg the step puts the log's last tally
in the check's summary, under the pass's last line. It also strips the dots a killed pytest
leaves on that line. The plugin travels in the `--pytest` command, so the image's pass stays as
it is, and a seed's reproduce line loads the plugin too. `tests/test_ci_shuffled_1051.py`
replays #1289's timeout through the step, scaled down. It plants #1289's changed files at their
weights, each sleeping 0.03 s for each second of its weight, and a stand-in pass kills the seed
at its cap. The test checks that the log and the summary name the started files of leg 1's group,
slowest first, and the test that was running.

#### Replay of #988

The job catches the order dependence that turned main red. On 2026-11-28 main's step (at
4e964de1) ran as written, with only its two shas filled in. It ran in the synth-ci runner image
(`--cpus 4 --memory 6g`) with agent-ops' pass (b16d88338) at `/opt/shuffled-pass/`:

- At #988's head `391c047b3d0c`, base `73fb676d40e6`, the job failed at the first seed:
  `shuffled pass: failure: shuffled order fails at seed 2927495 (1 test file; log has the
  command)`, `2 failed, 15 passed`. `test_each_type_rows_and_drawings_are_deterministic[Granola]`
  and `[Flour]` raised `KeyError: 'Goldfield Farms'` because no earlier test had filled the owner
  table.
- At #1041's fix `b656498af`, the job ran the same file and the same seeds and passed:
  `shuffled pass: success: shuffled 1 test file, 8 seeds 2927495..2927502 ok (111s)`, `17
  passed` on every seed. For this run the base was that tree without
  `tests/test_retail_food_pantry_964.py`, and the key was #988's head sha.

The pass's output from both runs is in `tests/data/shuffled_replay_988/`, with the runner's
checkout path in its `rootdir:` lines replaced by `<checkout>`.
`tests/test_ci_shuffled_1051.py` feeds each one through the step and checks the exit status and
the summary. To run the replay again on a runner that has the pass (`391c047b3d0c` is not on
main, so the first line fetches #988's head):

```sh
git fetch origin pull/988/head
git switch --detach 391c047b3d0c && uv sync --locked
python3 /opt/shuffled-pass/shuffled_pass.py --base 73fb676d40e6 --pytest "uv run -q --locked pytest"
git switch --detach b656498af && uv sync --locked
export GIT_INDEX_FILE="$(mktemp -u)"; git read-tree HEAD
git rm -q --cached tests/test_retail_food_pantry_964.py
base=$(git commit-tree "$(git write-tree)" -p HEAD -m "the fix without the #988 test file")
unset GIT_INDEX_FILE
python3 /opt/shuffled-pass/shuffled_pass.py --base "$base" --key 391c047b3d0c78ab1ee3f7bed24d98c9dafe2f38 --pytest "uv run -q --locked pytest"
```

## No test file over 3 minutes (#1035)

A module's tests stay on one worker (`--dist loadgroup`), so the heaviest file is the floor of
its shard's time. `tests/test_ci_file_budget_1035.py` reads `scripts/ci_shard_weights.json`
and refuses a file over 180 s unless `REASONS` in that test names why. A reason also has to name
a file still over the budget, so it goes when a refresh measures its file under it.

Refresh the table from a green run on the self-hosted runners, where every run now goes. The
seconds of a hosted run are not the ones the shards spend. The refresh for #1035 read push run
44208080586 (main 91fc09a9) and covers 472 files and 13,458 s. The next refresh read push run
45800458450 (main 392ace80, 12 shards) and covers 580 files and 12,764 s.

What a heavy file most often repeats is a build the worker could share:

* `templates()` in `tests/retail_templates.py` reads the retail templates once per worker. A call
  to `scale.templates()` takes 6 to 9 s, and `test_retail_scale.py` made 23 of them.
* `tests/templates_memo.py` keeps `scale.templates()` for every caller (#1035). `tests/conftest.py`
  installs it when a session starts, before the collection, so a module whose `parametrize` calls
  it at import shares it too (#1035, below): the first call computes, and each call returns a list of its own,
  unpickled in 0.15 s, so an edit is not shared. 139 test files make about 200 calls. While a
  `MonkeyPatch` holds an edit, the call computes and nothing is kept, so a test that patches what
  the templates are made of reads what it made. A plain assignment to a module is not seen: patch
  with `monkeypatch`. `tests/test_templates_memo_1035.py` compares the copy with a computation in
  another process under another hash seed, which is the determinism two calls in one process no
  longer prove, and refuses a module that binds the function by `from ... scale import templates`.
  Over 25 sampled retail test files on three workers, the catalogue time fell from 547 s to 254 s
  and the `templates` share from 317 s to 29 s (a loaded machine; the sum of the calls, not wall).
* `tests/test_type_seam.py` builds the small catalogue once per worker (`_small_build()`), and
  the 40-odd type files that compare against it share that build.
* Each type gate file built the whole small catalogue less its own type, and an uncached whole
  default build beside it: 49 items each, 1,765 s and 801 s of the 15,097 worker-seconds of
  push-to-main run 45957873124. `test_type_seam.py` now checks the property they share once,
  for every type at both sizes: every type built alone is its slice of the whole build
  (`test_every_type_built_alone_is_its_slice_of_the_whole_build`, #790).
* The same 49 files each also rebuilt the default catalogue and compared every other type with
  `golden-catalog/flat.jsonl` (about 10 s an item, 491 s of that run). `test_type_seam.py` now
  makes that comparison once (`test_every_type_builds_as_the_committed_golden_has_it`), naming
  each type that moved; `type_gates.golden_difference` is the pure comparison and
  `test_the_golden_check_names_every_type_a_change_moves` pins it on planted rows. The rebuild
  scan refuses a type file that defines or calls the golden helper again (#790).
* `tests/test_merge_pr.py` runs `ecom-generate build` through its fake `uv` many times on the
  same tree. `tests/merge_pr_build_store.py` keys a build on its arguments (less the
  `--directory` path) and the content of `src/`, `pyproject.toml` and `uv.lock`, the only repo
  files a build opens. The field map under `src/` counts by its path alone, because the build
  writes it and never reads it. The run's workers share the store, and one that needs a build
  another is making waits for it. A hit writes the files and output the first, real build wrote, and a
  failed build is never kept, so a case that changes the source still builds it
  (`tests/test_merge_pr_build_store_790.py`, #790).

A shared object is read, never edited. A test that edits one leaks the edit into every later
test on that worker. Copy the object before editing it.

## `merge_pr.sh --github-ci <N>`

Builds the merged tree exactly as `--local-ci` does (steps 1 and 2), pushes it to the
throwaway branch `ci/merge-<N>`, dispatches `ci.yaml` on it with `base`, `head` and `pr` as
inputs (the pull request jobs read their range and the PR text from them), waits for the run,
and merges as before (same head-moved checks, same lock). The PR branch is pushed only after
a green run. The throwaway branch is deleted on every exit. A red run prints each failing job
with its URL and its `FAILED`/`ERROR` lines; a run red only on the golden freshness tests is
regenerated once (#440), as under `--local-ci`. Step 3 (the drift, golden, seam and README size
tests) is skipped: the same files run in the shards, so the README sum of two PRs is seen
there only by shard 9 on the throwaway merge branch. `GEN_GITHUB_CI=1` makes it the default.
`--local-ci` stays as the fallback when GitHub is down or out of minutes; both print
`gen-merge-minutes` at the end.

## Superseded runs are cancelled (#614), main runs never (#1029)

`ci.yaml` has a `concurrency` block. A pull request's newer head cancels its older run; a merged
sha's run is its proof (agent-ops#1743), so no run on main is ever cancelled:

| Run                        | Group             | Cancelled by a newer run of the group                                     |
| -------------------------- | ----------------- | ------------------------------------------------------------------------- |
| push to `main`             | `ci-push-<sha>`   | no: each merged sha keeps its own result, so a later push cannot erase it |
| pull request               | `ci-pr-<number>`  | yes: only the newest head of a pull request matters                       |
| dispatched (`--github-ci`) | `ci-run-<run id>` | no: the group is the run's own, so a merge check is never cancelled       |

A batch of merges queues one main run per merge. `tests/test_ci_runs_on_596.py` reads the
block and evaluates the group and `cancel-in-progress` for each kind of run.

The VM chain (`vm_genchain.sh` in agent-ops, run on the agent VM) calls
`bash scripts/merge_pr.sh --local-ci $n`; switching it is replacing `--local-ci` with
`--github-ci` on that line.

## A red pull request run cancels the rest of itself (#1175)

A red run used to keep every runner it held until each shard ended (`fail-fast: false`, no
cancel). Those shards cannot change the result, and they take runners from the merge path's run,
since GitHub hands a queued job to whichever self-hosted runner asks first. Each required job
(`REQUIRED_CI` in `scripts/merge_pr/config.sh`) now has a job of its own that cancels the run:

```yaml
cancel-on-red-lint:
  needs: [lint]
  if: failure() && github.event_name == 'pull_request'
  runs-on: ubuntu-latest
  permissions:
    contents: read
    actions: write
```

- It runs `scripts/ci_cancel_run.py` once the required job has **ended** red, its in-shard rerun and
  its `always()` uploads done. The red job is recorded as `failure` and the run's other jobs end as
  `cancelled`. There is one per required job because a single job that needs them all would start
  only when all had ended; it is hosted, so it does not queue behind the `synth-ci` pool.
- The cancel is **never a step of the red job**. GitHub records a job that is still running when its
  run is cancelled as `cancelled`, even though a step of it failed: in job 137725634488 the `Tests`
  step is `failure` and the job is `cancelled` (`tests/fixtures/cancelled_from_inside_1175.json`).
  Nothing then reads the pull request as red: v3 re-ran that head instead of starting a fix round.
- The `tests`, `ceiling-catalogue` and `shuffled` matrices have `fail-fast: ${{ github.event_name ==
  'pull_request' }}`: a red leg keeps `failure`, GitHub cancels its sibling legs, so the matrix job
  ends and its cancel job starts. On a push or a dispatched run it is `false` and every leg ends.
- Only a `pull_request` run cancels: a push to main, a merge-group run and a dispatched run
  (`merge_pr.sh --github-ci`, the batch train) never do, since their result is a merged sha's
  proof. `scripts/ci_cancel_run.py` checks the event again and cancels nothing on any other.
- Only the cancel jobs are granted `actions: write`; the workflow's default token stays
  `contents: read`. A fork's pull request gets a read-only token: the cancel answers 403, the
  job says so, and the rest of the run goes on.
- On a green run, a push and a dispatched run the cancel jobs are **skipped**. They are in no
  `REQUIRED_CI` list, and `SKIPPED_BY_DESIGN_CI` in `scripts/merge_pr/config.sh` names them, since
  `merge_pr.sh` refuses any other skipped check.
- The cancelled jobs run again on the pull request's next push. `merge_pr.sh --local-ci` and the
  prepush gate leave the cancel jobs out (`only_cancels` in `scripts/local_ci_jobs.py`): a local
  run has no run to cancel.
- `tests/test_ci_cancel_on_red_1175.py` pins the jobs, and that they run only on a red pull request
  run; `tests/test_ci_cancel_run_1175.py` pins the script.

**The replay.** `scripts/ci_red_run_replay.py` reads a run's jobs (`gh api
"repos/<owner>/<repo>/actions/runs/<id>/jobs?per_page=100&filter=latest"`) and prints the
runner-minutes a cancel at its first red required check frees. On the recorded runs
(`tests/fixtures/red_runs_1175.json`): the three red runs of the 2026-11-23 04:56Z queue and one
from 2026-11-22:

| Run (pull request)    | First red required check | Jobs that ran on | Runner-min freed |
| --------------------- | ------------------------ | ---------------- | ---------------- |
| 45102749533 (#1171)   | `tests (10)` 04:26:22Z   | 8                | 39.9             |
| 45103039265 (#1166)   | `red-commit-proof` 03:54Z | 19              | 144.2            |
| 45106728542 (#1172)   | `red-commit-proof` 04:00Z | 19              | 128.8            |
| 45084861912 (#1120)   | `red-commit-proof` 23:53Z | 23              | 135.5            |

About 7.5 runner-hours over four red runs.

**What this costs.** A fix round sees only the failures up to the first red check, not every
shard's: run 45084861912 had `red-commit-proof` red and five `tests` shards red as well, and a
cancel at the first would have shown only the first. Such a pull request can take one more fix
round; count fix rounds per red pull request before and after this change.

## A pull request's shard stops at its first failing test (#1331)

The cancel above fires when a leg goes red, and a `tests` shard went red only when its whole
pytest run ended. Run 47147900446: `tests (1)` red at 11.9 min, its siblings cancelled at 10 to
12 min, 2.0 runner-min freed of 126.4. A red pull request run cost about what a green one did:
1,051 runner-min over 10 red runs in the 24 h to 2026-12-04T03:50Z.

- On a `pull_request` run the Tests step adds `--maxfail=1` to its pytest options: xdist stops
  the shard's session at its first failure (exit 2, `Interrupted: stopping after 1 failures`).
  That is no lost worker, so `scripts/ci_run_pytest.py` does not rerun it.
- A shard whose first session (the files that read no shared build) is red skips its second
  session and stops waiting for the builds.
- A push to main and a dispatched run (`merge_pr.sh --github-ci`, the batch train) add nothing:
  every shard runs to its end, so a red main lists every failure. A local run takes this machine's
  options and runs whole too.
- What this costs: a red shard's log names its first failure only, and a pull request's junit,
  module-peak and residue reports stop there. The refresh commands above read green runs, and a
  green run has no failure to stop at, so it runs whole.
- `tests/test_ci_maxfail_1331.py` pins the option, the event it is added on and the skipped
  session. Running a pull request's changed test files first in their shard is #1331's next slice.

## The metric: `gen-merge-minutes`

Wall minutes from the start of `merge_pr.sh <N>` to the squash merge, printed as
`gen-merge-minutes: <m.d> (#N, <mode>, <start> to <end>)`. Before #348 a `--local-ci` merge
took about 55 minutes on the loaded VM. The target is under 15 for `--github-ci`.

The issue's target, a typical merge under 10 minutes, is for `--local-ci` on the agent VM; the
15 above is for `--github-ci`, whose shards queue behind the runner cap. They are two modes
with two targets, not two readings of one. Measured on the VM (2026-10-19, 5 of the heaviest
modules, 674 tests, `-n 2 --dist loadgroup`, one run): 358 s of wall for 696 s of test time,
which is 0.295 of the same modules' weights in `scripts/ci_shard_weights.json` (the hosted
runners' seconds; per module 0.19 to 0.57). Applying that ratio to the whole weight table, a
simulation of xdist's rule (each unit to the worker that frees first) gives a whole-suite run
of about 412 s on 13 workers in alphabetical order and 375 s in run order, and 268 s against
207 s on 24. That is a projection from a five-module sample, not a measured whole-suite run,
and it assumes the merge tests cost the same ratio; the last measured whole-suite runs
(637 to 729 s on 12 workers) were on a VM with a load average of 20 to 33, before #442 made
the grouping take effect (its re-measurement on CI's shards: docs/adding-a-type.md, "The
suite runs on several workers"). Three real merges
with their `gen-merge-minutes` lines are still the figure that closes the issue's first bullet.

## What each target times (#348, 2026-11-02)

The two targets above time `merge_pr.sh` from its start to the squash merge. Since late October
the generator's merges mostly go another way: agent-ops `coordinator/gen_train.sh` merges a PR
at once when its head is the reviewed sha, every check is green and GitHub reads it CLEAN. It
calls `merge_pr.sh <N>` only for a PR whose update from main conflicts. After at most
`TRAIN_BATCH` merges (default 5) it waits for main's push run to be green before it merges more.
Of the 25 merge calls the train logged from 10-31 11:15Z to 11-02 00:27Z (its `MERGE-CALL` lines),
one went through `merge_pr.sh` (#779, which refused it), so `gen-merge-minutes` was printed for
none of the merges.

Since agent-ops#2313 (the 2026-11-19 ruling) the train merges optimistically, as agent-ops does: a
PR merges on agent-ops' shared gate (`coordinator/ghshim/required_checks.py check`), which needs
every check named in `.github/required-checks.json` green at the PR's head and an ARM for it, and
merges main in only when main's newer change meets the PR's files or imports. `tests` there is
the roll-up of the `tests (N)` shards of one run, as the gate reads it. `main-merged-tree` is not
in the list: it runs only on a push to main, so a PR's head never carries it.

| Run | What its time is | Target | Measured |
| --- | --- | --- | --- |
| `merge_pr.sh --local-ci <N>` | `gen-merge-minutes` | under 10 | not run since the train |
| `merge_pr.sh --github-ci <N>` | `gen-merge-minutes` | under 15 | not run since the train |
| a train merge (pass 1) | the merge call, seconds | none | the PR's own run before it |
| a pull request's run | the PR's own wait | none | 14 to 45 min on 11-01 |
| the push run on `main` | the train's wait every batch | under 15 (#790) | 22 to 37 min |

The 10 and the 15 are kept, each for its mode. The push run on `main` had no target; it has the
`--github-ci` one now, since it runs the same shards on the same runners. The `Measured`
column comes from `gh run list --workflow ci.yaml --limit 40` on 11-02: 12 push runs on `main`
from 11-01 06:16Z to 11-02 00:27Z took 22.4 to 37.3 minutes, and one took 82.0.

What sets a push run's time is its job-minutes over the runner slots it gets. Run 41367228402
(11-02, 24.2 min) had 16 `tests (N)` shards, each with `created: 2/2 workers` in a
`--cpus 4 --memory 6g` container (`PYTEST_XDIST_AUTO_NUM_WORKERS=2`, agent-ops
`vm/ci_runner/runner.conf`). The shards' pytest walls ran from 378 to 922 s and add up to
9,650 s, and the run used 175 job-minutes. Eight shards started 2 minutes in and the other eight
10 to 14 minutes in, as slots freed. Each shard's ten slowest phases (160 in all, the
`slowest 10 durations` lines) add up to 8,832 s of about 19,300 worker-seconds. Worker peaks
(`peak worker memory:`) run from 0.4 to 3.5 GB, and in 13 of the 16 shards one of the two
workers stays under 1.2 GB. Cutting those tests, and the worker count they hold down, is #790.

### One wave on the runner slots (#1035)

A full run has as many `tests` shards as the CI host has slots: 12, the `CI_MAX_JOBS` of
`alex-prism-generator-ci` (agent-ops `vm/ci_runner/README.md`, "Two hosts"), which ran 18 to 20
of the 20 shards of each push run below. `tests/test_ci_one_wave_1035.py` holds the matrix to
that count; a change of the host's slots changes the test's `RUNNER_SLOTS`, the matrix and `--of`.

At 20 shards a push run ran in two waves: the push run of #1270's merge (45773051124, on
685921c1) ran 13 shards at once and 7 from +7.7 min, and took 17.2 min wall-clock and 139.7
job-minutes. The three before it (45757600755, 45743453354, 45707103035) took 18.1, 16.4 and
18.0 min, at most 12, 12 and 14 jobs at once. Done-when 2 of #1035 is under 15.

By the junit of runs 45757600755 and 45773051124, about 85 s of a shard is fixed: about 45 s
of job (checkout, uv, the artifacts) and 20 to 90 s of pytest start and worker tail past the
tests' own seconds. The rest is in proportion to the shard's weight. On 12 slots, 20 shards left
8 slots with two shards and 4 with one. Estimated by these figures:

| shards | waves on 12 slots | push run wall | test job-minutes |
|---|---|---|---|
| 20 (until #1035) | 2 | 16.4 to 18.1 min, measured | 130 to 140, measured |
| 24 | 2 | about 16 min | about 145 |
| 12 | 1 | about 14.5 to 15.5 min | about 119 |

The `ceiling-catalogue` job's 2.75 min comes first in each. A pull request's deal does not
change: it is dealt to as few shards as keep each within the budget (10 for a full selection), and
its run has 8 fewer `tests` jobs with nothing to run. At 12, one shard of a full run gets three
workers, not seven of 20, which the estimate counts. The push runs after #1035 merges measure it.

They took 15.5 and 17.2 min, both over the 15-minute target:

| run | main | wall | slowest shard's pytest | shards on 3 workers |
|---|---|---|---|---|
| 45800458450 | 392ace80 (#1273) | 15.5 min | shard 12, 711 s (1,208 s of tests on 2 workers) | 1 of 12 |
| 45803214136 | 76a431cb (#1274) | 17.2 min, with shards started up to 7.8 min late on busy slots | shard 12, 665 s | 1 of 12 |

The `ceiling-catalogue` job took 2.7 min and a shard's job about 45 s more than its pytest, so
the slowest shard's pytest has to stay under about 670 s to fit 15 min. The shards' test seconds
ran from 893 to 1,208 against the table's even deal, so the table was refreshed from run
45800458450's junit (580 files, 12,764 s). Each shard's pytest took about 1.1 times its seconds
over its workers, plus about 40 s. The deal that gathers the heavy modules (above) brings the
slowest shard's seconds over workers from 534 s to 511 s on that table. The push runs after it
merges measure Done-when 2 again.

The first one, 45828240017 on 50c2a8b8 (#1275's merge), took 14.8 min wall-clock and 140.8
job-minutes, within the 15: its 12 shards started at +2.7 to +4.5 min and ran 8.6 to 12.0 min.

## A shard starts before the shared builds are there (#1035)

Of the 34 push runs after #1280, only a re-run attempt went under 15 min (46847052114, 13.4 min);
the rest took 15.4 to 27.1 min, for example 46847005606 at 17.9 min and 46787902915 at 18.5. The
12 shards started only when `ceiling-catalogue` ended, at +3.8 min (its ceiling build step is
181 s), and then ran 10 to 14 min: until +3.8 most runners sat idle. Locally the ceiling build
takes 96 s and the rest of `measure()` 66 s.

`tests` now needs only the `test-plan` job, which plans every shard and uploads `test-plans` (see
"A pull request runs the tests its change reaches"); the `ceiling-catalogue` legs check out one
commit and build. `test-plan` is a required check (`REQUIRED_CI`) with a `cancel-on-red-test-plan` job: a plan that
failed also leaves a shard with no plan, which is a red `tests`, not a skipped one. A shard's Tests step
runs two pytest sessions:

1. The files that read no shared build (`scripts/ci_shared_builds.py --free`) run at once, with
   no build in the environment. A file reads one when it imports a `test_*` module that reads
   one (`from test_retail_scale import TARGET`), or when its text names `retail_figures`,
   `shared_builds`, `retail_ceiling`, `clash_queries`, `pack_counts`, `build_derived`,
   `build_ceiling` or `build_shared_100k`, after a word boundary.
2. Meanwhile `ci_shared_builds.py --wait` polls the run's artifacts with the job's token
   (`actions: read`; the step's `ARTIFACTS_TOKEN`, unset before any test runs) and downloads
   `ceiling-catalogue` and `hundred-k-builds` as each leg uploads it. The archive URL redirects to
   storage, which is fetched without the token. GitHub lists an artifact while its leg is still
   finalizing the upload, and until then its archive answers 404. The wait polls that artifact
   again, not red (#1350): run 47846911294 lost shards 8, 9 and 11, every test passed, to that
   404 one or two seconds before each leg ended. So is any transient answer from any of its
   requests, the artifact and job listings, the redirect or the download (#1349): a 404, 408, 429
   or 5xx, a timeout or a lost connection. A download cut partway is one: a file shorter than its
   `Content-Length` is asked again, not opened as a broken zip. Run 47822504152's `tests (2)` lost
   its 2147 passed tests to one 404 so. Each such answer is said with its URL and asked again on the next poll; a
   401, 403 or other 4xx is red at once. The wait is red when a leg ended without success, or
   after 900 s, and its line names each leg's state and, when a request failed, the URL that
   failed last with its last error (`last failed: <url> answered 503, ...`). Then the files that read a build
   (`--reads`) run with `RETAIL_FIGURES_CACHE` and `SHARED_BUILDS_DIR` set, as before. A red wait
   is a red step, and those files do not run.

Two sessions, not one that holds a test until the builds arrive: 7 modules call `figures()` at
import (`test_retail_scale.py`, `test_grocery_154.py`, ...), so a hold would stop the collection,
and a test's limit is 300 s. Each session has its own worker count (`ci_shards.py --workers`) and
its own junit, module-peaks, module-residue and type-reads file; the second's names end `-builds`, and each upload
takes both (`junit-K*.xml`). A file the rule misses still passes: with no cache it builds what it
reads itself, as before #539. A local run has no `GITHUB_RUN_ID`, so it waits for nothing: its
own `ceiling-catalogue` job made the builds in the tree. `tests/test_ci_shared_builds_1035.py`
covers the split, the wait on a fake API (arrived, leg red, deadline, a transient answer from each
request), the step run and the workflow's shape.

The `ceiling-catalogue` legs are queued when the run starts, the shards only once `test-plan` has
ended, so on full self-hosted slots the legs are ahead of the shards. Done-when 2 is measured on
the push runs after this merges.

## A shard checks out one commit (#1035)

The three push runs after #1319 (wall-clock from the first job's start to the last job's end):

| run | main | wall | slowest Tests step | checkouts over 150 s |
|---|---|---|---|---|
| 47190428826 | 0c87a69b (#1319) | 22.9 min, shards from +4.0 to +8.0 | 745 s | 156, 233, 491 s |
| 47190492198 | 21254190 | 33.3 min, shards from +9.0 to +21.9 behind the run above | 776 s | 355 s |
| 47201664295 | 588c309b | attempt 1 red at 5.3 min, attempt 2 14.5 min | 755 s | none |

Attempt 1 of 47201664295 went red when `test-plan`'s checkout ran into the job's 5 min. With
`fetch-depth: 0`, `actions/checkout` fetches every branch and tag: 1,482 refs, 308 MB. Shard 12 of
47190428826 sat 8 min 11 s in that `git fetch`. Over 59 `ci` runs (1,179 checkouts) the median
was 24 s and the p95 43 s. The three over 300 s fell in 20:00 to 20:30Z on 12-03, while three runs
fetched at once. From the agent VM, every ref took 14 to 15 s (GitHub's cached pack), main's
history alone 101 to 105 s, and main at depth 1 3.1 s (27 MB). Fewer refs are slower, so the cut
is depth.

A `tests` shard now checks out at depth 1: `tests/test_merge_pr.py` seeds its origin by a depth-1
fetch of HEAD's tree (#881), and no other test reads the history. `test-plan` checks out at depth
1 on a push, which has no range, and at full depth for a pull request or dispatched run, whose plan
reads `base...head`. `tests/test_ci_plan_1035.py` and `tests/test_ci_shared_builds_1035.py` pin
both. The slowest Tests step (745 to 776 s) is still over the 670 s that fits 15 min. Done-when 2
is measured again on the push runs after this merges.

## A shard's first session collected for three minutes (#1035)

The push run after #1334, 47428369362 on 1351ca54, took 15.4 min. Its slowest Tests step was
shard 3's, 735 s, though its 918 s of tests were under the shards' mean of 1,014 s; shard 5, which
started at +4.7 min on a busy slot, ended the run with 633 s. Shard 3's first session took 624 s
for 744 s of tests on 2 workers, 250 s more than its modules take scheduled on 2 workers; shard
5's took 213 s more, the other shards' 13 to 91 s. The gap was the collection, which every xdist
worker makes of every module of its session: 190 s for shard 3's 31 free files, 170 s for shard
5's 34, 3 s for shard 2's 35. Two files made nearly all of it:

| file | collected alone | why |
|---|---|---|
| `tests/test_furniture_fill_1214.py` | 161 s | its `parametrize` calls `scale.templates()` (13 to 15 s) about ten times at import, and the memo was installed only at a test's setup |
| `tests/test_retail_upper_material_472.py` | 178 s | `from test_retail_scale import TARGET` runs `figures()` at import, and the split read only the file's own text, so it measured the ceiling with no cache |

`tests/conftest.py` now installs the memo in `pytest_sessionstart` (it imports `scale`, about
0.5 s and 37 MB), and the split follows a file's imports of `test_*` modules, so 49 more files
run in the second session: `test_retail_upper_material_472.py`, the two set-screw files that
import `test_type_set_screws_hex_socket`, and 46 type files that take `same_product_duplicates`
from `test_catalog_brands_voice`. A file it takes in that reads nothing only waits for the builds
the first session already outlasts. On main the two free collections fell to about 40 s and 2 s.
`tests/test_templates_memo_1035.py` and `tests/test_ci_shared_builds_1035.py` pin both. Done-when
2 is measured again on the push runs after this merges.

## The merged-tree job holds a slot (#1035)

The 40 push runs after #1336 (47925590170 to 50719346659) took a median 15.8 min, 10 of 40 under
15. Their slowest Tests step was 610 to 755 s (median 693 s), under 670 s in 12 of 40, and the
shard that ended a run was the last to start, a median 6.3 min in. A push run has 15 runner jobs
(the 12 `tests` shards, the two `ceiling-catalogue` legs and `main-merged-tree`) on 12 slots, so
three shards wait for a slot. The third waits for `main-merged-tree`, which held its slot 5.8 to
6.2 min: its check step took 335 to 349 s, mostly `tests/test_type_seam.py`, whose 300 s of
weights ran on one of the runner's 2 workers, since `--dist loadgroup` keeps a module's tests on
one worker.

Two changes shorten it. `tests/test_type_seam.py` sets `XDIST_SPREAD = True`
(`tests/xdist_groups.py`): its 11 slow cases (18 to 43 s each) are independent and share only the
per-process small build, so they spread over the workers. And `main-merged-tree` runs
`PYTEST_ADDOPTS="-n 4 --dist loadgroup"`, one worker per CPU of its `--cpus 4` container, in
place of `-n auto`, which the runner caps at 2 for the shards' memory: the checks' recorded peaks
(`scripts/ci_module_peaks.json`) come to about 3,455 MB on 4 workers, under
`ci_shards.SHARD_PEAK_MB` (4,944 MB). Locally, `pytest -q -n N --dist loadgroup $(scripts/merge_pr.sh
--print-checks)` took 282 s on main on 2 workers, 226 s with the spread on 2, and 122 s with the
spread on 4 (peak 391 MB a worker); CI ran about 1.2 times the local time (345 s to 282 s).
`tests/test_ci_merged_tree_1035.py` pins both: a check file over the group budget spreads, and the
job's workers match its CPUs while their peaks fit. Done-when 2 is measured again on the push runs
after this merges.

## The ceiling build does its work once (#1035)

On the three green push runs after #1417 (50782942953, 50798728418, 50810558808: 14.1, 17.9 and
15.9 min), the last shards waited 4.1 to 4.7 min for the `ceiling-catalogue (ceiling)` leg's slot.
Its build step took 272 s on 50810558808, against 131 s on 45800458450 (#1273), when the 670 s
budget above was set. Part of that is the build and part is the host: on one idle machine,
`scripts/build_ceiling.py` took 142 s at 392ace80 (#1273) and 194 s at 40bbe676. A profile of the
second showed two loops that grow with the square of the template count:
- `scale.build` summed the SKUs of every record so far before it took each of the 27,808
  templates (386M generator steps);
- `scale.templates()` built the set of styles kept out of its main-color and sale passes again
  for each template.

It also showed that `scale.templates()`, about 19 s a build, ran five times in one measurement:
three from `retail_figures.measure`, one from `_motif_inks` and one from `build`.

`build` now keeps a running total, and `templates()` builds that set once. `retail_figures.measure`
runs inside `templates_hold.held()`, where `templates()` builds each `baseline` list once and
hands each caller its own copy (a pickle round trip, about 1 s), so the measurement builds the
templates twice, not five times. Outside a hold every call builds, as before, so a test that
patches a row module still sees its change. Timed side by side on one loaded machine,
`build_ceiling.py` took 225 s on main and 142 s with the change. `figures.json` is byte for byte
the same, and the unpickled ceiling is equal (its 49,143 records and their templates).
`tests/test_ci_ceiling_build_1035.py` counts the work on stand-in templates and builds no
catalogue. Done-when 2 is measured again on the push runs after this merges.

## The builds answer a repeated question once (#790)

Push-to-main run 53225336255 (97aafbac1, 16.6 min) ran 10,267 test seconds. Most of them are
catalog builds and drawings that many modules need, so this cut is in what those calls do. A
profile of each showed the same small question asked again and again:

* the default industrial build: a name's sentence case (900,000 times), a name's key
  (3,000,000), a length read from its text (800,000) and written to it (450,000), each for a few
  thousand different inputs;
* `scale.templates()`: the parameters of a drawing function, read again for each of 138,000
  pictures; the 11,000 picture products, written once for their ids and once for themselves; the
  templates grouped again for each group that lacks a main color;
* `scale.build` and `export.standard_document`: a pattern compiled again for each derived style
  (there are more of them than `re` keeps), and a shade split into color and pattern 18,000,000
  times;
* a drawing's measure (`sheet_extent`): the outline of a group of paths, six in seven of them
  already worked out for another size or colorway.

Each answer is now kept, in a bounded `lru_cache` or a local. `tests/test_build_repeats_790.py`
holds each to one piece of work and to the answer it gave before. CPU seconds on one busy machine,
main and the change in turn, twice each; every output is byte for byte the same:

| Work | main | this change |
| --- | --- | --- |
| `ecom-generate build` (default) | 45.5, 38.9 | 26.8, 24.5 |
| `scale.templates()` | 17.6, 14.1 | 8.6, 11.1 |
| `scale.build` to the ceiling | 134.4, 124.7 | 83.0, 90.1 |
| its 50,281 documents written | 46.0, 40.1 | 26.7, 22.9 |
| 4,062 pictures drawn | 14.7, 14.2 | 11.7, 11.1 |
| all 112,878 pictures drawn, once each | 472.9 | 309.1 |

`tests/test_merge_pr.py` was the largest file (1,485 s). Each xdist worker of each shard built the
default catalogue for itself, about 24 builds a run. The workers of a run now share one store.
Its slowest case, `test_two_prs_that_each_add_a_type_merge_one_after_the_other_by_the_script`
(182 s), built one type's tree twice: the case asked for it in other words than the script, and the
pushed branch held the field map its first build wrote. The case now uses the script's words, and
the store knows that file is written and never read.

One shard's share of the file on two workers, as CI runs it, took 481 and 475 CPU seconds on main
and 348 and 314 with the change; that case took 254 and 257 s, and 174 and 157 s. The slow
items of six files that build or draw (`test_golden_pins_reseed_50`, `test_catalog_golden`,
`test_noise_text`, `test_catalog_generate`, one part each of `test_every_image_clear_of_logo_932`
and `test_retail_sheet_242`) took 431 CPU seconds on main and 274 with the change. The weights
table is not touched here: refresh it from a green push run after the merge.

## Where the jobs run (#596)

Every job's `runs-on` (but a `cancel-on-red-*` job's, #1175) is one expression: `[self-hosted, synth-ci]` when the repository variable
`SYNTH_CI_SELF_HOSTED` is `true` and the run is a push, a dispatched run or a pull request whose
head branch is in this repository; `ubuntu-latest` otherwise, so a fork's pull request never runs
on the self-hosted runner. That runner (agent-ops `vm/ci_runner/`) runs each job in its own
throwaway container on the agent VM, `--cpus 4 --memory 6g` with swap equal to memory, four jobs
at a time, and `-n auto` starts 2 workers there (agent-ops `vm/ci_runner/runner.conf`:
`CI_CPUS`, `CI_MEMORY`, `CI_MAX_JOBS`, `CI_PYTEST_WORKERS`), so a full run's jobs queue behind
each other there. Unsetting the variable sends every job back to
hosted runners with no commit. A push to `main` can have its own runners. When the repository variable `SYNTH_CI_MAIN_RUNNER` is
`true`, a push event's jobs request `[self-hosted, synth-ci-main]` instead, and so do the jobs of
the merge train's batch run: a `workflow_dispatch` on a `ci/batch-*` ref (agent-ops
`coordinator/gen_train.sh`, #1031). A pull request the fleet runs first asks for them too
(#1027): a red main's fix, titled `fix(main-red)...` or labelled `main-red-fix` (agent-ops#1720),
and a PR v3 labels `ci-first` (agent-ops#1876). These are the launcher's `FIRST_LABELS`, and the
launcher counts their queued jobs as main jobs. A fork's pull request stays on `ubuntu-latest`
whatever its title. Every other pull request and dispatched run (including
`merge_pr.sh --github-ci` on `ci/merge-<N>`) keeps `[self-hosted, synth-ci]`. A run reads its
title and labels when it starts: a label set later moves only the PR's next run. The VM
registers the last `--main-jobs N` slots with the `synth-ci-main` label (agent-ops
`vm/ci_runner/README.md`), so a merge's main run and a batch run wait behind no other pull-request run.
They share those runners with the first pull-request runs above, so a `ci-first` or red main's fix
run can hold a main runner while a main push or batch run queues. A
full run is 20 jobs (12 of them `tests` shards; a push run is 16) of roughly 135 to 165 job-minutes, so N sets its duration: about 135/N + 3
minutes (one runner is worse than the shared pool, four about 37 minutes). Set the variable
to `false` to send main pushes, batch runs and the first pull-request runs back to the shared pool with no commit. `tests/test_ci_runs_on_596.py` holds every job to the expression, but for the `cancel-on-red-*` jobs (#1175), which are
hosted.

## A lost xdist worker is an infra failure, rerun once (#629)

Three pull requests had a `tests` shard end red with no test id: both workers went down within a
tenth of a second (`node down: Not properly terminated`), and the controller then raised
`INTERNALERROR> KeyError: <WorkerController gw2>` replacing them. The two worker crashes read
back were at 94 % and 98 % of the shard's items, on two different shards; main's same shards were
green.

The cause was the job container's memory cap. The runner host's kernel log
(`/var/log/kern.log*` on the agent VM; a job cannot read it) has a `CONSTRAINT_MEMCG` OOM kill
seconds before each red job ended. On run 39608972042, `tests (7)` ended at 16:42:55Z and
`tests (1)` at 16:46:06Z:

```
2026-10-21T16:42:36 memory: usage 6291456kB, limit 6291456kB
2026-10-21T16:42:36 Memory cgroup out of memory: Killed process 841076 (python) anon-rss:2343888kB
2026-10-21T16:42:36 Memory cgroup out of memory: Killed process 841081 (python) anon-rss:2103808kB
2026-10-21T16:45:59 Memory cgroup out of memory: Killed process 938488 (python) anon-rss:2069332kB
2026-10-21T16:45:59 Memory cgroup out of memory: Killed process 938484 (python) anon-rss:1704908kB
2026-10-21T16:45:59 Memory cgroup out of memory: Killed process 1304392 (git) anon-rss:1153084kB
```

The task table of the 16:42:36 report adds up to the 6 GiB cap: the two xdist workers (2304 and
2069 MiB), two `git` processes (904 and 676 MiB) next to a `git-upload-pack` (a test fixture's
local fetch, its pack-objects counting all the host's CPUs), and the runner's own 260 MiB. The
host was not short of memory; the job's cgroup was. Such kills recur in the log from 2026-10-20 to
2026-10-26 14:05Z, and none come after it. agent-ops#458 capped git in the job image
(`pack.threads` at `CI_CPUS`, `pack.windowMemory` 100m, about 0.84 GB), merged 2026-10-26 15:58Z.
From then to 2026-11-02 00:01Z the kernel log has no OOM kill. With `-n` held at 2 and git
capped, the shard fits. On main's run 41361458944 the largest `peak worker memory:` lines
(MiB) were `tests (7)` at gw0 3532 and gw1 809, then `tests (11)` and `tests (1)` at about 3100
for one worker. Shard 7's two worker peaks, git's cap (about 800 MiB) and the runner (260 MiB) add
up to about 5.4 GiB of the 6 GiB `memory.max`. That is under 1 GiB of headroom, so the next time
a worker's peak goes over about 4000 MiB, split that shard.

The Tests step runs `python3 scripts/ci_run_pytest.py -- uv run --locked pytest ...`. When the
output shows a lost worker the script prints `infra: worker lost` (a `::warning::` annotation),
then what a job can read: the job cgroup's `memory.events` OOM counts, `memory.peak` and
`memory.max` (and `memory.current` as `now=`), the largest finished process's peak RSS, the
host's MemAvailable and SwapFree, and the kernel OOM lines when `dmesg` is readable. It then runs the shard once more (`--reruns N`, default
1). A shard that loses a worker on every attempt ends with exit code 75 and an `::error::infra:
worker lost` annotation, not a test's exit code. A run whose tests failed with every worker alive
is never rerun. The next occurrence therefore names its cause in the job log, and a first
occurrence no longer reds a pull request. If the evidence shows memory (`oom_kill` above 0 in
`memory.events`), split that shard (the matrix list in `ci.yaml`) or raise `CI_MEMORY`. A
lower `-n` is no option, since one worker is the serial run. `tests/test_ci_worker_lost_629.py`
is the guard.

The tests job runs with `--max-worker-restart=0` (#916): a lost worker ends the run, and the
script reruns it. Without it, xdist starts a replacement worker, but under `--dist loadgroup`
it gives the replacement no module, so pytest never ends. On main's run 42543867279 at
d708bdd66520, the host's OOM killer took a worker in nine shards over two attempts. Eight of them
sat until the 25-minute job timeout and ended cancelled, with no rerun.
`test_a_worker_lost_under_the_tests_job_s_options_ends_the_run` runs a module that kills its
worker under the job's own options, and it needs the run to end.

A shard that hangs (workers OOM-killed and never replaced, a deadlock) never exits, so evidence
printed only after pytest exits never reached the log: such a red read only "timed out" until the
host's `journalctl -k` was read (#918). The script therefore also prints it while pytest runs. A
SIGTERM, SIGINT or SIGHUP, as the job's timeout or a cancel sends, prints the same lines and the
kernel OOM lines as `ci_run_pytest: SIGTERM at <s> s, pytest still running: ...`, stops pytest
and exits `128 + signal`. The runner may skip the catchable signal and end the step with SIGKILL,
so a timer also prints them every `--evidence-every` seconds (default 300; 0 turns it off) as
`ci_run_pytest: pytest still running at <s> s: ...`. A shard killed outright still shows the
evidence of its last five minutes. `tests/test_ci_timeout_evidence_918.py` is the guard.

Python runs a signal's handler on the main thread, between bytecodes. The main thread used to
relay pytest's output, so a signal that landed inside a blocking read waited until pytest printed
again, and one that landed inside `sys.stdout.flush()` had its own write raise `RuntimeError:
reentrant call`. Either way a hung shard printed nothing (#929). The output is therefore relayed
on its own thread, and the main thread only waits on it, waking every `SIGNAL_LATENCY` seconds
(0.5), so the handler runs within that. `tests/test_ci_signal_mid_write_929.py` blocks the relay
on a full pipe and sends SIGTERM into that write.

That cause was found by reading the code: the tests ended a wrapper that outlived their patience
with SIGKILL, which runs no handler, so their log never said where its threads were (#931). The
script therefore has faulthandler dump every thread's stack to stderr on SIGUSR1, and goes on
running. Every test that starts the wrapper does it through `tests/wrapper_process.py`, which runs
it with `PYTHONFAULTHANDLER=1` and, on giving up, sends SIGUSR1, waits three seconds for the dump,
and only then kills the session. A test that hangs on the wrapper thus fails with the wrapper's
`Thread 0x... (most recent call first):` stacks in its captured output: the main thread in
`run_once`, the relay in `relay`, the timer in `tick`. `tests/test_ci_thread_dump_931.py` is the
guard, and it fails a test file that starts the wrapper by itself. To see where a hung wrapper is
by hand, `kill -USR1 <pid>`.

A killed worker never sends its `module peak memory:` figures to the controller, so the script
also names where each lost worker was (#845). Each attempt names a fresh directory in
`WORKER_PEAK_DIR`, and `tests/worker_peak.py` has each worker append `<module>\t<MB>` to
`<dir>/<gw>.peaks` as a module starts and each time its peak rises. For each `[gwN] node down`
line the log then shows `ci_run_pytest: gwN was in tests/test_x.py at 2100 MB`: the module the
worker was running when the kernel killed it, and that worker's peak while it ran. Start the
investigation with that module. A worker with no `/proc` (macOS), or one killed before its first
module, gets `gwN left no module peak`. A run outside `ci_run_pytest.py` names no directory and
writes no file.

Before splitting, look for a leak. #820's shard 9 lost both workers on every attempt (run
41743387835, `peak=6144 MB limit=6144 MB`, largest process 2767 MB). Run alone in one process,
`tests/test_type_seam.py` went from 51 to 2107 MB and kept all of it after its last test: each
test that built `generate.generate(SMALL)` added about 245 MB. `gc.get_referrers` on a leftover
`Generator` led to a `functools.cache` on a method (`FinishMixin._always_published`), whose
`(self, type_key)` keys held every Generator and its spec sets for the life of the worker. With
the cache kept on the instance, the module peaks at 91 MB. The same 25 modules ran with `-n 2` in
a 6 GB cgroup with no swap with worker peaks of 985 and 497 MB, where before the kernel killed
them at 95 %. A module whose RSS after its last test is its peak, and grows with each test, holds
something; `tests/test_build_frees_its_generator_839.py` keeps a finished build from holding its
Generator.
