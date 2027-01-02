"""Beer. Every list names barley malt, the source of its gluten."""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

HEAD = {
    ("BLG", "Premium Lager"): "water, barley malt, maize, hops, hop extract, yeast",
    ("BLG", "Helles Lager"): "water, pilsner malt, caramalt, hop pellets, hop extract, yeast",
    ("BLG", "Pilsner"): "water, pilsner malt (barley), saaz hops, malted barley, hop extract, yeast",
    ("BLG", "Golden Table Beer"): "water, barley malt, caramalt, english hops, hop extract, yeast",
    ("BLG", "Export Lager"): "water, barley malt, rice, hops, hop extract, yeast",
    ("BPA", "Session Pale Ale"): "water, pale malt (barley), crystal malt, citra hops, hop extract, yeast",
    ("BPA", "American Pale Ale"): "water, pale malt (barley), crystal malt, cascade hops, centennial hops, yeast",
    ("BPA", "Hazy Pale Ale"): "water, pale malt (barley), oats, wheat malt, mosaic hops, yeast",
    ("BPA", "Hazy Wheat Beer"): "water, wheat malt, barley malt, coriander seed, orange peel, hops, yeast",
    ("BSO", "Tropical Pineapple Sour Beer"): "water, barley malt, wheat malt, pineapple juice ({3-6}%), passion fruit juice, lactic acid, hops, yeast",
    ("BSO", "Raspberry Sour Beer"): "water, barley malt, wheat malt, raspberry puree ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Passion Fruit Sour Beer"): "water, barley malt, wheat malt, passion fruit juice ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Salted Gose Sour Beer"): "water, wheat malt, barley malt, sea salt, coriander seed, lactic acid, hops, yeast",
    ("BFR", "Raspberry Fruit Beer"): "water, barley malt, raspberry juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Cherry Fruit Beer"): "water, barley malt, cherry juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Blood Orange Fruit Beer"): "water, barley malt, blood orange juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Peach Fruit Beer"): "water, barley malt, peach puree ({8-12}%), sugar, hops, yeast",
    ("BAF", "Alcohol Free Lager"): "water, barley malt, maize, hops, hop extract, yeast",
    ("BAF", "Alcohol Free Pale Ale"): "water, pale malt (barley), crystal malt, citra hops, hop extract, yeast",
    ("BAF", "Low Alcohol Pilsner"): "water, pilsner malt (barley), saaz hops, malted barley, hop extract, yeast",
    ("BAF", "Alcohol Free Wheat Beer"): "water, wheat malt, barley malt, coriander seed, hops, yeast",
    ("BSO", "Blackcurrant Sour Beer"): "water, barley malt, wheat malt, blackcurrant juice ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Mango Sour Beer"): "water, barley malt, wheat malt, mango puree ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Cherry Sour Beer"): "water, barley malt, wheat malt, cherry juice ({4-8}%), lactic acid, hops, yeast",
    ("BSO", "Lemon & Lime Sour Beer"): "water, barley malt, wheat malt, lemon juice ({3-6}%), lime juice, lactic acid, hops, yeast",
    ("BFR", "Strawberry Fruit Beer"): "water, barley malt, strawberry juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Apricot Fruit Beer"): "water, barley malt, apricot puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Blackcurrant Fruit Beer"): "water, barley malt, blackcurrant juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Elderflower Fruit Beer"): "water, barley malt, elderflower cordial ({8-12}%), sugar, hops, yeast",
    ("BAF", "Alcohol Free Amber Ale"): "water, pale malt (barley), crystal malt, caramalt, fuggle hops, yeast",
    ("BAF", "Alcohol Free Stout"): "water, pale malt (barley), roasted barley, chocolate malt, hops, yeast",
    ("BAF", "Low Alcohol Golden Ale"): "water, pale malt (barley), crystal malt, goldings hops, hop extract, yeast",
    ("BAF", "Alcohol Free Citrus Lager"): "water, barley malt, maize, lemon juice, hops, hop extract, yeast",
    ("BFR", "Pineapple Fruit Beer"): "water, barley malt, pineapple juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Plum Fruit Beer"): "water, barley malt, plum puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Pear Fruit Beer"): "water, barley malt, pear juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Mango Fruit Beer"): "water, barley malt, mango puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Gooseberry Fruit Beer"): "water, barley malt, gooseberry puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Lychee Fruit Beer"): "water, barley malt, lychee juice ({8-12}%), sugar, hops, yeast",
    ("BFR", "Damson Fruit Beer"): "water, barley malt, damson puree ({8-12}%), sugar, hops, yeast",
    ("BFR", "Rhubarb Fruit Beer"): "water, barley malt, rhubarb juice ({8-12}%), sugar, hops, yeast",
    ("BAF", "Alcohol Free Session IPA"): "water, pale malt (barley), crystal malt, citra hops, mosaic hops, yeast",
    ("BAF", "Alcohol Free Dark Lager"): "water, barley malt, roasted barley, munich malt, hops, yeast",
    ("BAF", "Low Alcohol Amber Lager"): "water, barley malt, caramalt, maize, hops, yeast",
    ("BAF", "Alcohol Free Hazy Pale Ale"): "water, pale malt (barley), oats, wheat malt, mosaic hops, yeast",
    ("BAF", "Alcohol Free Blonde Ale"): "water, pale malt (barley), wheat malt, goldings hops, hop extract, yeast",
    ("BAF", "Low Alcohol Pale Lager"): "water, pilsner malt (barley), maize, hops, hop extract, yeast",
    ("BAF", "Alcohol Free Porter"): "water, pale malt (barley), brown malt, chocolate malt, hops, yeast",
    ("BAF", "Alcohol Free Lime Lager"): "water, barley malt, maize, lime juice, hops, hop extract, yeast",
}  # fmt: skip

BASE_ROWS = """
barley: barley malt; brown malt; chocolate malt; munich malt; caramalt; crystal malt; pale malt (barley); pilsner malt; pilsner malt (barley); roasted barley
apricots: apricot puree
blackcurrants: blackcurrant juice
cherries: cherry juice
gooseberries: gooseberry puree
lychees: lychee juice
pears: pear juice
plums: plum puree; damson puree
strawberries: strawberry juice
rhubarb: rhubarb juice
elderflower: elderflower cordial
hops: cascade hop; centennial hop; citra hop; fuggle hop; goldings hop; hop extract; hop pellet; mosaic hop; saaz hop
lactic acid: lactic acid
"""
