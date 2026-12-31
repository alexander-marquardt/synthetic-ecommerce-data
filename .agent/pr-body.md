Closes #1510

## What changes
- Fifteen orange dress products, each in one color that its title names and in every size its section sells:
  - Womens > Dresses: 7 (6 Orange, 1 Burnt Orange), 5 sizes each, in the Midi, Maxi, Mini, Slip, T-Shirt, Jumper and Shift leaves (`_ORANGE` in `womens_depth_rows.py`).
  - Kids > Girls > Dresses: 8 (7 Orange, 1 Bright Orange), 6 school ages each (`_ORANGE` in `kids_depth_rows.py`).
- 13 products carry the value `Orange` itself, so a filter on that one value finds at least ten. No new category, attribute or color value. None is printed, so the carrot-print dresses of #1511 (not orange) are not touched.
- The Dress type carries one more apparel decoy, an eighth of class 7 (`Spec.brand_decoys`, set by `decoy_apparel._BRAND_DECOYS`), so its 39 decoys stay at a tenth of its 389 styles. Class 7 is the last class a type builds, so no other decoy moves to another exemplar. One more decoy in every class (`_MORE["Dress"]` 7 -> 8) was tried first: it moved two class 6 decoys ('Jumper Lane Dress', 'Boot Hill Dress') onto Girls dresses and gave a new hem decoy an exemplar whose hem mask misses the torso, so `test_the_new_rows_take_no_text_match_decoys_with_them` and `test_a_hem_is_the_torsos_and_does_not_color_the_sleeve_cuffs` failed. With Dress at 7 a class and no extra decoy, `test_large_types_carry_ten_percent_decoys` fails with `('Dress', 38, 389)` (`uv run pytest tests/test_retail_apparel_decoys_311.py -k ten_percent`).
- The two depth tests allow a product to sell one color when its title names that color. The Red dress pack (gen#727) had this exemption already; it now also covers the orange dresses.

## Evidence
- Before: a ceiling build at `646a7ab5` (`uv run python -m synthetic_ecommerce_data.domains.retail.scale --skus ceiling --out base/nested.jsonl --flat base/flat.jsonl`) holds **1** dress product in the two sections with an Orange SKU (`PLT-SDMAXI`). This was counted by reading `flat.jsonl`.
- Red commit `66d37eff`: `tests/test_retail_orange_dresses_1510.py` has five tests, each failing on an assertion before the rows exist.
- After: `uv run pytest -n 2` over the new test and the retail tests the change touches (kids/womens depth, dress packs, picture sharing, main colors, apparel and text-match decoys, scale, figures, type specs, output standard, text agrees, shape honesty, title grammar/forms, catalog titles/standards). The first run found 4 failures; the fix commit addresses each of them, and the rerun result is under Tests.

## Not in this PR
The search side (`orange dress` showing these in tier 1 on R&I Combined) is checked where the catalogue is served, after the usual catalogue roll; nothing here loads an index.

Docs-Impact: new page docs/retail-prototype/orange-dresses-1510.md; one paragraph in docs/retail-kids-depth.md and docs/retail-womens-depth.md.
