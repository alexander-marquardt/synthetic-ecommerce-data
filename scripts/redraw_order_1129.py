"""The redraw order of the product pictures, from the fill sweep and the demo's top 12 (gen#1129).

    uv run python scripts/picture_fill_1129.py --out .agent/fill-1129
    uv run python scripts/redraw_order_1129.py --rows .agent/fill-1129/rows.json

A product type is in the order when it is in scope and its picture fills less than gen#1111's
floor (``FLOOR``, half the product area). A type drawn to scale is out of scope and never in it,
nor is one whose stored picture style is ``technical`` (gen#1516).
The groups come in three tiers: the redraws the maintainer named, with their own issues
(``NAMED``); the retail groups, by the slots their types fill in the top 12 of the R&I demo's seed
queries (``tests/data/seed_top12_1129.json``), then by worst median area; and the realistic
industrial groups, in the same way. Each family of kits has its own file in
``scripts/redraw_groups_1129/``, which this script finds by itself. It changes no drawing:
docs/retail-prototype/picture-fill-1129.md.
"""

from __future__ import annotations

import argparse
import collections
import json
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

from synthetic_ecommerce_data import picture_styles

HITS = Path(__file__).resolve().parents[1] / "tests" / "data" / "seed_top12_1129.json"
#: One file per family of kits, found by glob, so two pull requests edit no common line (gen#1658).
FAMILIES = Path(__file__).resolve().parent / "redraw_groups_1129"
#: gen#1111's fill test: a picture under this share of the product area needs a redraw.
FLOOR = 0.50
NAMED_TIER, RETAIL_TIER, INDUSTRIAL_TIER = 1, 2, 3


@dataclass(frozen=True)
class Group:
    """The kits one redraw issue covers. A kit may be ``kit:shape`` (one shape of a kit that
    holds several kinds), which wins over the group of the whole kit; ``types`` claims a product
    type wherever it is drawn."""

    title: str
    kits: tuple[str, ...]
    issue: int = 0  # 0: not filed yet
    tier: int = RETAIL_TIER
    types: tuple[str, ...] = ()


#: The keys of a family's file. ``title`` opens the group of ``issue``, with its ``tier`` (retail
#: when left out), its ``types`` and its ``place`` in the table; a file with no ``title`` adds its
#: ``kits`` to the group of ``issue``. ``no_redraw`` gives a kit or ``kit:shape`` its reason.
KEYS = frozenset({"issue", "title", "tier", "place", "kits", "types", "no_redraw"})
ADDING = frozenset({"issue", "kits", "no_redraw"})


def _once(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """A JSON object that says no key twice (``json`` keeps the last one and says nothing)."""
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError(f"a key is there twice: {sorted(k for k, _ in pairs)}")
    return out


def load(folder: Path) -> tuple[tuple[Group, ...], tuple[Group, ...], dict[str, str]]:
    """``NAMED``, ``GROUPS`` and ``NO_REDRAW`` from every ``*.json`` of ``folder``. A kit that two
    lines claim, an unknown key and an issue that no file titles raise, and say where."""
    heads: dict[int, dict] = {}
    kits: dict[int, list[str]] = collections.defaultdict(list)
    no_redraw: dict[str, str] = {}
    claimed: dict[str, str] = {}
    for path in sorted(folder.glob("*.json")):
        family: dict = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_once)
        if unknown := family.keys() - (KEYS if "title" in family else ADDING):
            raise ValueError(f"{path.name}: unknown keys {sorted(unknown)}")
        reasons = family.get("no_redraw", {})
        for k in (*family.get("kits", ()), *reasons):
            if k in claimed:
                raise ValueError(f"{path.name}: {k} is in {claimed[k]} already")
            claimed[k] = path.name
        no_redraw |= reasons
        if "title" in family:
            if family["issue"] in heads:
                raise ValueError(f"{path.name}: another file titles issue {family['issue']}")
            heads[family["issue"]] = family
        if "kits" in family:
            kits[family["issue"]] += family["kits"]
    if untitled := kits.keys() - heads.keys():
        raise ValueError(f"no file in {folder.name} titles the issues {sorted(untitled)}")
    groups = [
        Group(h["title"], tuple(kits[n]), n, h.get("tier", RETAIL_TIER), tuple(h.get("types", ())))
        for n, h in sorted(heads.items(), key=lambda item: (item[1]["place"], item[0]))
    ]
    named = tuple(g for g in groups if g.tier == NAMED_TIER)
    return named, tuple(g for g in groups if g.tier != NAMED_TIER), no_redraw


