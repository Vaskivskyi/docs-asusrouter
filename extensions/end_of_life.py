"""End of life page from the device registry.

Replaces ``{{ eol_timeline }}`` in Markdown with a timeline of the devices
Asus added to its end of life (EOL) list or removed from it, newest first, and
``{{ eol_devices }}`` with the cards of all devices on the list, in the order
of the device list. The state is ``support.stock.eol`` of
``devices/<slug>.json`` and its changes are ``support.stock.eol_history``, both
written by ``scripts/eol_update.py``. Wired
in ``mkdocs.yml`` as a Markdown extension, with ``extensions/`` on
``PYTHONPATH``.
"""

from __future__ import annotations

import html
import json
from typing import Any

from device_groups import LINES, WIFI, line, natural
from markdown import Extension
from markdown.preprocessors import Preprocessor

from devices import REGISTRY, device_card, model_label, tag

TIMELINE_PLACEHOLDER = "{{ eol_timeline }}"
DEVICES_PLACEHOLDER = "{{ eol_devices }}"

# EU only first: still supported elsewhere
STATES = {
    "eu": ("End of life in the EU", "warn"),
    "global": ("End of life", "bad"),
}
# No state of its own on the page, only a change in the timeline
REMOVED = ("Removed from the list", "good")


def order(device: dict[str, Any]) -> tuple[Any, ...]:
    """Order of the device list: WiFi generation, product line, name."""
    return (
        list(WIFI).index(device["wifi"]),
        list(LINES).index(line(device)),
        natural(device),
    )


def history(device: dict[str, Any]) -> list[dict[str, str | None]]:
    """EOL states of a device, oldest first, no date when it is not known."""
    stock = device["support"]["stock"]
    if "eol_history" in stock:
        return stock["eol_history"]
    return [{"state": stock["eol"], "date": None}] if stock.get("eol") else []


def eol_devices() -> list[dict[str, Any]]:
    """Devices which are or were on the EOL list."""
    devices = (
        json.loads(path.read_text(encoding="utf-8")) for path in REGISTRY.glob("*.json")
    )
    return sorted((d for d in devices if history(d)), key=order)


def row(date: str, device: dict[str, Any], state: str) -> str:
    """One change of the timeline."""
    text, tone = STATES.get(state, REMOVED)
    return (
        '<div class="ar-timeline-row">'
        f'<div class="ar-timeline-side ar-timeline-side--date">{date}</div>'
        f'<a class="ar-timeline-feature" href="{device["slug"]}/">'
        f"{html.escape(model_label(device))}</a>"
        f'<div class="ar-timeline-side ar-timeline-side--state">{tag(text, tone)}</div>'
        "</div>"
    )


def timeline() -> list[str]:
    """HTML lines of the changes with a known date, newest first."""
    changes = [
        (change["date"], device, change["state"])
        for device in eol_devices()
        for change in history(device)
        if change["date"]
    ]
    changes.sort(key=lambda change: change[0], reverse=True)
    lines = [
        '<div class="ar-timeline">',
        (
            '<div class="ar-timeline-head"><span>First seen</span><span></span>'
            "<span>Asus support</span></div>"
        ),
    ]
    year = None
    for date, device, state in changes:
        if date[:4] != year:
            year = date[:4]
            lines.append(f'<div class="ar-timeline-group">{year}</div>')
        lines.append(row(date, device, state))
    return [*lines, "</div>", ""]


def cards() -> list[str]:
    """Markdown lines with the cards of all EOL devices by state."""
    devices = eol_devices()
    lines: list[str] = []
    for state, (text, _tone) in STATES.items():
        members = [d for d in devices if d["support"]["stock"]["eol"] == state]
        if not members:
            continue
        lines += [f"### {text}", ""]
        for key, label in WIFI.items():
            group = [d for d in members if d["wifi"] == key]
            if not group:
                continue
            lines += [
                f"#### {label}",
                "",
                '<div class="ar-device-grid">'
                + "".join(device_card(d) for d in group)
                + "</div>",
                "",
            ]
    return [
        *lines,
        (
            "Amazon links are affiliate links: as an Amazon Associate I earn from "
            "qualifying purchases"
        ),
        "{ .ar-devices-note }",
        "",
    ]


RENDER = {TIMELINE_PLACEHOLDER: timeline, DEVICES_PLACEHOLDER: cards}


class EndOfLifePreprocessor(Preprocessor):
    """Replace the end of life placeholders."""

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        for text in lines:
            render = RENDER.get(text.strip())
            out += render() if render else [text]
        return out


class EndOfLifeExtension(Extension):
    """Register the end of life preprocessor."""

    def extendMarkdown(self, md) -> None:
        # Before any other preprocessor, so the result is plain Markdown
        md.preprocessors.register(EndOfLifePreprocessor(md), "end_of_life", 1000)


def makeExtension(**kwargs) -> EndOfLifeExtension:
    return EndOfLifeExtension(**kwargs)
