"""The stock of product pictures: flat or textured, technical or realistic (gen#1516).

    uv run python scripts/picture_fill_1129.py --out .agent/stock --skus 500000
    gh issue list --state open --limit 1000 --json number > .agent/open.json
    uv run python scripts/picture_stock_1516.py --rows .agent/stock/rows.json \\
        --open-issues .agent/open.json --commit <sha> --out docs/picture-stock-1516.md

One row per category, a product type and the shape that draws it. It joins the fill sweep
(``picture_fill_1129.py``: kit, products, SKUs, fill, flat), the stored picture style
(``picture_styles.json``), the redraw groups (``redraw_order_1129.py``: the issue) and the demo's
recorded top 12 (``tests/data/seed_top12_1129.json``). The flat ``realistic`` rows come first,
most products first. It draws nothing and files nothing: docs/picture-styles.md.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import redraw_order_1129 as ro

from synthetic_ecommerce_data import picture_styles

#: The sections of the table, in order: (picture style, flat, heading).
SECTIONS = (
    ("realistic", True, "Flat and realistic: due a redraw"),
    ("realistic", False, "Textured and realistic"),
    ("technical", True, "Flat and technical: right as they are"),
    ("technical", False, "Textured and technical"),
)
TO_FILE = "to file"
#: How many flat ``realistic`` rows the page names as the first to redraw.
FIRST = 10


def demo_slots(types: list[dict], hits: dict) -> collections.Counter:
    """Top-12 slots per (type, shape) drawn today. The recording names the shape of its day, so
    slots of a shape since redrawn go to the type's shape with the most SKUs. Slots of a type the
    catalogue no longer holds are kept under their recorded name."""
    drawn = {(r["type"], r["shape"]) for r in types}
    main_shape = {r["type"]: r["shape"] for r in sorted(types, key=lambda r: r["skus"])}
    out: collections.Counter = collections.Counter()
    for (ptype, shape), n in ro.slots(hits).items():
        unit = (ptype, shape)
        out[unit if unit in drawn else (ptype, main_shape.get(ptype, shape))] += n
    return out


def redraw_issue(row: dict, open_issues: set[int]) -> str:
    """The open issue of the row's redraw group, else ``to file``."""
    try:
        issue = ro.group_of(row).issue
    except KeyError:  # a kit no redraw group holds (``NO_REDRAW``, or an industrial one)
        return TO_FILE
    return f"#{issue}" if issue in open_issues else TO_FILE


def stock(
    types: list[dict], styles: dict[str, picture_styles.Style], hits: dict, open_issues: set[int]
) -> list[dict]:
    """The sweep's rows with style, slots and issue, most products first. A type with no stored
    style raises ``KeyError``, so no category is left out."""
    filled = demo_slots(types, hits)
    rows = []
    for r in types:
        style = styles[r["type"]]
        due = r["flat"] and style.style == "realistic"
        rows.append(
            {
                **r,
                "style": style.style,
                "how": style.how,
                "slots": filled[(r["type"], r["shape"])],
                "issue": redraw_issue(r, open_issues) if due else "-",
            }
        )
    return sorted(rows, key=lambda r: (-r["products"], -r["skus"], r["type"], r["shape"]))


def counts(rows: list[dict]) -> dict[str, int]:
    """The four counts, and how many flat ``realistic`` rows the demo shows or no issue covers."""
    due = [r for r in rows if r["flat"] and r["style"] == "realistic"]
    return {
        "categories": len(rows),
        "types": len({r["type"] for r in rows}),
        "flat": sum(r["flat"] for r in rows),
        "textured": sum(not r["flat"] for r in rows),
        "technical": sum(r["style"] == "technical" for r in rows),
        "realistic": sum(r["style"] == "realistic" for r in rows),
        "due": len(due),
        "due_in_demo": sum(r["slots"] > 0 for r in due),
        "due_to_file": sum(r["issue"] == TO_FILE for r in due),
    }


def first_to_redraw(rows: list[dict]) -> list[dict]:
    """The flat ``realistic`` rows the demo shows most, then those with the most products."""
    due = [r for r in rows if r["flat"] and r["style"] == "realistic"]
    return sorted(due, key=lambda r: (-r["slots"], -r["products"], -r["skus"]))[:FIRST]


def _table(rows: list[dict]) -> list[str]:
    lines = [
        "| category | kit: shape | products | SKUs | picture style | pictures | fill "
        "| top-12 slots | redraw issue |",
        "|" + "---|" * 9,
    ]
    for r in rows:
        shown = f"**{r['slots']}**" if r["slots"] else "0"
        lines.append(
            f"| {r['type']} | `{r['kit']}`: {r['shape']} | {r['products']:,} | {r['skus']:,} "
            f"| {r['style']} ({r['how']}) | {'flat' if r['flat'] else 'textured'} "
            f"| {r['area']:.0%} | {shown} | {r['issue']} |"
        )
    return lines


def page(rows: list[dict], commit: str) -> str:
    c = counts(rows)
    lines = [
        "# The stock of product pictures (gen#1516)",
        "",
        f"Made by `scripts/picture_stock_1516.py` from the drawings of main at `{commit}`. It is a",
        "record of that commit: make it again, never edit it by hand. How to read `technical`,",
        "`realistic`, flat and textured: [picture-styles.md](picture-styles.md).",
        "",
        "A category is a product type and the shape that draws it. Fill is the share of the",
        "product area the picture paints. Top-12 slots, in bold when there are any, are what the",
        "demo's 60 seed queries showed when recorded on 2026-11-23. A redraw issue is given for",
        f"flat `realistic` rows only; `{TO_FILE}` means no open issue covers the row.",
        "",
        "| count | categories |",
        "|---|---|",
        f"| all ({c['types']:,} product types) | {c['categories']:,} |",
        f"| flat | {c['flat']:,} |",
        f"| textured | {c['textured']:,} |",
        f"| `technical` | {c['technical']:,} |",
        f"| `realistic` | {c['realistic']:,} |",
        f"| flat and `realistic` | {c['due']:,} |",
        f"| of those, shown by the demo's seed queries | {c['due_in_demo']:,} |",
        f"| of those, with no open redraw issue | {c['due_to_file']:,} |",
    ]
    first = first_to_redraw(rows)
    if first:
        lines += ["", "## The ten to redraw first", ""]
        lines += [
            "The flat `realistic` rows with the most top-12 slots, then the most products.",
            "",
        ]
        lines += [
            f"{i}. {r['type']} (`{r['kit']}`: {r['shape']}): {r['slots']} slots, "
            f"{r['products']:,} products, {r['issue']}"
            for i, r in enumerate(first, 1)
        ]
    for style, flat, heading in SECTIONS:
        part = [r for r in rows if r["style"] == style and r["flat"] == flat]
        if part:
            lines += ["", f"## {heading}", "", *_table(part)]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--rows", type=Path, required=True, help="the sweep's rows.json")
    parser.add_argument(
        "--open-issues", type=Path, required=True, help="gh issue list --state open --json number"
    )
    parser.add_argument("--commit", required=True, help="the commit of main the sweep drew")
    parser.add_argument("--hits", type=Path, default=ro.HITS, help="the recorded top 12")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    types = json.loads(args.rows.read_text(encoding="utf-8"))["types"]
    hits = json.loads(args.hits.read_text(encoding="utf-8"))
    open_issues = {i["number"] for i in json.loads(args.open_issues.read_text(encoding="utf-8"))}
    rows = stock(types, picture_styles.stored(), hits, open_issues)
    args.out.write_text(page(rows, args.commit), encoding="utf-8")
    print(json.dumps(counts(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
