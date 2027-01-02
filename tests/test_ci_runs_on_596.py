"""Every CI job picks the self-hosted runner only for this repository's own runs (#596).

A fork's pull request must stay on GitHub-hosted runners: its code would otherwise run on the
agent VM. The variable gate lets the runner be switched off with no commit.

A push to main may ask for the runners reserved for it (agent-ops#189): the ``synth-ci-main`` label
that only the last slots of the VM register with, so a merge's run does not queue behind the pull
requests' jobs. A ``push`` asks for it, and so does the merge train's batch run (a
``workflow_dispatch`` on a ``ci/batch-*`` ref, synthetic-ecommerce-data#1031), only while
``SYNTH_CI_MAIN_RUNNER`` is ``true``. merge_pr.sh's dispatch on ``ci/merge-<N>`` keeps the pool.
So does a pull request, but for one the fleet runs first (synthetic-ecommerce-data#1027): a red
main's fix, titled ``fix(main-red)...`` or labelled ``main-red-fix`` (agent-ops#1720), and a PR
v3 labels ``ci-first`` (agent-ops#1876). The labels are the launcher's ``FIRST_LABELS``.

The last part is the dispatched rebuild of the generated files (#1576): its workflow is read, never
run; ``scripts/rebuild_commit.py`` runs for real, on a throwaway origin with small stand-ins.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

CI = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "ci.yaml"
POOL = ["self-hosted", "synth-ci"]
MAIN = ["self-hosted", "synth-ci-main"]
RUNS_ON = (
    "${{ vars.SYNTH_CI_SELF_HOSTED == 'true' && (github.event_name != 'pull_request' || "
    "github.event.pull_request.head.repo.full_name == github.repository) && "
    "fromJSON((github.event_name == 'push' || (github.event_name == 'workflow_dispatch' && "
    "startsWith(github.ref_name, 'ci/batch-')) || (github.event_name == 'pull_request' && "
    "(startsWith(github.event.pull_request.title, 'fix(main-red)') || "
    "contains(github.event.pull_request.labels.*.name, 'main-red-fix') || "
    "contains(github.event.pull_request.labels.*.name, 'ci-first')))) && "
    "vars.SYNTH_CI_MAIN_RUNNER == 'true' && "
    "'[\"self-hosted\",\"synth-ci-main\"]' || '[\"self-hosted\",\"synth-ci\"]') "
    "|| 'ubuntu-latest' }}"
)


def _contains(seq, item):
    """GitHub's ``contains``: an array holds an equal item, a string a substring; case ignored."""
    if isinstance(seq, list):
        return any(str(x).lower() == item.lower() for x in seq)
    return item.lower() in (seq or "").lower()


def runs_on(event, *, self_hosted="true", main="true", head="o/r", repo="o/r", ref="main",
            title="feat(x): y", labels=()):
    """What ci.yaml's expression gives: GitHub's ``&&`` and ``||`` return an operand, as Python's.

    It evaluates the ``lint`` job's ``runs-on`` as ci.yaml holds it, so a row here fails when the
    file routes a run wrong; ``test_every_job_runs_on_the_one_expression`` holds every job to it.
    """
    template = yaml.safe_load(CI.read_text())["jobs"]["lint"]["runs-on"]
    body = re.fullmatch(r"\$\{\{ (.*) \}\}", template).group(1)
    for gh, py in [
        (r"vars\.SYNTH_CI_SELF_HOSTED", "SELF_HOSTED"),
        (r"vars\.SYNTH_CI_MAIN_RUNNER", "MAIN"),
        (r"github\.event\.pull_request\.head\.repo\.full_name", "HEAD"),
        (r"github\.event\.pull_request\.title", "TITLE"),
        (r"github\.event\.pull_request\.labels\.\*\.name", "LABELS"),
        (r"github\.repository", "REPO"),
        (r"github\.event_name", "EVENT"),
        (r"github\.ref_name", "REF_NAME"),
        (r"fromJSON", "json.loads"),
        (r"startsWith", "starts_with"),
        (r"contains", "contains_"),
        (r"&&", " and "),
        (r"\|\|", " or "),
    ]:
        body = re.sub(gh, py, body)
    names = {"json": json, "SELF_HOSTED": self_hosted, "MAIN": main, "HEAD": head, "REPO": repo}
    # GitHub's startsWith ignores case and reads a missing value (a push has no PR title) as "".
    names["starts_with"] = lambda s, prefix: (s or "").lower().startswith(prefix.lower())
    names["contains_"] = _contains
    pr = event == "pull_request"
    return eval(body, {**names, "EVENT": event, "REF_NAME": ref,
                       "TITLE": title if pr else None, "LABELS": list(labels) if pr else []})


