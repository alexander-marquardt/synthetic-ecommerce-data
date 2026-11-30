# The public release of the WANDS drawings

The WANDS persona (elastic/prism-wands) shows a drawing for each of the 42,994 products of the
WANDS product search dataset. This repository's renderer drew them
([render and finishes](retail-prototype/render-and-finishes-1022.md)); they are synthetic
drawings of each product's type and attributes, not pictures of the real products. gen#1022's
last step asks for them to be published as a release of this repository, keyed by WANDS
`product_id`, so that anyone looking for WANDS images can download them (gen#1291).

## What the release holds

| Asset           | What it is                                                                  |
| --------------- | --------------------------------------------------------------------------- |
| `images.tar.gz` | the SVGs, each at `wands/<image id>.svg`, under a random image id           |
| `index.csv`     | `product_id,file`: the WANDS `product_id` and the file's path in the archive |

Its tag is `wands-drawings-<count>-<YYYYMMDD>`. That is neither a `v*` tag, which
[the release workflow](releasing.md) builds a generator release from, nor the `images-*` tag of
the demo catalog's image bundle, so no pin or workflow of this repository reads it.

The release holds only our SVGs and the index. The index carries two identifiers a row and no
WANDS title, description or other WANDS text. The notes label the drawings as synthetic, say how
many show only the product's department, state this repository's MIT license, credit WANDS
(Wayfair ANnotation DataSet, Chen et al., ECIR 2022, MIT), say the release is not affiliated with
or endorsed by Wayfair, and show the join to WANDS `product.csv` on `product_id`.

## The published release

The release is
[`wands-drawings-42994-20261130`](https://github.com/alexander-marquardt/synthetic-ecommerce-data/releases/tag/wands-drawings-42994-20261130),
published 2026-11-30. Its index has 42,994 rows, one for each drawing in the archive.

| Asset           | Bytes     | sha256                                                             |
| --------------- | --------- | ------------------------------------------------------------------ |
| `images.tar.gz` | 8,901,330 | `411c576eb1bea86e2194b094c46d253121e1ce482bb9b9e82ed082cf30007f8f` |
| `index.csv`     | 1,407,708 | `1da044eacf87e90cdf85a88b0a0429153fd7eb54a3056c701e1204b8cce64ea3` |

Both download without an account, and `sha256sum` prints the digests above:

```sh
curl -fLO https://github.com/alexander-marquardt/synthetic-ecommerce-data/releases/download/wands-drawings-42994-20261130/images.tar.gz
curl -fLO https://github.com/alexander-marquardt/synthetic-ecommerce-data/releases/download/wands-drawings-42994-20261130/index.csv
sha256sum images.tar.gz index.csv
```

It was made from the archive of the persona's image release `images-42994-20261125`, uploaded
byte for byte, and the persona's `data/wands/wands_pictures.json`, with the command under
[How it is made](#how-it-is-made). 13,373 of the drawings show the product's own type and the
other 29,621 its department. Before it was published the archive was read whole: every member is
a `wands/<image id>.svg` file made only of `svg`, `g`, `path`, `rect`, `circle` and `ellipse`
elements, with no text, title, link or comment.

A later set of drawings is a new release under its own tag, and this section then names that
one; a published release's assets are not replaced.

## How it is made

No WANDS data is in this repository (the 2026-11-15 ruling of gen#1022): the map from WANDS
`product_id` to image id is committed on the persona side, and the archive is the persona's
image release. `scripts/wands_drawings_release.py` reads both by path and writes the other two
files:

```sh
uv run python scripts/wands_drawings_release.py \
    --archive images.tar.gz --map wands_pictures.json --out build/wands-drawings
```

It writes `build/wands-drawings/index.csv` and `build/wands-drawings/RELEASE_NOTES.md`, then
prints the `gh release create` command that uploads the archive and the index under the notes.
It publishes nothing itself.

- From the map it reads each product's `image_id`, and counts the entries that name a `type`
  (the drawings of a product's own type). No other field of the map is copied anywhere.
- From the archive it reads the member names and the file's sha256. The archive is uploaded as
  it is, byte for byte.
- The index is in numeric `product_id` order, so the same inputs write the same bytes.

## What it refuses

A map and an archive that do not match one product to one file are refused whole: the script
prints one line a problem for the first 50 problems, then the total, writes nothing and exits 1.
With 60 problems the last line is `refused: 60 problem(s), the first 50 shown; nothing written`.

| Refused                                         | The line                                             |
| ----------------------------------------------- | ---------------------------------------------------- |
| a product whose file is not in the archive      | `product 10: wands/<id>.svg is not in the archive`   |
| an archive file no product names                | `wands/<id>.svg: no product of the map names it`     |
| two products with one file                      | `product 10: wands/<id>.svg is also product 7's`     |
| a product id that is not digits                 | `product '<id>': a WANDS product_id is digits only`  |
| an image id that is not lowercase hex, or none  | `product 4: image id '<id>' is not lowercase hex`    |

The last two keep any text out of the index: a title or a phrase in either column stops the
release. `tests/test_wands_drawings_release_1291.py` holds each of these on an archive and a map
of our own drawings.
