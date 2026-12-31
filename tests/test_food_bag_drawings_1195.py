"""What each food bag draws, from hand-written records and without a build (#1195).

``tests/test_food_bags_fill_1195.py`` holds the built SKUs to their fill. Here each kind of food is
drawn alone: by ``bag_looks``, ``kit_foodbag_dry``, ``kit_foodbag_film``, ``kit_foodbag_pieces`` and
``kit_foodbag_parts``."""

from __future__ import annotations

import hashlib
import re

import pytest

from synthetic_ecommerce_data.domains.retail import (
    bag_looks,
    kit,
    kit_foodbag_parts,
    pack_copies,
    textured_looks,
)

#: The kinds of pasta sold as long strands, which have a bag of their own.
LONG = {"spaghetti", "linguine", "pepper linguine"}
#: Each shape's own flat picture, which a product type with no look keeps: its digest.
PLAIN = {
    "bag": "33db140601e78e298248cc38c573cb5f87e092ce95256a10e39d53226e2cd234",
    "fish_bag": "07ef5f42adab788339b8094f88c117fbf7b35eba16471c736641c3b85ba352d1",
    "crisps_bag": "d3a2037ea6e9da11a6069c1c58d5e429c6ff9a05eb65603184bc79762a7fa337",
}


def test_every_kind_of_food_is_drawn_and_no_two_are_drawn_alike():
    """The food alone changes the picture: one label, one brand, one weight, every kind."""
    fill = kit.Fill("solid", "#c9a34a", "#ffffff")
    seen = 0
    assert bag_looks.LOOKS, "no type has a look"
    for (ptype, _), rows in bag_looks.LOOKS.items():
        foods = {own for _, own in bag_looks.KINDS[ptype]}
        assert foods, ptype
        drawn = set()
        for food in foods:
            own = rows[0 if food in LONG else -1][1]
            draw = bag_looks.drawings()[own]
            drawn.add("".join(draw(fill.base, fill, "Food", food=food)))
            seen += 1
        assert len(drawn) == len(foods), ptype
    assert seen >= 60


@pytest.mark.parametrize(
    ("ptype", "title", "food", "look"),
    [
        ("Pasta", "Fair Spaghetti", "spaghetti", "long pasta bag"),
        ("Pasta", "Fair Lemon & Pepper Linguine", "pepper linguine", "long pasta bag"),
        ("Pasta", "Fair Gluten Free Penne", "penne", "pasta bag"),
        ("Rice & Grains", "Fair Coconut Jasmine Rice", "jasmine", "grain bag"),
        ("Flour", "Fine Milled Buckwheat Flour", "buckwheat", "flour bag"),
        ("Flour", "Fine Milled Plain Flour", "wheat", "flour bag"),
        ("Frozen Vegetables", "Fries Cooked in Olive Oil", "fries", "frozen bag"),
        ("Granola", "Oat Granola with Mixed Seed", "seed", "granola pouch"),
        ("Sweets", "Sherbet Lemons, 200g", "sherbet", "sweets bag"),
        ("Sweets", "Sour Wine Gums", "sour gums", "sweets bag"),
        ("Battered Fish", "Beer Battered Cod Fillets", "beer batter", "fish bag"),
        ("Crisps", "Cheese & Onion Crinkle Cut Crisps", "crinkle", "crisps bag"),
    ],
)
def test_the_food_is_read_from_the_words_of_its_name(ptype, title, food, look):
    shape = next(s for t, s in bag_looks.LOOKS if t == ptype)
    rec = {"product_type": ptype, "title": title, "brand": "Pantry Mill", "product_id": "X",
           "drawing": {"shape": shape, "label": None}}  # fmt: skip
    assert textured_looks.params(rec) == {"look": look}
    assert bag_looks.params(rec, {})["food"] == food


def test_a_weight_is_read_from_the_title_or_the_description():
    rec = {"title": "Sherbet Lemons, 200g", "description": ""}
    assert bag_looks.weight(rec, {}) == "200g"
    assert bag_looks.weight({"title": "Potatoes", "description": "A 600g bag."}, {}) == "600g"
    assert bag_looks.weight({"title": "Fries", "description": "Frozen."}, {}) == ""


