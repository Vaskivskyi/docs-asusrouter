"""End of life (EOL) states of the devices.

The state is ``support.stock.eol`` of ``devices/<slug>.json`` and its changes
are ``support.stock.eol_history``, both written by ``scripts/eol_update.py``.
"""

from __future__ import annotations

import json
from typing import Any

from device_groups import LINES, WIFI, line, natural

from devices import REGISTRY

# EU only first: still supported elsewhere
STATES = {
    "eu": ("End of life in the EU", "warn"),
    "global": ("End of life", "bad"),
}
# First day the registry has the states, also those without a date
KNOWN_SINCE = "2026-12-13"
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


def state_on(device: dict[str, Any], day: str) -> str | None:
    """EOL state of a device on a day, none when it is not known."""
    states = [
        item["state"]
        for item in history(device)
        if (item["date"] or KNOWN_SINCE) <= day
    ]
    return states[-1] if states else None


def eol_devices() -> list[dict[str, Any]]:
    """Devices which are or were on the EOL list."""
    devices = (
        json.loads(path.read_text(encoding="utf-8")) for path in REGISTRY.glob("*.json")
    )
    return sorted((d for d in devices if history(d)), key=order)
