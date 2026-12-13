"""Confirmed device count from the device registry.

Replaces ``{{ confirmed_models }}`` in Markdown with the number of models
confirmed by users, rounded down to the nearest ten below the count, e.g.
75 -> 70 and 80 -> 70, so the text can read "more than 70 models".

The registry is ``devices/*.json``, read once per build. Wired in
``mkdocs.yml`` as a Markdown extension, with ``extensions/`` on ``PYTHONPATH``.
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path

from markdown import Extension
from markdown.preprocessors import Preprocessor

REGISTRY = Path(__file__).resolve().parent.parent / "devices"
PLACEHOLDER = "{{ confirmed_models }}"


@cache
def confirmed_models() -> int:
    """Confirmed model count, rounded down below the count to a ten."""
    count = sum(
        1
        for path in REGISTRY.glob("*.json")
        if json.loads(path.read_text(encoding="utf-8")).get("status") == "confirmed"
    )
    return max(count - 1, 0) // 10 * 10


class DeviceCountPreprocessor(Preprocessor):
    """Fill the confirmed model placeholder."""

    def run(self, lines: list[str]) -> list[str]:
        if not any(PLACEHOLDER in line for line in lines):
            return lines
        value = str(confirmed_models())
        return [line.replace(PLACEHOLDER, value) for line in lines]


class DeviceCountExtension(Extension):
    """Register the placeholder preprocessor."""

    def extendMarkdown(self, md) -> None:
        # Before any other preprocessor, so the value is plain text
        md.preprocessors.register(DeviceCountPreprocessor(md), "device_count", 100)


def makeExtension(**kwargs) -> DeviceCountExtension:
    return DeviceCountExtension(**kwargs)
