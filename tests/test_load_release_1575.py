"""The industrial half of a load release: older rows drawn by this checkout (gen#1575)."""

from __future__ import annotations

import gzip
import hashlib
import json
import shlex
import shutil
import subprocess
import sys
import tarfile
import zlib
from pathlib import Path

import pytest
import yaml

from synthetic_ecommerce_data import load_publish, load_release
from synthetic_ecommerce_data.core import bundle, ground_truth

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "golden-catalog"
sys.path.insert(0, str(ROOT / "scripts"))

import local_ci_jobs  # noqa: E402

WORKFLOW = ROOT / ".github" / "workflows" / "load-release.yaml"
FILES = ("nested.jsonl", "flat.jsonl", "images.jsonl", "authored_names.json")


def _older_rows(tmp_path: Path, parents: int = 5) -> tuple[Path, list[dict]]:
    """The first golden products, their recorded sha256s those of an older drawing code."""
    rows = tmp_path / "rows"
    rows.mkdir()
    for name in FILES:
        shutil.copy(GOLDEN / name, rows / name)
    nested = (GOLDEN / "nested.jsonl").read_text("utf-8").splitlines()[:parents]
    held = {v["image_id"] for line in nested for v in json.loads(line)["variants"]}
    manifest = [
        json.loads(line) | {"sha256": "0" * 64}
        for line in (GOLDEN / "images.jsonl").read_text("utf-8").splitlines()
        if json.loads(line)["image_id"] in held
    ]
    (rows / "nested.jsonl").write_text("\n".join(nested) + "\n", "utf-8")
    _write_manifest(rows, manifest)
    return rows, manifest


def _write_manifest(rows: Path, manifest: list[dict]) -> None:
    text = "".join(json.dumps(row) + "\n" for row in manifest)
    (rows / "images.jsonl").write_text(text, "utf-8")


def test_rows_an_older_commit_recorded_are_drawn_by_this_one(tmp_path) -> None:
    rows, manifest = _older_rows(tmp_path)
    with pytest.raises(bundle.BundleMismatchError):
        bundle.rebuild(rows)  # the catalog's own check still refuses them
    refused = ""
    try:
        digest, count = load_release.draw(rows, tmp_path / "industrial.tar.gz")
    except bundle.BundleMismatchError as exc:
        refused = str(exc)
    assert refused == ""
    with tarfile.open(tmp_path / "industrial.tar.gz") as tar:
        files = []
        members = tar.getmembers()
        assert members, "the draw archives one drawing per manifest row"
        for member in members:
            handle = tar.extractfile(member)
            assert handle is not None, member.name
            files.append((member.name, handle.read()))
    assert {name for name, _ in files} == {f"industrial/{row['path']}" for row in manifest}
    assert (digest, count) == (bundle.files_digest(files), len(manifest))
    sidecar = (tmp_path / "industrial.tar.gz.content-sha256").read_text("utf-8")
    assert sidecar == f"{digest}  {count}\n"


@pytest.mark.parametrize("fault", ["row without a SKU", "SKU without a row"])
def test_a_drawn_set_that_is_not_the_recorded_one_is_refused(tmp_path, fault) -> None:
    rows, manifest = _older_rows(tmp_path)
    extra = manifest[0] | {"image_id": "x/y/z", "path": "x/y/z.svg"}
    _write_manifest(rows, [*manifest, extra] if fault == "row without a SKU" else manifest[1:])
    with pytest.raises(bundle.BundleMismatchError, match="x/y/z|not in images.jsonl"):
        load_release.draw(rows, tmp_path / "industrial.tar.gz")
    assert not (tmp_path / "industrial.tar.gz").exists()


def test_the_pin_names_a_full_commit_lines_and_seed(tmp_path) -> None:
    pin = load_release.industrial_rows()
    assert len(pin.commit) == 40 and pin.lines > 0
    path = tmp_path / "pin.json"
    path.write_text(json.dumps(pin._asdict() | {"lines": 1}), "utf-8")
    assert load_release.industrial_rows(path).lines == 1
    good = pin._asdict()
    bad = [good | {"commit": pin.commit[:12]}, good | {"lines": "39000"}, good | {"seed": None},
           good | {"lines": 0},
           {"commit": pin.commit}]  # fmt: skip
    for held in bad:
        path.write_text(json.dumps(held), "utf-8")
        with pytest.raises(ValueError, match="pin.json"):
            load_release.industrial_rows(path)