#: The jobs that cancel a red pull request run (#1175) are hosted, so they never queue behind the
#: pool they free. They read no pull request code but scripts/ci_cancel_run.py.
HOSTED = {
    "cancel-on-red-lint",
    "cancel-on-red-ceiling-catalogue",
    "cancel-on-red-tests",
    "cancel-on-red-commit-messages",
    "cancel-on-red-file-size",
    "cancel-on-red-red-commit-proof",
    "cancel-on-red-shuffled",
    "cancel-on-red-customer-name-check",
    "cancel-on-red-could-break",
    "cancel-on-red-mypy",
    "cancel-on-red-mutants",
    "cancel-on-red-no-derived-files",
    "cancel-on-red-dependency-review",
    "cancel-on-red-test-plan",
}


def test_every_job_runs_on_the_one_expression():
    jobs = yaml.safe_load(CI.read_text())["jobs"]
    assert jobs.keys() - HOSTED
    want = {n: "ubuntu-latest" if n in HOSTED else RUNS_ON for n in jobs}
    wrong = {n: job.get("runs-on") for n, job in jobs.items() if job.get("runs-on") != want[n]}
    assert wrong == {}


def test_every_job_exempt_from_the_expression_exists():
    assert yaml.safe_load(CI.read_text())["jobs"].keys() >= HOSTED


def test_the_expression_keeps_fork_pull_requests_on_hosted_runners():
    assert "github.event.pull_request.head.repo.full_name == github.repository" in RUNS_ON
    assert RUNS_ON.startswith("${{ vars.SYNTH_CI_SELF_HOSTED == 'true' && (")
    assert RUNS_ON.endswith("|| 'ubuntu-latest' }}")
    assert runs_on("pull_request", head="fork/r") == "ubuntu-latest"
    assert runs_on("pull_request", head="fork/r", main="false") == "ubuntu-latest"


@pytest.mark.parametrize("event, kw, want", [
    ("push", {}, MAIN),
    ("push", {"main": "false"}, POOL),                         # the variable is the switch
    ("push", {"main": ""}, POOL),                              # unset
    ("pull_request", {}, POOL),                                # a pull request asks only when first
    # a red main's fix (agent-ops#1720) and a ci-first PR (agent-ops#1876) ask, #1027
    ("pull_request", {"title": "fix(main-red): revert 52a262da"}, MAIN),
    ("pull_request", {"title": "Fix(Main-Red): revert"}, MAIN),     # startsWith ignores case
    ("pull_request", {"labels": ["main-red-fix"]}, MAIN),
    ("pull_request", {"labels": ["sev:1", "ci-first"]}, MAIN),
    ("pull_request", {"labels": ["main-red"]}, POOL),          # another label keeps the pool
    ("pull_request", {"labels": ["priority:1000", "sev:1"]}, POOL),
    ("pull_request", {"title": "fix(main): red tests"}, POOL),  # only the fix(main-red) prefix
    ("pull_request", {"title": "feat(x): fix(main-red) later"}, POOL),  # the prefix starts it
    ("pull_request", {"labels": ["main-red-fix"], "main": "false"}, POOL),  # the switch holds
    ("pull_request", {"title": "fix(main-red): x", "main": ""}, POOL),
    ("pull_request", {"labels": ["ci-first"], "head": "fork/r"}, "ubuntu-latest"),  # a fork
    ("pull_request", {"title": "fix(main-red): x", "self_hosted": "false"}, "ubuntu-latest"),
    ("workflow_dispatch", {"ref": "ci/merge-12"}, POOL),       # merge_pr.sh --github-ci runs here
    ("workflow_dispatch", {}, POOL),                           # a dispatch on main by hand
    # the merge train's batch run (agent-ops coordinator/gen_train.sh, #1031)
    ("workflow_dispatch", {"ref": "ci/batch-gen_train"}, MAIN),
    ("workflow_dispatch", {"ref": "ci/batch-gen_train", "main": "false"}, POOL),
    ("workflow_dispatch", {"ref": "ci/batch-gen_train", "main": ""}, POOL),
    ("workflow_dispatch", {"ref": "ci/batch-gen_train", "self_hosted": "false"}, "ubuntu-latest"),
    ("pull_request", {"ref": "ci/batch-gen_train"}, POOL),     # only a dispatch on the ref asks
    ("push", {"ref": "feature/ci/batch-x"}, MAIN),             # a push asks whatever its ref
    ("workflow_dispatch", {"ref": "feature/ci/batch-x"}, POOL),  # the prefix starts the ref
    ("push", {"self_hosted": "false"}, "ubuntu-latest"),       # the #596 switch still wins
    ("pull_request", {"self_hosted": "false"}, "ubuntu-latest"),
])
def test_a_push_a_batch_dispatch_or_a_first_pull_request_asks_for_the_reserved_runners(
    event, kw, want
):
    assert runs_on(event, **kw) == want


