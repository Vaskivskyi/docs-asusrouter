"""Write the firmware releases of all devices as public files.

``firmware/*.json`` and ``merlin/*.json`` are the only sources of the releases.
This script writes a file with every known release by device and an RSS feed of
the latest ones into the built site: ``firmware.json`` and ``firmware.xml`` for
stock firmware, ``merlin.json`` and ``merlin.xml`` for Merlin and Gnuton.

Run after the build:
``PYTHONPATH=extensions uv run python scripts/firmware_list.py``
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from collections.abc import Callable
from datetime import UTC, datetime
from email.utils import format_datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from devices_list import PAGE_BASE
from firmware_history import (
    ForkRelease,
    all_fork_releases,
    fork_history,
    releases,
    stage,
)

from devices import model_label

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "dist"
FEED_SIZE = 100


def data(items: list[Any], fields: Callable[[Any], dict[str, Any]]) -> dict[str, Any]:
    """Releases by device, newest first."""
    devices: dict[str, dict[str, Any]] = {}
    for item in items:
        slug = item.device["slug"]
        entry = devices.setdefault(
            slug, {"name": model_label(item.device), "slug": slug, "releases": []}
        )
        entry["releases"].append(
            {"version": item.version, "date": item.date, **fields(item)}
        )
    return {"device_page_base": PAGE_BASE, "devices": list(devices.values())}


def feed(
    items: list[Any],
    title: str,
    page: str,
    description: str,
    label: Callable[[Any], str],
    *,
    dated: bool = False,
) -> ET.ElementTree:
    """RSS feed of releases, ``dated`` when a label can come back later."""
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = title
    ET.SubElement(channel, "link").text = f"{PAGE_BASE}{page}/"
    ET.SubElement(channel, "description").text = description
    for item in items:
        slug = item.device["slug"]
        name = model_label(item.device)
        version = label(item)
        released = datetime.fromisoformat(item.date).replace(tzinfo=UTC)
        entry = ET.SubElement(channel, "item")
        ET.SubElement(entry, "title").text = f"{name} {version}"
        ET.SubElement(entry, "link").text = f"{PAGE_BASE}{quote(slug)}/"
        ET.SubElement(
            entry, "guid", isPermaLink="false"
        ).text = f"{slug} {version}{f' {item.date}' if dated else ''}"
        ET.SubElement(entry, "pubDate").text = format_datetime(released, usegmt=True)
        ET.SubElement(entry, "category").text = name
    ET.indent(rss)
    return ET.ElementTree(rss)


def write(name: str, releases_data: dict[str, Any], rss: ET.ElementTree) -> None:
    """Write the file and the feed into the built site."""
    (SITE / f"{name}.json").write_text(
        json.dumps(releases_data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    rss.write(SITE / f"{name}.xml", encoding="utf-8", xml_declaration=True)


def fork_label(item: ForkRelease) -> str:
    """Project and version, a Gnuton version names its project itself."""
    return item.version if item.project == "Gnuton" else f"Merlin {item.version}"


def main() -> None:
    """Write the files of stock firmware, and of Merlin and Gnuton."""
    stock = releases()
    write(
        "firmware",
        data(stock, lambda item: {"beta": item.beta, "removed": item.removed}),
        feed(
            [item for item in stock if not item.removed][:FEED_SIZE],
            "Asus router firmware",
            "firmware",
            "Latest stock firmware releases of ASUSWRT devices, by AsusRouter",
            lambda item: f"{item.version} beta" if item.beta else item.version,
        ),
    )
    forks = all_fork_releases(fork_history)
    write(
        "merlin",
        data(
            forks,
            lambda item: {
                "project": item.project,
                "stage": stage(item.version)[0].lower() if item.beta else "stable",
            },
        ),
        feed(
            forks[:FEED_SIZE],
            "Merlin and Gnuton firmware",
            "firmware-merlin",
            "Latest ASUSWRT-Merlin and Gnuton firmware releases, by AsusRouter",
            fork_label,
        ),
    )
    print(f"Wrote {len(stock)} stock, {len(forks)} Merlin and Gnuton releases")


if __name__ == "__main__":
    main()
