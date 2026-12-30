# Every path starts at its department

The top level of every `category_path`, industrial and retail alike, is the store's department,
from the closed list in `core/departments.py`; there is no `department` field (the 2026-10-28
ruling on #125, after gen#281). Industrial types author their paths from their root down
(`Milling > End mills > Square end mills`), and `domains/industrial/taxonomy.DEPARTMENT_OF` files
each root under Hardware, Tools or Workshop & safety, so the document reads `Tools > Milling > End
mills > Square end mills`. A root with no row is refused, and `core/standard.check_catalog`
refuses a top level off the list for any domain. The table was the catalogue repository's
(`INDUSTRIAL_DEPARTMENTS`, which re-rooted every industrial path at load) until it moved here.

The retail list grows by a department's family issue: `Automotive` joined it with gen#970
(`docs/retail-automotive.md`), and `Books` with gen#1119
(`docs/retail-prototype/books-1119.md`): its eight leaves sit under it (`Books > Fiction`), and
`Books` is a book's build-record `department` too. `Eyewear` joined it with gen#1520
([retail-prototype/eyewear-1520.md](retail-prototype/eyewear-1520.md)) as a department that holds
only further paths (`category_paths`) so far: each pair there keeps its own department as its
primary path, and an industrial line filed there (the protective glasses) is the first industrial
product with a path outside Hardware, Tools and Workshop & safety.
