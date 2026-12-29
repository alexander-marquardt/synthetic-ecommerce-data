#!/usr/bin/env python3
"""The vulnerability gate: a change that brings in a high or critical advisory fails.

The rule: contributing/vulnerability-gate.md, "The vulnerability gate fails a
change that brings in a high or critical advisory, and files one already on
main (#16291, #16471)".

Three subcommands, run by ``.github/workflows/vuln-gate.yaml``:

``pip-audit``
    Runs PyPA's ``pip-audit`` on an exported, hashed requirements file and exits
    0 when it wrote a readable JSON report, findings or none. pip-audit exits 1
    both on findings and on a failed download, so its own exit cannot tell the
    retry wrapper (``.github/scripts/retry.sh``) which one happened; this can. A
    finding is the gate's input, not a reason to fetch again.

``judge``
    Reads the pip-audit report, each npm advisory report (the registry bulk
    envelope ``npm_registry_advisories.py`` writes, or ``npm audit --json``) and
    each image's trivy report (``trivy image --format json``) against the
    checked-in allowlist ``.github/vuln-allowlist.json`` and exits (with
    ``--trivy-db``, the summary first names the DB scanned with by its
    ``UpdatedAt``, #16636):

    * 0: every high, critical or unknown-severity finding is covered by a live
      allowlist entry or is on a package version main already has;
    * 1: a high, critical or unknown-severity finding no entry covers that the
      change brings in, or a stale entry (past its ``expires`` date, or its
      ``issue`` no longer open) that covers one the change brings in. With
      ``--fail-expiring``, and with neither ``--main`` nor a merge base, every
      stale entry fails;
    * 2: the gate could not judge (a report, a lockfile or the allowlist
      unreadable, or an OSV or GitHub lookup that failed three times). Never
      read as clean.

    What a change brings in (#16471). ``--main`` judges main's own tree: every
    finding there is already on main, so none fails, and ``--findings-out``
    writes the blocking ones no entry covers for ``file-advisories``, and the
    covered ones a published fix can clear (:func:`fixable_here`, #16818). A pull
    request or a merge-queue entry passes the package set of its merge base:
    ``--base-uv-lock``, ``--npm-lock`` and ``--base-npm-lock`` per workspace,
    and per image ``--base-image`` (the merge base's image, scanned) or
    ``--unchanged-image`` (the change leaves the image's inputs alone). A
    finding fails only on a package version the merge base lacks; one the base
    has goes to the summary and fails nothing. With none of these (a sister
    repository's caller), every blocking finding no entry covers fails.

    Medium and low findings, and entries that match no finding, go to the job
    summary and fail nothing. An entry that expires within ``WARN_DAYS`` days
    (today up to today + 7, both counted) is a ``::warning::`` and a summary
    section, each day until it expires; it fails nothing, unless
    ``--fail-expiring`` is given: the workflow's daily scheduled run on main
    passes it, so the red run reaches main-ci-alert.yaml a week ahead (#16501).

``file-advisories``
    Files, or rewrites in place, one ``lane:security``,
    ``audience:prism-developer`` issue per source package and fix state the
    given findings files name (``durable_issue.py``): curl's twelve advisories
    are one issue, not twelve (#18476). ``priority:1000`` and
    ``sev:1-critical`` when a change can fix it now (a fix, and a high or
    critical advisory), else ``priority:100``, ``sev:3-latent`` and
    ``client-release-blocker``; a later run raises an open issue only to
    1000, never lowers one. Never ``ci-failure``: no run failed.

Severity. npm advisories carry one. pip-audit's JSON does not, so each Python
advisory's severity is the ``database_specific.severity`` of its GHSA record on
OSV (the id itself or its first GHSA alias). An advisory with no GHSA record, or
one whose record names no severity, is ``unknown`` and blocks like a high: a
security gate that reads "could not tell" as clean fails in the one direction
nothing recovers from. trivy names a severity per finding (the distribution's
own for an OS package); its ``UNKNOWN`` blocks the same way.

An allowlist entry is ``{"advisory", "package", "issue", "expires"}``: an
advisory id (a GHSA, PYSEC or CVE id, any id or alias the report gives), the
package it is in, the ``owner/repo#N`` issue that fixes it, and the last day it
holds (``YYYY-MM-DD``). It covers a finding of that package carrying that id.
An image's OS package also matches by its source package, so one entry for
``util-linux`` covers the CVE in ``libblkid1``, ``libmount1`` and the rest.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess  # noqa: S404  # runs pip-audit and gh, fixed argv, no shell
import sys
import time
import tomllib
import urllib.error
import urllib.request
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import durable_issue  # noqa: E402  # sibling in .github/scripts, on the sys.path insert above
import npm_audit_advisories  # noqa: E402  # sibling in .github/scripts, on the sys.path insert above
import npm_registry_advisories  # noqa: E402  # sibling in .github/scripts, on the sys.path insert above

OSV_VULN_URL = "https://api.osv.dev/v1/vulns/{id}"
BLOCKING = ("critical", "high", "unknown")
# npm's ``moderate`` and GitHub's ``MODERATE`` are the issue's "medium".
_SEVERITY_NAMES = {
    "critical": "critical",
    "high": "high",
    "moderate": "medium",
    "medium": "medium",
    "low": "low",
    "info": "low",
}
_ISSUE = re.compile(r"^(?P<repo>[\w.-]+/[\w.-]+)#(?P<number>[1-9]\d*)$")
_ENTRY_KEYS = ("advisory", "package", "issue", "expires")
ATTEMPTS = 3  # The one issue per source package already on main (#16471, #18476), never
# ci-failure: no run failed. lane:security first: durable_issue finds the open issue under labels[0].
# The audience is the label gate's third group: without it the issue-labels
# workflow adds needs-triage, which the queue skips (#16950).
# ISSUE_LABELS: a change can fix it now, a high or critical advisory with a fix.
ISSUE_LABELS = (
    "lane:security",
    "priority:1000",
    "sev:1-critical",
    "audience:prism-developer",
)
# Any other: no change fixes it today, but a client release waits on it (#18476).
RELEASE_BLOCKER = "client-release-blocker"
RELEASE_BLOCKER_LABELS = (
    "lane:security",
    "priority:100",
    "sev:3-latent",
    "audience:prism-developer",
    "client-release-blocker",
)
# The severities that put an issue with a fix at priority:1000 (#18476).
FIXABLE_NOW = frozenset({"critical", "high"})
# The repository the rule lives in; another one's issue names it in full.
CORE_REPO = "elastic/prism"
_ISSUE_COLUMNS = ("severity", "ecosystem", "package", "version", "fix")
# A finding's fix, as its issue's title names it (#18476).
NO_FIX = "no fix published"
# (ecosystem, PEP 503 package name, installed version): a package a report lists.
type Package = tuple[str, str, str]
# An entry this many days or fewer from its last day is warned about (#16501).
WARN_DAYS = 7


class CannotJudge(Exception):
    """An input or a lookup the gate cannot read: exit 2, never clean."""


def normalise_severity(raw: object) -> str:
    """One of critical, high, medium, low or unknown."""
    return _SEVERITY_NAMES.get(str(raw or "").strip().lower(), "unknown")


def package_key(name: str) -> str:
    """PEP 503's normal form, which leaves an npm name as it is but for case."""
    return re.sub(r"[-_.]+", "-", name).lower()


