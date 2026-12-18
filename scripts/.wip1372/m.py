"""Scratch: per shape, min cover of every SKU and the worst params."""
import sys, collections, time
from pathlib import Path
sys.path.insert(0, "scripts")
import picture_fill_1129 as pf
from synthetic_ecommerce_data.domains.retail import image_release, scale
TYPES = {"bar_stool": "Bar Stool", "office_chair": "Office Chair", "tv_stand": "TV Unit",
         "shoe_storage": "Shoe Storage", "wall_shelf": "Wall Shelf", "storage_cabinet": "Storage Cabinet"}
want = sys.argv[1:] or list(TYPES)
out = Path(".agent/svg"); out.mkdir(exist_ok=True)
for shape in want:
    t = time.time(); worst = {}; n = 0; bad = 0
    for rec in scale.templates():
        if rec["drawing"]["shape"] != shape or rec["product_type"] != TYPES[shape]:
            continue
        key = repr(sorted((rec["drawing"].get("params") or {}).items()))
        for sku in rec["skus"]:
            svg = image_release.render(rec, sku, styled=False)
            g = pf.measure(svg, pf.TURN_AREA); n += 1
            ok = g.cover >= 0.5 and g.highlight and g.shadow and not g.flat
            bad += not ok
            if key not in worst or g.cover < worst[key][0]:
                worst[key] = (g.cover, g.highlight, g.shadow, g.flat, sku["sku"])
                (out / f"{shape}-{len(worst)}.svg").write_bytes(svg) if key not in worst else None
    vals = sorted(worst.items(), key=lambda kv: kv[1][0])
    print(f"{shape}: {n} SKUs, {bad} short, {len(worst)} forms, min {vals[0][1][0]:.3f} max {vals[-1][1][0]:.3f} ({time.time()-t:.0f}s)")
    for k, v in vals[:4]:
        print("   ", f"{v[0]:.3f} hl={v[1]} sh={v[2]} flat={v[3]}", k)
