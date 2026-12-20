"""Roadmap timeline from ``roadmap.yml``.

Replaces ``{{ roadmap }}`` in Markdown with a timeline of features, one row
each: the feature on the line, the library release on the left and the
integration release on the right, newest first. Each item of
``roadmap.yml`` names a released version, ``dev`` or ``planned`` per product,
and ``milestone: true`` highlights it.
Released items take their date from the changelog file of that version, so a
version without a release file is an error. Wired in ``mkdocs.yml`` as a
Markdown extension, with ``extensions/`` on ``PYTHONPATH``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml
from markdown import Extension
from markdown.preprocessors import Preprocessor

from changelog import CHANGELOG_DIR, parse

ROOT = Path(__file__).resolve().parent.parent
ROADMAP = ROOT / "roadmap.yml"

PLACEHOLDER = re.compile(r"^\{\{ roadmap \}\}$")
PRODUCTS = ("library", "integration")
# Groups above the released years, in page order
STATUSES = {"planned": "Planned", "dev": "dev"}


@dataclass(frozen=True)
class Side:
    """One product of a feature: released, in development or planned."""

    status: str
    version: str = ""
    date: str = ""


@dataclass(frozen=True)
class Feature:
    """One row of the timeline."""

    title: str
    sides: dict[str, Side]
    milestone: bool = False

    @property
    def first(self) -> str:
        """Date of the first release, empty when not released."""
        return min((s.date for s in self.sides.values() if s.date), default="")

    @property
    def group(self) -> str:
        """Timeline group: the year of the first release, or a status."""
        if self.first:
            return self.first[:4]
        statuses = {side.status for side in self.sides.values()}
        return STATUSES["dev"] if "dev" in statuses else STATUSES["planned"]


def release_date(product: str, version: str) -> str:
    """Date of a release from its changelog file."""
    path = CHANGELOG_DIR / product / f"{version}.md"
    if not path.exists():
        raise ValueError(f"roadmap.yml: no {product} release {version}")
    return parse(path).date


def features() -> list[Feature]:
    """Planned, then in development, then released features newest first."""
    items = yaml.safe_load(ROADMAP.read_text(encoding="utf-8")) or []
    result: list[Feature] = []
    for item in items:
        sides: dict[str, Side] = {}
        for product in PRODUCTS:
            value = item.get(product)
            if value is None:
                continue
            value = str(value)
            if value in STATUSES:
                sides[product] = Side(value)
            else:
                sides[product] = Side("released", value, release_date(product, value))
        result.append(Feature(item["title"], sides, bool(item.get("milestone"))))
    groups = list(STATUSES.values())
    upcoming = sorted(
        (f for f in result if not f.first),
        # Milestones first within a group
        key=lambda f: (groups.index(f.group), not f.milestone, f.title),
    )
    done = sorted((f for f in result if f.first), key=lambda f: f.first, reverse=True)
    return upcoming + done


def side_lines(product: str, side: Side | None, group: str) -> list[str]:
    """Markdown lines of one product of a row."""
    lines = [f'<div class="ar-timeline-side ar-timeline-side--{product}" markdown>', ""]
    if side is not None and side.status == "released":
        anchor = side.version.replace(".", "-")
        lines += [
            f"[{side.version} · {side.date}](changelog/{product}.md#{anchor})",
            "{ .ar-timeline-meta }",
            "",
        ]
    # The group heading already names the status shared by the whole row
    elif side is not None and STATUSES[side.status] != group:
        lines += [f'<p class="ar-timeline-meta">{STATUSES[side.status]}</p>', ""]
    return [*lines, "</div>", ""]


def render() -> list[str]:
    """Markdown lines of the timeline: one row per feature."""
    lines = [
        '<div class="ar-timeline" markdown>',
        "",
        (
            '<div class="ar-timeline-head"><span>Library</span><span></span>'
            "<span>Integration</span></div>"
        ),
        "",
    ]
    group = None
    for feature in features():
        if feature.group != group:
            group = feature.group
            lines += [f'<div class="ar-timeline-group">{group}</div>', ""]
        library, integration = (feature.sides.get(product) for product in PRODUCTS)
        css = "ar-timeline-feature"
        if feature.milestone:
            css += " ar-timeline-feature--milestone"
        lines += [
            '<div class="ar-timeline-row" markdown>',
            "",
            *side_lines("library", library, group),
            f'<div class="{css}">{feature.title}</div>',
            "",
            *side_lines("integration", integration, group),
            "</div>",
            "",
        ]
    return [*lines, "</div>", ""]


class RoadmapPreprocessor(Preprocessor):
    """Replace the roadmap placeholder."""

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        for line in lines:
            if PLACEHOLDER.match(line.strip()):
                out += render()
            else:
                out.append(line)
        return out


class RoadmapExtension(Extension):
    """Register the roadmap preprocessor."""

    def extendMarkdown(self, md) -> None:
        # Before any other preprocessor, so the result is plain Markdown
        md.preprocessors.register(RoadmapPreprocessor(md), "roadmap", 1000)


def makeExtension(**kwargs) -> RoadmapExtension:
    return RoadmapExtension(**kwargs)