def lookup_id(ids: Sequence[str]) -> str:
    """The id a person looks up: the GHSA when there is one, else the first."""
    return next((i for i in ids if i.startswith("GHSA-")), ids[0])


@dataclass(frozen=True)
class Finding:
    ecosystem: str
    package: str
    version: str
    ids: tuple[str, ...]
    severity: str
    fix: str
    # An image's OS package: the distribution source package it was built from.
    source: str = ""
    # The image a trivy finding is in (its ``--image`` name); empty for a lockfile's.
    image: str = ""

    @property
    def advisory(self) -> str:
        """The id a person looks up: the GHSA when there is one."""
        return lookup_id(self.ids)

    @property
    def blocking(self) -> bool:
        return self.severity in BLOCKING


@dataclass(frozen=True)
class Entry:
    advisory: str
    package: str
    issue: str
    expires: dt.date

    def covers(self, finding: Finding) -> bool:
        names = {package_key(finding.package)}
        if finding.source:
            names.add(package_key(finding.source))
        return package_key(self.package) in names and self.advisory in finding.ids


@dataclass(frozen=True)
class MergeBase:
    """The package set at the merge base a PR or a queue entry is judged against (#16471)."""

    packages: frozenset[Package] = frozenset()
    # The npm packages the change's own lockfiles resolve: an npm finding names
    # the vulnerable range, not the version installed.
    npm_head: frozenset[Package] = frozenset()
    # Images whose inputs (Dockerfiles, base-image pins, lockfiles) the change leaves alone.
    unchanged_images: frozenset[str] = frozenset()

    def brings_in(self, finding: Finding) -> bool:
        """True when the merge base lacks the package version ``finding`` is on."""
        if finding.image in self.unchanged_images:
            return False
        key = (finding.ecosystem, package_key(finding.package))
        if finding.ecosystem.startswith("npm ("):
            ours = {v for e, n, v in self.npm_head if (e, n) == key}
            theirs = {v for e, n, v in self.packages if (e, n) == key}
            return not ours or not ours <= theirs
        return (*key, finding.version) not in self.packages


@dataclass
class Verdict:
    failures: list[str] = field(default_factory=list)
    allowlisted: list[tuple[Finding, Entry]] = field(default_factory=list)
    reported: list[Finding] = field(default_factory=list)
    unused: list[Entry] = field(default_factory=list)
    failed: list[Finding] = field(default_factory=list)
    # Blocking and on a package version main already has: no entry covers it, or
    # on main's own run one does and a fix is published (#16818).
    on_main: list[Finding] = field(default_factory=list)
    # Live entries whose last day is within WARN_DAYS of today (#16501).
    expiring: list[Entry] = field(default_factory=list)
    # Expired or closed-issue entries that fail nothing on this run (#16875).
    stale: list[Entry] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.failures


