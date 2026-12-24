"""Firmware page from the release history of the devices.

Replaces ``{{ firmware_timeline }}`` in Markdown with the stock firmware
releases of the latest months, ``{{ firmware_history }}`` with all of them, and
``{{ firmware_devices }}`` with all devices by the year of their latest firmware.
``{{ merlin_timeline }}``, ``{{ merlin_history }}`` and ``{{ merlin_devices }}``
are the same for Merlin and Gnuton. ``{{ device_timeline <slug> }}`` is the timeline of one device from its
announcement to its end of life. The releases are in
``firmware/<slug>.json``, written by ``scripts/firmware_update.py``, those of
Merlin and Gnuton in ``merlin/<slug>.json``, written by
``scripts/merlin_history.py``. The announcements of Merlin are in
``merlin-threads.yml``. The release notes of Asus are in
``notes/<slug>.json``, ``release-notes.js`` shows them. Wired in ``mkdocs.yml`` as a Markdown extension, with ``extensions/`` on ``PYTHONPATH``.
"""

from __future__ import annotations

import html
import json
import re
from collections.abc import Callable
from datetime import date
from itertools import groupby, islice
from pathlib import Path
from typing import Any, NamedTuple

import yaml
from eol_states import KNOWN_SINCE, REMOVED, STATES, history, state_on
from markdown import Extension
from markdown.postprocessors import Postprocessor
from markdown.preprocessors import Preprocessor

from devices import (
    MERLIN_HISTORY,
    REGISTRY,
    WIFI,
    code,
    model_label,
    natural,
    search_text,
    tag,
)

HISTORY = Path(__file__).resolve().parent.parent / "firmware"
NOTES = HISTORY.parent / "notes"
THREADS = HISTORY.parent / "merlin-threads.yml"

TIMELINE_PLACEHOLDER = "{{ firmware_timeline }}"
HISTORY_PLACEHOLDER = "{{ firmware_history }}"
DEVICES_PLACEHOLDER = "{{ firmware_devices }}"
MERLIN_TIMELINE_PLACEHOLDER = "{{ merlin_timeline }}"
MERLIN_HISTORY_PLACEHOLDER = "{{ merlin_history }}"
MERLIN_DEVICES_PLACEHOLDER = "{{ merlin_devices }}"
DEVICE_PLACEHOLDER = re.compile(r"<p>\{\{ device_timeline ([\w()+-]+) \}\}</p>")
# Short tags of the end of life states
EOL_TAGS = {"eu": "EOL EU", "global": "EOL"}
# Launch dates of a device under ``dates``, latest first
LAUNCH = {"released": "Released", "announced": "Announced"}
# Year, month or day, as exact as it is known
LAUNCH_DATE = re.compile(r"\d{4}(-\d\d){0,2}")
# 388.9_2-gnuton2, 102.10_1-gnuton1_beta3
GNUTON_VERSION = re.compile(r"(.+)-gnuton(\d+).*")
# Asus has no fixed wording for security changes
SECURITY = re.compile(r"secur|vulnerab|CVE-\d", re.IGNORECASE)
# Says "security", but is not a change of it
NOT_SECURITY = re.compile(
    r"security (?:concerns|feature|protocols)|enhanced security mechanisms",
    re.IGNORECASE,
)
CVE = re.compile(r"CVE-\d{4}-\d{4,}", re.IGNORECASE)
# CVE numbers in a hint, some notes have dozens
MAX_CVES = 10
CHANGELOGS = "https://www.asuswrt-merlin.net/changelog"
GNUTON_RELEASES = (
    "https://github.com/Asuswrt-Merlin/asuswrt-merlin.ng-{}.gnuton/releases/tag/{}"
)
# Months in the short timeline
MONTHS = 3
# Years in the short Merlin and Gnuton timeline
MERLIN_YEARS = 2


class Release(NamedTuple):
    """One stock firmware release of a device."""

    date: str
    version: str
    beta: bool
    # First day it was missing on the Asus page
    removed: str | None
    # Release notes of Asus, empty when there are none
    notes: str
    device: dict[str, Any]