def test_a_cushions_size_is_not_a_pack():
    rec = {"title": "Cushion", "drawing": {"shape": "cushion"}}
    assert pack_copies.count(rec, {"size": "45 x 45cm"}) == 1
    assert pack_copies.count(rec, {"size": "6 x 25g"}) == 6


@pytest.mark.parametrize("shape", PLAIN)
def test_a_type_with_no_look_keeps_the_shapes_flat_drawing(shape):
    rec = {"product_type": "Bird Food", "title": "Seed", "drawing": {"shape": shape}}
    assert textured_looks.params(rec) == {}
    assert bag_looks.params(rec, {}) == {}
    svg = kit.render(shape, kit.Fill("solid", "#7fb3a8", "#1c7c7d"), "Food")
    assert hashlib.sha256(svg.encode()).hexdigest() == PLAIN[shape]


def _drawn(look: str, food: str, **params: str) -> str:
    fill = kit.Fill("solid", "#c9a34a", "#ffffff")
    marks = {"line": "Pantry Mill Finest Slow Dried Organic", "chips": "#c9a34a,#3b6fb6"}
    return kit.render("bag", fill, "Label", params={"look": look, "food": food, **marks, **params})


#: Look -> the digest of its pictures: every kind of its food, with and without a brand, a
#: flavor, a weight and a name. The pictures were looked at; a change of one is looked at too.
PICTURES: dict[str, str] = {
    "grain bag": "5f009dad90874b1a2ad32652399b3de510eecfa39313a6252b7b9eea2ae138ea",
    "long pasta bag": "55122661921ea3a764e9c0e1fd94906215bf153072293edaa3f5cb77f4192eec",
    "pasta bag": "261744902e95bfe86fc11e610aab8a318147b9548b9dad00310963c8e1e97cf6",
    "flour bag": "68883b0ce2f69a5dd7e6cd00f04d39e56901275c440907699ffbaa2d8c49ed24",
    "frozen bag": "c0ed54abf6d445b7c46142d38757cee28fbdad2ad5f2158ce5253072e847f7b2",
    "granola pouch": "dd8456cabf0d0e1bf5b54d9d948834a2ce8fa044ab9bade2a7d4a152967963af",
    "sweets bag": "3c92a9361a2573c682712f611e0f0e1372bc3b1cb67894695cdae0683e1c0e0e",
    "fish bag": "6a55b6c3ddff89e0a8cb13ade683eedbfed047405d6cb55fa4c2c78ec28aee67",
    "crisps bag": "771ebafebcecb5c544462e6966d5c8d07dd57d168f69e6d9e5ba454714720611",
}

#: The params a picture is pinned with: bare, a full record's, and a film's sweets.
FULL = {"brand": "Pantry Mill", "flavor": "Best Label", "pack": "140g", "tone": "#7a1f4a"}
FILM = {"flavor": "Long Name", "name": "A Name", "seal": "yes", "film": "yes", "pack": "1kg"}


@pytest.mark.parametrize("look", bag_looks.PACK_BOTTOMS)
def test_the_pictures_are_the_ones_that_were_looked_at(look):
    ptype = next(t for (t, _), rows in bag_looks.LOOKS.items() if look in {own for _, own in rows})
    digest = hashlib.sha256()
    kinds = bag_looks.KINDS[ptype]
    assert kinds
    for _, food in kinds:
        for params in ({}, FULL, FILM):
            digest.update(_drawn(look, food, **params).encode())
    assert digest.hexdigest() == PICTURES[look]


def test_every_look_has_a_drawing_and_a_smallest_scale():
    looks = {own for rows in bag_looks.LOOKS.values() for _, own in rows}
    assert looks == set(bag_looks.drawings()) == set(bag_looks.PACK_BOTTOMS)
    assert all(textured_looks.PACK_BOTTOMS[look] == bag_looks.PACK_BOTTOMS[look] for look in looks)


def _rec(**own: object) -> dict:
    flavors = [{"key": "flavor", "value": name} for name in ("Toffee", "Fizzy Cola")]
    chips = {"chips": "#111111,#222222"}
    return {
        "product_type": "Sweets",
        "title": "Pantry Mill Fair Sweets, 90g",
        "brand": "Pantry Mill",
        "product_id": "X",
        "drawing": {"shape": "bag", "label": "Sweets", "params": chips},
        "attributes": flavors,
    } | own