def _git(cwd: Path, *args: str) -> str:
    config = ("user.name=t", "user.email=t@example.com", "core.hooksPath=/dev/null")
    flags = [word for value in config for word in ("-c", value)]
    return subprocess.check_output(["git", *flags, *args], cwd=cwd, text=True).strip()


def test_the_rows_are_built_at_the_pinned_commit_and_no_worktree_is_left(
    tmp_path, monkeypatch
) -> None:
    repo, bin_dir = tmp_path / "repo", tmp_path / "bin"
    repo.mkdir()
    bin_dir.mkdir()
    _git(repo, "init", "-q")
    for text in ("old", "new"):
        (repo / "code").write_text(text, "utf-8")
        _git(repo, "add", "code")
        _git(repo, "commit", "-q", "-m", text)
    old = _git(repo, "rev-parse", "HEAD~1")
    uv = bin_dir / "uv"  # records the code it ran beside, and its arguments
    uv.write_text(
        "#!/usr/bin/env bash\nargs=$*\n"
        'while [ $# -gt 0 ]; do if [ "$1" = --out ]; then out=$2; fi; shift; done\n'
        'mkdir -p "$out"; cat code > "$out/code"; echo "$args" > "$out/args"\n',
        "utf-8",
    )
    uv.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir), prepend=":")
    monkeypatch.setattr(load_release, "ROOT", repo)
    work = tmp_path / "work"
    work.mkdir()
    pin = load_release.IndustrialRows(old, 70, 9)
    for _ in range(2):  # a rerun on the same --work builds again
        rows = load_release.build_rows(pin, work)
        assert (rows / "code").read_text("utf-8") == "old"
        ran = (rows / "args").read_text("utf-8")
        assert ran == f"run --locked ecom-generate build --lines 70 --seed 9 --out {rows}\n"
        assert not (work / "rows-source").exists()
        assert len(_git(repo, "worktree", "list").splitlines()) == 1


def test_a_directory_an_interrupted_run_left_is_dropped(tmp_path, monkeypatch) -> None:
    repo, left = tmp_path / "repo", tmp_path / "rows-source"
    for directory in (repo, left):
        directory.mkdir()
    (left / "half").write_text("x", "utf-8")
    _git(repo, "init", "-q")
    monkeypatch.setattr(load_release, "ROOT", repo)
    load_release._drop_worktree(left)  # a directory git does not list as a worktree
    assert not left.exists()
    monkeypatch.setattr(load_release, "ROOT", tmp_path / "no-repository")
    with pytest.raises(subprocess.CalledProcessError):
        load_release._drop_worktree(left)


@pytest.mark.parametrize("step", ["worktree", "build"])
def test_a_step_that_fails_stops_the_build(tmp_path, monkeypatch, step) -> None:
    """Each command's own failure is the one raised, not a later step's."""
    asked: list[tuple[str, bool]] = []

    def run(argv, check=False, **_kwargs) -> None:
        name = "build" if argv[0] == "uv" else argv[4]  # git -C <root> worktree add|prune
        asked.append((name, check))
        if name == {"worktree": "add", "build": "build"}[step] and check:
            raise subprocess.CalledProcessError(7, argv)

    monkeypatch.setattr(load_release.subprocess, "run", run)
    failed = False
    try:
        load_release.build_rows(load_release.IndustrialRows("0" * 40, 1, 1), tmp_path)
    except subprocess.CalledProcessError:
        failed = True
    assert failed, asked


def test_the_command_exits_0_with_the_archive_and_1_with_the_reason(
    tmp_path, monkeypatch, capsys
) -> None:
    assert (load_release.ROOT / "golden-catalog").is_dir()
    rows, manifest = _older_rows(tmp_path)
    monkeypatch.setattr(load_release, "build_rows", lambda pin, work: rows)
    archive = tmp_path / "industrial.tar.gz"
    argv = ["--work", str(tmp_path / "new" / "work"), "--archive", str(archive)]
    for _ in range(2):  # --work is made with its parents, and may be there already
        code, failure = None, ""
        try:
            code = load_release.main(argv)
        except OSError as exc:
            failure = str(exc)
        assert (code, failure) == (0, "")
    assert f"{len(manifest)} files, content digest" in capsys.readouterr().out

    _write_manifest(rows, manifest[1:])
    assert load_release.main(argv) == 1
    assert "industrial half REFUSED" in capsys.readouterr().err

    def not_built(pin, work) -> Path:
        raise subprocess.CalledProcessError(7, ["uv"])

    monkeypatch.setattr(load_release, "build_rows", not_built)
    assert load_release.main(argv) == 1
    assert "NOT BUILT" in capsys.readouterr().err


