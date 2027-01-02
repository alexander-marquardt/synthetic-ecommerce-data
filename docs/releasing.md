# Releasing the generator

A merged decoy or product used to reach the catalogue repository only by hand: the generator had
no releases, and the catalogue pins `catalog_release.json` and `images_release.json` by
digest (gen#536). The image pin is ONE set for the combined catalog, industrial and retail
together, one file per SKU (gen#706), and it ships as its own release, tagged
`images-<count>-<YYYYMMDD>` (gen#804). A release is a `v*` tag.

## What a tag does

`.github/workflows/release.yaml` runs on a pushed `v*` tag and:

1. builds the retail ceiling (`python -m synthetic_ecommerce_data.domains.retail.scale --skus ceiling
   --out build/release/retail/nested.jsonl --flat build/release/retail/flat.jsonl`, the build run to
   its ceiling);
2. builds the industrial large catalog (`ecom-generate build --lines 39000`, `config.LARGE_BUILD_LINES`),
   then sweeps the build sizes (gen#949): `ecom-generate build` at `--lines` 2600, 4000 and 10000
   into `build/sweep/<lines>`, and checks that each of those builds and the large build wrote
   `nested.jsonl`, `flat.jsonl`, `images.jsonl` and `stats.json`. A value only a larger build
   draws once stopped the 4000-line build part-way while the default build passed. The sweep is
   too slow for CI (2 to 4 minutes), which keeps the per-material test
   (`tests/test_material_styles_949.py`); `RELEASE_SWEEP_LINES` names other sizes;
3. composes the two into the ONE catalog (`ecom-generate compose --domain industrial=... --domain
   retail=...`, gen#125): `build/release/catalog/catalog.ndjson`, industrial's flat file then
   retail's, byte for byte, and `provenance.json`, where each domain's lines sit and each part's
   sha256. A union the output standard refuses (a `sku` or `product_id` two domains share, a key
   two domains name differently) fails the tag. It is gzipped as `catalog.ndjson.gz`;
4. builds the one image bundle (`python -m synthetic_ecommerce_data.domains.retail.image_release
   --skus ceiling --industrial-catalog ...`) as
   `images.tar.gz`: both halves' drawings, a file per SKU, refused if two SKUs share a file or a
   SKU has none;
5. uploads the catalog and its provenance to the tag's release with
   `catalog.ndjson.gz.content-sha256` (`<sha256>  <count>`);
6. uploads the bundle to its own release, `images-<count>-<YYYYMMDD>` (the archive's file count
   from `images.tar.gz.content-sha256` and the UTC day of the run, gen#804), with that sidecar and
   `images.tar.gz.sha256` and `drawings.jsonl.gz`, the drawing each image was rendered from, a row
   per image (gen#924, [docs/images.md](images.md)). The images release holds `images.tar.gz`
   and nothing of the catalog.
   A second `v*` tag the same day whose archive has the same count reuses that release when its
   `images.tar.gz.content-sha256` is the same, and fails when it differs;
7. runs `scripts/open_pin_bump_pr.py --images-tag images-<count>-<YYYYMMDD>` before it uploads
   anything. The script prints the two pin files with the new digests and the body that names them,
   and opens nothing: v3's catalogue load publishes and pins the images in
   `elastic/prism-retail-and-industrial` (agent-ops#917). `catalog_release.json` names the `v*`
   tag, `images_release.json` the images tag. The catalog pin's digest is of the
   UNCOMPRESSED composed documents (a gzip's bytes depend on the toolchain); the image pin's is the content digest `image_release.py` prints. The script refuses
   an `--images-tag` that is not `images-<count>-<YYYYMMDD>`, names no real date, or counts other
   than the archive's files.

## Composing locally

```sh
uv run ecom-generate compose --domain industrial=out/catalog --domain retail=out/retail --out out/combined
```

Each `--domain` is a domain's finished build (a directory holding its `nested.jsonl` and
`flat.jsonl`). `compose` writes `catalog.ndjson` (every domain's flat file byte for byte, in the
order given) and `provenance.json`, and writes nothing when the union breaks the output standard.

## The build's memory

The release runner is `ubuntu-latest` (16 GB), so the industrial build's peak memory decides
how large a catalogue it can make (gen#952). These are peak RSS and wall time, measured by
`/usr/bin/time -v ecom-generate build --lines N` on a 32-vCPU Linux machine:

| `--lines` | SKUs | before gen#952 | passes fixed (gen#977) | one type at a time |
|---|---|---|---|---|
| 2,600 | 14,559 | 354 MiB, 24 s | 118 MiB, 18 s | 63 MiB |
| 10,000 | 49,378 | 1,114 MiB, 69 s | 307 MiB, 44 s | 93 MiB |
| 39,000 | 176,348 | 3,866 MiB, 197 s | 790 MiB, 155 s | 268 MiB |

The last column was measured on a loaded machine, so it gives no wall time. Its CPU time at
10,000 lines is the same as the column before it (62 s and 64 s of user time, side by side).
Each step leaves the output byte for byte the same.

Two passes held the catalogue a second time, and neither does now:

- The price census (`price_report.collect`) stored every within-cell SKU pair. A cell's pairs
  grow with the square of its members, so they took 2.2 GiB at 39,000 lines and would take about
  17.7 GiB at 500K SKUs. `CellPairs` now keeps each cell's members once and generates the pairs
  each time a price row counts them.
- The figures pass (`generate_cli._measured_figures`) read `flat.jsonl` back as one list of
  dicts, which took 3.3 GiB. It now reads each file one line at a time.

`tests/test_build_peak_memory_952.py` fails if either pass holds such a list again.

The build then held the catalogue object itself, about 2.7 KB per SKU, about 1.4 GiB at 500K
SKUs. Now it builds one product type at a time (`generate.iter_types`). It builds a type,
audits it, writes its lines and drops it before it builds the next, so the peak grows with the
largest type and not with the catalogue. What it keeps across types:

- tallies and per-type summaries (`measure.Measurement`);
- the price census's per-SKU ids and keys (`price_report.PriceTally`);
- the non-copying audit's collisions.

The figures pass (`prism.derive.measure`) counts each product's (product, value) pairs when it
reaches the product's last document and then drops them. A product's documents come one after
another; if a product appears again after another one, the pass refuses rather than counting it
twice. The build writes into a temporary directory beside `--out` and moves the files into
`--out` once every audit has passed, so a refusal after some types were written still leaves
`--out` untouched (gen#253).

`tests/test_build_streams_by_type_952.py` holds this:

- When `--lines` doubles from 2,600 to 5,200, the peak RSS may grow by at most 25 MiB. It grows
  by about 5 MiB. Holding the catalogue whole, it grew by 70 MiB.
- No earlier type's products are alive when the next type is built.
- The files are those the whole catalogue writes.

The `--stress-keys` build streams too (gen#952 slice 3). C, the copies per attribute, needs
every base key in the catalogue before the first product is expanded. So the build writes each
type's nested documents to a spool file in the temporary directory and keeps only the set of
keys. Once the audits pass, `stress.write` reads the spool one document at a time. It expands
the document, writes its nested and flat lines, counts it in the census and then reads the next.
The census keeps only, per key, the products that carry it and its distinct values. Measured
with `--seed 7 --stress-keys 5000 --stress-copies 3`, each pair of builds side by side, with
every file byte for byte the same:

| `--lines` | whole lists (before) | spooled |
|---|---|---|
| 2,600 | 204 MiB | 66 MiB |
| 5,200 | 347 MiB | 73 MiB |
| 39,000 | 1,736 MiB | 272 MiB |

The same test file runs the stress build at 2,600 and 5,200 lines under the same 25 MiB
ceiling. It also checks that every file the stress build writes is what the whole-list path
writes, at the golden seed and at 5,200 lines.

## Load releases

`.github/workflows/load-release.yaml` publishes what a catalogue load needs from a commit of `main`
as the release `load-<full commit sha>` (gen#1575). It runs on each push to `main` and by hand
(Actions, Load release, Run workflow, on `main`), on the `synth-ci` runners, with no secret but the
run's own token. The release holds:

| asset | what it is |
|---|---|
| `flat.jsonl.gz` | the flat export of `domains.retail.scale --skus ceiling --seed 0` |
| `retail.tar.gz` | the drawings of `domains.retail.image_release --skus ceiling` |
| `industrial.tar.gz` | the pinned industrial rows, drawn by this commit (next section) |
| `<asset>.content-sha256`, one for each of the three | `<sha256>  <count>`: for the export, the sha256 and line count of the decompressed file; for an archive, the content digest and file count `image_release` writes |
| `release.json` | `commit`, this commit; `industrial`, the `commit`, `lines` and `seed` of the industrial rows |

- The release is a draft until its assets have been downloaded again and each matches its
  `.content-sha256`. A run that fails publishes nothing, and the next one deletes the draft it left.
- It is never the repository's latest release.
- Not every commit gets one. A running build finishes, and of the commits that wait behind it only
  the newest is built next.
- The newest 20 stay (`KEEP` in `src/synthetic_ecommerce_data/load_publish.py`). Older ones are
  deleted with their tags after each publication.
- A commit already published is left as it is. To build it again, delete its release and tag first.

The three parts are three jobs, so each has a runner's 6 GB to itself. Each job's log and summary
state what its build used: `peak memory <n> MiB of <limit> MiB` (`scripts/peak_memory.py`). When a
part is lost (a preempted runner), "Re-run failed jobs" within a day builds that part alone.

`image_release` writes each drawing to disk as it is rendered and packs the archive from those
files. It used to hold them all, with the tar and the gzip, and was killed at the runner's limit
(gen#1697). `tests/test_image_release_memory_1575.py` fails if it holds them again.

A pull request that changes one of the files the workflow names under `pull_request` builds the
three parts on the same runners and publishes nothing.

## The industrial half of a load release

The catalogue load serves the industrial rows its own repository pins, cut at an older commit of this
one, with the newest drawings (gen#1575). One command builds that half:

```sh
uv run python -m synthetic_ecommerce_data.load_release --work out/load --archive out/industrial.tar.gz
```

It reads the commit, lines and seed of the pinned rows from
`src/synthetic_ecommerce_data/core/data/load_industrial_rows.json`, rebuilds the rows with
`ecom-generate build` in a worktree at that commit (which the clone must hold: not a shallow one),
and draws them with the code checked out. The drawn image ids must be the ones that build recorded; the
bytes may differ, which `ecom-generate images` refuses. `<archive>.content-sha256` holds the content
digest and the file count.

When the loading repository moves its pin, change the three values in the same way: they repeat the
`generator` and `generator_config` keys of its catalogue `PROVENANCE.json`, which this public
repository cannot read. The load is to refuse a release whose values differ from its pin.

## The dry run

A manual run of the workflow (Actions, Release, Run workflow, with a `tag` such as `v0.0.0-dryrun`)
builds the same assets, prints the pins and the body (`scripts/open_pin_bump_pr.py`) and uploads
them as the `release-dry-run` artifact. It creates no release, so it runs on a
fork. Locally, with the two built files:

```sh
python3 scripts/open_pin_bump_pr.py --tag v0.0.0-dryrun --catalog build/release/catalog/catalog.ndjson \
    --images-sidecar build/release/images.tar.gz.content-sha256
```

## The token

A release needs no repository secret. The maintainer ruled on 2026-11-02 that the pins do not move
by a cross-repository request (agent-ops#917): v3's catalogue load publishes and pins the images with
the access it already has. The workflow's own `github.token` creates the two releases in this
repository and cannot write to another. `tests/test_no_derived_files_536.py` fails if `release.yaml`
reads a secret or opens a pull request (gen#1246).

`release.yaml` is not a pull-request check: `scripts/local_ci_jobs.py` (`NOT_A_CHECK`) leaves it
out of `merge_pr.sh --local-ci`.

## The flat document's price and rating shapes

A flat document states its price as `price` in `currency` (`USD`) and its
availability as `in_stock`, the same columns the nested variant and the retail
flat document carry, so the composed catalog (`ecom-generate compose`) has one
price shape. The `stock` count stays beside them; no shape writes `price_usd`
(gen#125), since the Combined loader reads `price`. On the retail side, a `rating` entry carries its number as
`value_canonical` with no unit (a score, `core/standard.py` `SCORE_KEYS`), and a
shoe's fit is `fit_width`. Both are shapes the catalogue repo's Combined
projection used to make (gen#125).

## The WANDS drawings release

The drawings of the WANDS products are a release of their own, tagged
`wands-drawings-<count>-<YYYYMMDD>`, which this workflow neither builds nor reads:
[the public release of the WANDS drawings](wands-drawings-release.md) (gen#1291).
