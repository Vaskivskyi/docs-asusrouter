"""Confirmed device count from the library device list.

Replaces ``{{ confirmed_models }}`` in Markdown with the number of models
confirmed by users, rounded down to the nearest ten below the count, e.g.
75 -> 70 and 80 -> 70, so the text can read "more than 70 models".

The list is ``readme/shared/devices.json`` on the library ``dev`` branch, the
same file the library README is built from. Fetched once per build; a failed
fetch fails the build. Wired in ``mkdocs.yml`` as a Markdown extension, with
``extensions/`` on ``PYTHONPATH``.
"""

from __future__ import annotations

import json
from functools import cache
from urllib.request import urlopen

from markdown import Extension
from markdown.preprocessors import Preprocessor

DEVICES_URL = (
    "https://raw.githubusercontent.com/Vaskivskyi/asusrouter/dev/"
    "readme/shared/devices.json"
)
PLACEHOLDER = "{{ confirmed_models }}"
TIMEOUT = 30


@cache
def confirmed_models() -> int:
    """Confirmed model count, rounded down below the count to a ten."""
    with urlopen(DEVICES_URL, timeout=TIMEOUT) as response:
        data = json.load(response)
    count = sum(1 for device in data["devices"] if device["status"] == "confirmed")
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
