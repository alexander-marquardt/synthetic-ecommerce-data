# Lunch boxes, boxed groceries, socket sets and car organizers are drawn as they are sold (gen#1195)

Eleven product types were drawn as two plain cartons, `box` and `box_wide`. A lunch box, a bag of
coffee beans, a socket set and a felt organizer were one picture in four colors. Each product now has
a drawing of its own, lit from the left on a ground shadow, with the counts, flavors, weights and
colors its record states.

| Type | Drawn as | Fill before | Fill now |
| --- | --- | --- | --- |
| Battered Fish | a frozen carton with its two battered fillets on a dish | 52% | 90% |
| Biscuit | an open box of its own biscuit: jam and cream rounds, strawberry cream oblongs, raspberry shortbread squares, lavender fingers, lemon and ginger rounds; or a box of foil chocolate coins | 52% | 82% to 86% |
| Cake (`box`) | the carton of a mug cake mix, the risen cake in its mug on the front | 52% | 80% |
| Car Boot Organiser | a fabric box of three compartments; or a felt caddy for the glove box | 51% | 67% to 78% |
| Chocolate Box | squares of tablet in a gift box; a milk chocolate train on its track; a dark chocolate train with a truck of buttons | 52% | 86% to 96% |
| Coffee (`box`) | a gusseted bag of beans | 33% to 52% | 70% to 77% |
| Coffee (`box_wide`) | an open box of 30 pods | 56% | 86% |
| Cookies | a carton, with a stack of cookies in front | 52% | 76% |
| Laundry Detergent | a carton of powder and its scoop; a card sleeve of sheets; three sachets of descaler | 52% | 72% to 84% |
| Lunch Box | a clip box with its film's emblem on the lid; an open box of three compartments; a cooler with its ice pack | 52% | 83% to 92% |
| Socket Set | an open case with every socket, ratchet, extension bar and adaptor the record counts | 58% | 97% |
| Sugar | a carton with a heap of its own crystals on the front | 52% | 71% to 72% |

Every one of the 85 SKUs is textured now; 53 were flat before. The fill is measured on the plain
sheet with `picture_fill_1129.measure`, over every SKU of the built templates.

![Each product, before (top) and after (bottom)](../images/other-boxes-fill-1195.png)

## Which product gets which drawing

`boxed_looks.LOOKS` names the look by product type, shape and words of the title or the description,
and `textured_looks.look` asks it. A derived style keeps its template's description, so it keeps the
look. A product none of whose words is listed keeps the plain carton, because a picture of the wrong
biscuit is worse than a plain one. Tea, coffee pods, hampers and the other types of the two shapes
are not listed, and Cake in shape `cake` keeps the drawing of [gen#1559](textured-looks-1559.md).

- **Words.** A biscuit, cookie, chocolate, fish, cake or descaler pack prints its product's whole
  title without the brand, so no word that says what it is is lost. A decaf bag says "Decaf Beans".
- **Stated facts.** `boxed_looks.params` reads the origin, scent, weight, sugar type and washes. A
  bag has a valve and a carton a pour flap only where the record says so.
- **Counts.** The box of 30 pods draws and prints its own count, so `pack_copies` adds no outer box
  or tag. A socket set draws all its pieces and keeps its printed count.
- **Emblems.** A film's emblem is printed on the middle of the lid (`film_emblems.PLACES`).
- **Level.** The products stand on their base, so `orientation.level_because` never turns them.

The drawings are in `kit_boxed_bakes`, `kit_boxed_car`, `kit_boxed_chocolate`, `kit_boxed_drinks`,
`kit_boxed_laundry`, `kit_boxed_lunch` and `kit_boxed_sockets`; `kit_boxed_parts` holds what they
share.

`tests/test_other_boxes_fill_1195.py` holds every SKU to 50%, a highlight and a shadow, and checks
the looks, the counts, the words, the colors, the sheet's edge, the brand's logo and the pictures of
the other types of the shapes. `tests/test_other_boxes_kits_1195.py` holds the bytes of each drawing,
and `tests/test_other_boxes_looks_1195.py` what each record tells its drawing.
