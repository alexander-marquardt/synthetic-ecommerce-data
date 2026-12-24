# Asserts that pass over an empty iterable

A test whose assertions sit inside `for row in rows:` passes when `rows` is
empty, because the loop body never runs. When a product type is renamed or
dropped, a test that filters rows on its old name goes on passing and checks
nothing (#1442).

`tests/test_empty_iterable_asserts_1442.py` runs elastic/prism's detector over
`tests/` and compares what it finds with
`tests/data/empty_iterable_asserts_ratchet_1442.txt`. It refuses:

- a site the file does not list, so a new one cannot merge unread;
- a line whose site is gone, so the list only shrinks.

A listed site is not a known defect. It was there when the gate was added, and
nobody has read it.

## What it finds

- a `for` whose body asserts, or `assert all(...)` over a generator or a list
  comprehension (shape `A`);
- a loop that collects offenders into a list, then `assert not offenders`
  (shape `B`).

It leaves out an iterable it can show is not empty: a non-empty literal, a name
an earlier `assert` in the same test mentions, or the result of a helper in the
same file that refuses an empty one.

## When the gate refuses your test

State that a row matched, before the loop:

```python
tents = [row for row in rows if row["product_type"] == "Tent"]
assert tents, "the build holds no tent"
for row in tents:
    assert row["berth"]
```

If you read the site and it cannot be empty, put `# NON-EMPTY-BY: <reason>` on
its line or the line above. Do not add a line to the ratchet file.

When a line is stale (you repaired, renamed or deleted its test), delete the
line. A renamed test is a new site under its new name, so repair it.

List every site, with its line number (about 15 s):

```sh
python3 vendor/prism/scripts/census_empty_iterable_asserts.py --tests-dir tests
```

## What it cannot see

The nearest shapes it misses are `assert not any(...)`, `assert not [...]` and
`assert [...] == []` written in one expression. It also does not see a guard in
`conftest.py`, and it credits an earlier `assert` that only shares a name with
the iterable. The docstring of the script lists the rest.

The script is a vendored copy: change it in elastic/prism, then
[resync it](file-size-budget.md#resync-the-vendored-gate).