# --- the concurrency group (#614, #1029) --------------------------------------------------
# A merged sha's CI result is its proof (agent-ops#1743): a push to main has a group of its own
# sha and is never cancelled, so a later push cannot erase it. A pull request keeps its own
# group per number and cancels its older head; a dispatched run (merge_pr.sh --github-ci) is
# never cancelled, so its group is unique to the run.

def _concurrency_value(template, names):
    """What GitHub's ``${{ }}`` gives for ``template``, with the same &&/|| operand semantics."""
    if not isinstance(template, str):
        return template

    def evaluate(expr):
        for gh, py in [
            (r"github\.event\.pull_request\.number", "PR"),
            (r"github\.event_name", "EVENT"),
            (r"github\.run_id", "RUN"),
            (r"github\.sha", "SHA"),
            (r"github\.ref", "REF"),
            (r"format\(", "fmt("),
            (r"&&", " and "),
            (r"\|\|", " or "),
        ]:
            expr = re.sub(gh, py, expr)
        return eval(expr, {"fmt": lambda f, *a: f.format(*a), **names})

    whole = re.fullmatch(r"\$\{\{ (.*) \}\}", template)
    if whole:
        return evaluate(whole.group(1))
    return re.sub(r"\$\{\{ (.*?) \}\}", lambda m: str(evaluate(m.group(1))), template)


def concurrency(event, *, ref="refs/heads/main", pr=None, run=1, sha="6f0702fe"):
    """The (group, cancel-in-progress) the CI workflow gives a run of ``event``."""
    block = yaml.safe_load(CI.read_text())["concurrency"]
    names = {"EVENT": event, "REF": ref, "PR": pr, "RUN": run, "SHA": sha}
    return (
        _concurrency_value(block["group"], names),
        _concurrency_value(block["cancel-in-progress"], names),
    )


def test_a_newer_push_to_main_never_cancels_the_older_main_run():
    # 2026-11-15: the push of 6aeb4daa (#988) cancelled run 43755228001 on 6f0702fe (#1026)
    older = concurrency("push", run=101, sha="6f0702fe")
    newer = concurrency("push", run=102, sha="6aeb4daa")
    assert older[0] != newer[0]
    assert older[1] is False
    assert newer[1] is False


def test_no_push_run_cancels_whatever_its_ref():
    for ref in ["refs/heads/main", "refs/heads/other"]:
        assert concurrency("push", ref=ref)[1] is False


def test_a_pull_request_keeps_its_own_group_and_cancels_only_its_own_older_head():
    assert concurrency("pull_request", ref="refs/pull/7/merge", pr=7, run=1) == (
        concurrency("pull_request", ref="refs/pull/7/merge", pr=7, run=2)
    )
    seven = concurrency("pull_request", pr=7, run=1)
    eight = concurrency("pull_request", pr=8, run=1)
    assert seven[0] != eight[0]
    assert seven[1] is True


def test_a_pull_request_main_and_a_dispatched_run_never_share_a_group():
    assert concurrency("pull_request", pr=7)[0] != concurrency("push")[0]
    # a run id equal to a pull request number must not land in that pull request's group
    assert concurrency("pull_request", pr=7)[0] != concurrency("workflow_dispatch", run=7)[0]


def test_a_dispatched_run_is_never_cancelled_and_never_cancels_another():
    first = concurrency("workflow_dispatch", ref="refs/heads/ci/merge-7", run=1)
    second = concurrency("workflow_dispatch", ref="refs/heads/ci/merge-7", run=2)
    assert first[0] != second[0]
    assert first[0] != concurrency("push")[0]
    assert first[1] is False


