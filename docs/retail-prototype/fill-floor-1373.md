# Every retail type fills half its product area, or is a named exception (gen#1373)

#1129's sweep ([picture-fill-1129](picture-fill-1129.md)) measures how much of the product area
(`house_styles.TURN_AREA`) each retail type's plain-sheet picture paints. Each redraw issue then
held its own types to 50% in its own `tests/test_*fill*` file. A kit added after the sweep was in
none of those lists: 16 of the 19 types in the seven kits added from 2026-11-24 to 11-26 filled
under 50%, and only a later sweep found them.

`tests/test_fill_floor_1373.py` holds the floor for every type. It draws each in-scope retail
(product type, shape) of the built templates at its most common pack, the way the sweep's
`common` row does, and measures it with `picture_fill_1129.measure`. A row under 50% passes only
when `tests/data/picture_fill_exceptions_1373.json` lists it in one of three places:

- **`redraw`**: the row's measured area and `issue`, the open issue that owns its redraw. A new
  type enters here only with the number of an issue that is already open.
- **`named_floor`**: the row's measured area and `test`, the fill test of a closed redraw that
  names the type's own measured floor (a toothbrush is long and thin, so it is laid on the slant
  at 13%: `tests/test_personal_care_fill_1207.py`).
- **`technical`**: the row's measured area only. The type is bought on its specification
  ([picture-styles.md](../picture-styles.md)), so it gets no redraw (gen#1516). The test refuses a
  `technical` type under `redraw` and a `realistic` one here.

`scripts/new_type.py` prints the same measure of the spec it writes
(`area: ('Tracksuit', 'top') fills <n>% of the product area, meets the 50% floor`, or `under`).
That is the example row's drawing, so it says nothing of the shape you draw afterwards: the test
measures that. Both read `picture_fill_1129.common_rows` and its `FLOOR`.

The list only shrinks. One product stands for its row, and a change to the draw order can change
which one. So when a listed row's measured product reaches 50%, the row counts the smallest fill
among all its products at the common pack. A listed row that has every one of those at 50% or
more fails the test until its entry is removed, so the redraw PR that lifts a type deletes its line. A row that falls more than one point below
its listed area fails too, and so does an entry for a (type, shape) the build no longer draws.

An issue can close with its entries still in the file, and then nobody owns those redraws. The test
runs without the network, so `scripts/check_fill_exceptions_1373.py` asks GitHub instead, once a day
on main (`.github/workflows/fill-exceptions.yaml`). It fails and names each issue that is closed or
does not exist, with the types that name it: reopen the issue, or give those types another open one.
Exit 2 means GitHub's answer could not be read, not that an entry is wrong.
Once `redraw` is empty it passes without asking GitHub.

The file started from main on 2026-12-21 (6da4b258): 509 of the 813 retail rows were under 50%.
491 are under `redraw`, owned by #1189 to #1206, #1372 and #1418, which was filed for the 11
types no open issue named. The other 18 are under `named_floor`.

Run it: `uv run pytest tests/test_fill_floor_1373.py` (about 30 s; it renders one SKU per row).