@pytest.mark.parametrize("missing", ["--work", "--archive"])
def test_the_command_needs_both_paths(tmp_path, monkeypatch, capsys, missing) -> None:
    monkeypatch.setattr(load_release, "build_rows", lambda pin, work: tmp_path)
    monkeypatch.setattr(load_release, "draw", lambda rows, archive: ("0" * 64, 0))
    argv = [w for f in ("--work", "--archive") if f != missing for w in (f, str(tmp_path / f[2:]))]
    refused = ""
    try:
        load_release.main(argv)
    except SystemExit:
        refused = capsys.readouterr().err
    except (AttributeError, TypeError) as exc:
        refused = repr(exc)
    assert f"the following arguments are required: {missing}" in refused


#: The release's copy of the file the flat export writes beside ``--flat``.
TRUTH = f"{ground_truth.FILE}.gz"


def _assets(directory: Path) -> Path:
    """The assets of a load release, small, each with the sidecar its build writes."""
    directory.mkdir()
    held = {}
    for name, fact in (("flat.jsonl.gz", "title"), (TRUTH, "true_color")):
        lines = "".join(f'{{"sku": "{sku}", "{fact}": "x"}}\n' for sku in "ab").encode()
        (directory / name).write_bytes(gzip.compress(lines))
        held[name] = f"{hashlib.sha256(lines).hexdigest()}  2\n"
    for half in ("retail", "industrial"):
        files = [(f"{half}/{name}.svg", f"<svg>{name}</svg>".encode()) for name in "abc"]
        bundle.write_archive(files, directory / f"{half}.tar.gz")
        held[f"{half}.tar.gz"] = f"{bundle.files_digest(files)}  3\n"
    for name, text in held.items():
        (directory / f"{name}.content-sha256").write_text(text, "utf-8")
    return directory


@pytest.mark.parametrize("name", ["flat.jsonl.gz", TRUTH, "retail.tar.gz", "industrial.tar.gz"])
def test_an_asset_that_is_not_its_sidecars_is_named(tmp_path, name) -> None:
    out = _assets(tmp_path / "out")
    assert load_publish.problems(out) == []
    sidecar = out / f"{name}.content-sha256"
    sidecar.write_text(f"{'0' * 64}  2\n", "utf-8")
    assert [line.split(":")[0] for line in load_publish.problems(out)] == [name]
    sidecar.unlink()
    assert [line.split(":")[0] for line in load_publish.problems(out)] == [name]


