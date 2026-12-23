"""Write the end of life (EOL) data of all devices as a public file.

The registry ``devices/*.json`` is the only source of device data. This
script writes ``eol.json`` in the built site: every device which is or was on
the Asus EOL list with its current state and all known states. The state is
``none`` for a device removed from the list. A ``null`` date is not known.
``eol.xml`` is an RSS feed of the changes, also of those by Merlin.

Run after the build: ``PYTHONPATH=extensions uv run python scripts/eol_list.py``
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from devices_list import PAGE_BASE
from end_of_life import MERLIN, changes
from eol_states import eol_devices, history
from eol_update import EOL_URL
from firmware_list import FEED_SIZE, feed

from devices import model_label

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "dist" / "eol.json"
FEED = ROOT / "dist" / "eol.xml"

FEED_LABELS = {
    "eu": "end of life in the EU",
    "global": "end of life",
    "none": "removed from the end of life list",
    MERLIN: "no longer supported by ASUSWRT-Merlin",
}


def entry(device: dict[str, Any]) -> dict[str, Any]:
    """EOL state of one device, its date is the date of that state."""
    states = history(device)
    return {
        "name": model_label(device),
        "slug": device["slug"],
        **states[-1],
        "history": states,
    }


def main() -> None:
    """Write the EOL data into the built site."""
    data = {
        "source": EOL_URL,
        "device_page_base": PAGE_BASE,
        "devices": [entry(device) for device in eol_devices()],
    }
    OUTPUT.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    feed(
        changes()[:FEED_SIZE],
        "End of life of Asus routers",
        "end-of-life",
        "Changes of the Asus and ASUSWRT-Merlin support of devices, by AsusRouter",
        lambda change: FEED_LABELS[change.state],
        dated=True,
    ).write(FEED, encoding="utf-8", xml_declaration=True)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: {len(data['devices'])} devices")


if __name__ == "__main__":
    main()