REPO = Path(__file__).resolve().parent.parent
WORKFLOW = REPO / ".github" / "workflows" / "rebuild-generated.yaml"
SCRIPT = REPO / "scripts" / "rebuild_commit.py"
PARTS = REPO / "scripts" / "merge_pr"
BRANCH = "wip/rebuild-20261230T233500-i"
RUN = "uv run --locked "


def _workflow() -> dict:
    assert WORKFLOW.is_file(), "there is no rebuild-generated.yaml"
    workflow: dict = yaml.safe_load(WORKFLOW.read_text("utf-8"))
    return workflow


def _load(path: Path):
    assert path.is_file(), f"there is no {path.name}"
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _merge_script_commands() -> list[str]:
    """What rebuild_generated of tree.sh runs, in order, its arrays read from config.sh."""
    tree = (PARTS / "tree.sh").read_text("utf-8")
    config = (PARTS / "config.sh").read_text("utf-8")
    body = tree.split("rebuild_generated() {", 1)[1].split("\n}\n", 1)[0]
    ran = re.findall(r'uv run -q --locked --directory "\$work" (.+?) *\\\n', body)
    commands = []
    for command in ran:
        array = re.fullmatch(r'"\$\{(\w+)\[@\]\}"', command)
        if array:
            line = re.search(rf"^{array[1]}=\((.*)\)$", config, re.MULTILINE)
            assert line, f"config.sh lost its {array[1]} line"
            command = line[1]
        commands.append(RUN + command)
    return commands


def test_the_workflow_runs_the_merge_scripts_commands_in_its_order() -> None:
    steps = _workflow()["jobs"]["rebuild"]["steps"]
    ran = [s for s in steps if s.get("run", "").startswith("uv ")]
    expected = _merge_script_commands()
    assert len(expected) == 3
    assert [s["run"] for s in ran] == expected
    assert [s["working-directory"] for s in ran] == ["tree"] * 3
    module = _load(SCRIPT)
    assert expected == [module.BUILD, module.BUILDS, module.PINS]


def test_only_a_dispatch_starts_it_and_the_run_is_named_by_the_job() -> None:
    workflow = _workflow()
    on = workflow[True]  # YAML 1.1 reads the key `on` as true
    assert list(on) == ["workflow_dispatch"]
    assert set(on["workflow_dispatch"]["inputs"]) == {"branch", "job"}
    assert "${{ inputs.job }}" in workflow["run-name"]


def test_the_job_that_runs_the_branchs_code_cannot_write() -> None:
    workflow = _workflow()
    jobs = workflow["jobs"]
    assert workflow["permissions"] == {}
    assert {name: job["permissions"] for name, job in jobs.items()} == {
        "rebuild": {"contents": "read"},
        "commit": {"contents": "write"},
    }
    assert "secrets." not in WORKFLOW.read_text("utf-8")
    checkouts = [s for s in jobs["rebuild"]["steps"] if "checkout@" in s.get("uses", "")]
    assert len(checkouts) == 2
    for step in checkouts:
        assert step["with"]["persist-credentials"] is False
    uv = next(s for s in jobs["rebuild"]["steps"] if "setup-uv@" in s.get("uses", ""))
    assert uv["with"]["enable-cache"] is False


def test_the_job_that_can_write_runs_only_mains_script() -> None:
    job = _workflow()["jobs"]["commit"]
    assert job["needs"] == "rebuild"
    checkouts = [s for s in job["steps"] if "checkout@" in s.get("uses", "")]
    assert len(checkouts) == 1
    assert "with" not in checkouts[0], "a ref or path here could bring in the branch's code"
    runs = [s["run"] for s in job["steps"] if "run" in s]
    assert runs == ['python3 scripts/rebuild_commit.py commit rebuilt "$BRANCH" "$SHA"']


def test_the_rebuild_runs_on_a_synth_ci_runner() -> None:
    assert _workflow()["jobs"]["rebuild"]["runs-on"] == (
        "${{ vars.SYNTH_CI_SELF_HOSTED == 'true' && "
        "fromJSON('[\"self-hosted\",\"synth-ci\"]') || 'ubuntu-latest' }}"
    )


