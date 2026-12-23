"""Write the end of life (EOL) data of all devices as a public file.

The registry ``devices/*.json`` is the only source of device data. This
script writes ``eol.json`` in the built site: every device which is or was on
the Asus EOL list with its current state and all known states. The state is
``none`` for a device removed from the list. A ``null`` date is not known.

Run after the build: ``PYTHONPATH=extensions uv run python scripts/eol_list.py``
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from devices_list import PAGE_BASE
from end_of_life import eol_devices, history
from eol_update import EOL_URL

from devices import model_label

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "dist" / "eol.json"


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
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: {len(data['devices'])} devices")


if __name__ == "__main__":
    main()
