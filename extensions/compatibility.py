"""Home Assistant compatibility of the integration releases.

Replaces ``{{ compatibility }}`` in Markdown with a timeline in the style of
the roadmap: one row per integration release on the line, newest first, the
minimum Home Assistant version on the left and, on the right, the Home
Assistant releases and `dev` commits where it works next to the core ASUSWRT
integration.
Patches of one minor version stay close, a new minor version leaves a gap
and a new major version starts a group. ``compatibility.yml`` is written by
``scripts/compatibility_update.py``. Wired in ``mkdocs.yml`` as a Markdown
extension, with ``extensions/`` on ``PYTHONPATH``.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml
from markdown import Extension
from markdown.preprocessors import Preprocessor
from packaging.version import Version

from changelog import CHANGELOG_DIR, STAGE_LABELS, parse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "compatibility.yml"

PLACEHOLDER = re.compile(r"^\{\{ compatibility \}\}$")
CORE = "https://github.com/home-assistant/core"


def release_link(tag: str) -> str:
    return f'<a href="{CORE}/releases/tag/{tag}">{tag}</a>'


def commit_link(sha: str, date: str) -> str:
    return f'<a href="{CORE}/commit/{sha}" title="{date}"><code>{sha[:7]}</code></a>'


def badge(text: str, *, empty: bool = False) -> str:
    css = "ar-compat-badge ar-compat-badge--none" if empty else "ar-compat-badge"
    return f'<span class="{css}">{text}</span>'


def line(label: str, badges: list[str]) -> str:
    """One line of the right side: its label, then each range."""
    return (
        f'<div class="ar-compat-line"><span class="ar-compat-label">{label}</span>'
        f'<span class="ar-compat-ranges">{"".join(badges)}</span></div>'
    )


def releases(ranges: list[dict]) -> list[str]:
    """Badges of the releases: lowest release to highest stable."""
    if not ranges:
        return [badge("conflict", empty=True)]
    result = []
    # Newest first, as the releases
    for item in reversed(ranges):
        if item["to"] is None:
            end = "beta only"
        else:
            end = release_link(item["to"]) + (" (latest)" if item["latest"] else "")
        result.append(badge(f"{release_link(item['from'])} → {end}"))
    return result


def dev(ranges: list[dict]) -> list[str]:
    """Badges of the dev commits: first commit to the one that ended it."""
    if not ranges:
        return [badge("conflict", empty=True)]
    result = []
    # Newest first, as the releases
    for item in reversed(ranges):
        # A range without a first commit began before ASUSWRT used the library
        begin = (
            "earlier"
            if item["from"] is None
            else commit_link(item["from"], item["from_date"])
        )
        end = "now" if item["to"] is None else commit_link(item["to"], item["to_date"])
        result.append(badge(f"{begin} → {end}"))
    return result


def minimum(version: str | None) -> str:
    """Badge of the minimum Home Assistant version of a release."""
    if version is None:
        return badge("no minimum", empty=True)
    return badge(f"<code>{version}</code> or newer")


def release(item: dict) -> str:
    """The release on the line: version, date and pre-release stage."""
    version = item["version"]
    name = f"<strong>{version}</strong>"
    path = CHANGELOG_DIR / "integration" / f"{version}.md"
    # A release without its changelog yet is listed without the link
    if path.exists():
        anchor = version.replace(".", "-")
        name = f'<a href="../changelog/integration/#{anchor}">{name}</a>'
        name += f' <span class="ar-compat-date">{parse(path).date}</span>'
    css = "ar-compat-release"
    if pre := Version(version).pre:
        css += " ar-compat-release--prerelease"
        name += f' <span class="ar-badge ar-badge--prerelease">{STAGE_LABELS[pre[0]]}</span>'
    return f'<div class="{css}">{name}</div>'


def spacing(previous: Version | None, current: Version) -> str:
    """Gap above a row: none for a patch, more for a new minor version."""
    if previous is None or previous.major != current.major:
        return ""
    if previous.release[:2] != current.release[:2]:
        return " ar-compat-row--minor"
    return ""


def render() -> list[str]:
    """HTML lines of the timeline."""
    data = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    head = (
        '<div class="ar-compat-head"><span>Home Assistant</span>'
        "<span>AsusRouter</span><span>Simultaneously with ASUSWRT integration</span></div>"
    )
    lines = ['<div class="ar-compat">', head]
    previous: Version | None = None
    for item in data["integration"]:
        current = Version(item["version"])
        if previous is None or previous.major != current.major:
            lines.append(f'<div class="ar-timeline-group">{current.major}.x</div>')
        left = minimum(item.get("homeassistant"))
        right = line("Releases", releases(item["releases"])) + line(
            "Dev", dev(item["dev"])
        )
        lines += [
            f'<div class="ar-compat-row{spacing(previous, current)}">',
            f'<div class="ar-compat-side ar-compat-side--minimum">{left}</div>',
            release(item),
            f'<div class="ar-compat-side ar-compat-side--asuswrt">{right}</div>',
            "</div>",
        ]
        previous = current
    return [*lines, "</div>", ""]


class CompatibilityPreprocessor(Preprocessor):
    """Replace the compatibility placeholder."""

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        for line in lines:
            if PLACEHOLDER.match(line.strip()):
                out += render()
            else:
                out.append(line)
        return out


class CompatibilityExtension(Extension):
    """Register the compatibility preprocessor."""

    def extendMarkdown(self, md) -> None:
        # Before any other preprocessor, so the result is plain Markdown
        md.preprocessors.register(CompatibilityPreprocessor(md), "compatibility", 1000)


def makeExtension(**kwargs) -> CompatibilityExtension:
    return CompatibilityExtension(**kwargs)
