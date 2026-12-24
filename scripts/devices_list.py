"""Write the device list for the library and integration READMEs.

The registry ``devices/*.json`` is the only source of device data. This
script writes its short form, ``devices.json`` in the built site, which the
README bots and the issue labeler of the library and the integration download
after each deploy.
A device without a status is expected to work, as on the device pages.

Run after the build: ``PYTHONPATH=extensions uv run python scripts/devices_list.py``
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from device_groups import WIFI

from devices import STATUS, model_label

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "devices"
OUTPUT = ROOT / "dist" / "devices.json"
PAGE_BASE = "https://asusrouter.vaskivskyi.com/devices/"

EMOJI = {"confirmed": "💚", "expected": "💛", "not_supported": "❌"}
# README group names, longer than the device page labels
LABELS = {"expected": "Expected to work"}


def aliases_of(device: dict[str, Any], known: set[str]) -> list[str]:
    """Other names of one device."""
    names = [
        device["model"],
        device["name"],
        *device.get("model_alt", []),
        *device.get("name_alt", []),
        *device.get("bundles", []),
    ]
    return [name for name in dict.fromkeys(names) if name and name not in known]


def sort_key(device: dict[str, Any]) -> list[Any]:
    """Sort by model, numbers by value: BT6 before BT10."""
    name = device["name"].lower()
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", name)]


def entry(device: dict[str, Any]) -> dict[str, Any]:
    """Short form of one registry device."""
    item: dict[str, Any] = {
        "name": model_label(device),
        "slug": device["slug"],
        "wifi": device["wifi"],
        "status": device.get("status") or "expected",
    }
    firmware = {kind: v for kind, v in device.get("tested", {}).items() if v}
    if firmware:
        item["firmware"] = firmware
    amazon = device.get("links", {}).get("amazon")
    if amazon:
        item["amazon"] = amazon
    aliases = aliases_of(device, {item["name"], item["slug"]})
    if aliases:
        item["aliases"] = aliases
    return item


def build() -> dict[str, Any]:
    """The device list with its WiFi generations and statuses."""
    devices = [
        entry(json.loads(path.read_text(encoding="utf-8")))
        for path in REGISTRY.glob("*.json")
    ]
    return {
        "device_page_base": PAGE_BASE,
        "wifi_generations": [
            {
                "id": key,
                "label": label if key == "wired" else f"{label} | 802.11{key}",
            }
            for key, label in WIFI.items()
        ],
        "statuses": {
            key: {"emoji": EMOJI[key], "label": LABELS.get(key, label)}
            for key, (label, _note, _tone) in STATUS.items()
        },
        "devices": sorted(devices, key=sort_key),
    }


def main() -> None:
    """Write the device list into the built site."""
    data = build()
    OUTPUT.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: {len(data['devices'])} devices")


if __name__ == "__main__":
    main()
