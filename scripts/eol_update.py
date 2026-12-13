"""Update the Asus end of life (EOL) state of all devices in the registry.

Reads the Asus EOL list (https://www.asus.com/event/network/EOL-product/) and
writes ``support.stock.eol``: ``"global"``, ``"eu"`` for a model marked
"(only EU)", or ``false``. Global wins when a model is on the list twice.

The state only goes up, from none to EU to global. A model that leaves the
list keeps its state and is reported, so a broken page cannot reset it.
Stdlib only.

Run: ``uv run python scripts/eol_update.py``
"""

from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "devices"
EOL_URL = "https://www.asus.com/event/network/EOL-product/"

# Names on the EOL list that match no name of the device
ALIASES = {
    "RT-ACRH13": "RT-AC58U",
}
EOL_NAME = re.compile(r'<span class="eol-name">([^<]+)</span>')
EU_ONLY = re.compile(r"\s*\(only EU\)\s*$", re.IGNORECASE)
RANK = {False: 0, "eu": 1, "global": 2}


def get(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def key(name: str) -> str:
    """Name for matching: RT-AC1200G+ matches RT-AC1200GPLUS, TUF-AX6000 TUF Gaming AX6000."""
    name = name.upper().replace("PLUS", "+").replace("TUF GAMING", "TUF")
    return re.sub(r"[\s_\-()]", "", name)


def eol_list() -> dict[str, str]:
    """EOL state by matching key of the listed name."""
    found: dict[str, str] = {}
    for raw in EOL_NAME.findall(get(EOL_URL)):
        name = html.unescape(raw).strip()
        state = "eu" if EU_ONLY.search(name) else "global"
        name = ALIASES.get(EU_ONLY.sub("", name), EU_ONLY.sub("", name))
        match = key(name)
        if RANK[state] > RANK[found.get(match, False)]:
            found[match] = state
    return found


def names(device: dict[str, Any]) -> set[str]:
    """Matching keys of every name the device is sold under."""
    model = device["model"]
    hardware = device.get("hardware") or ""
    if hardware and not model.endswith(f" {hardware}"):
        model = f"{model} {hardware}"
    return {
        key(name)
        for name in (
            device["slug"],
            model,
            *device.get("model_alt", []),
            *device.get("name_alt", []),
        )
    }


def main() -> int:
    listed = eol_list()
    if not listed:
        print("no models found on the EOL page")
        return 1
    for path in sorted(REGISTRY.glob("*.json")):
        device = json.loads(path.read_text(encoding="utf-8"))
        stock = device["support"]["stock"]
        old = stock.get("eol", False)
        new = max(
            (listed.get(name, False) for name in names(device)),
            key=lambda state: RANK[state],
        )
        if RANK[new] < RANK[old]:
            print(f"{path.stem}: no longer on the EOL list as {old}, kept")
        elif new != old:
            stock["eol"] = new
            path.write_text(
                json.dumps(device, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            print(f"{path.stem}: {old or '-'} -> {new}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