def test_a_cut_archive_is_named_and_not_raised(tmp_path) -> None:
    out = _assets(tmp_path / "out")
    for name in load_publish.ASSETS:
        (out / name).write_bytes((out / name).read_bytes()[: (out / name).stat().st_size // 2])
    named = [line.split(":")[0] for line in load_publish.problems(out)]
    assert named == list(load_publish.ASSETS)


def test_the_export_is_packed_with_the_sha256_and_lines_of_the_file_itself(tmp_path) -> None:
    flat = tmp_path / "flat.jsonl"
    flat.write_bytes(b'{"sku": "a"}\n' * 3)
    packed = []
    for name in ("one.jsonl.gz", "two.jsonl.gz"):
        archive = tmp_path / name
        argv = ["pack", "--flat", str(flat), "--archive", str(archive)]
        assert load_publish.main(argv) == 0
        assert gzip.decompress(archive.read_bytes()) == flat.read_bytes()
        sidecar = (tmp_path / f"{name}.content-sha256").read_text("utf-8")
        assert sidecar == f"{hashlib.sha256(flat.read_bytes()).hexdigest()}  3\n"
        packed.append(archive.read_bytes())
    assert packed[0] == packed[1], "the same export packs to the same bytes"


SHA = "a" * 40


class _GitHub:
    """``gh release`` over a dict: what each call leaves, and the calls in order."""

    def __init__(self, monkeypatch) -> None:
        self.releases: dict[str, dict] = {}
        self.calls: list[tuple[str, ...]] = []
        self.damage = ""  # an asset the upload spoils
        self.lose = ""  # an asset the upload drops
        monkeypatch.setattr(load_publish, "_gh", self)

    def hold(self, tag: str, day: int, draft: bool = False) -> None:
        stamp = None if draft else f"2026-12-{day:02d}T00:00:00Z"
        self.releases[tag] = {"isDraft": draft, "publishedAt": stamp, "files": {}}

    def __call__(self, verb: str, *args: str) -> str:
        self.calls.append((verb, *args))
        if verb == "list":
            keys = ("isDraft", "publishedAt")
            rows = [{"tagName": t} | {k: r[k] for k in keys} for t, r in self.releases.items()]
            return json.dumps(rows)
        tag = args[0]
        if verb == "create":
            assert "--draft" in args and args[args.index("--target") + 1] == SHA
            self.hold(tag, 0, draft=True)
            paths = [Path(arg) for arg in args[1:] if Path(arg).is_file()]
            self.releases[tag]["files"] = {path.name: path.read_bytes() for path in paths}
            self.releases[tag]["files"].pop(self.lose, None)
            if self.damage:
                self.releases[tag]["files"][self.damage] = b"spoiled"
        elif verb == "download":
            for name, data in self.releases[tag]["files"].items():
                (Path(args[args.index("--dir") + 1]) / name).write_bytes(data)
        elif verb == "edit":
            assert args[1:] == ("--draft=false", "--latest=false")
            self.releases[tag] |= {"isDraft": False, "publishedAt": "2026-12-31T00:00:00Z"}
        elif verb == "delete":
            assert ("--cleanup-tag" in args) is not self.releases[tag]["isDraft"]
            del self.releases[tag]
        else:
            raise AssertionError(f"gh release {verb}")
        return ""

    def verbs(self) -> list[str]:
        return [call[0] for call in self.calls]


def _publish(out: Path) -> int:
    return load_publish.main(["publish", "--assets", str(out), "--commit", SHA])


def test_the_release_is_visible_only_after_its_downloaded_copy_checks_out(
    tmp_path, monkeypatch
) -> None:
    out, github = _assets(tmp_path / "out"), _GitHub(monkeypatch)
    assert _publish(out) == 0
    assert github.verbs() == ["list", "create", "download", "edit", "list"]
    release = github.releases[f"load-{SHA}"]
    sidecars = {f"{name}.content-sha256" for name in load_publish.ASSETS}
    assert set(release["files"]) == {*load_publish.ASSETS, *sidecars, "release.json"}
    pin = load_release.industrial_rows()._asdict()
    assert json.loads(release["files"]["release.json"]) == {"commit": SHA, "industrial": pin}
    assert _publish(out) == 0  # a second run of the commit changes nothing
    assert github.releases[f"load-{SHA}"] is release
    assert "create" not in github.verbs()[5:]


@pytest.mark.parametrize("name", ["retail.tar.gz", "release.json", "flat.jsonl.gz.content-sha256"])
def test_a_spoiled_upload_stays_a_draft_and_the_next_run_replaces_it(
    tmp_path, monkeypatch, capsys, name
) -> None:
    out, github = _assets(tmp_path / "out"), _GitHub(monkeypatch)
    github.damage = name
    assert _publish(out) == 1
    assert name in capsys.readouterr().err
    assert github.releases[f"load-{SHA}"]["isDraft"] is True
    github.damage = ""
    assert _publish(out) == 0
    assert github.releases[f"load-{SHA}"]["isDraft"] is False


def test_a_wrong_asset_or_a_short_sha_creates_no_release(tmp_path, monkeypatch) -> None:
    out, github = _assets(tmp_path / "out"), _GitHub(monkeypatch)
    assert load_publish.main(["publish", "--assets", str(out), "--commit", SHA[:12]]) == 1
    (out / "industrial.tar.gz").unlink()
    assert _publish(out) == 1
    assert github.releases == {} and "create" not in github.verbs()


def test_the_release_holds_what_each_sku_really_is(tmp_path, monkeypatch) -> None:
    out, github = _assets(tmp_path / "out"), _GitHub(monkeypatch)
    assert _publish(out) == 0
    files = github.releases[f"load-{SHA}"]["files"]
    for name in ("ground_truth.jsonl.gz", "ground_truth.jsonl.gz.content-sha256"):
        assert files.get(name) == (out / name).read_bytes(), name


@pytest.mark.parametrize("fault", ["missing", "altered", "no sidecar"])
def test_a_wrong_ground_truth_publishes_nothing(tmp_path, monkeypatch, capsys, fault) -> None:
    out, github = _assets(tmp_path / "out"), _GitHub(monkeypatch)
    if fault == "altered":
        (out / TRUTH).write_bytes(gzip.compress(b'{"sku": "a"}\n{"sku": "c"}\n'))
    else:
        (out / (TRUTH if fault == "missing" else f"{TRUTH}.content-sha256")).unlink()
    assert _publish(out) == 1
    assert f"NOT PUBLISHED: {TRUTH}: " in capsys.readouterr().err
    assert github.releases == {} and "create" not in github.verbs()


def test_only_the_newest_load_releases_stay_and_no_other_release_is_touched(
    tmp_path, monkeypatch
) -> None:
    out, github = _assets(tmp_path / "out"), _GitHub(monkeypatch)
    loads = [f"load-{day:040x}" for day in range(1, load_publish.KEEP + 3)]
    for day, tag in enumerate(loads, start=1):
        github.hold(tag, day)
    others = ["wands-drawings-42994-20261130", "v1.0", "load-notes"]
    for tag in others:
        github.hold(tag, 1)
    github.hold("v2.0", 1, draft=True)
    github.hold(f"load-{'b' * 40}", 1, draft=True)
    assert _publish(out) == 0
    assert set(github.releases) == {*others, "v2.0", f"load-{SHA}", *loads[3:]}
    held = [tag for tag in github.releases if load_publish.TAG.fullmatch(tag)]
    assert len(held) == load_publish.KEEP
    assert f"The newest {load_publish.KEEP} stay" in (ROOT / "docs/releasing.md").read_text("utf-8")


def test_the_workflow_builds_main_with_the_loads_own_commands_and_one_at_a_time() -> None:
    held = yaml.safe_load(WORKFLOW.read_text("utf-8"))
    triggers = held.get("on", held.get(True))
    assert triggers == {"push": {"branches": ["main"]}, "workflow_dispatch": None}
    group = {"group": "load-release-${{ github.ref }}", "cancel-in-progress": False}
    assert held["concurrency"] == group
    build, publishing = held["jobs"]["build"], held["jobs"]["publish"]
    assert build["if"] == "github.ref == 'refs/heads/main'" and publishing["needs"] == "build"
    for job in (build, publishing):
        assert '\'["self-hosted","synth-ci"]\'' in job["runs-on"]
    parts = {
        row["part"]: " ".join(row["run"].split()) for row in build["strategy"]["matrix"]["include"]
    }
    assert "retail.scale \\ --skus ceiling --seed 0 --flat" in parts["flat.jsonl.gz"]
    assert "retail.image_release \\ --skus ceiling --out" in parts["retail.tar.gz"]
    assert "synthetic_ecommerce_data.load_release \\ --work" in parts["industrial.tar.gz"]
    for name, run in parts.items():
        assert f"--archive out/{name}" in run
    assert held["permissions"] == {"contents": "read"}
    assert publishing["permissions"] == {"contents": "write"} and "permissions" not in build
    assert "secrets." not in WORKFLOW.read_text("utf-8")
    assert WORKFLOW.name in local_ci_jobs.NOT_A_CHECK


def test_the_workflow_packs_the_ground_truth_and_uploads_every_asset() -> None:
    build = yaml.safe_load(WORKFLOW.read_text("utf-8"))["jobs"]["build"]
    rows = {row["part"]: row for row in build["strategy"]["matrix"]["include"]}
    export = " ".join(rows["flat.jsonl.gz"]["run"].replace("\\\n", " ").split())
    flat, truth = "--flat out/flat.jsonl ", f"--flat out/{ground_truth.FILE} --archive out/{TRUTH}"
    assert f"load_publish pack {truth}" in export
    assert export.index(f"retail.scale --skus ceiling --seed 0 {flat}") < export.index(truth)
    upload = next(s["with"] for s in build["steps"] if "upload-artifact" in s.get("uses", ""))
    sent = []
    for part, row in rows.items():
        path = upload["path"].replace("${{ matrix.part }}", part)
        sent += path.replace("${{ matrix.also }}", row.get("also", "")).split()
    assets = [*load_publish.ASSETS, *(f"{name}.content-sha256" for name in load_publish.ASSETS)]
    assert sorted(sent) == sorted(f"out/{name}" for name in assets)


def test_the_asset_table_lists_every_asset() -> None:
    text = (ROOT / "docs/releasing.md").read_text("utf-8")
    section = text.split("\n## Load releases\n")[1].split("\n## ")[0]
    listed = [line.split("`")[1] for line in section.splitlines() if line.startswith("| `")]
    assert listed == [*load_publish.ASSETS, "<asset>.content-sha256", "release.json"]
    assert TRUTH in listed


def test_the_packed_bytes_hold_no_time_and_are_compressed_at_level_6(tmp_path, capsys) -> None:
    data = "".join(f'{{"sku": "{n * 7919 % 100003:x}", "n": {n}}}\n' for n in range(4000)).encode()
    flat, archive = tmp_path / "flat.jsonl", tmp_path / "flat.jsonl.gz"
    flat.write_bytes(data)
    assert load_publish.main(["pack", "--flat", str(flat), "--archive", str(archive)]) == 0
    packed = archive.read_bytes()
    assert packed[4:8] == bytes(4), "the gzip header's time"
    level_6 = zlib.compressobj(6, zlib.DEFLATED, -zlib.MAX_WBITS)
    assert packed[10:-8] == level_6.compress(data) + level_6.flush()
    held = f"{hashlib.sha256(data).hexdigest()}  4000"
    assert capsys.readouterr().out == f"{archive}  {held}\n"


def test_gh_returns_what_it_printed_and_a_failure_is_raised(tmp_path, monkeypatch) -> None:
    gh = tmp_path / "gh"
    gh.write_text('#!/usr/bin/env bash\necho "$*"\n[ "$3" != fails ]\n', "utf-8")
    gh.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path), prepend=":")
    assert load_publish._gh("view", "a-tag") == "release view a-tag\n"
    with pytest.raises(subprocess.CalledProcessError):
        load_publish._gh("view", "fails")