def notes_of(slug: str) -> dict[tuple[str, bool], str]:
    """Release notes of a device by version and whether it is a beta."""
    path = NOTES / f"{slug}.json"
    if not path.exists():
        return {}
    return {
        (item["version"], item.get("beta", False)): item["notes"]
        for item in json.loads(path.read_text(encoding="utf-8"))
    }


def is_security(notes: str) -> bool:
    """Whether release notes mention a security change."""
    return bool(SECURITY.search(NOT_SECURITY.sub("", notes)))


def cves(notes: str) -> list[str]:
    """CVE numbers in release notes."""
    return sorted({number.upper() for number in CVE.findall(notes)})


def order(device: dict[str, Any]) -> tuple[Any, ...]:
    """Order within a day: WiFi generation, name."""
    return list(WIFI).index(device["wifi"]), natural(device)


def releases_of(slug: str) -> list[Release]:
    """Known releases of a device, newest first."""
    path = HISTORY / f"{slug}.json"
    if not path.exists():
        return []
    device = json.loads((REGISTRY / path.name).read_text(encoding="utf-8"))
    notes = notes_of(slug)
    return [
        Release(
            item["date"],
            item["version"],
            item.get("beta", False),
            item.get("removed"),
            notes.get((item["version"], item.get("beta", False)), ""),
            device,
        )
        for item in json.loads(path.read_text(encoding="utf-8"))
    ]


def releases() -> list[Release]:
    """Known releases of all devices, newest first."""
    found = [item for path in HISTORY.glob("*.json") for item in releases_of(path.stem)]
    # Within a day by WiFi generation and name
    found.sort(key=lambda release: order(release.device))
    return sorted(found, key=lambda release: release.date, reverse=True)


def newest_first(version: str) -> tuple[bool, int, int]:
    """Sort key of a version: firmware generation, then build, highest first."""
    major, build = (int(number) for number in re.findall(r"\d+", version)[:2])
    # Asus restarted the count with 102, after 388
    return major >= 200, -major, -build


def state_tag(state: str) -> str:
    """Short tag of an end of life state, in full on hover."""
    title, tone = STATES[state]
    return tag(EOL_TAGS[state], tone, title)


def eol_tag(device: dict[str, Any], day: str) -> str:
    """Tag of the end of life state on the day of a release, if any."""
    state = state_on(device, day)
    return state_tag(state) if state in EOL_TAGS else ""


def model(device: dict[str, Any], day: str) -> str:
    """Link to a device, with its end of life state on the day of the release."""
    link = f'<a href="{device["slug"]}/">{html.escape(model_label(device))}</a>'
    return f"<span>{link}{eol_tag(device, day)}</span>"


def shield(items: list[Release]) -> str:
    """Mark of a release with security changes."""
    if not any(is_security(item.notes) for item in items):
        return ""
    title = "Asus mentions security changes"
    if found := sorted({number for item in items for number in cves(item.notes)}):
        rest = len(found) - MAX_CVES
        title += f": {', '.join(found[:MAX_CVES])}"
        title += f" and {rest} more" if rest > 0 else ""
    return (
        f'<span class="ar-security" title="{title}">'
        '<span class="md-visually-hidden">Security</span></span>'
    )


def stock_version(items: list[Release]) -> str:
    """Version of a release for one or more devices, a button for its notes."""
    version = code(items[0].version)
    # Devices with the same notes together, the first one has the text
    groups: dict[str, list[dict[str, Any]]] = {}
    for item in items:
        if item.notes:
            groups.setdefault(item.notes, []).append(item.device)
    if not groups:
        return version
    data = [
        [devices[0]["slug"], ", ".join(model_label(device) for device in devices)]
        for devices in groups.values()
    ]
    beta = " data-beta" if items[0].beta else ""
    return (
        '<button class="ar-notes" type="button" title="Release notes" '
        f'data-version="{html.escape(items[0].version)}"{beta} '
        f'data-notes="{html.escape(json.dumps(data))}">'
        f"{version}{shield(items)}</button>"
    )


def release_label(items: list[Release], removed: bool) -> str:
    """Version with its tags."""
    return (
        f"{stock_version(items)}{tag('Beta', 'warn') if items[0].beta else ''}"
        f"{tag('Removed', 'bad', 'Asus removed this release') if removed else ''}"
    )


