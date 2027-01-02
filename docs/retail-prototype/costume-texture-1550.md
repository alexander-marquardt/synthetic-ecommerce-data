# Costumes, masks, headbands and mustaches in their own materials (gen#1550)

**In short:** costumes, masks, novelty headbands and fake mustaches are lit and drawn in the material each states.

Before gen#1550 these pictures were flat line drawings, while the fruit, the chocolate and the
colas beside them were lit and textured. The shapes, their params and what each theme or style
draws are as they were ([costumes-1450](costumes-1450.md)). Now each has a highlight, a shadow and
the material its row states (`kit_costumes.STUFF`):

| Material | Drawn as | Themes and styles |
|---|---|---|
| Polyester | a diagonal rib, folds | witch, skeleton, ghost, pirate, knight, superhero, astronaut |
| Satin | close threads, folds, a gleam on the wide faces | vampire, wizard, princess, satin cape, Venetian mask, devil horns |
| Felt | pressed fibers lying every way | pumpkin, bee, cat mask, cat ears, unicorn |
| Fleece | curls | dinosaur |
| Velvet | a short pile, deep folds | hooded cape |
| Faux fur | hairs on the face and standing off the edge | bunny ears, reindeer antlers |
| Paper pulp | specks and short fibers | blank face mask |
| Foam | open cells, the fur carved in locks | wolf mask |
| Plastic | smooth, with a gleam | skull mask, robot mask, alien boppers |
| Synthetic hair | strand by strand, in four shades of the color | every mustache |

A knight's sleeves are linked mail and the helmet is steel; a crown, a buckle and a trim are gold.

- **The light is shared.** `costume_light.py` holds the gradients, the material tiles, the folds,
  the hairs and the cast shadows. Each is white and black over the SKU's own paint, so the color
  stays the one the SKU names.
- **A drawing goes through `with_defs`**, which puts the gradients and tiles it uses in front of
  it, each once. A new material is one more entry in `costume_light.DEFS`.
- **No other shape changed.** Of the kit's 643 shapes, only these four draw differently.

`tests/test_retail_costumes_1450.py` holds every product of the three types to a highlight, a
shadow and at least half of the product area at every pack it sells, in the SKU's color, and each
theme and style to the material of its row. It also holds the details that change color to show
on the SKU's: a witch's laces, a skeleton's bones, a vampire's lining, a cape's star, a cat's
whiskers and a Venetian mask's gem. The sweep (`scripts/picture_fill_1129.py`) reads all
four shapes as textured.

Drill bit sets, cable ties and fridge magnets, the last slice of gen#1550, are still flat.

Nine products before (main at `3d4fb696`) and after:

![Three costumes, two masks, two headbands and two mustaches, before and after](../images/costume-texture-1550.png)