@pytest.mark.parametrize(
    ("branch", "ref", "passes"),
    [
        (BRANCH, "refs/heads/main", True),
        ("main", "refs/heads/main", False),
        ("issue-1576", "refs/heads/main", False),
        ("x/wip/rebuild-1", "refs/heads/main", False),
        ("wip/rebuild-", "refs/heads/main", False),
        ("wip/rebuild-1 main", "refs/heads/main", False),
        (BRANCH, f"refs/heads/{BRANCH}", False),
    ],
)
def test_the_first_step_refuses_any_other_branch(branch: str, ref: str, passes: bool) -> None:
    step = _workflow()["jobs"]["rebuild"]["steps"][0]
    assert step["env"] == {"BRANCH": "${{ inputs.branch }}"}
    assert "${{" not in step["run"], "an input pasted into a shell line is run as code"
    done = subprocess.run(
        ["bash", "-eo", "pipefail", "-c", step["run"]],
        env={"PATH": os.environ["PATH"], "BRANCH": branch, "GITHUB_REF": ref},
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert (done.returncode == 0) is passes, done.stdout + done.stderr


def test_every_generated_file_names_the_command_that_writes_it() -> None:
    module = _load(SCRIPT)
    from synthetic_ecommerce_data import generate_cli
    from synthetic_ecommerce_data.core import price

    by = {path: module.written_by(path) for path in module.generated()}
    assert len(by) == 10
    assert by[generate_cli.field_map_target().relative_to(REPO).as_posix()] == module.BUILD
    assert by[Path(price.BUILDS_FILE).relative_to(REPO).as_posix()] == module.BUILDS
    assert by["tests/data/golden_pins.json"] == module.PINS
    assert by["golden-catalog/stats.json"] == module.BUILD
    with pytest.raises(module.Refused):
        module.written_by("README.md")


# -- the script on a throwaway origin ----------------------------------------


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=A Builder", "-c", "user.email=b@example.com",
         *args],
        capture_output=True, text=True, check=True,
    ).stdout.strip()  # fmt: skip


@pytest.fixture
def world(tmp_path: Path) -> dict:
    """An origin with the side branch, `tree` (the rebuild job's) and `main` (the commit job's)."""
    module = _load(SCRIPT)
    paths = module.generated()
    origin, tree, main = tmp_path / "origin.git", tmp_path / "tree", tmp_path / "main"
    subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(tree)], check=True)
    for path in [*paths, "hand.txt"]:
        (tree / path).parent.mkdir(parents=True, exist_ok=True)
        (tree / path).write_text(f"old {path}\n", "utf-8")
    _git(tree, "add", "-A")
    _git(tree, "commit", "-q", "-m", "tree")
    _git(tree, "remote", "add", "origin", origin.as_uri())
    _git(tree, "push", "-q", "origin", "HEAD:refs/heads/main", f"HEAD:refs/heads/{BRANCH}")
    subprocess.run(["git", "clone", "-q", "-b", "main", origin.as_uri(), str(main)], check=True)
    return {"module": module, "paths": paths, "origin": origin, "tree": tree, "main": main,
            "out": tmp_path / "rebuilt", "sha": _git(tree, "rev-parse", "HEAD")}  # fmt: skip


def _tip(world: dict) -> str:
    return _git(world["origin"], "rev-parse", f"refs/heads/{BRANCH}")


def _collect_and_commit(world: dict) -> str:
    world["module"].collect(world["tree"], world["out"])
    new: str = world["module"].commit(world["main"], world["out"], BRANCH, world["sha"])
    return new


def test_a_stale_file_becomes_one_commit_on_the_branch(world: dict) -> None:
    stale = "golden-catalog/stats.json"
    (world["tree"] / stale).write_text("rebuilt\n", "utf-8")
    new = _collect_and_commit(world)
    origin = world["origin"]
    assert _tip(world) == new
    assert _git(origin, "rev-list", "--parents", "-n", "1", new).split()[1:] == [world["sha"]]
    assert _git(origin, "diff", "--name-only", world["sha"], new) == stale
    assert _git(origin, "show", f"{new}:{stale}") == "rebuilt"
    assert _git(origin, "log", "-1", "--format=%an %ae %cn", new) == (
        "A Builder b@example.com A Builder"
    )


def test_a_rebuild_that_changed_nothing_is_an_empty_commit_with_every_line(world: dict) -> None:
    new = _collect_and_commit(world)
    origin = world["origin"]
    assert new != world["sha"]
    assert _git(origin, "diff", "--name-only", world["sha"], new) == ""
    message = _git(origin, "log", "-1", "--format=%B", new)
    lines = [line for line in message.splitlines() if line.startswith("Regenerated: ")]
    by = world["module"].written_by
    assert lines == [f"Regenerated: {path} by {by(path)}" for path in world["paths"]]
    checker = _load(REPO / "scripts" / "check_commit_msg.py")
    assert checker.problems(message, skip_comment_lines=False) == []