def entry(items: list[Release]) -> str:
    """One version and its devices."""
    removed = bool(items[0].removed)
    content = "".join(model(item.device, item.date) for item in items)
    modifier = " ar-firmware--removed" if removed else ""
    return (
        f'<div class="ar-firmware{modifier}">'
        f"<span>{release_label(items, removed)}</span>"
        f'<div class="ar-firmware-models">{content}</div></div>'
    )


def day_row(day: str, content: str) -> str:
    """One day of a timeline."""
    return (
        '<div class="ar-timeline-row">'
        f'<div class="ar-timeline-side--date">{day}</div>'
        f'<div class="ar-firmware-day">{content}</div></div>'
    )


def heading(name: str, anchor: str, full: str = "") -> str:
    """Month or year, linked to itself or to its place in the full timeline."""
    # In a block element, Markdown puts a link of its own into a paragraph
    if full:
        return (
            f'<div class="ar-timeline-group"><a href="{full}#{anchor}">{name}</a></div>'
        )
    return (
        f'<div class="ar-timeline-group" id="{anchor}">'
        f'<a href="#{anchor}">{name}</a></div>'
    )


def more(href: str) -> str:
    """Button to the full timeline."""
    return (
        '<div class="ar-timeline-group ar-timeline-more">'
        f'<a href="{href}">Full history</a></div>'
    )


def timeline(limit: int | None = None) -> list[str]:
    """HTML lines of the release days by month, latest months or all."""
    # Asus often releases one version for many devices on the same day
    days: dict[str, dict[tuple[str, bool, bool], list[Release]]] = {}
    for item in releases():
        versions = days.setdefault(item.date, {})
        # Asus can remove a version for some of its devices only
        key = (item.version, item.beta, bool(item.removed))
        versions.setdefault(key, []).append(item)
    lines = ['<div class="ar-timeline ar-timeline--days">']
    months = groupby(days.items(), lambda day: day[0][:7])
    for month, group in islice(months, limit):
        name = date.fromisoformat(f"{month}-01").strftime("%B %Y")
        # The short timeline drops old months, so its months link to the full one
        lines.append(heading(name, month, "firmware-history/" if limit else ""))
        for day, versions in group:
            newest = sorted(versions.items(), key=lambda item: newest_first(item[0][0]))
            entries = "".join(entry(items) for _, items in newest)
            lines.append(day_row(day, entries))
    if limit:
        lines.append(more("firmware-history/"))
    return [*lines, "</div>", ""]


class Event(NamedTuple):
    """One point of a device timeline."""

    # Sort key: day, then all others below the firmware of the day
    order: tuple[str, bool]
    day: str | None
    row: str
    # View that shows it, all of them if empty
    view: str = ""


def only(view: str) -> str:
    """Class of what a single view shows."""
    return f" ar-only-{view}" if view else ""


def event(
    day: str | None,
    label: str,
    content: str = "",
    *,
    tone: str = "",
    removed: bool = False,
    order_by: str = "",
    view: str = "",
) -> Event:
    """Day on the left, label on the line, details on the right."""
    unknown = "" if day else " ar-timeline-unknown"
    modifier = f" ar-timeline-label--{tone}" if tone else ""
    faded = " ar-timeline-removed" if removed else ""
    row = (
        f'<div class="ar-timeline-row ar-timeline-point{unknown}{faded}{only(view)}">'
        f'<div class="ar-timeline-side--date">{day or "unknown"}</div>'
        f'<span class="ar-timeline-label{modifier}">{label}</span>'
        f'<div class="ar-timeline-event">{content}</div></div>'
    )
    return Event((order_by or day or "", bool(content)), day, row, view)


def eol_events(device: dict[str, Any], *, forks: bool) -> list[Event]:
    """End of life states of a device, by Asus and by Merlin."""
    merlin = device["support"]["merlin"]
    events = []
    if merlin["eol"]:
        events.append(event(merlin["eol_date"], "Merlin EOL", tone="bad", view="fork"))
    return events + [
        event(
            item["date"],
            EOL_TAGS.get(item["state"], "Not EOL"),
            tone=STATES.get(item["state"], REMOVED)[1],
            # Not known when, but not later than this
            order_by=item["date"] or KNOWN_SINCE,
            view="stock" if forks else "",
        )
        for item in reversed(history(device))
    ]


