"""The public release of the WANDS drawings is built from an archive and an id map (gen#1291).

The 42,994 drawings existed only as a release of the private persona repository, whose archive
names each file by a random image id, so a reader could neither download them nor tell which
WANDS product a file draws. ``scripts/wands_drawings_release.py`` writes the two files a public
release of this repository adds to that archive: ``index.csv``, from WANDS ``product_id`` to the
file, and the release notes.

The archive and the map here are made in the test, of drawings of our own: no WANDS data is in
this repository (the 2026-11-15 ruling of gen#1022), and the script reads both by path.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import wands_drawings_release as release  # noqa: E402

#: product id -> the map's entry, in the two shapes the persona's map holds: a product drawn as
#: its own type, and one drawn as its department. Every field but ``image_id`` is one the index
#: and the notes must never carry.
ID_MAP = {
    "10": {"image_id": "00aa00aa00aa00aa", "department": "kitchen"},
    "2": {
        "image_id": "ffee00112233aabb",
        "type": "vanity",
        "color": "Periwinkle",
        "proportions": {"height_per_width": 1.06},
    },
    "0": {"image_id": "695e65c411d4dbc1", "department": "furniture"},
}


def _svg(image_id: str) -> bytes:
    return f'<svg xmlns="http://www.w3.org/2000/svg"><title>{image_id}</title></svg>'.encode()


def _archive(path: Path, image_ids: list[str]) -> Path:
    with tarfile.open(path, "w:gz") as tar:
        for image_id in image_ids:
            data = _svg(image_id)
            info = tarfile.TarInfo(f"wands/{image_id}.svg")
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return path


def _inputs(tmp_path: Path, id_map: dict | None = None, image_ids: list[str] | None = None):
    id_map = ID_MAP if id_map is None else id_map
    if image_ids is None:
        image_ids = [entry["image_id"] for entry in id_map.values()]
    archive = _archive(tmp_path / "images.tar.gz", image_ids)
    map_path = tmp_path / "wands_pictures.json"
    map_path.write_text(json.dumps(id_map), encoding="utf-8")
    return archive, map_path


def _run(tmp_path: Path, archive: Path, map_path: Path, *more: str) -> int:
    return release.main(
        ["--archive", str(archive), "--map", str(map_path), "--out", str(tmp_path / "out"), *more]
    )


def test_the_index_has_one_row_a_product_in_product_id_order_naming_its_file(tmp_path) -> None:
    archive, map_path = _inputs(tmp_path)
    assert _run(tmp_path, archive, map_path) == 0
    index = tmp_path / "out" / "index.csv"
    assert index.exists()
    rows = list(csv.reader(index.read_text("utf-8").splitlines()))
    assert rows == [
        ["product_id", "file"],
        ["0", "wands/695e65c411d4dbc1.svg"],
        ["2", "wands/ffee00112233aabb.svg"],
        ["10", "wands/00aa00aa00aa00aa.svg"],
    ]
    with tarfile.open(archive) as tar:
        assert sorted(row[1] for row in rows[1:]) == sorted(tar.getnames())


def test_the_index_and_the_notes_carry_no_map_field_but_the_image_id(tmp_path) -> None:
    archive, map_path = _inputs(tmp_path)
    _run(tmp_path, archive, map_path)
    out = tmp_path / "out"
    assert out.is_dir()
    assert sorted(p.name for p in out.iterdir()) == ["RELEASE_NOTES.md", "index.csv"]
    written = (out / "index.csv").read_text("utf-8") + (out / "RELEASE_NOTES.md").read_text("utf-8")
    for word in ("vanity", "Periwinkle", "kitchen", "furniture", "1.06", "proportions"):
        assert word not in written, word


def test_the_notes_say_what_the_drawings_are_their_license_the_credit_and_the_join(
    tmp_path,
) -> None:
    archive, map_path = _inputs(tmp_path)
    _run(tmp_path, archive, map_path, "--tag", "wands-drawings-3-20261130")
    out = tmp_path / "out"
    assert (out / "RELEASE_NOTES.md").exists()
    notes = (out / "RELEASE_NOTES.md").read_text("utf-8")
    flat = " ".join(notes.split())
    assert "synthetic drawings" in flat
    assert "not pictures of the real products" in flat
    # What a reader should know before using them: how many draw only the department.
    assert "1 of the 3 drawings show the product's own type" in flat
    assert "2 show only its department" in flat
    assert "MIT license" in flat and "LICENSE" in flat
    assert "Wayfair ANnotation DataSet" in flat and "Chen et al." in flat and "ECIR 2022" in flat
    assert "not affiliated with Wayfair" in flat and "nor endorsed by" in flat
    assert "product.csv" in flat and 'on="product_id"' in flat and 'sep="\\t"' in flat
    # The assets are named with the digests a reader checks a download against.
    assert f"`images.tar.gz`: {hashlib.sha256(archive.read_bytes()).hexdigest()}" in flat
    index_sha = hashlib.sha256((out / "index.csv").read_bytes()).hexdigest()
    assert f"`index.csv`: {index_sha}" in flat
    assert "releases/download/wands-drawings-3-20261130/index.csv" in flat


def test_the_tag_defaults_to_the_count_and_the_utc_date_and_the_command_is_printed(
    tmp_path, capsys
) -> None:
    archive, map_path = _inputs(tmp_path)
    assert _run(tmp_path, archive, map_path, "--date", "20261201") == 0
    printed = capsys.readouterr().out
    assert "gh release create wands-drawings-3-20261201" in printed
    assert "--notes-file" in printed and "index.csv" in printed and str(archive) in printed
    # The script builds the files; it never publishes.
    assert release.tag_for(42994, "20261130") == "wands-drawings-42994-20261130"


def test_a_map_and_an_archive_that_do_not_match_one_to_one_are_refused(tmp_path, capsys) -> None:
    ids = [entry["image_id"] for entry in ID_MAP.values()]
    members = [f"wands/{i}.svg" for i in ids]
    assert release.problems(ID_MAP, members) == []

    missing = release.problems(ID_MAP, members[1:])
    assert missing == ["product 10: wands/00aa00aa00aa00aa.svg is not in the archive"]

    extra = release.problems(ID_MAP, [*members, "wands/1234567890abcdef.svg"])
    assert extra == ["wands/1234567890abcdef.svg: no product of the map names it"]

    # The lower product id keeps the file; the later one is named.
    shared = {**ID_MAP, "7": {"image_id": ids[0]}}
    assert release.problems(shared, members) == [
        "product 10: wands/00aa00aa00aa00aa.svg is also product 7's"
    ]

    # Refused whole: nothing is written when a problem stands.
    archive, map_path = _inputs(tmp_path, image_ids=ids[1:])
    assert _run(tmp_path, archive, map_path) == 1
    assert not (tmp_path / "out").exists()
    assert "product 10: wands/00aa00aa00aa00aa.svg is not in the archive" in capsys.readouterr().err


def test_a_refusal_prints_the_first_fifty_problems_and_says_how_many_there_are(
    tmp_path, capsys
) -> None:
    # Sixty products, none of whose files is in the archive: sixty problems.
    id_map = {str(n): {"image_id": f"{n:016x}"} for n in range(60)}
    archive, map_path = _inputs(tmp_path, id_map=id_map, image_ids=[])
    assert _run(tmp_path, archive, map_path) == 1
    lines = capsys.readouterr().err.splitlines()
    assert lines[:-1] == [
        f"product {n}: wands/{n:016x}.svg is not in the archive" for n in range(50)
    ]
    assert lines[-1] == "refused: 60 problem(s), the first 50 shown; nothing written"

    # At or under fifty, every problem is printed and the last line says only the count.
    few = {str(n): {"image_id": f"{n:016x}"} for n in range(2)}
    archive, map_path = _inputs(tmp_path, id_map=few, image_ids=[])
    assert _run(tmp_path, archive, map_path) == 1
    assert capsys.readouterr().err.splitlines() == [
        "product 0: wands/0000000000000000.svg is not in the archive",
        "product 1: wands/0000000000000001.svg is not in the archive",
        "refused: 2 problem(s); nothing written",
    ]


def test_an_id_that_is_not_an_identifier_is_refused_so_no_text_reaches_the_index() -> None:
    members = ["wands/00aa00aa00aa00aa.svg"]
    titled = {"Solid wood bed": {"image_id": "00aa00aa00aa00aa"}}
    assert release.problems(titled, members) == [
        "product 'Solid wood bed': a WANDS product_id is digits only",
        "wands/00aa00aa00aa00aa.svg: no product of the map names it",
    ]
    worded = {"4": {"image_id": "a bed, drawn"}}
    assert release.problems(worded, []) == [
        "product 4: image id 'a bed, drawn' is not lowercase hex"
    ]
    assert release.problems({"4": {"department": "bed"}}, []) == ["product 4: no image_id"]


def test_the_docs_page_records_the_published_release_its_tag_and_each_assets_digest() -> None:
    """The release is published by hand from the script's output, so the page is the record of
    which one it is: a reader checks a download against the digest written here."""
    page = (ROOT / "docs" / "wands-drawings-release.md").read_text("utf-8")
    _, _, published = page.partition("## The published release")
    assert published, "docs/wands-drawings-release.md has no `## The published release` section"
    published = published.split("\n## ")[0]

    tags = set(re.findall(r"wands-drawings-[0-9]+-[0-9]{8}", published))
    assert len(tags) == 1, f"the section names one release tag, not {sorted(tags)}"
    (tag,) = tags
    _, _, count, date = tag.split("-")
    assert tag == release.tag_for(int(count), date)
    assert f"{int(count):,} rows" in published

    rows = dict(
        re.findall(r"^\| `([^`]+)` +\| +[0-9,]+ +\| `([0-9a-f]{64})` +\|$", published, re.M)
    )
    assert set(rows) == {"images.tar.gz", release.INDEX}
    assert len(set(rows.values())) == 2
    base = f"https://github.com/{release.REPOSITORY}/releases/download/{tag}"
    for asset in rows:
        assert f"curl -fLO {base}/{asset}" in published
