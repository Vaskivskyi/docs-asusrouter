"""Firmware limitation notes on the library module pages.

Each group of ``docs/help/firmware-limitations.md`` is a heading with the
module name as its anchor, e.g. ``## WiFi {#wifi}``. A module page is found
by its ``asusrouter.modules.<name>`` line: when a group has that name, a note
linking to the group is added after the line.

Wired in ``mkdocs.yml`` as a Markdown extension, with ``extensions/`` on
``PYTHONPATH``.
"""

from __future__ import annotations

import re
from pathlib import Path

from markdown import Extension
from markdown.preprocessors import Preprocessor

LIMITATIONS = (
    Path(__file__).resolve().parent.parent / "docs" / "help" / "firmware-limitations.md"
)
# Relative to a page in docs/library/modules/
LINK = "../../help/firmware-limitations.md"

_GROUP_RE = re.compile(r"^## .+\{#([a-z_]+)\}\s*$", re.MULTILINE)
_MODULE_RE = re.compile(r"^`asusrouter\.modules\.([a-z_]+)`$")


def groups() -> set[str]:
    """Module names with a group of firmware limitations."""
    # Read on every page, so the live preview follows edits of the page
    return set(_GROUP_RE.findall(LIMITATIONS.read_text(encoding="utf-8")))


class FirmwareLimitationsPreprocessor(Preprocessor):
    """Add the note after the module line of a module page."""

    def run(self, lines: list[str]) -> list[str]:
        for index, line in enumerate(lines):
            # The build keeps the `\r` of CRLF line endings
            match = _MODULE_RE.match(line.rstrip())
            if match is None:
                continue
            name = match.group(1)
            if name not in groups():
                return lines
            note = [
                "",
                '!!! note "Firmware limitations"',
                "",
                (
                    "    Some behaviour of this module comes from the firmware and"
                    f" cannot be changed, see [Firmware limitations]({LINK}#{name})"
                ),
            ]
            return lines[: index + 1] + note + lines[index + 1 :]
        return lines


class FirmwareLimitationsExtension(Extension):
    """Register the note preprocessor."""

    def extendMarkdown(self, md) -> None:
        md.preprocessors.register(
            FirmwareLimitationsPreprocessor(md), "firmware_limitations", 90
        )


def makeExtension(**kwargs) -> FirmwareLimitationsExtension:
    return FirmwareLimitationsExtension(**kwargs)