def launch_events(device: dict[str, Any]) -> list[Event]:
    """Release and announcement of a device, latest first."""
    events = []
    dates = device.get("dates", {})
    announced = dates.get("announced") or ""
    for key, label in LAUNCH.items():
        day = dates.get(key)
        if not day:
            continue
        if not LAUNCH_DATE.fullmatch(day):
            raise ValueError(f"{device['slug']}: {key} is not a date: {day}")
        # Released in 2020 is after announced in 2020-07
        order_by = announced if announced.startswith(day) else day
        events.append(event(day, label, tone="good", order_by=order_by))
    return events


def load_threads() -> dict[str, str]:
    """Announcements of the Merlin releases by version."""
    threads = yaml.safe_load(THREADS.read_text(encoding="utf-8"))
    if numbers := [key for key in threads if not isinstance(key, str)]:
        # YAML reads 102.10 as the number 102.1
        raise ValueError(f"{THREADS.name}: versions without quotes: {numbers}")
    return threads


def thread_version(version: str) -> str:
    """Version as in the list of announcements, the same for all its betas."""
    return re.sub(r"(alpha|beta)\d+$", r"\1", version)


def changelog(item: dict[str, Any], threads: dict[str, str]) -> str:
    """Link to the changes of a Merlin or Gnuton release."""
    version = item["version"]
    if item.get("gnuton"):
        name = item.get("tag", version)
        generation = "3006" if name.startswith("3006.") else "3004"
        return GNUTON_RELEASES.format(generation, name)
    if thread := threads.get(thread_version(version)):
        return thread
    major = int(version[:3])
    if major < 200:
        page = "-3006"
    elif major < 382:
        page = "-380"
    elif major < 388:
        page = "-386"
    else:
        page = ""
    return f"{CHANGELOGS}{page}"


def fork_version(version: str, url: str) -> str:
    """Version with its changelog, a Gnuton one short with its full name on hover."""
    match = GNUTON_VERSION.fullmatch(version)
    short = "-".join(match.groups()) if match else version
    title = version if match else "Changelog"
    return f'<a href="{url}" title="{html.escape(title)}">{code(short)}</a>'


def stage(version: str) -> tuple[str, str]:
    """Name and sign of an unstable release."""
    return ("Alpha", "α") if "alpha" in version else ("Beta", "β")


def firmware_event(
    day: str,
    label: str,
    version: str,
    content: str,
    view: str,
    *,
    beta: bool,
    removed: bool = False,
) -> Event:
    """One firmware release, a beta or removed one has its state as the label."""
    if removed:
        label = "Removed"
    elif beta:
        # Merlin and Gnuton keep their name, next to stock firmware
        title, sign = stage(version)
        name = title if view == "stock" else f"{label} {sign}"
        label = f'<span title="{title}">{name}</span>'
    tone = "warn" if beta and not removed else ""
    return event(day, label, content, tone=tone, removed=removed, view=view)


class ForkRelease(NamedTuple):
    """One Merlin or Gnuton release of a device."""

    date: str
    version: str
    # Beta or alpha
    beta: bool
    # Merlin or Gnuton
    project: str
    changelog: str
    device: dict[str, Any]


def fork_history(slug: str) -> list[ForkRelease]:
    """Known Merlin and Gnuton releases of a device, newest first."""
    path = MERLIN_HISTORY / f"{slug}.json"
    if not path.exists():
        return []
    device = json.loads((REGISTRY / path.name).read_text(encoding="utf-8"))
    threads = load_threads()
    return [
        ForkRelease(
            item["date"],
            item["version"],
            item.get("beta", False),
            "Gnuton" if item.get("gnuton") else "Merlin",
            changelog(item, threads),
            device,
        )
        for item in json.loads(path.read_text(encoding="utf-8"))
    ]


def fork_releases(slug: str) -> list[ForkRelease]:
    """Merlin and Gnuton releases of a device to show, newest first."""
    return [
        item
        for index, item in enumerate(fork_history(slug))
        # Only an alpha or beta that is the newest release, Merlin deletes the older ones
        if not (item.beta and index)
    ]


