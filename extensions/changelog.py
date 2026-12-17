"""Changelog pages from one file per release.

Replaces ``{{ changelog <product> }}`` in Markdown with every release of the
product, newest first, grouped by major version with one card per minor
version. Each release is ``changelog/<product>/<version>.md`` at
the repository root: front matter with ``version``, ``date``, ``title``,
``milestone`` and, for the integration, ``library``, then the sections of the
release. The heading, the date, the release link and links for ``#123`` and
``@user`` are added here, so the files hold only the text. Wired in
``mkdocs.yml`` as a Markdown extension, with
``extensions/`` on ``PYTHONPATH``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path

from markdown import Extension
from markdown.preprocessors import Preprocessor

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG_DIR = ROOT / "changelog"

REPOSITORIES = {
    "library": "Vaskivskyi/asusrouter",
    "integration": "Vaskivskyi/ha-asusrouter",
}

PLACEHOLDER = re.compile(r"^\{\{ changelog (\w+) \}\}$")
REFERENCE = re.compile(r"(?<![\w/&#\[])#(\d+)\b")
# Issue or pull request in the other repository, as in ``asusrouter#123``
CROSS_REFERENCE = re.compile(r"(?<![\w/\[-])(asusrouter|ha-asusrouter)#(\d+)\b")
MENTION = re.compile(r"(?<![\w/\[])@([A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)\b")
EMPTY_TEXT = "Maintenance release: dependency and development updates only."
# Release files nest lists by 2 spaces, like GitHub; Python-Markdown needs 4
NESTED_ITEM = re.compile(r"^( +)(?=[-*] |\d+\. )")
# Version with an optional pre-release part, as in ``2.0.0b0``
VERSION = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:(a|b|rc)(\d+))?$")
# Pre-release stages in order; a final release sorts after all of them
STAGES = {"a": 0, "b": 1, "rc": 2}
STAGE_FINAL = len(STAGES)
STAGE_LABELS = {"a": "Alpha", "b": "Beta", "rc": "Release candidate"}


@dataclass(frozen=True)
class Release:
    """One release file."""

    version: str
    date: str
    title: str
    milestone: bool
    library: str
    body: str

    @property
    def key(self) -> tuple[int, ...]:
        """Sort key: major, minor, patch, then the pre-release stage and number."""
        match = VERSION.match(self.version)
        if match is None:
            raise ValueError(f"unsupported version {self.version}")
        major, minor, patch, stage, number = match.groups()
        return (
            int(major),
            int(minor),
            int(patch),
            STAGES[stage] if stage else STAGE_FINAL,
            int(number or 0),
        )

    @property
    def stage(self) -> str:
        """Pre-release stage label, empty for a final release."""
        match = VERSION.match(self.version)
        return STAGE_LABELS[match.group(4)] if match and match.group(4) else ""


def parse(path: Path) -> Release:
    """Read a release file: simple ``key: value`` front matter and body."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path}: missing front matter")
    end = text.index("\n---\n", 4)
    meta: dict[str, str] = {}
    for line in text[4:end].splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return Release(
        version=meta["version"],
        date=meta["date"],
        title=meta.get("title", ""),
        milestone=meta.get("milestone", "false") == "true",
        library=meta.get("library", ""),
        body=text[end + 5 :].strip(),
    )


def releases(product: str) -> list[Release]:
    """All releases of a product, newest first."""
    items = [parse(path) for path in (CHANGELOG_DIR / product).glob("*.md")]
    return sorted(items, key=lambda item: item.key, reverse=True)


def link_references(text: str, repository: str) -> str:
    """Link ``#123``, ``asusrouter#123`` and ``@user`` outside inline code."""
    parts = text.split("`")
    for index in range(0, len(parts), 2):
        part = CROSS_REFERENCE.sub(
            r"[\1#\2](https://github.com/Vaskivskyi/\1/issues/\2)", parts[index]
        )
        part = REFERENCE.sub(rf"[#\1](https://github.com/{repository}/issues/\1)", part)
        parts[index] = MENTION.sub(r"[@\1](https://github.com/\1)", part)
    return "`".join(parts)


