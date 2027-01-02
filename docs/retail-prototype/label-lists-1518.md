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
| Pasta | durum wheat semolina, and squid ink in a black pasta | the description |
| Tea | the leaves of the blend | `blend`, else the title |
| Coffee | arabica coffee; a decaffeinated and a freeze-dried (instant) one say so | `caffeine`, the title |
| Jam | the fruit, sugar, pectin and citric acid; more fruit in an extra fruit or reduced sugar one | `fruit`, the title |
| Crisps, Chutney | the potatoes or the fruit, then the flavor | `flavor`, the title |
| Cake | the sponge or fruit cake its description names | the description |
| Sweets, chocolate boxes, frozen chips, meat free, beer, juice, gifts | a list for each kind | the title and description |
| The types with one to three styles (`label_lists.SINGLES`) | a list for each | the title |

- **Allergens.** The list's allergens are stated as `contains` on the product and on each SKU, as the
  grocery build states them. No `may_contain` or `dietary` is added.
- **Nothing else moves.** The pass runs after every style is drawn, so ids, titles, prices and
  pictures are what they were.
- **A new value needs a row.** An attribute value, or a title and description that no row's words
  match, stops the build, and a new label needs its base ingredient in `grocery_foods/label_lists.py`.
- **A style of two flavors lists by SKU.** Each SKU lists its own flavor and states that list's
  allergens. The style lists what all its SKUs share, or nothing when they share nothing, and
  contains what any of them does.
- **A hamper or a gift** lists the ingredients of everything in it as one list.

A template that states its own list on the product (a "Rich Fruit Cake", a "Thai Green Curry") keeps
it: the flat row of each SKU carries it. Fresh produce, olive oil, wine, spirits, cider, perry and
mead carry no list, as on a real pack; a beer lists its ingredients, as the grocery build's beers do.

Tests: `tests/test_label_lists_1518.py`.