#: ``NAMED``: the redraws the maintainer named (2026-11-21), in the order the issue lists them.
#: ``GROUPS``: one redraw issue each. ``kit_bags`` (gen#1187), ``kit_sewing_tools`` (gen#1184),
#: ``kit_household_appliances`` (gen#1177), ``kit_flowers`` (gen#1170) and ``kit_pliers`` (gen#1233)
#: are named ahead of the open pull requests that add them, so those PRs stay green. Issues 1546 to
#: 1550 are the texture redraws of gen#1516: flat ``realistic`` shapes that fill half the area
#: already.
#: ``NO_REDRAW``: the retail shapes no fill redraw covers (a whole kit, or ``kit:shape``): they
#: fill half the product area already, no catalogue template draws them, or gen#1372 redrew their
#: kit. A group may still hold single shapes of such a kit.
#: tests/test_redraw_order_1129.py refuses a shape that is in no group and not here.
NAMED, GROUPS, NO_REDRAW = load(FAMILIES)


def ungrouped(shapes: dict[str, str]) -> list[str]:
    """The shapes (name to kit) that no group and no ``NO_REDRAW`` line holds, as ``kit:shape``."""
    held = {k for g in (*NAMED, *GROUPS) for k in g.kits} | NO_REDRAW.keys()
    return sorted(f"{k}:{s}" for s, k in shapes.items() if not {k, f"{k}:{s}"} & held)


def group_of(
    row: dict, named: tuple[Group, ...] = NAMED, groups: tuple[Group, ...] = GROUPS
) -> Group:
    """The one group a type row belongs to; a row of no group raises, so no picture is dropped."""
    every = (*named, *groups)
    for g in every:
        if row["type"] in g.types:
            return g
    for held in (f"{row['kit']}:{row['shape']}", row["kit"]):
        for g in every:
            if held in g.kits:
                return g
    raise KeyError(f"no redraw group holds {row['kit']} {row['type']} ({row['shape']})")


def redraws(types: list[dict]) -> list[dict]:
    """The rows that need a redraw: in scope, under the fill floor, and not ``technical``."""
    styles = picture_styles.stored()
    technical = {t for t, s in styles.items() if s.style == "technical"}
    return [r for r in types if r["in_scope"] and r["area"] < FLOOR and r["type"] not in technical]


def slots(hits: dict) -> collections.Counter:
    """Top-12 slots per (product type, shape) over every seed query."""
    out: collections.Counter = collections.Counter()
    for rows in hits["queries"].values():
        for _domain, ptype, shape, n in rows:
            out[(ptype, shape)] += n
    return out


def order(
    types: list[dict],
    hits: dict,
    named: tuple[Group, ...] = NAMED,
    groups: tuple[Group, ...] = GROUPS,
) -> list[dict]:
    """One row per group with a type to redraw (and every named one), in redraw order."""
    filled = slots(hits)
    members: dict[Group, list[dict]] = collections.defaultdict(list)
    for r in redraws(types):
        members[group_of(r, named, groups)].append(r)
    rows = []
    for i, g in enumerate((*named, *groups)):
        rs = members.get(g, [])
        if not rs and g.tier != NAMED_TIER:
            continue
        rows.append(
            {
                "group": g,
                "types": rs,
                "slots": sum(filled[(r["type"], r["shape"])] for r in rs),
                "skus": sum(r["skus"] for r in rs),
                "area": statistics.median(r["area"] for r in rs) if rs else None,
                "named": i if g.tier == NAMED_TIER else 0,
            }
        )
    return sorted(
        rows,
        key=lambda r: (
            (r["group"].tier, r["named"])
            if r["group"].tier == NAMED_TIER
            else (r["group"].tier, -r["slots"], r["area"], r["group"].title)
        ),
    )


def _rounded(skus: int) -> int:
    """To the hundred from 1,000 up: an exact count in the doc can equal a figure the build
    measures, which tests/test_measured_figures.py refuses; it never reads a round one."""
    return round(skus, -2) if skus >= 1000 else skus


def order_table(rows: list[dict]) -> str:
    lines = [
        "| # | redraw | issue | kits | types under 50% | SKUs | median area % | top-12 slots |",
        "|" + "---|" * 8,
    ]
    for i, r in enumerate(rows, 1):
        g = r["group"]
        issue = f"gen#{g.issue}" if g.issue else "to file"
        area = "-" if r["area"] is None else f"{r['area']:.0%}"
        kits = ", ".join(f"`{k}`" for k in sorted({t["kit"] for t in r["types"]}) or g.kits)
        lines.append(
            f"| {i} | {g.title} | {issue} | {kits} | {len(r['types'])} | {_rounded(r['skus']):,} "
            f"| {area} | {r['slots']} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--rows", type=Path, required=True, help="the sweep's rows.json")
    parser.add_argument("--hits", type=Path, default=HITS, help="the recorded top 12")
    args = parser.parse_args(argv)
    types = json.loads(args.rows.read_text(encoding="utf-8"))["types"]
    hits = json.loads(args.hits.read_text(encoding="utf-8"))
    sys.stdout.write(order_table(order(types, hits)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