SECTIONS = {
    "Breaking changes": ("material-alert", "breaking"),
    "New modules": ("material-puzzle-plus", "features"),
    "Features": ("material-star-four-points", "features"),
    "Updated": ("material-update", "features"),
    "Bug fixes": ("material-bug", "fixes"),
    "Under the hood": ("material-cog", "other"),
    "Translations": ("material-translate", "translations"),
}


def sections(lines: list[str]) -> list[str]:
    """Sections as labelled blocks, so the page outline lists only releases."""
    result: list[str] = []
    opened = False
    for line in lines:
        if not line.startswith("### "):
            result.append(NESTED_ITEM.sub(lambda m: m.group(1) * 2, line))
            continue
        label = line[4:].strip()
        icon, kind = SECTIONS.get(label, ("material-circle-small", "other"))
        if opened:
            result += ["", "</div>"]
        result += [
            f'<div class="ar-release-block ar-release-block--{kind}" markdown>',
            "",
            f":{icon}: {label}",
            "{ .ar-release-section }",
        ]
        opened = True
    if opened:
        result += ["", "</div>"]
    return result


def release_lines(release: Release, repository: str, latest: bool) -> list[str]:
    """Markdown lines of one release inside its minor version card."""
    title = release.version
    if release.title:
        title += f" — {release.title}"
    if latest:
        title += ' <span class="ar-badge ar-badge--latest">Latest</span>'
    if release.stage:
        title += f' <span class="ar-badge ar-badge--prerelease">{release.stage}</span>'
    if release.milestone:
        title += ' <span class="ar-badge ar-badge--milestone">Milestone</span>'
    anchor = release.version.replace(".", "-")
    url = f"https://github.com/{repository}/releases/tag/{release.version}"
    meta = f'[{release.date} :fontawesome-brands-github:]({url} "GitHub release")'
    if release.library:
        # Library version the release shipped with, linked to its changelog entry
        anchor_library = release.library.replace(".", "-")
        library = f"library.md#{anchor_library}"
        meta = f'[Library {release.library}]({library} "Library changelog") · {meta}'
    body = link_references(release.body, repository) or EMPTY_TEXT
    return [
        '<div class="ar-release-entry" markdown>',
        '<div class="ar-release-header" markdown>',
        "",
        title,
        f"{{ #{anchor} .ar-release-title }}",
        "",
        meta,
        "{ .ar-changelog-meta }",
        "",
        "</div>",
        "",
        *sections(body.splitlines()),
        "",
        "</div>",
        "",
    ]


def render(product: str) -> list[str]:
    """Markdown lines of all releases: major headings, one card per minor."""
    repository = REPOSITORIES[product]
    items = releases(product)
    # Latest is the newest final release, as on GitHub
    latest = next((item for item in items if not item.stage), None)
    lines: list[str] = []
    for major, major_items in groupby(items, key=lambda item: item.key[0]):
        lines += [f"## {major}.x releases {{ #v{major} }}", ""]
        for (_, minor), group in groupby(major_items, key=lambda item: item.key[:2]):
            lines += [
                '<div class="ar-release" markdown>',
                "",
                f"### {major}.{minor} {{ #v{major}-{minor} }}",
                "",
            ]
            for item in group:
                lines += release_lines(item, repository, item is latest)
            lines += ["</div>", ""]
    return lines


class ChangelogPreprocessor(Preprocessor):
    """Replace changelog placeholders."""

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        for line in lines:
            match = PLACEHOLDER.match(line.strip())
            if match:
                out += render(match.group(1))
            else:
                out.append(line)
        return out


class ChangelogExtension(Extension):
    """Register the changelog preprocessor."""

    def extendMarkdown(self, md) -> None:
        # Before any other preprocessor, so the result is plain Markdown
        md.preprocessors.register(ChangelogPreprocessor(md), "changelog", 100)


def makeExtension(**kwargs) -> ChangelogExtension:
    return ChangelogExtension(**kwargs)