def _retrying[T](what: str, call: Callable[[], T]) -> T:
    """``call()``, tried ``ATTEMPTS`` times; the last error is a CannotJudge."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            return call()
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            if attempt == ATTEMPTS:
                raise CannotJudge(f"{what}: {exc}") from exc
            time.sleep(2 * attempt)
    raise AssertionError("unreachable")  # pragma: no cover


def osv_record(advisory_id: str) -> dict[str, Any] | None:
    """The OSV record of ``advisory_id``, or None when OSV has none (404)."""

    def fetch() -> dict[str, Any] | None:
        url = OSV_VULN_URL.format(id=advisory_id)
        try:
            with urllib.request.urlopen(url, timeout=30) as response:  # noqa: S310  # fixed https URL
                record: dict[str, Any] = json.load(response)
                return record
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            raise

    return _retrying(f"OSV lookup of {advisory_id}", fetch)


def severity_from_osv(record: dict[str, Any] | None) -> str:
    """The GHSA severity a record carries, ``unknown`` when it carries none."""
    if not record:
        return "unknown"
    return normalise_severity((record.get("database_specific") or {}).get("severity"))


def npm_patched(finding: Finding) -> bool:
    """True when the OSV record of an npm advisory names a patched version of the package.

    npm's bulk report names the vulnerable range only. No GHSA id, no record, or a
    record with no ``fixed`` event for the package shows no patched version (#16818).
    """
    ghsa = next((i for i in finding.ids if i.startswith("GHSA-")), "")
    record = (osv_record(ghsa) if ghsa else None) or {}
    return any(
        "fixed" in event
        for affected in record.get("affected") or []
        if affected.get("package", {}).get("ecosystem") == "npm"
        and package_key(affected["package"].get("name", ""))
        == package_key(finding.package)
        for span in affected.get("ranges") or []
        for event in span.get("events") or []
    )


def python_findings(
    report: Any, *, lookup: Callable[[str], dict[str, Any] | None] | None = None
) -> list[Finding]:
    """Every advisory in a pip-audit JSON report, its severity read from OSV."""
    lookup = lookup or osv_record
    deps = report.get("dependencies") if isinstance(report, dict) else None
    if not isinstance(deps, list):
        raise CannotJudge(
            "the pip-audit report has no 'dependencies' list, so it is not a "
            "readable result and is not read as a clean tree"
        )
    severities: dict[str, str] = {}
    findings: dict[tuple[str, str], Finding] = {}
    for dep in deps:
        if "vulns" not in dep:
            # pip-audit lists a dependency it skipped (not on PyPI) with a
            # ``skip_reason`` and no ``vulns``: say so rather than pass it.
            print(
                f"::warning::pip-audit skipped {dep.get('name')}: {dep.get('skip_reason')}"
            )
            continue
        for vuln in dep["vulns"]:
            ids = (vuln["id"], *vuln.get("aliases", []))
            ghsa = next((i for i in ids if i.startswith("GHSA-")), None)
            if ghsa is None:
                severity = "unknown"
            else:
                if ghsa not in severities:
                    severities[ghsa] = severity_from_osv(lookup(ghsa))
                severity = severities[ghsa]
            finding = Finding(
                ecosystem="python",
                package=dep["name"],
                version=dep["version"],
                ids=ids,
                severity=severity,
                fix=", ".join(vuln.get("fix_versions") or []) or "none listed",
            )
            findings.setdefault((package_key(finding.package), vuln["id"]), finding)
    return list(findings.values())


def lock_packages(text: str, *, where: str) -> set[Package]:
    """Every package a ``uv.lock`` pins; an empty file (no lockfile at the base) pins none."""
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise CannotJudge(f"{where}: {exc}") from exc
    return {
        ("python", package_key(str(p["name"])), str(p["version"]))
        for p in data.get("package") or []
        if isinstance(p, dict) and p.get("name") and p.get("version")
    }


def npm_packages(lockfile: Any, *, workspace: str) -> set[Package]:
    """Every version a ``package-lock.json`` resolves; ``{}`` (no lockfile) resolves none."""
    if not isinstance(lockfile, dict):
        raise CannotJudge(f"{workspace}: the lockfile is not a JSON object")
    if not lockfile:
        return set()
    try:
        resolved = npm_registry_advisories.lockfile_dependencies(lockfile)
    except ValueError as exc:
        raise CannotJudge(f"{workspace}: {exc}") from exc
    return {
        (f"npm ({workspace})", package_key(name), version)
        for name, versions in resolved.items()
        for version in versions
    }


def npm_findings(report: Any, *, workspace: str) -> list[Finding]:
    """Every advisory in an npm report, by the parser the npm lanes share."""
    try:
        advisories = npm_audit_advisories.parse_report(
            report, workspace=workspace, min_severity="info"
        )
    except ValueError as exc:
        raise CannotJudge(f"{workspace}: {exc}") from exc
    return [
        Finding(
            ecosystem=f"npm ({workspace})",
            package=a.package,
            version=a.vulnerable_range,
            ids=tuple(i for i in (a.ghsa, str(a.advisory_id)) if i),
            severity=normalise_severity(a.severity),
            fix="unknown (see the advisory)",
        )
        for a in advisories
    ]


def _trivy_results(report: Any, *, image: str) -> list[dict[str, Any]]:
    """A trivy schema-2 report's ``Results``; anything else is a CannotJudge."""
    if not isinstance(report, dict) or report.get("SchemaVersion") != 2:
        raise CannotJudge(f"{image}: not a trivy JSON report of schema version 2")
    results = report.get("Results")
    if not isinstance(results, list):
        raise CannotJudge(
            f"{image}: the trivy report has no 'Results' list, so it is not a "
            "readable result and is not read as a clean image"
        )
    return results


def image_findings(report: Any, *, image: str) -> list[Finding]:
    """Every vulnerability in a trivy image report (``SchemaVersion`` 2).

    An OS package's source package comes from the report's package list, which
    trivy's JSON carries by default; a library has none. The ids are trivy's
    ``VulnerabilityID`` and its ``VendorIDs`` (a CVE's GHSA), so a pip-audit
    entry by GHSA covers the same advisory found in the image.
    """
    findings: dict[tuple[str, str, str], Finding] = {}
    for result in _trivy_results(report, image=image):
        sources = {
            (p.get("Identifier") or {}).get("UID"): p.get("SrcName") or ""
            for p in result.get("Packages") or []
        }
        for vuln in result.get("Vulnerabilities") or []:
            uid = (vuln.get("PkgIdentifier") or {}).get("UID")
            status = vuln.get("Status") or "unknown status"
            finding = Finding(
                ecosystem=f"image {image} ({result.get('Type')})",
                package=vuln["PkgName"],
                version=vuln.get("InstalledVersion", ""),
                ids=(vuln["VulnerabilityID"], *(vuln.get("VendorIDs") or [])),
                severity=normalise_severity(vuln.get("Severity")),
                fix=vuln.get("FixedVersion") or f"no fix published ({status})",
                source=sources.get(uid, ""),
                image=image,
            )
            key = (finding.package, finding.version, vuln["VulnerabilityID"])
            findings.setdefault(key, finding)
    return list(findings.values())


def _trivy_version(package: dict[str, Any]) -> str:
    """A trivy package's version as its findings print it: ``epoch:version-release``."""
    version = str(package.get("Version") or "")
    if package.get("Epoch"):
        version = f"{package['Epoch']}:{version}"
    if package.get("Release"):
        version = f"{version}-{package['Release']}"
    return version


def image_packages(report: Any, *, image: str) -> set[Package]:
    """Every package of a trivy report: its package list and each finding's."""
    packages: set[Package] = set()
    for result in _trivy_results(report, image=image):
        ecosystem = f"image {image} ({result.get('Type')})"
        for package in result.get("Packages") or []:
            name = package_key(str(package.get("Name")))
            packages.add((ecosystem, name, _trivy_version(package)))
        for vuln in result.get("Vulnerabilities") or []:
            name = package_key(vuln["PkgName"])
            packages.add((ecosystem, name, vuln.get("InstalledVersion", "")))
    return packages


def standing(verdict: Verdict) -> list[dict[str, Any]]:
    """The blocking findings main files an issue for (``Verdict.on_main``), for ``file-advisories``."""
    return [
        {
            "ecosystem": f.ecosystem,
            "package": f.package,
            "version": f.version,
            "ids": list(f.ids),
            "severity": f.severity,
            "fix": f.fix,
            "source": f.source,
        }
        for f in verdict.on_main
    ]


def load_allowlist(data: Any) -> list[Entry]:
    """The allowlist's entries; any malformed one is a CannotJudge."""
    raw = data.get("entries") if isinstance(data, dict) else None
    if not isinstance(raw, list):
        raise CannotJudge("the allowlist has no 'entries' list")
    entries = []
    for index, item in enumerate(raw):
        where = f"allowlist entry {index}"
        if not isinstance(item, dict) or sorted(item) != sorted(_ENTRY_KEYS):
            raise CannotJudge(
                f"{where} must have exactly the keys {', '.join(_ENTRY_KEYS)}"
            )
        if not _ISSUE.match(str(item["issue"])):
            raise CannotJudge(f"{where}: issue {item['issue']!r} is not owner/repo#N")
        try:
            expires = dt.date.fromisoformat(str(item["expires"]))
        except ValueError as exc:
            raise CannotJudge(f"{where}: expires is not YYYY-MM-DD: {exc}") from exc
        entries.append(
            Entry(str(item["advisory"]), str(item["package"]), item["issue"], expires)
        )
    return entries


def github_issue_state(issue: str) -> str:
    """``open`` or ``closed``, from the GitHub API (``gh``, its token from GH_TOKEN)."""
    repo, _, number = issue.partition("#")  # load_allowlist checked the form
    argv = [
        "gh",
        "api",
        f"repos/{repo}/issues/{number}",
        "--jq",
        ".state",
    ]

    def fetch() -> str:
        proc = subprocess.run(  # noqa: S603  # fixed argv
            argv, check=True, capture_output=True, text=True
        )
        return proc.stdout.strip()

    return _retrying(f"the state of {issue}", fetch)


def judge(
    findings: Iterable[Finding],
    entries: Sequence[Entry],
    *,
    today: dt.date,
    issue_state: Callable[[str], str] | None = None,
    base: MergeBase | None = None,
    on_main: bool = False,
    fail_expiring: bool = False,
) -> Verdict:
    """The verdict on ``findings``; see the module docstring for what fails.

    ``on_main``: the run judges main's own tree, so no finding fails. ``base``:
    a finding fails only when the merge base lacks its package version. A stale
    entry fails the same way: with a base, only over a blocking finding the
    change brings in; on main, only with ``fail_expiring``, the scheduled run (#16875).
    """
    issue_state = issue_state or github_issue_state
    verdict = Verdict()
    findings = list(findings)
    states = {issue: issue_state(issue) for issue in sorted({e.issue for e in entries})}
    for entry in entries:
        name = f"allowlist entry {entry.advisory} ({entry.package}, {entry.issue})"
        reasons: list[str] = []
        if entry.expires < today:
            reasons.append(
                f"{name} expired on {entry.expires}: fix it, or extend it naming why"
            )
        elif entry.expires <= today + dt.timedelta(days=WARN_DAYS):
            verdict.expiring.append(entry)
            if fail_expiring:
                verdict.failures.append(
                    f"{name} expires on {entry.expires}, within {WARN_DAYS} days: "
                    "fix it, or extend it naming why"
                )
        if states[entry.issue] != "open":
            reasons.append(
                f"{name}: {entry.issue} is {states[entry.issue]}, so the entry no longer "
                "names open work: remove it, or name the issue that still fixes it"
            )
        if not reasons:
            continue
        if base is not None:
            brought_in = sorted(
                {
                    f"{f.ecosystem} {f.package} {f.version}"
                    for f in findings
                    if f.blocking and entry.covers(f) and base.brings_in(f)
                }
            )
            if brought_in:
                what = f" (this change brings in {', '.join(brought_in)})"
                verdict.failures += [reason + what for reason in reasons]
            else:
                verdict.stale.append(entry)
        elif on_main and not fail_expiring:
            verdict.stale.append(entry)
        else:
            verdict.failures += reasons
    used: set[Entry] = set()
    for finding in findings:
        cover = next((e for e in entries if e.covers(finding)), None)
        if cover is not None:
            used.add(cover)
        if not finding.blocking:
            verdict.reported.append(finding)
        elif cover is not None:
            verdict.allowlisted.append((finding, cover))
            # The entry keeps the run green; it does not put off the fix (#16818).
            if on_main and fixable_here(finding):
                verdict.on_main.append(finding)
        elif on_main or (base is not None and not base.brings_in(finding)):
            verdict.on_main.append(finding)
        else:
            brought = "this change brings it in: " if base is not None else ""
            verdict.failed.append(finding)
            verdict.failures.append(
                f"{finding.severity} {finding.advisory} in {finding.ecosystem} "
                f"{finding.package} {finding.version} (fixed in {finding.fix}): "
                f"{brought}upgrade it, or allowlist it naming the issue that fixes it"
            )
    verdict.unused = [e for e in entries if e not in used]
    return verdict


def _table(header: str, rows: list[tuple[str, ...]]) -> list[str]:
    cols = header.count("|") - 1
    return [
        header,
        "|" + "---|" * cols,
        *("| " + " | ".join(r) + " |" for r in rows),
        "",
    ]


def render(verdict: Verdict) -> str:
    out = [
        "### Vulnerability gate: "
        + ("passed" if verdict.passed else "FAILED")
        + " (#16291)",
        "",
    ]
    if verdict.failures:
        out += ["Fails the run:", "", *(f"- {f}" for f in verdict.failures), ""]
    if verdict.expiring:
        out.append(
            f"Allowlist entries that expire within {WARN_DAYS} days ({len(verdict.expiring)}): "
            "from the day after its date each fails main's scheduled run and any change "
            "that brings its finding in, so fix it or extend it naming why:"
        )
        out += _table(
            "| advisory | package | issue | expires |",
            [
                (e.advisory, e.package, e.issue, str(e.expires))
                for e in verdict.expiring
            ],
        )
    if verdict.stale:
        out.append(
            "Allowlist entries past their date or naming a closed issue, which "
            f"fail nothing here ({len(verdict.stale)}): no finding each covers is "
            "brought in by a change, and main's scheduled run fails on each (#16875):"
        )
        out += _table(
            "| advisory | package | issue | expires |",
            [(e.advisory, e.package, e.issue, str(e.expires)) for e in verdict.stale],
        )
    if verdict.allowlisted:
        out.append(
            f"Allowlisted ({len(verdict.allowlisted)}), each held by its issue until it expires:"
        )
        out += _table(
            "| severity | advisory | package | issue | expires |",
            [
                (
                    f.severity,
                    f.advisory,
                    f"{f.package} {f.version}",
                    e.issue,
                    str(e.expires),
                )
                for f, e in verdict.allowlisted
            ],
        )
    if verdict.on_main:
        out.append(
            f"Already on main ({len(verdict.on_main)}): main already has each "
            "package version, so none fails a run; main's run files one "
            "issue per source package, at priority:1000 when a high or critical "
            "one has a fix (#16471, #18476); one held by "
            "an entry with a published fix is filed too (#16818):"
        )
        out += _table(
            "| severity | advisory | package | fixed in |",
            [
                (f.severity, f.advisory, f"{f.package} {f.version}", f.fix)
                for f in verdict.on_main
            ],
        )
    if verdict.reported:
        out.append(f"Medium and low ({len(verdict.reported)}), reported only:")
        out += _table(
            "| severity | advisory | package | fixed in |",
            [
                (f.severity, f.advisory, f"{f.package} {f.version}", f.fix)
                for f in verdict.reported
            ],
        )
    if verdict.unused:
        # The dependency and image jobs each judge their own reports, so an
        # entry for the other job's findings is listed here too.
        out += [
            "<details><summary>"
            f"Allowlist entries no finding matched in this job's reports ({len(verdict.unused)}): "
            "an entry no job matches can go once its fix merged"
            "</summary>",
            "",
            *(f"- {e.advisory} ({e.package}, {e.issue})" for e in verdict.unused),
            "",
            "</details>",
            "",
        ]
    return "\n".join(out)


def _core_prefix(repository: str) -> str:
    """What goes before ``#<n>`` in an issue of ``repository`` to name core's issue."""
    return "" if repository == CORE_REPO else CORE_REPO


def fix_state(fix: str) -> str:
    """A finding's fix as its issue's title names it: published, in the advisory, or none."""
    if fix.startswith(NO_FIX) or fix == "none listed":
        return NO_FIX
    if fix.startswith("unknown"):
        return "fix in the advisory"
    return "fix published"


def fixable_here(finding: Finding) -> bool:
    """True when a fix exists and a change in this repository can take it (#16818).

    A library found in an image names no source package. One a lockfile pins is
    reported from that lockfile too; any other came with the base image (the
    setuptools in pip's vendored SBOM, #16380), so its entry still holds it.
    An npm finding's own ``fix`` is always unknown, so its advisory is looked up.
    """
    if finding.image and not finding.source:
        return False
    if finding.ecosystem.startswith("npm ("):
        return npm_patched(finding)
    return fix_state(finding.fix) != NO_FIX


def ecosystem_family(ecosystem: str) -> str:
    """An image finding's package type (``debian``), else the ecosystem's first word."""
    match = re.fullmatch(r"image .* \((?P<type>[^()]+)\)", ecosystem)
    return match["type"] if match else ecosystem.split(" ", 1)[0]


# (ecosystem family, source package, fix state): what one issue tracks (#18476).
type IssueKey = tuple[str, str, str]


@dataclass(frozen=True)
class PackageIssue:
    """One issue ``file_advisories`` files or rewrites: its title, body and labels."""

    title: str
    body: str
    labels: tuple[str, ...]


def issue_labels(state: str, severities: Iterable[str]) -> tuple[str, ...]:
    """The labels of a new issue: priority:1000 only when a change can fix it now (#18476).

    That is a fix (published, or named in the advisory) and a high or critical
    advisory. Anything else, no fix published or only unknown, medium or low
    severities, is priority:100 and a client-release blocker.
    """
    if state != NO_FIX and FIXABLE_NOW & set(severities):
        return ISSUE_LABELS
    return RELEASE_BLOCKER_LABELS


def package_title(key: IssueKey, repository: str = CORE_REPO) -> str:
    """The title of the one issue that tracks ``key`` on ``repository``'s main."""
    family, name, state = key
    core = _core_prefix(repository)
    return (
        f"Vulnerability gate: {family} package {name} ({state}) should be fixed; "
        f"currently main carries its advisories ({core}#16471)"
    )


def package_issues(
    lists: Iterable[Any], *, run_url: str, repository: str = CORE_REPO
) -> list[PackageIssue]:
    """One issue per source package and fix state in ``standing``'s files.

    An image's OS package is filed under the source package it was built from
    (curl and libcurl4t64 are both curl), a finding without one under its own
    name. A file that is not a list, or a finding without its keys, is a
    CannotJudge.
    """
    core = _core_prefix(repository)
    rule = f"{core}'s contributing" if core else "contributing"
    grouped: dict[IssueKey, set[tuple[str, ...]]] = {}
    for data in lists:
        if not isinstance(data, list):
            raise CannotJudge("a findings file is not a list of findings")
        for found in data:
            try:
                key = (
                    ecosystem_family(str(found["ecosystem"])),
                    package_key(str(found.get("source") or found["package"])),
                    fix_state(str(found["fix"])),
                )
                row = (
                    lookup_id(found["ids"]),
                    *(str(found[k]) for k in _ISSUE_COLUMNS),
                )
            except (TypeError, KeyError, IndexError) as exc:
                raise CannotJudge(f"a finding is malformed: {exc!r}") from exc
            grouped.setdefault(key, set()).add(row)
    issues = []
    for key, rows in sorted(grouped.items()):
        family, name, state = key
        count = len({row[0] for row in rows})
        advisories = f"{count} advisor{'y' if count == 1 else 'ies'}"
        labels = issue_labels(state, (row[1] for row in rows))
        if labels == ISSUE_LABELS:
            priority = (
                "Priority 1000: a fix exists and an advisory is high or critical, "
                f"so a change can remove it now ({core}#18476)."
            )
        else:
            priority = (
                f"Priority 100 and `{RELEASE_BLOCKER}`: no change removes it now "
                "(no fix published, or no advisory high or critical), but a client "
                "release waits until it is fixed or allowlisted with a reason and "
                f"an expiry ({core}#18476)."
            )
        if state == NO_FIX:
            close = (
                "To close it: no fixed version is published, so no upgrade "
                "fixes it yet. Allowlist every advisory listed here in one "
                "change, each entry naming this issue, or upgrade once a fix "
                "is published."
            )
        else:
            close = (
                "To close it: upgrade the package, or its base image, to a "
                "version without these advisories. An allowlist entry does not "
                "close it, unless the package is a library only an image holds "
                "or an npm package whose advisory names no patched version "
                f"({core}#16818)."
            )
        body = [
            f"The vulnerability gate's run on main ({run_url}) finds {advisories} "
            f"of {family} package {name} ({state}) on package versions main "
            "already has. It fails no run, since no change brought them in, so "
            f"this issue is how they get fixed ({core}#16471). One issue per "
            "source package and fix state: each main run that still finds "
            "them rewrites this body, and an advisory found later is added "
            f"to it ({core}#18476).",
            "",
            *_table(
                "| advisory | severity | where | package | version | fixed in |",
                sorted(rows),
            ),
            f"{close} {priority} The rule: {rule}/vulnerability-gate.md, "
            '"The vulnerability gate fails a change that brings in a high or '
            f'critical advisory, and files one already on main ({core}#16291, {core}#16471)".',
        ]
        issues.append(
            PackageIssue(package_title(key, repository), "\n".join(body), labels)
        )
    return issues


def raise_if_fixable(
    issue: PackageIssue, open_issue: dict[str, object] | None, run: durable_issue.Runner
) -> bool:
    """Raise the open issue to priority:1000 when it now has a fix and a high or critical advisory.

    The one change a later run makes to an open issue's labels: never a lower
    priority, and never a raise for an advisory no change can fix (#18476).
    """
    if open_issue is None or issue.labels != ISSUE_LABELS:
        return False
    raw = open_issue.get("labels")
    held = {
        str(label.get("name") if isinstance(label, dict) else label)
        for label in (raw if isinstance(raw, list) else [])
    }
    if "priority:1000" in held:
        return False
    add = [label for label in ISSUE_LABELS if label not in held]
    drop = sorted(held & (set(RELEASE_BLOCKER_LABELS) - set(ISSUE_LABELS)))
    cmd = [
        "gh",
        "issue",
        "edit",
        str(open_issue["number"]),
        "--add-label",
        ",".join(add),
    ]
    run([*cmd, *(["--remove-label", ",".join(drop)] if drop else [])])
    return True


def file_advisories(
    paths: Sequence[Path],
    *,
    run_url: str,
    repository: str = CORE_REPO,
    runner: durable_issue.Runner | None = None,
) -> list[str]:
    """File, or rewrite in place, one issue per source package; reads every file first.

    A new issue takes :func:`issue_labels`; an open one keeps its labels but
    for :func:`raise_if_fixable`. The ``client-release-blocker`` label is made
    before the first issue that needs it, so a repository without it files.
    """
    run: durable_issue.Runner = durable_issue._run if runner is None else runner
    issues = package_issues(
        [_read_json(str(p)) for p in paths], run_url=run_url, repository=repository
    )
    outcomes = []
    label_made = False
    for issue in issues:
        found = durable_issue.find_open_issue(
            title=issue.title, labels=issue.labels, runner=run
        )
        raised = raise_if_fixable(issue, found, run)
        if found is None and RELEASE_BLOCKER in issue.labels and not label_made:
            run(
                [
                    "gh",
                    "label",
                    "create",
                    RELEASE_BLOCKER,
                    "--force",
                    "--color",
                    "FBCA04",
                    "--description",
                    "Fixed or allowlisted before a client release (#18476)",
                ]
            )
            label_made = True
        outcome = durable_issue.file_or_update_issue(
            issue.body, title=issue.title, labels=issue.labels, runner=run
        )
        outcomes.append(f"{outcome}, raised to priority:1000" if raised else outcome)
    return outcomes


def _pair(spec: str, flag: str) -> tuple[str, str]:
    """``NAME=PATH`` split; any other form is a CannotJudge."""
    name, sep, path = spec.partition("=")
    if not sep:
        raise CannotJudge(f"{flag} {spec!r} is not NAME=PATH")
    return name, path


def merge_base(args: argparse.Namespace) -> MergeBase:
    """The merge base's package set the judge arguments name (#16471)."""
    packages: set[Package] = set()
    for path in args.base_uv_lock:
        try:
            text = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            raise CannotJudge(f"{path}: {exc}") from exc
        packages |= lock_packages(text, where=path)
    for spec in args.base_npm_lock:
        workspace, path = _pair(spec, "--base-npm-lock")
        packages |= npm_packages(_read_json(path), workspace=workspace)
    for spec in args.base_image:
        image, path = _pair(spec, "--base-image")
        packages |= image_packages(_read_json(path), image=image)
    head: set[Package] = set()
    for spec in args.npm_lock:
        workspace, path = _pair(spec, "--npm-lock")
        head |= npm_packages(_read_json(path), workspace=workspace)
    return MergeBase(
        frozenset(packages), frozenset(head), frozenset(args.unchanged_image)
    )


def trivy_db_line(metadata: Any) -> str:
    """The line naming the trivy DB a scan used, read from the ``metadata.json``
    trivy writes beside it (#16636).

    The cache key names only the day the DB was cached, and a key that misses
    restores an older day's DB that trivy then replaces, so the log never said
    which DB a red scan read. Its ``UpdatedAt`` does: a finding no commit
    brought in shows as a DB published after the last green run's.
    """
    if not isinstance(metadata, dict) or not isinstance(metadata.get("UpdatedAt"), str):
        raise CannotJudge("the trivy DB metadata names no UpdatedAt")
    nxt = metadata.get("NextUpdate") or "unknown"
    got = metadata.get("DownloadedAt") or "unknown"
    return (
        f"Trivy DB: published {metadata['UpdatedAt']}, "
        f"next update {nxt}, downloaded {got}"
    )


def _read_json(path: str) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise CannotJudge(f"{path}: {exc}") from exc


def run_pip_audit(argv: Sequence[str], out: Path) -> int:
    """Run pip-audit; 0 when ``out`` then holds a readable report."""
    out.unlink(missing_ok=True)
    proc = subprocess.run(  # noqa: S603  # argv from the workflow
        [*argv, "--format", "json", "--output", str(out)], check=False
    )
    try:
        report = json.loads(out.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(
            f"::error::pip-audit exited {proc.returncode} and wrote no readable report: {exc}"
        )
        return proc.returncode or 1
    if not isinstance(report, dict) or "dependencies" not in report:
        print(
            f"::error::pip-audit exited {proc.returncode} and its report has no dependencies list"
        )
        return proc.returncode or 1
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser(
        "pip-audit", help="run pip-audit; 0 when it wrote a readable report"
    )
    audit.add_argument("--out", required=True, type=Path)
    audit.add_argument(
        "pip_audit", nargs=argparse.REMAINDER, help="-- then pip-audit's argv"
    )
    run = sub.add_parser("judge", help="judge the reports against the allowlist")
    run.add_argument("--allowlist", required=True)
    # Once per locked set: a sister repository may hold more than one uv.lock.
    run.add_argument(
        "--pip-audit",
        dest="pip_audit_reports",
        action="append",
        default=[],
        metavar="REPORT",
    )
    run.add_argument("--npm", action="append", default=[], metavar="WORKSPACE=REPORT")
    run.add_argument("--image", action="append", default=[], metavar="IMAGE=REPORT")
    run.add_argument("--summary", help="append the markdown summary here")
    run.add_argument(
        "--trivy-db",
        metavar="METADATA",
        help="the metadata.json of the trivy DB the images were scanned with: "
        "its UpdatedAt heads the summary (#16636)",
    )
    run.add_argument("--today", type=dt.date.fromisoformat, default=None)
    run.add_argument(
        "--main",
        action="store_true",
        help="judge main's own tree: no finding fails (#16471)",
    )
    run.add_argument(
        "--findings-out", type=Path, help="write the blocking findings already on main"
    )
    run.add_argument(
        "--base-uv-lock",
        action="append",
        default=[],
        metavar="LOCK",
        help="the merge base's uv.lock (an empty file: it had none)",
    )
    run.add_argument(
        "--npm-lock", action="append", default=[], metavar="WORKSPACE=LOCK"
    )
    run.add_argument(
        "--base-npm-lock",
        action="append",
        default=[],
        metavar="WORKSPACE=LOCK",
        help="the merge base's package-lock.json ({}: it had none)",
    )
    run.add_argument(
        "--base-image", action="append", default=[], metavar="IMAGE=REPORT"
    )
    run.add_argument("--unchanged-image", action="append", default=[], metavar="IMAGE")
    filer = sub.add_parser(
        "file-advisories",
        help="file or update one issue per source package already on main",
    )
    filer.add_argument("--run-url", required=True)
    filer.add_argument(
        "--repository", default=CORE_REPO, help="the repository the issues are filed in"
    )
    filer.add_argument("findings", nargs="*", type=Path)
    run.add_argument(
        "--fail-expiring",
        action="store_true",
        help="fail on an entry within the warning window (the daily scheduled run)",
    )
    args = parser.parse_args(argv)

    if args.command == "pip-audit":
        command = [a for a in args.pip_audit if a != "--"]
        if not command:
            parser.error("pip-audit needs the command after --")
        return run_pip_audit(command, args.out)
    if args.command == "file-advisories":
        try:
            outcomes = file_advisories(
                args.findings, run_url=args.run_url, repository=args.repository
            )
        except CannotJudge as exc:
            print(
                f"::error::the findings could not be read, so nothing was filed: {exc}"
            )
            return 2
        for outcome in outcomes:
            print(outcome)
        return 0
    based = any(
        (
            args.base_uv_lock,
            args.npm_lock,
            args.base_npm_lock,
            args.base_image,
            args.unchanged_image,
        )
    )
    if args.main and based:
        parser.error("--main judges main's own tree, which has no merge base")

    try:
        findings: list[Finding] = []
        for path in args.pip_audit_reports:
            findings += python_findings(_read_json(path))
        for spec in args.npm:
            workspace, sep, path = spec.partition("=")
            if not sep:
                raise CannotJudge(f"--npm {spec!r} is not WORKSPACE=REPORT")
            findings += npm_findings(_read_json(path), workspace=workspace)
        for spec in args.image:
            image, sep, path = spec.partition("=")
            if not sep:
                raise CannotJudge(f"--image {spec!r} is not IMAGE=REPORT")
            findings += image_findings(_read_json(path), image=image)
        entries = load_allowlist(_read_json(args.allowlist))
        db = trivy_db_line(_read_json(args.trivy_db)) if args.trivy_db else None
        base = merge_base(args) if based else None
        verdict = judge(
            findings,
            entries,
            today=args.today or dt.datetime.now(dt.UTC).date(),
            base=base,
            on_main=args.main,
            fail_expiring=args.fail_expiring,
        )
    except CannotJudge as exc:
        print(
            f"::error::vulnerability gate could not judge, so this run is NOT VALIDATED: {exc}"
        )
        return 2
    if args.findings_out:
        args.findings_out.parent.mkdir(parents=True, exist_ok=True)
        args.findings_out.write_text(
            json.dumps(standing(verdict), indent=1) + "\n", encoding="utf-8"
        )
    summary = render(verdict)
    if db:
        heading, _, rest = summary.partition("\n")
        summary = f"{heading}\n\n{db}\n{rest}"
    print(summary)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as handle:
            handle.write(summary + "\n")
    for entry in verdict.expiring:
        print(
            f"::warning::allowlist entry {entry.advisory} ({entry.package}, {entry.issue}) "
            f"expires on {entry.expires}, and main's scheduled run fails the day after: "
            "fix it, or extend it naming why"
        )
    if verdict.stale:
        print(
            f"::warning::{len(verdict.stale)} allowlist entries are past their date or "
            "name a closed issue, and fail nothing here: main's scheduled run fails "
            "on each (#16875)"
        )
    for failure in verdict.failures:
        print(f"::error::{failure}")
    return 0 if verdict.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
