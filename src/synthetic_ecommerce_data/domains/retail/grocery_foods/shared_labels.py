"""The label values that the lists of two or more modules write (salt, sugar, wheat flour ...).

Closed: a new label value goes in the module of the food that writes it, where its base may be
stated again (``wheat: naan bread``), so two features edit no common line (#1574).
``scripts/check_no_registry_append.py`` refuses a row added here.
"""

# ruff: noqa: E501 -- one flavor per line reads better than wrapped (data only).

from __future__ import annotations

BASE_ROWS = """
almonds: almond; roasted almond; ground almond
cashews: cashew nut
hazelnuts: hazelnut
peanuts: peanut; peanut paste; roasted peanut
walnuts: walnut
coconut: coconut chip; coconut extract; coconut milk; coconut oil; desiccated coconut
oranges: orange peel; candied orange peel; orange flavoring; orange juice; orange juice from concentrate; orange oil; seville orange; blood orange juice; orange zest
lemons: lemon juice; lemon juice from concentrate; lemon oil; lemon peel; lemon zest; natural lemon flavoring
limes: lime juice
honey: honey; honeycomb piece
maple syrup: maple syrup
cocoa: cocoa butter; cocoa mass; cocoa powder
chocolate: chocolate chip; dark chocolate chip; milk chocolate; milk chocolate chip; dark chocolate
milk: milk; whole milk; condensed skimmed milk; skimmed milk powder; whole milk powder; pasteurised semi-skimmed cows' milk
cream: cream; double cream; cream powder; sour cream powder
cheese: cheese; cheddar cheese; cheese powder; edam cheese; emmental cheese; mozzarella cheese
butter: butter
whey: whey powder
yoghurt: yoghurt; live yoghurt culture
eggs: egg; egg yolk; pasteurised egg
wheat: wheat bran; wheat flour; wheat malt; wholegrain wheat; wholemeal wheat flour; durum wheat semolina
barley: barley malt extract; malted barley; malted barley flour
beer: beer (water, barley malt)
oats: oat; oat bran; oat flour; rolled oat; wholegrain oat
rice: rice; rice flour
maize: maize; maize starch; modified maize starch
sweetcorn: sweetcorn
rye: rye flour
soya: soya flour; hulled soya bean; emulsifier (soya lecithin); soya protein
sunflower: emulsifier (sunflower lecithin)
sunflower seeds: sunflower seed
tomatoes: tomato; tomatoe; tomato juice; tomato puree
potatoes: potatoe; potato starch; potato
sweet potatoes: sweet potato
peppers: red pepper; jalapeno pepper
black pepper: black pepper
paprika: smoked paprika; paprika
chillies: chilli; chilli extract; chilli powder; red chilli
sugar: sugar; icing sugar; caramelised sugar; brown sugar
glucose: dextrose; glucose syrup
syrup: golden syrup
tapioca: tapioca starch
caramel: caramel piece; color (caramel); color (caramel e150d)
apples: apple juice; apple juice concentrate; apple juice from concentrate; apple puree; dried apple; apple; pressed apple
apricots: apricot
bananas: banana puree; dried banana
cranberries: cranberry; dried cranberry
cherries: glace cherry; cherry juice from concentrate
dates: date
grapes: concentrated grape juice
mangoes: mango; mango puree; dried mango
passion fruit: passion fruit juice
peaches: peach puree
pineapples: pineapple; pineapple juice; pineapple juice from concentrate; pineapple puree; dried pineapple
papayas: dried papaya
raspberries: raspberry; raspberry juice; raspberry puree; freeze-dried raspberry; raspberry jam
strawberries: strawberry; strawberry jam; strawberry puree; dried strawberry; freeze-dried strawberry
raisins: raisin
vine fruit: vine fruit
fruit juice: fruit juice from concentrate
cornflower: cornflower petal
jasmine: jasmine petal
carrots: carrot
chickpeas: chickpea; chickpea flour
courgettes: courgette
peas: pea protein
green beans: green bean
haricot beans: haricot bean
kidney beans: kidney bean
onions: onion; onion powder; caramelised onion
shallots: shallot
pumpkin seeds: pumpkin seed
poppy seeds: poppy seed
linseed: linseed
curry paste: green curry paste
mustard: mustard powder
herbs: herbs (parsley, thyme)
basil: basil
chives: chive
cinnamon: cinnamon
coriander: coriander; coriander seed; ground coriander
cumin: cumin
garlic: garlic
ginger: ginger; ginger extract; ginger root; ground ginger
nutmeg: nutmeg
oregano: oregano
parsley: parsley
turmeric: turmeric
spice: spice; spice extract
mint: mint; mint extract
peppermint: peppermint leave; peppermint oil
vanilla: vanilla extract
bergamot: bergamot flavoring
rooibos: rooibo
lemongrass: lemongrass
sarsaparilla: sarsaparilla extract
beef: beef
chicken: chicken breast; cooked chicken breast
pork: pork; pork belly
cod: cod
haddock: haddock
salmon: salmon
coffee: coffee extract; decaffeinated arabica coffee; freeze-dried arabica coffee
black tea: black tea (assam); black tea (ceylon); black tea (kenya); black tea
green tea: green tea (gunpowder); green tea (sencha); green tea
hops: english hop; hop
water: water; spring water; carbonated water; carbonated mineral water; carbonated spring water
salt: salt; sea salt
yeast: yeast; yeast extract
suet: vegetable suet
vinegar: cider vinegar; spirit vinegar; white wine vinegar; white wine vinegar powder; malt vinegar; vinegar
smoke: oak smoke; smoke flavoring
natural flavoring: natural flavoring
palm oil: palm oil
olive oil: olive oil
rapeseed oil: rapeseed oil
sunflower oil: sunflower oil
vegetable oil: vegetable oil
citric acid: acidity regulator (citric acid); citric acid
dipotassium phosphate: acidity regulator (dipotassium phosphate)
sodium citrate: acidity regulator (sodium citrate)
sodium diacetate: acidity regulator (sodium diacetate)
ascorbic acid: antioxidant (ascorbic acid); ascorbic acid
rosemary: antioxidant (rosemary extract); rosemary
anthocyanins: color (anthocyanins)
carotenes: color (carotenes)
pectin: gelling agent (pectin)
gellan gum: stabiliser (gellan gum)
sodium nitrite: preservative (sodium nitrite)
sodium bicarbonate: raising agent (sodium bicarbonate); sodium bicarbonate
diphosphates: raising agents (diphosphates, sodium carbonates)
malic acid: malic acid
phosphoric acid: phosphoric acid
vitamins: vitamins (b12, d2); vitamins (niacin, b6, folic acid)
vitamin a: vitamin a
vitamin c: vitamin c
vitamin d: vitamin d; vitamin d3
niacin: niacin
sultanas: sultana
riboflavin: riboflavin
thiamin: thiamin
iron: iron
magnesium: magnesium
calcium: calcium; calcium carbonate
caffeine: caffeine
sucralose: sweeteners (sucralose, acesulfame k)
leeks: leek
beetroot: beetroot
cucumbers: cucumber
lettuce: lettuce
mayonnaise: mayonnaise (rapeseed oil, water, egg yolk, white wine vinegar)
mushrooms: mushroom
spinach: spinach
pepper: white pepper
"""