def all_fork_releases(
    of_device: Callable[[str], list[ForkRelease]] = fork_releases,
) -> list[ForkRelease]:
    """Merlin and Gnuton releases of all devices, newest first."""
    found = [
        item for path in MERLIN_HISTORY.glob("*.json") for item in of_device(path.stem)
    ]
    found.sort(key=lambda release: order(release.device))
    return sorted(found, key=lambda release: release.date, reverse=True)


def fork_events(slug: str) -> list[Event]:
    """Merlin and Gnuton releases on a device timeline."""
    return [
        firmware_event(
            item.date,
            item.project,
            item.version,
            fork_version(item.version, item.changelog),
            "fork",
            beta=item.beta,
        )
        for item in fork_releases(slug)
    ]


def fork_model(device: dict[str, Any], day: str) -> str:
    """Link to a device, tagged if Merlin had dropped it by the day of the release."""
    link = f'<a href="{device["slug"]}/">{html.escape(model_label(device))}</a>'
    eol = device["support"]["merlin"].get("eol_date")
    dropped = tag("EOL", "bad", "End of life") if eol and eol <= day else ""
    return f"<span>{link}{dropped}</span>"


def fork_tag(project: str, version: str, beta: bool) -> str:
    """Merlin or Gnuton, with the sign of an unstable release."""
    if not beta:
        return tag(project)
    title, sign = stage(version)
    return tag(f"{project} {sign}", "warn", title)


def fork_timeline(limit: int | None = None) -> list[str]:
    """HTML lines of the Merlin and Gnuton releases by year, latest years or all."""
    lines = ['<div class="ar-timeline ar-timeline--days">']
    years = groupby(all_fork_releases(), lambda item: item.date[:4])
    for year, items in islice(years, limit):
        full = "firmware-merlin-history/" if limit else ""
        lines.append(heading(year, year, full))
        for day, group in groupby(items, lambda item: item.date):
            versions: dict[tuple[str, bool, str, str], list[dict[str, Any]]] = {}
            for item in group:
                key = (item.version, item.beta, item.project, item.changelog)
                versions.setdefault(key, []).append(item.device)
            newest = sorted(versions.items(), key=lambda item: newest_first(item[0][0]))
            entries = "".join(
                '<div class="ar-firmware">'
                f"<span>{fork_version(version, url)}"
                f"{fork_tag(project, version, beta)}</span>"
                '<div class="ar-firmware-models">'
                f"{''.join(fork_model(device, day) for device in devices)}</div></div>"
                for (version, beta, project, url), devices in newest
            )
            lines.append(day_row(day, entries))
    if limit:
        lines.append(more("firmware-merlin-history/"))
    return [*lines, "</div>", ""]


def switch(fork: str) -> str:
    """Buttons for the firmware on the timeline."""
    buttons = "".join(
        f'<button class="ar-chip" type="button" data-view="{view}" '
        f'aria-pressed="{str(view == "all").lower()}">{label}</button>'
        for view, label in (("stock", "Stock"), ("fork", fork), ("all", "All"))
    )
    return (
        '<div class="ar-timeline-switch" role="group" aria-label="Firmware">'
        f"{buttons}</div>"
    )


def device_timeline(slug: str) -> list[str]:
    """HTML lines of what is known about a device by year."""
    device = json.loads((REGISTRY / f"{slug}.json").read_text(encoding="utf-8"))
    forks = fork_events(slug)
    events = eol_events(device, forks=bool(forks))
    events += [
        firmware_event(
            item.date,
            "FW",
            item.version,
            stock_version([item]),
            "stock",
            beta=item.beta,
            removed=bool(item.removed),
        )
        for item in releases_of(slug)
    ]
    events += launch_events(device)
    events += forks
    if not events:
        return ["Nothing known yet", ""]
    # A date without a day or month sorts below the others of its month or year
    events.sort(key=lambda item: item.order, reverse=True)
    lines = []
    view = ""
    if forks:
        gnuton = device["support"]["merlin"]["gnuton"]
        lines.append(switch("Gnuton" if gnuton else "Merlin"))
        view = ' data-view="all"'
    lines += [
        '<div class="ar-timeline-scroll">',
        f'<div class="ar-timeline ar-timeline--days ar-timeline--device"{view}>',
    ]
    # Views with something in a year, to hide the year in the others
    views: dict[str, set[str]] = {}
    for item in events:
        if item.day:
            views.setdefault(item.day[:4], set()).add(item.view)
    year = None
    for item in events:
        # An unknown day does not start a year
        if item.day and item.day[:4] != year:
            year = item.day[:4]
            shown = views[year]
            single = only(next(iter(shown))) if len(shown) == 1 else ""
            lines.append(f'<div class="ar-timeline-group{single}">{year}</div>')
        lines.append(item.row)
    return [
        *lines,
        "</div>",
        "</div>",
        (
            '<button class="ar-chip ar-timeline-older" type="button" hidden>'
            "Show older</button>"
        ),
        "",
    ]


