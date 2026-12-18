"""Scratch: one plain-sheet SVG per form of each slice-1 shape, with its cover, into <dir>."""
import sys, json
from pathlib import Path
sys.path.insert(0, "scripts")
import picture_fill_1129 as pf
from synthetic_ecommerce_data.domains.retail import image_release, scale
TYPES = {"bar_stool": "Bar Stool", "office_chair": "Office Chair", "tv_stand": "TV Unit",
         "shoe_storage": "Shoe Storage", "wall_shelf": "Wall Shelf", "storage_cabinet": "Storage Cabinet"}
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
want = sys.argv[2:] or list(TYPES)
covers = {}
for rec in scale.templates():
    s = rec["drawing"]["shape"]
    if s not in want or rec["product_type"] != TYPES[s]:
        continue
    p = rec["drawing"].get("params") or {}
    name = s + "-" + "-".join(p[k] for k in sorted(p))
    if name in covers:
        continue
    svg = image_release.render(rec, rec["skus"][0], styled=False)
    (out / f"{name}.svg").write_bytes(svg)
    g = pf.measure(svg, pf.TURN_AREA)
    covers[name] = [round(g.cover, 3), g.highlight, g.shadow, g.flat]
(out / "covers.json").write_text(json.dumps(covers, indent=0))
for k in sorted(covers, key=lambda k: covers[k][0]):
    print(k, covers[k])
