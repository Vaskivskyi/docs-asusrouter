"""Device grouping shared by the device list and the device menu."""

from __future__ import annotations

import re
from typing import Any

WIFI = {
    "bn": "WiFi 8",
    "be": "WiFi 7",
    "axe": "WiFi 6E",
    "ax": "WiFi 6",
    "ac": "WiFi 5",
    "n": "WiFi 4",
    "wired": "Wired",
}
LINES = ("ROG", "TUF", "ZenWiFi", "ExpertWiFi", "Other")


def line(device: dict[str, Any]) -> str:
    """Product line of a device."""
    slug = device["slug"]
    if slug.startswith(("GT", "GS-")) or device.get("name", "").startswith("ROG"):
        return "ROG"
    if slug.startswith("TUF-"):
        return "TUF"
    if slug.startswith("ZenWiFi"):
        return "ZenWiFi"
    if slug.startswith("ExpertWiFi"):
        return "ExpertWiFi"
    return "Other"


def natural(device: dict[str, Any]) -> list[Any]:
    """Sort key by name, numbers by value: BT6 before BT10."""
    name = (device.get("name") or device["model"]).lower()
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", name)]
