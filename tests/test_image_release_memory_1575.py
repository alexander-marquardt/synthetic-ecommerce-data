"""The image release holds neither its drawings nor its archive in memory (gen#1575).

On the retail ceiling the command was killed at a CI runner's 6 GB: it kept every drawing in one
list, the whole tar beside them, and the whole gzip beside that. It now writes each drawing to its
files as it is rendered, and the archive is read back from those files one at a time.
"""

from __future__ import annotations

import random
import tarfile
import tracemalloc

import pytest

from synthetic_ecommerce_data.domains.retail import image_release

#: Bytes of one stand-in drawing: together they dwarf everything else the command holds. They are
#: random, so the gzip is as large as they are and would show if it were held.
DRAWING = 50_000


@pytest.fixture(scope="module")
def sample() -> list[dict]:
    return image_release.records()[:4]


def test_the_command_holds_no_list_of_drawings_and_no_archive(
    sample, tmp_path, monkeypatch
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
