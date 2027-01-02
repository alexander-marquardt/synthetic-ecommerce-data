"""An entry of the fill floor's exceptions file names an issue that is still open (gen#1373).

``scripts/check_fill_exceptions_1373.py`` asks GitHub for the state of each issue the file names.
These tests hand it recorded answers, so none of them needs the network.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_fill_exceptions_1373 as check  # noqa: E402
import local_ci_jobs  # noqa: E402

HAT = {"kit": "kit", "type": "Hat", "shape": "hat", "area": 0.2, "issue": 1198}
BOOT = {"kit": "kit", "type": "Boot", "shape": "boot", "area": 0.1, "issue": 1190}
NOT_FOUND = {"type": "NOT_FOUND", "path": ["repository", "i1198"]}


def _file(tmp_path: Path, *redraw: dict) -> Path:
    path = tmp_path / "exceptions.json"
    named = {"kit": "kit", "type": "Razor", "shape": "razor", "area": 0.1, "test": "tests/t.py"}
    path.write_text(json.dumps({"floor": 0.5, "redraw": redraw, "named_floor": [named]}))
    return path


def _gh(
    tmp_path: Path, monkeypatch, states: dict[int, str | None], errors=(), code: int = 0
) -> Path:
    """Put a ``gh`` on ``PATH`` that answers as GitHub does, so the script's own call runs.

    The returned file gets one line, the arguments as JSON, each time ``gh`` runs.
    """
    issues = {f"i{n}": None if s is None else {"state": s} for n, s in states.items()}
    body = {"data": {"repository": issues}, **({"errors": list(errors)} if errors else {})}
    log = tmp_path / "gh-calls"
    gh = tmp_path / "gh"
    gh.write_text(
        f"#!{sys.executable}\n"
        "import json, sys\n"
        f"open({str(log)!r}, 'a').write(json.dumps(sys.argv[1:]) + '\\n')\n"
        f"sys.stdout.write({json.dumps(body)!r})\n"
        "sys.stderr.write('gh: an error\\n')\n"
        f"sys.exit({code})\n"
    )
    gh.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path), prepend=os.pathsep)
    return log


def test_an_entry_whose_issue_has_closed_fails_and_is_named(tmp_path, monkeypatch, capsys):
    _gh(tmp_path, monkeypatch, {1198: "CLOSED", 1190: "OPEN"})
    assert check.main(["--file", str(_file(tmp_path, HAT, BOOT))]) == 1
    out = capsys.readouterr().out
    assert "#1198 is closed" in out and "Hat (hat)" in out
    assert "1190" not in out and "Boot" not in out


def test_an_entry_whose_issue_does_not_exist_fails(tmp_path, monkeypatch, capsys):
    """GitHub answers a missing number, or a pull request's, with null; ``gh`` then exits 1."""
    _gh(tmp_path, monkeypatch, {1198: None, 1190: "OPEN"}, errors=[NOT_FOUND], code=1)
    assert check.main(["--file", str(_file(tmp_path, HAT, BOOT))]) == 1
    assert "#1198 is not an issue" in capsys.readouterr().out


def test_the_real_file_passes_while_every_issue_it_names_is_open(tmp_path, monkeypatch, capsys):
    named = {e["issue"] for e in json.loads(check.EXCEPTIONS.read_text())["redraw"]}
    log = _gh(tmp_path, monkeypatch, dict.fromkeys(named, "OPEN"))
    assert check.main([]) == 0
    assert f"{len(named)} issues" in capsys.readouterr().out
    calls = log.read_text().splitlines() if log.exists() else []
    assert len(calls) == (1 if named else 0)
    assert [n for n in named if f"issue(number: {n})" not in " ".join(json.loads(calls[0]))] == []


def test_a_file_with_no_redraw_left_passes_and_asks_github_nothing(tmp_path, monkeypatch, capsys):
    """The list only shrinks, and GitHub refuses a query that asks for no issue."""
    log = _gh(tmp_path, monkeypatch, {}, code=1)
    assert check.main(["--file", str(_file(tmp_path))]) == 0
    assert "all 0 issues" in capsys.readouterr().out
    assert not log.exists()


def test_an_answer_that_could_not_be_read_is_not_a_closed_issue(tmp_path, monkeypatch, capsys):
    """Another GraphQL error, then a ``gh`` that failed and named none."""
    for errors in ([{"type": "RATE_LIMITED"}], []):
        _gh(tmp_path, monkeypatch, {1198: None}, errors=errors, code=1)
        assert check.main(["--file", str(_file(tmp_path, HAT))]) == 2, errors
        out = capsys.readouterr().out
        assert out.endswith("states from GitHub: gh: an error\n"), errors
        assert "could not read" in out, errors


def test_a_repository_github_does_not_find_is_not_a_closed_issue(tmp_path, monkeypatch, capsys):
    def run(cmd, **_):
        body = {"data": {"repository": None}, "errors": [{"type": "NOT_FOUND"}]}
        return subprocess.CompletedProcess(cmd, 1, json.dumps(body), "gh: no repository")

    monkeypatch.setattr(check.subprocess, "run", run)
    assert check.main(["--file", str(_file(tmp_path, HAT))]) == 2
    assert "no repository" in capsys.readouterr().out


def test_an_answer_that_is_not_json_is_not_a_closed_issue(tmp_path, monkeypatch, capsys):
    def run(cmd, **_):
        return subprocess.CompletedProcess(cmd, 1, "", "gh: HTTP 502")

    monkeypatch.setattr(check.subprocess, "run", run)
    assert check.main(["--file", str(_file(tmp_path, HAT))]) == 2
    assert "HTTP 502" in capsys.readouterr().out


def test_a_local_run_of_the_pull_request_checks_leaves_the_scheduled_one_out():
    jobs = local_ci_jobs.load_jobs(ROOT / ".github" / "workflows")
    assert "lint" in jobs and "fill-exceptions" not in jobs


def test_the_help_says_what_the_check_refuses():
    done = subprocess.run(
        [sys.executable, check.__file__, "--help"], capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr
    assert "Refuse a fill-floor exception" in " ".join(done.stdout.split())
