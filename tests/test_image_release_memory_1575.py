"""The image release holds neither its drawings nor its archive in memory (gen#1575).

On the retail ceiling the command was killed at a CI runner's 6 GB: it kept every drawing in one
list, the whole tar beside them, and the whole gzip beside that. It now writes each drawing to its
files as it is rendered, and the archive is read back from those files one at a time.
"""

from __future__ import annotations

import gzip
import hashlib
import io
import random
import tarfile
import tracemalloc
from pathlib import Path

import pytest

from synthetic_ecommerce_data.core import bundle
from synthetic_ecommerce_data.domains.retail import image_release

#: Bytes of one stand-in drawing: together they dwarf everything else the command holds. They are
#: random, so the gzip is as large as they are and would show if it were held.
DRAWING = 50_000


@pytest.fixture(scope="module")
def sample() -> list[dict]:
    return image_release.records()[:4]


def test_the_command_holds_no_list_of_drawings_and_no_archive(
    sample, tmp_path, monkeypatch, capsys
) -> None:
    def render(rec: dict, sku: dict, styled: bool = True) -> bytes:
        return random.Random(sku["sku"]).randbytes(DRAWING)

    monkeypatch.setattr(image_release, "records", lambda skus=None: sample)
    monkeypatch.setattr(image_release, "render", render)
    archive = tmp_path / "images.tar.gz"
    argv = ["--out", str(tmp_path / "images"), "--archive", str(archive), "--jobs", "1"]
    tracemalloc.start()
    try:
        assert image_release.main(argv) == 0
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    with tarfile.open(archive) as tar:
        sizes = [member.size for member in tar]
    assert len(sizes) == sum(len(rec["skus"]) for rec in sample) > 50
    assert set(sizes) == {DRAWING}
    # one product's drawings are held at a time, and all of them are held at least once if kept
    assert peak < sum(sizes) / 2, (peak, sum(sizes))
    assert (
        f"{len(sizes)} files for {len(sizes)} SKUs, {sum(sizes):,} bytes" in capsys.readouterr().out
    )
    beside, inside = (
        folder / image_release.DRAWINGS_FILE for folder in (tmp_path, tmp_path / "images")
    )
    assert beside.read_bytes() == inside.read_bytes()


def _packed_in_memory(files: list[tuple[str, bytes]]) -> bytes:
    """The archive as it was made before it was streamed: the whole tar, then the whole gzip."""
    raw, packed = io.BytesIO(), io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path, data in sorted(files):
            info = tarfile.TarInfo(name=path)
            info.size, info.mode = len(data), 0o644
            tar.addfile(info, io.BytesIO(data))
    with gzip.GzipFile(fileobj=packed, mode="wb", mtime=0, compresslevel=9) as gz:
        gz.write(raw.getvalue())
    return packed.getvalue()


def test_the_streamed_archive_is_the_bytes_of_the_one_packed_in_memory(tmp_path) -> None:
    files = [(f"retail/mug/{n}.svg", b"<svg>%d</svg>" % (n * 7919) * 300) for n in (3, 1, 2)]
    want = _packed_in_memory(files)
    on_disk = []
    for path, data in files:
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_bytes(data)
        on_disk.append((path, tmp_path / path))
    for name, held in (("bytes", files), ("paths", on_disk)):
        archive = tmp_path / "new" / name / "images.tar.gz"
        assert bundle.write_archive(held, archive) == hashlib.sha256(want).hexdigest()
        assert archive.read_bytes() == want, name


@pytest.mark.parametrize("tops", [("industrial",), ("industrial", "retail"), ("retail", "fresh")])
def test_the_folders_written_to_and_the_root_keep_no_older_file(tmp_path, tops) -> None:
    for top in ("industrial", "retail"):
        (tmp_path / top / "old").mkdir(parents=True)
        (tmp_path / top / "old" / "gone.svg").write_bytes(b"old")
    files = [(f"{top}/mug/{n}.svg", b"new") for n in (1, 2) for top in tops]
    bundle.write_files(iter(files), tmp_path, root="retail")
    kept = [] if "industrial" in tops else ["industrial/old/gone.svg"]
    found = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*.svg"))
    assert found == sorted(kept + [path for path, _ in files])


def test_a_drawings_file_is_sorted_rows_of_sorted_keys_in_utf_8(tmp_path: Path) -> None:
    rows = [{"title": "Café", "image_url": "/b"}, {"title": "Mug", "image_url": "/a"}]
    image_release.write_drawings(rows, tmp_path / "drawings.jsonl.gz")
    assert gzip.decompress((tmp_path / "drawings.jsonl.gz").read_bytes()).decode("utf-8") == (
        '{"image_url": "/a", "title": "Mug"}\n{"image_url": "/b", "title": "Café"}\n'
    )


def test_image_files_starts_no_worker_unless_asked(sample, monkeypatch) -> None:
    def refuse(max_workers: int) -> None:
        pytest.fail(f"a pool of {max_workers} workers was started")

    monkeypatch.setattr(image_release, "ProcessPoolExecutor", refuse)
    monkeypatch.setattr(image_release, "render", lambda rec, sku, styled=True: b"<svg/>")
    assert len(image_release.image_files(sample[:1])) == len(sample[0]["skus"])
