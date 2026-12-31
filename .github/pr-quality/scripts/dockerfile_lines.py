"""A Dockerfile's stages, base images and installed packages, read from its text (#16294).

Its callers read a Dockerfile and must agree on what it holds:
``scripts/container_images.py`` (the image report, #16293),
``.github/scripts/check_dependency_lines.py`` (the PR gate, #16294) and
``scripts/release_zip.py`` (what an image copies from the release zip, #20519). The gate
runs on a bare Python, so this module imports the standard library only.

Read: continued lines, comments and blank lines inside them, heredocs, the
JSON form of ``RUN``, and ``ARG`` defaults a ``FROM`` names. Not read: an image
named by ``COPY --from=`` or ``RUN --mount=from=``, and a package fetched by
anything but the package managers below (``curl | sh``).
"""

from __future__ import annotations

import dataclasses
import json
import re
from collections.abc import Iterator


@dataclasses.dataclass
class Stage:
    """One ``FROM`` and the ``RUN`` lines under it."""

    number: int  # the FROM's line
    role: str  # its AS name, or "stage N"
    ref: str  # its image; a FROM on an earlier stage holds that stage's
    runs: list[tuple[str, list[str]]] = dataclasses.field(default_factory=list)


def is_dockerfile(name: str) -> bool:
    """``Dockerfile``, ``Dockerfile.<x>`` or ``<x>.Dockerfile``, not its ignore file or a recording."""
    if name.endswith((".dockerignore", ".recorded")):
        return False
    return (
        name == "Dockerfile"
        or name.startswith("Dockerfile.")
        or name.endswith(".Dockerfile")
    )


#: A heredoc's opening, not a here-string (``<<<``) or a shift (``1<<2``).
_HEREDOC = re.compile(r"(?<!<)<<-?\s*([\"']?)([A-Za-z_]\w*)\1")


def _heredoc(line: str, following: list[str]) -> tuple[str, int]:
    """``line`` with its heredoc's commands joined on, and how many lines they took."""
    taken = 0
    for opened in _HEREDOC.finditer(line):
        rest = [raw.strip() for raw in following[taken:]]
        if opened.group(2) in rest:
            end = rest.index(opened.group(2))
            body = "\n".join(r for r in rest[:end] if not r.startswith("#"))
            line += " ; " + body.replace("\\\n", " ").replace("\n", " ; ")
            taken += end + 1
    return line, taken


def logical_lines(text: str) -> Iterator[tuple[int, str, list[str]]]:
    """Each instruction with its first line number and the comment lines directly above it."""
    lines = text.splitlines()
    comments: list[str] = []
    joined, start, skip = "", 0, 0
    for number, raw in enumerate(lines, 1):
        if number <= skip:
            continue
        line = raw.strip()
        if line.startswith("#"):
            if not joined:
                comments.append(line)
            continue  # inside a continued line Docker drops it
        if joined and not line:
            continue
        if not joined:
            start = number
        if line.endswith("\\"):
            joined += line[:-1] + " "
            continue
        whole, taken = _heredoc(joined + line, lines[number:])
        skip = number + taken
        yield start, whole, comments
        joined, comments = "", []
    if joined:
        yield start, joined, comments


_VARIABLE = re.compile(r"\$(?:(\w+)|\{(\w+)(?::?-([^${}]*))?\})")


def _filled(value: str, defaults: dict[str, str]) -> str:
    """``value`` with each variable a default is known for; any other stays as written."""

    def fill(found: re.Match[str]) -> str:
        name = found.group(1) or found.group(2)
        return defaults.get(name, found.group(3) or found.group(0))

    return _VARIABLE.sub(fill, value)


def stages(text: str) -> list[Stage]:
    """The stages of a Dockerfile, in order, each with the ``RUN`` lines under it."""
    defaults: dict[str, str] = {}
    named: dict[str, Stage] = {}
    out: list[Stage] = []
    for number, line, comments in logical_lines(text):
        keyword, rest = (*line.split(None, 1), "", "")[:2]
        keyword = keyword.upper()
        words = [w for w in rest.split() if not w.startswith("--")]
        if keyword == "ARG" and not out:
            for word in words:
                name, equals, value = word.partition("=")
                if equals:  # no default: the FROM keeps ${NAME}
                    defaults[name] = _filled(value.strip("\"'"), defaults)
        elif keyword == "FROM" and words:
            ref = _filled(words[0].strip("\"'"), defaults)
            role = (
                words[2]
                if len(words) == 3 and words[1].upper() == "AS"
                else f"stage {len(out) + 1}"
            )
            earlier = named.get(ref.lower())
            stage = Stage(number, role, earlier.ref if earlier else ref)
            named[role.lower()] = stage
            out.append(stage)
        elif keyword == "RUN" and out:
            out[-1].runs.append((_shell_form(rest), comments))
    return out


