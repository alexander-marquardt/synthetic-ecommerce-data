# Ingredient lists outside the grocery build (#1518)

The grocery build writes an `ingredients` list on each of its food SKUs. The food styles of the type
specs (`type_specs/`), and every style derived from them, had none. Before this pass, 6,410 Food &
drink SKUs of the ceiling build had no list, fresh produce included; 2,202 of them were coffee pod
SKUs, 1,122 granola SKUs and 684 baking SKUs (flour and brownie mix).

`label_lists.complete` is the last pass of `scale.build`. It labels a style whose product type is in
`label_lists.LABELS` and that has no list, from the style's own attributes, so a derived style lists
what its title says:

| Type | List | Read from |
|---|---|---|
| Coffee Pods | `100% arabica coffee` | the type |
| Granola | the grain, the flavor, then rapeseed oil, sugar and salt | `grain`, `flavor` |
| Flour | the flour; a white wheat flour also lists its fortification | `flour_type` |
| Brownie Mix | sugar, wheat flour and cocoa powder, then the flavor | `flavor` |

- **Allergens.** The list's allergens are stated as `contains` on the product and on each SKU, as the
  grocery build states them. No `may_contain` or `dietary` is added.
- **Nothing else moves.** The pass runs after every style is drawn, so ids, titles, prices and
  pictures are what they were.
- **A new value needs a row.** A grain, flavor or flour type with no row stops the build, and a new
  label needs its base ingredient in `grocery_ingredients.BASE`.

Still without a list: the smaller categories of the issue's first table (pasta, tea, cakes, coffee,
crisps, jam and others), which are the issue's slice 2. Fresh produce, olive oil and drinks over
1.2% alcohol carry none on a real pack.

Tests: `tests/test_label_lists_1518.py`.
