"""What a retail golden slice test prints when it fails (gen#1394).

A golden slice pins the ids, titles and prices of a type's first styles. The usual cause of a move
is another type: a template whose text uses a lead word of ``line_grammar`` takes that word from
the deal, so styles of other types get other range words. :func:`check_golden` therefore prints
each changed row's old and new title and the deal words the texts have now and the golden build's
did not.

The golden build's deal words are the committed :data:`RECORD`. After a change that adds or removes
one, check the golden slices, then rewrite the record::

    uv run python tests/retail_golden.py
"""

from __future__ import annotations

import json
from pathlib import Path

from synthetic_ecommerce_data.domains.retail import line_grammar, scale

#: The deal words of the build the committed golden slices came from, one per line.
RECORD = Path(__file__).parent / "data" / "retail_golden_deal_words.txt"
#: The fields of a slice that is written as tuples.
FIELDS = ("product_id", "title", "sku_count", "price")
#: The longest value of a field other than the title that the report prints.
VALUE_CAP = 200


def deal_words() -> frozenset[str]:
    """The lead words the templates' texts use, so that no brand is dealt them.

    A food family's words are left out: its deal does not read the texts (``Deal``)."""
    leads = {
        w.lower()
        for fam in line_grammar._NUMBERED.values()
        if not fam.bare
        for w in (*fam.leads, *fam.grocery_leads)
    }
    return line_grammar.text_words(scale.templates()) & leads


def recorded() -> frozenset[str]:
    return frozenset(RECORD.read_text(encoding="utf-8").split())


def _by_id(rows: list | str) -> dict[str, dict]:
    if isinstance(rows, str):
        rows = [json.loads(line) for line in rows.splitlines()]
    docs = [r if isinstance(r, dict) else dict(zip(FIELDS, r, strict=True)) for r in rows]
    return {d["product_id"]: d for d in docs}


def _value(value: object) -> str:
    text = repr(value)
    return text if len(text) <= VALUE_CAP else f"{text[:VALUE_CAP]}..."


def report(got: list | str, golden: list | str) -> str:
    """Each row that differs, its titles in full, then the deal words added since."""
    new, old = _by_id(got), _by_id(golden)
    rows = []
    for pid, was in old.items():
        if pid not in new:
            rows.append(f'{pid}: only in the golden slice: "{was["title"]}"')
            continue
        now = new[pid]
        if now["title"] != was["title"]:
            rows.append(f'{pid}: "{was["title"]}" -> "{now["title"]}"')
        rows += [
            f"{pid}: {k} {_value(was.get(k))} -> {_value(now.get(k))}"
            for k in dict.fromkeys((*was, *now))
            if k != "title" and was.get(k) != now.get(k)
        ]
    rows += [f'{p}: only in this build: "{d["title"]}"' for p, d in new.items() if p not in old]
    if not rows:
        rows = ["the rows are the same; their order or their bytes differ"]
    added = ", ".join(sorted(deal_words() - recorded())) or "none"
    return "\n".join([
        "the golden slice moved, golden first, then this build:",
        *(f"  {row}" for row in rows),
        f"deal words added to line_grammar text_words since the golden build: {added}",
    ])  # fmt: skip


def check_golden(got: list | str, golden: list | str) -> None:
    """Fail with :func:`report` unless ``got`` equals ``golden``: rows, or the text of a
    ``.jsonl`` slice, which must match byte for byte."""
    if got != golden:
        raise AssertionError(report(got, golden))


if __name__ == "__main__":
    RECORD.write_text("".join(f"{w}\n" for w in sorted(deal_words())), encoding="utf-8")
    print(RECORD)