@pytest.mark.parametrize("stray", ["hand.txt", "new.txt"])
def test_a_change_outside_the_generated_files_is_refused(world: dict, stray: str) -> None:
    (world["tree"] / stray).write_text("changed\n", "utf-8")
    with pytest.raises(world["module"].Refused, match=re.escape(stray)):
        world["module"].collect(world["tree"], world["out"])
    assert not world["out"].exists()


def test_a_generated_file_the_rebuild_removed_is_refused(world: dict) -> None:
    (world["tree"] / "golden-catalog" / "flat.jsonl").unlink()
    with pytest.raises(world["module"].Refused, match=r"flat\.jsonl"):
        world["module"].collect(world["tree"], world["out"])


def test_a_branch_that_moved_during_the_run_is_left_alone(world: dict) -> None:
    world["module"].collect(world["tree"], world["out"])
    _git(world["tree"], "commit", "-q", "--allow-empty", "-m", "a later push")
    _git(world["tree"], "push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}")
    moved = _tip(world)
    with pytest.raises(world["module"].Refused, match="moved"):
        world["module"].commit(world["main"], world["out"], BRANCH, world["sha"])
    assert _tip(world) == moved


def test_a_branch_that_moves_after_the_check_is_left_alone(world: dict, monkeypatch) -> None:
    """The push itself refuses: the branch goes BACK one commit, so a plain push would land."""
    module, tree = world["module"], world["tree"]
    first = world["sha"]
    _git(tree, "commit", "-q", "--allow-empty", "-m", "the tree handed over")
    _git(tree, "push", "-q", "origin", f"HEAD:refs/heads/{BRANCH}")
    module.collect(tree, world["out"])
    real = module.git

    def git(root, *args, **kwargs):
        if args[0] == "push":
            _git(tree, "push", "-q", "--force", "origin", f"{first}:refs/heads/{BRANCH}")
        return real(root, *args, **kwargs)

    monkeypatch.setattr(module, "git", git)
    with pytest.raises(module.Refused, match="push"):
        module.commit(world["main"], world["out"], BRANCH, _git(tree, "rev-parse", "HEAD"))
    assert _tip(world) == first


@pytest.mark.parametrize("branch", ["main", "issue-1576", "wip/rebuild-", "wip/rebuild-1:main"])
def test_the_script_refuses_any_other_branch_too(world: dict, branch: str) -> None:
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "commit", str(world["out"]), branch, world["sha"]],
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert done.returncode == 1
    assert "is not wip/rebuild-<job id>" in done.stderr


def test_the_workflows_own_lines_put_the_commit_on_the_branch(world: dict) -> None:
    """The two script steps as the workflow writes them, in the directories it makes."""
    jobs = _workflow()["jobs"]
    collect = next(s["run"] for s in jobs["rebuild"]["steps"] if "collect" in s.get("run", ""))
    commit = next(s["run"] for s in jobs["commit"]["steps"] if "run" in s)
    main = world["main"]
    shutil.copytree(PARTS, main / "scripts" / "merge_pr")
    for name in ("merge_pr.sh", SCRIPT.name):
        shutil.copy2(REPO / "scripts" / name, main / "scripts" / name)
    (world["tree"] / "golden-catalog" / "stats.json").write_text("rebuilt\n", "utf-8")
    env = {**os.environ, "BRANCH": BRANCH, "SHA": world["sha"]}
    subprocess.run(["bash", "-e", "-c", collect], cwd=main.parent, env=env, check=True)
    world["out"].rename(main / "rebuilt")
    subprocess.run(["bash", "-e", "-c", commit], cwd=main, env=env, check=True)
    assert _git(world["origin"], "show", f"{BRANCH}:golden-catalog/stats.json") == "rebuilt"


def test_the_exit_code_says_whether_the_run_goes_on(world: dict) -> None:
    module = world["module"]
    collect = ["collect", str(world["tree"]), str(world["out"])]
    assert module.main(collect) == 0
    (world["tree"] / "hand.txt").write_text("changed\n", "utf-8")
    assert module.main(collect) == 1
    assert module.main(["collect"]) == 1


def test_an_unreadable_list_of_generated_files_stops_the_run(tmp_path: Path, monkeypatch) -> None:
    module = _load(SCRIPT)
    monkeypatch.setattr(module, "REPO", tmp_path)
    with pytest.raises(subprocess.CalledProcessError):
        module.generated()