def support(device: dict[str, Any]) -> str:
    """Asus support state of a device."""
    eol = device["support"]["stock"].get("eol")
    return state_tag(eol) if eol else tag("Supported", "good")


def by_year(
    items: list[Any],
    header: str,
    version: Callable[[Any], str],
    state: Callable[[Any], str],
) -> list[str]:
    """Markdown tables of the newest release of each device, by its year."""
    newest: dict[str, Any] = {}
    for item in items:
        newest.setdefault(item.device["slug"], item)
    lines: list[str] = []
    for year, group in groupby(newest.values(), lambda item: item.date[:4]):
        lines += [
            f"### {year}",
            "",
            '<div class="ar-table-scroll" markdown>',
            "",
            f"| Device | Latest firmware | Released | {header} |",
            "|---|---|---|---|",
        ]
        lines += [
            # firmware-search.js looks for the names in data-search
            f'| <span data-search="{html.escape(search_text(item.device))}">'
            f"[{html.escape(model_label(item.device))}](<{item.device['slug']}.md>)</span> "
            f"| {version(item)} | {item.date} | {state(item)} |"
            for item in group
        ]
        lines += ["", "</div>", ""]
    return lines


def devices() -> list[str]:
    """Devices by the year of their latest stock firmware."""
    items = [item for item in releases() if not (item.beta or item.removed)]
    return by_year(
        items,
        "Asus support",
        lambda item: stock_version([item]),
        lambda item: support(item.device),
    )


def fork_devices() -> list[str]:
    """Devices by the year of their latest Merlin or Gnuton firmware."""
    items = [item for item in all_fork_releases() if not item.beta]

    def state(item: ForkRelease) -> str:
        eol = item.device["support"]["merlin"]["eol"]
        return state_tag("global") if eol else tag("Supported", "good")

    return by_year(
        items,
        "Support",
        lambda item: f"[`{item.version}`]({item.changelog})",
        state,
    )


# Finished HTML
TIMELINES = {
    TIMELINE_PLACEHOLDER: lambda: timeline(MONTHS),
    HISTORY_PLACEHOLDER: timeline,
    MERLIN_TIMELINE_PLACEHOLDER: lambda: fork_timeline(MERLIN_YEARS),
    MERLIN_HISTORY_PLACEHOLDER: fork_timeline,
}
# Markdown
TABLES = {
    DEVICES_PLACEHOLDER: devices,
    MERLIN_DEVICES_PLACEHOLDER: fork_devices,
}


class TablesPreprocessor(Preprocessor):
    """Replace the placeholders of the tables."""

    def run(self, lines: list[str]) -> list[str]:
        out: list[str] = []
        for text in lines:
            table = TABLES.get(text.strip())
            out += table() if table else [text]
        return out


class TimelinesPostprocessor(Postprocessor):
    """Replace the placeholders of the timelines.

    After Markdown, which breaks finished HTML inside a column.
    """

    def run(self, text: str) -> str:
        for name, render in TIMELINES.items():
            if name in text:
                text = text.replace(f"<p>{name}</p>", "\n".join(render()))
        return DEVICE_PLACEHOLDER.sub(
            lambda match: "\n".join(device_timeline(html.unescape(match.group(1)))),
            text,
        )


class FirmwareExtension(Extension):
    """Register both processors."""

    def extendMarkdown(self, md) -> None:
        md.preprocessors.register(TablesPreprocessor(md), "firmware_tables", 990)
        md.postprocessors.register(TimelinesPostprocessor(md), "firmware_timelines", 5)


def makeExtension(**kwargs) -> FirmwareExtension:
    return FirmwareExtension(**kwargs)
