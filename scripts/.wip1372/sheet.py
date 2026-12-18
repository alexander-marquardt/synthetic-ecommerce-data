"""Scratch: one PNG of the given SVGs in a grid (nested SVGs, rsvg-convert), captioned."""
import re, subprocess, sys
from pathlib import Path
out, files = sys.argv[1], sys.argv[2:]
cols, size = 4, 300
rows = (len(files) + cols - 1) // cols
parts = []
for i, f in enumerate(files):
    s = Path(f).read_text()
    s = re.sub(r"<\?xml[^>]*>", "", s)
    s = re.sub(r'id="([^"]+)"', rf'id="c{i}\1"', s)
    s = re.sub(r'url\(#([^)]+)\)', rf'url(#c{i}\1)', s)
    s = re.sub(r'href="#([^"]+)"', rf'href="#c{i}\1"', s)
    x, y = (i % cols) * size, (i // cols) * (size + 20)
    s = re.sub(r"<svg\b[^>]*>", f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 400 400">', s, count=1)
    parts.append(s)
    parts.append(f'<rect x="{x + size * 0.07}" y="{y + size * 0.07}" width="{size * 0.86}" height="{size * 334 / 400}" fill="none" stroke="#f0f" stroke-width="1"/>')
    parts.append(f'<text x="{x + 4}" y="{y + size + 14}" font-size="11" font-family="sans-serif">{Path(f).stem}</text>')
doc = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{cols * size}" height="{rows * (size + 20)}"><rect width="100%" height="100%" fill="#fff"/>{"".join(parts)}</svg>'
Path(out).with_suffix(".svg").write_text(doc)
subprocess.run(["rsvg-convert", "-o", out, str(Path(out).with_suffix(".svg"))], check=True)
