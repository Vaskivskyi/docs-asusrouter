"""End of life page from the device registry.

Replaces ``{{ eol_timeline }}`` in Markdown with a timeline of the devices
Asus added to its end of life (EOL) list or removed from it and those Merlin
dropped, newest first, and ``{{ eol_devices }}`` with tables of all devices on
the list of Asus by WiFi generation. The states are in ``eol_states.py``. Wired
in ``mkdocs.yml`` as a Markdown extension, with ``extensions/`` on
``PYTHONPATH``.
"""

from __future__ import annotations

import html
from itertools import groupby
from typing import Any, NamedTuple

from device_groups import WIFI
from eol_states import REMOVED, STATES, eol_devices, history
from firmware_history import EOL_TAGS, day_row, heading, state_tag
from markdown import Extension
from markdown.postprocessors import Postprocessor
from markdown.preprocessors import Preprocessor

from devices import merlin_fork, model_label, search_text, tag

TIMELINE_PLACEHOLDER = "{{ eol_timeline }}"
DEVICES_PLACEHOLDER = "{{ eol_devices }}"

# State of a change by Merlin, the others are by Asus
MERLIN = "merlin"
# Tag, hint and tone of a change, in the order within a day
CHANGES = {
    "global": (EOL_TAGS["global"], *STATES["global"]),
    "eu": (EOL_TAGS["eu"], *STATES["eu"]),
    "none": ("Not EOL", *REMOVED),
    MERLIN: ("Merlin EOL", "No longer supported by ASUSWRT-Merlin", "bad"),
}


class Change(NamedTuple):
    """One change of the end of life state of a device."""

    date: str
    state: str
    device: dict[str, Any]


def changes() -> list[Change]:
    """Changes with a known date, newest first."""
    found = []
    for device in eol_devices():
        found += [
            Change(item["date"], item["state"], device)
            for item in history(device)
            if item["date"]
        ]
        merlin = device["support"]["merlin"]
        if merlin["eol"]:
            found.append(Change(merlin["eol_date"], MERLIN, device))
    found.sort(key=lambda change: list(CHANGES).index(change.state))
    return sorted(found, key=lambda change: change.date, reverse=True)


def timeline() -> list[str]:
    """HTML lines of the changes by year."""
    lines = ['<div class="ar-timeline ar-timeline--days">']
    for year, in_year in groupby(changes(), lambda change: change.date[:4]):
        lines.append(heading(year, year))
        for day, in_day in groupby(in_year, lambda change: change.date):
            entries = ""
            for state, group in groupby(in_day, lambda change: change.state):
                label, title, tone = CHANGES[state]
                models = "".join(
                    f'<span><a href="{change.device["slug"]}/">'
                    f"{html.escape(model_label(change.device))}</a></span>"
                    for change in group
                )
                entries += (
                    f'<div class="ar-firmware"><span>{tag(label, tone, title)}</span>'
                    f'<div class="ar-firmware-models">{models}</div></div>'
                )
            lines.append(day_row(day, entries))
    return [*lines, "</div>"]


def fork(device: dict[str, Any]) -> str:
    """Tag of the Merlin or Gnuton support of a device, if any."""
    merlin = device["support"]["merlin"]
    if merlin["eol"]:
        label, title, tone = CHANGES[MERLIN]
        return tag(label, tone, title)
    name = merlin_fork(device).capitalize()
    if not name:
        return ""
    if merlin["latest"]:
        return tag(name, "good")
    return tag(f"{name} β", "warn", "Beta")


def tables() -> list[str]:
    """Markdown tables of the devices on the list by WiFi generation."""
    devices = [d for d in eol_devices() if d["support"]["stock"]["eol"]]
    lines: list[str] = []
    for wifi, group in groupby(devices, lambda device: device["wifi"]):
        lines += [
            f"### {WIFI[wifi]}",
            "",
            '<div class="ar-table-scroll" markdown>',
            "",
            "| Device | Asus support | First seen | Merlin or Gnuton |",
            "|---|---|---|---|",
        ]
        lines += [
            # firmware-search.js looks for the names in data-search
            f'| <span data-search="{html.escape(search_text(device))}">'
            f"[{html.escape(model_label(device))}](<{device['slug']}.md>)</span> "
            f"| {state_tag(device['support']['stock']['eol'])} "
            f"| {history(device)[-1]['date'] or ''} | {fork(device)} |"
            for device in group
        ]
        lines += ["", "</div>", ""]
    return lines


class TablesPreprocessor(Preprocessor):
    """Replace the placeholder of the tables."""

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        for text in lines:
            out += tables() if text.strip() == DEVICES_PLACEHOLDER else [text]
        return out


class TimelinePostprocessor(Postprocessor):
    """Replace the placeholder of the timeline.

    After Markdown, which breaks finished HTML inside a column.
    """

    def run(self, text: str) -> str:
        if TIMELINE_PLACEHOLDER not in text:
            return text
        return text.replace(f"<p>{TIMELINE_PLACEHOLDER}</p>", "\n".join(timeline()))


class EndOfLifeExtension(Extension):
    """Register both processors."""

    def extendMarkdown(self, md) -> None:
        md.preprocessors.register(TablesPreprocessor(md), "eol_tables", 1000)
        md.postprocessors.register(TimelinePostprocessor(md), "eol_timeline", 5)


def makeExtension(**kwargs) -> EndOfLifeExtension:
    return EndOfLifeExtension(**kwargs)