def test_publish_returns_an_empty_list_and_writes_the_manifest(tmp_path, monkeypatch) -> None:
    out, github = _assets(tmp_path / "out"), _GitHub(monkeypatch)
    assert load_publish.publish(out, SHA) == []
    pin = load_release.industrial_rows()._asdict()
    manifest = json.dumps({"commit": SHA, "industrial": pin}, indent=2) + "\n"
    assert github.releases[f"load-{SHA}"]["files"]["release.json"] == manifest.encode()
    assert load_publish.publish(out, SHA) == []  # already published


def test_a_draft_that_lost_a_file_is_not_published(tmp_path, monkeypatch, capsys) -> None:
    out, github = _assets(tmp_path / "out"), _GitHub(monkeypatch)
    github.lose = "industrial.tar.gz"
    assert _publish(out) == 1
    assert "does not hold it" in capsys.readouterr().err
    assert github.releases[f"load-{SHA}"]["isDraft"] is True


@pytest.mark.parametrize(
    ("argv", "missing"),
    [
        ([], "command"),
        (["pack", "--archive", "a"], "--flat"),
        (["pack", "--flat", "f"], "--archive"),
        (["publish", "--commit", SHA], "--assets"),
        (["publish", "--assets", "out"], "--commit"),
    ],
)
def test_the_publishing_command_names_what_is_missing(monkeypatch, capsys, argv, missing) -> None:
    monkeypatch.setattr(load_publish, "pack", lambda flat, archive: "")
    monkeypatch.setattr(load_publish, "publish", lambda assets, commit: [])
    monkeypatch.setattr(load_publish, "prune", lambda: [])
    refused = ""
    try:
        load_publish.main(argv)
    except SystemExit:
        refused = capsys.readouterr().err
    assert f"the following arguments are required: {missing}" in refused


def test_the_retail_build_runs_one_render_process() -> None:
    """One process peaks near the runner's memory, and the default is one per CPU seen (#1592)."""
    rows = yaml.safe_load(WORKFLOW.read_text("utf-8"))["jobs"]["build"]["strategy"]["matrix"]
    run = next(row["run"] for row in rows["include"] if row["part"] == "retail.tar.gz")
    argv = shlex.split(run.replace("\\\n", " "))
    assert "synthetic_ecommerce_data.domains.retail.image_release" in argv
    assert "--jobs 1" in " ".join(argv) and argv[argv.index("--jobs") + 1] == "1"