def copied(text: str) -> list[tuple[int, str]]:
    """Each path a ``COPY`` or ``ADD`` takes from the build context, with its line.

    Not named: a file of another stage or image (``--from=``), a URL, a heredoc's text
    and a path that holds a variable, which only the build can fill.
    """
    found: list[tuple[int, str]] = []
    for number, line, _ in logical_lines(text):
        keyword, rest = (*line.split(None, 1), "", "")[:2]
        if keyword.upper() not in ("COPY", "ADD") or "<<" in rest:
            continue
        words = rest.split()
        if any(word.startswith("--from=") for word in words):
            continue
        plain = " ".join(word for word in words if not word.startswith("--"))
        found.extend(
            (number, source)
            for source in _shell_form(plain).split()[:-1]
            if "$" not in source
            and not source.startswith("git@")
            and "://" not in source
        )
    return found


def _shell_form(command: str) -> str:
    """``["apt-get", "install", "x"]`` as the words a shell line would hold."""
    try:
        words = json.loads(command)
    except ValueError:
        return command
    return " ".join(map(str, words)) if isinstance(words, list) else command


#: An OS package manager's install verb, then the words it installs.
_OS = re.compile(
    r"\b(?:(?:apt-get|apt|dnf|microdnf|yum)\s(?:.*\s)?install|apk\s(?:.*\s)?add)\s(.*)"
)
#: The same for a language's: only options may stand before the verb, so
#: ``npm run install x`` is a script, not an install.
_LANGUAGE = re.compile(
    r"\b(?:pip[\d.]*|pipx|uv(?:\s+(?:pip|tool))?|npm|pnpm|yarn(?:\s+global)?|gem|cargo|go)"
    r"\s+(?:-\S+\s+(?:[^-\s]\S*\s+)??)*(?:install|add|i)\s(.*)"
)
#: Options whose next word is their value, not a package.
_OS_VALUED = frozenset(
    [
        "-t",
        "--target-release",
        "-o",
        "--option",
        "-c",
        "--config-file",
        "-a",
        "--virtual",
        "-X",
        "--repository",
        "-p",
        "--root",
    ]
)
_LANGUAGE_VALUED = frozenset(
    [
        "-r",
        "--requirement",
        "-c",
        "--constraint",
        "-e",
        "--editable",
        "-i",
        "--index-url",
        "--extra-index-url",
        "--find-links",
        "-t",
        "--target",
        "--prefix",
        "--root",
        "--python",
        "-p",
        "--registry",
        "--version",
    ]
)
_REDIRECT = re.compile(r"\d*>{1,2}(?:&\d|\s*\S+)")


def _packages(
    command: str, manager: re.Pattern[str], valued: frozenset[str]
) -> list[str]:
    names: list[str] = []
    for part in re.split(r"&&|\|\||;|\|", _REDIRECT.sub(" ", command)):
        found = manager.search(part)
        words = found.group(1).split() if found else []
        for before, word in zip(["", *words], words, strict=False):
            word = word.strip("\"'()")
            # A path is this repository's own files, not a package.
            if before not in valued and not word.startswith(("-", ".", "/")):
                names.append(re.split(r"[=<>~!\[]|(?<=.)@", word, maxsplit=1)[0])
    return [name for name in names if name]


def installed(command: str) -> list[str]:
    """The packages a ``RUN`` line's OS package manager installs, without version pins."""
    return _packages(command, _OS, _OS_VALUED)


def language_installed(command: str) -> list[str]:
    """The packages pip, uv, npm and the like install by name, without version pins."""
    return _packages(command, _LANGUAGE, _LANGUAGE_VALUED)


def name_tag(ref: str) -> tuple[str, str]:
    """An image's name and its tag, ``latest`` when it names none; a digest is dropped."""
    name = ref.split("@", 1)[0]
    if ":" in name.rsplit("/", 1)[-1]:
        name, tag = name.rsplit(":", 1)
        return name, tag
    return name, "latest"


def base_image(ref: str) -> str:
    """What a version bump leaves alone: the name and the tag's variant words.

    ``python:3.12-slim`` and ``python:3.13.1-slim@sha256:...`` are one base
    image; ``python:3.12`` and ``python:3.12-alpine`` are two others.
    """
    name, tag = name_tag(ref)
    words = [re.sub(r"^v?\d.*|[\d.]+$", "", word) for word in tag.split("-")]
    return "-".join([f"{name}:", *(w for w in words if w not in ("", "latest"))])