def test_a_sku_of_several_flavors_reads_its_own():
    got = bag_looks.params(_rec(), {"flavor": "Fizzy Cola", "pack_size": "150g"})
    mill = {"brand": "Pantry Mill"}
    cola = {"food": "cola", "flavor": "Fizzy Cola", "pack": "150g", "tone": "#222222"}
    assert got == cola | mill
    first = {"food": "toffee", "flavor": "Toffee", "pack": "90g"}
    assert bag_looks.params(_rec(), {}) == first | mill


def test_a_flavor_with_no_color_of_its_own_has_no_tone():
    rec = _rec(drawing={"shape": "bag", "label": "Sweets", "params": {"chips": "#111111"}})
    assert "tone" not in bag_looks.params(rec, {"flavor": "Toffee"})
    assert "tone" not in bag_looks.params(_rec(), {"flavor": "Unlisted"})


def test_a_product_with_no_label_carries_its_name():
    bare = bag_looks.params(_rec(drawing={"shape": "bag", "label": None}, attributes=[]), {})
    assert bare["name"] == "Fair Sweets"
    assert "flavor" not in bare
    assert "name" not in bag_looks.params(_rec(attributes=[], title="Sweets"), {})
    other = _rec(attributes=[], title="Sherbet Lemons")
    assert "flavor" not in bag_looks.params(other, {}), "a title is not a flavor"


def test_a_film_a_press_seal_and_a_weight_are_read_from_the_record():
    assert bag_looks.params(_rec(product_id="BRD-KFDRSS"), {})["film"] == "yes"
    assert bag_looks.params(_rec(description="In a resealable bag."), {})["seal"] == "yes"
    assert bag_looks.weight(_rec(), {"net_weight_g": "1500"}) == "1.5kg"
    assert bag_looks.weight(_rec(), {"net_weight_g": 1000}) == "1kg"
    assert bag_looks.weight(_rec(), {"net_weight_g": 999}) == "999g"
    assert bag_looks.weight(_rec(), {"size": "6 x 25g"}) == "25g"


def test_a_label_that_says_the_whole_food_is_not_given_it_twice():
    whole = _rec(drawing={"shape": "bag", "label": "Toffee Sweets"})
    assert "flavor" not in bag_looks.params(whole, {"flavor": "Toffee"})
    assert bag_looks.params(whole, {"flavor": "Fizzy Cola"})["flavor"] == "Fizzy Cola"


def test_a_film_bag_of_sweets_prints_its_name_or_else_its_label():
    assert ">Label<" in _drawn("sweets bag", "cola", film="yes")
    named = _drawn("sweets bag", "cola", film="yes", name="A Name")
    assert ">A Name<" in named
    assert ">Label<" not in named


#: A food's name -> the rows its label prints it in: a short one whole, a long one in even rows.
ROWS = {
    "Penne": ["Penne"],
    "Long Grain Rice": ["Long Grain Rice"],
    "Mixed Vegetables": ["Mixed Vegetables"],
    "Gluten Free Penne": ["Gluten Free", "Penne"],
    "Beer Battered Cod Fillets": ["Beer Battered", "Cod Fillets"],
    "Roller Milled Wholemeal Wheat Flour": ["Roller Milled", "Wholemeal Wheat Flour"],
}


@pytest.mark.parametrize("name", ROWS)
def test_a_name_breaks_into_even_rows_that_stay_inside_the_label(name):
    x, y, w, h = 98.0, 150.0, 204.0, 130.0
    label = kit_foodbag_parts.sticker(x, y, w, h, name, "", "#7a1f4a", "Pantry Mill", "1kg")
    text = r'<text x="([\d.]+)" y="([\d.]+)".*?font-size="([\d.]+)".*?>([^<]+)</text>'
    rows = [(float(a), float(b), float(c), t) for a, b, c, t in re.findall(text, "".join(label))]
    printed = [row for row in rows if row[3] != "1kg"]
    assert [row[3] for row in printed] == ROWS[name]
    above = y + 20  # the foot of the brand's mark on the label's rim
    for cx, base, size, words in printed:
        half = 0.62 * size * len(words) / 2  # kit._word's own measure of bold type
        assert x <= cx - half and cx + half <= x + w, f"{words!r} runs past the label's side"
        assert base - 0.72 * size >= above, f"{words!r} runs into what is above it"
        above = base
    assert above <= y + h - 24, "the name runs into the weight band"
