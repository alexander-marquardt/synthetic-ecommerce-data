# Games, play sets and gift cards in the textured style (gen#1548, slice 2)

**In short:** board games, jigsaws, card games, role play toys and gift cards, which are also lit and shaded, fill their picture.

Before gen#1548 a board game, a jigsaw puzzle, a role play toy, a card game and a gift card were
flat line drawings. Their params and what each picture says about its product stay; the way they
are drawn changes.

- **A board game** (`kit_toys_games.board_game`) is a thick board with its dice and pawns standing
  on it, or a box with a lit top and a dark side and its cards or its sand timer beside it. A themed
  game's name is printed on the board or the box. It used to sit at the foot of the picture, half
  behind the brand plate.
- **A jigsaw** (`kit_toys_games.jigsaw`) has a lit edge along every cut, a sheen across the
  picture, and a loose piece that throws a shadow.
- **A role play toy** (`kit_toys_role_play.role_play`) is a play kitchen, a tool bench, a doctor's
  case, a shop till or a tea set, with depth, metal and glass. The tea set stands on two shelves,
  and each of its pieces is lit.
- **A card game** (`kit_toys_play.card_game`) is a tuck box with a lit top and a dark side, and
  three cards, each with its shadow on the one behind.
- **A gift card** (`kit_toy_word_decoys.gift_card`) is tied with a lit ribbon and a bow.

The light is in `kit_toy_light.py`. Its gradients are white and black at part strength over the
product's own color, so a red box is painted in the same red as before. The jigsaw and the board
games moved from `kit_toys.py` to `kit_toys_games.py`, and the play sets to `kit_toys_role_play.py`.

`tests/test_toys_fill_1209.py` holds the five shapes to a highlight, a shadow and half of the
product area at every kind and pack they are sold in, read with the sweep that called them flat
(`scripts/picture_fill_1129.py`).

The learning toys and the craft kits of gen#1548 are its slice 3
([learning-crafts-1548](learning-crafts-1548.md)).

![Games, play sets and a gift card, before and after](../images/games-1548.png)
