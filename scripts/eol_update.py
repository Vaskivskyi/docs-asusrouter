"""Update the Asus end of life (EOL) state of all devices in the registry.

Reads the Asus EOL list (https://www.asus.com/event/network/EOL-product/) and
writes ``support.stock.eol``: ``"global"``, ``"eu"`` for a model marked
"(only EU)", or ``false``. Global wins when a model is on the list twice.

The list has no dates, so ``support.stock.eol_history`` keeps every change with
the day this script first saw it: ``{"state": "eu", "date": "2026-12-23"}``. The
state is ``"none"`` for a model removed from the list, the date is ``null`` when
it is not known. A device without the ``eol`` field is new in the registry and
gets its state without a date.

A broken page looks like many models removed from the list. When more than
``MAX_DROPS`` devices lose a state, these changes are left out and reported.
``--confirm`` writes only them, for a pull request of their own: merging it
confirms them.
``--pending`` takes the branch of an open update, so its dates stay while it
waits for a review.
Stdlib only.

Run: ``uv run python scripts/eol_update.py [--pending BRANCH] [--confirm]``
"""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
import urllib.request
from datetime import UTC, datetime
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
# More devices than this losing a state look like a broken page
MAX_DROPS = 10

History = list[dict[str, str | None]]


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


def fetch_pending(branch: str) -> str:
    """Fetch the branch of an open update, empty when there is none."""
    # Any other failure stops the script: the dates would start again
    heads = subprocess.run(
        ["git", "ls-remote", "--heads", "origin", f"refs/heads/{branch}"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
    ).stdout
    if not heads:
        return ""
    sha = heads.split()[0]
    # A depth would cut the history of a full clone
    shallow = subprocess.run(
        ["git", "rev-parse", "--is-shallow-repository"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
    ).stdout.strip()
    depth = ["--depth=1"] if shallow == "true" else []
    subprocess.run(
        ["git", "fetch", "--quiet", *depth, "origin", sha], cwd=ROOT, check=True
    )
    return sha


def pending_history(ref: str, path: Path) -> History:
    """EOL history of a device in an update which is not merged yet."""
    result = subprocess.run(
        ["git", "show", f"{ref}:devices/{path.name}"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        encoding="utf-8",
    )
    if result.returncode:
        return []
    return json.loads(result.stdout)["support"]["stock"].get("eol_history", [])


def update(
    stock: dict[str, Any], state: str | bool, today: str, pending: History
) -> None:
    """Set the EOL state and add it to the history."""
    known = "eol" in stock
    old = stock.get("eol")
    stock["eol"] = state
    if not known:
        return
    if "eol_history" not in stock:
        # The state before the first change has no known date
        stock["eol_history"] = [{"state": old, "date": None}] if old else []
    history = stock["eol_history"]
    name = state or "none"
    seen = pending[len(history)] if len(pending) > len(history) else {}
    date = seen["date"] if seen.get("state") == name else None
    history.append({"state": name, "date": date or today})


def main() -> int:
    parser = argparse.ArgumentParser(description="Update the Asus EOL state")
    parser.add_argument("--pending", metavar="BRANCH", help="branch of an open update")
    parser.add_argument(
        "--confirm", action="store_true", help="only the changes left out"
    )
    args = parser.parse_args()
    ref = fetch_pending(args.pending) if args.pending else ""

    listed = eol_list()
    if not listed:
        print("no models found on the EOL page")
        return 1

    changes = []
    drops = []
    for path in sorted(REGISTRY.glob("*.json")):
        device = json.loads(path.read_text(encoding="utf-8"))
        old = device["support"]["stock"].get("eol", False)
        new = max(
            (listed.get(name, False) for name in names(device)),
            key=lambda state: RANK[state],
        )
        if new == old:
            continue
        text = f"{path.stem}: {old or 'none'} -> {new or 'none'}"
        (drops if RANK[new] < RANK[old] else changes).append((path, device, new, text))

    broken = len(drops) > MAX_DROPS
    if args.confirm:
        changes = drops if broken else []
    elif broken:
        print(f"{len(drops)} devices lost a state, more than {MAX_DROPS}: left out")
        print("they wait in a pull request of their own")
    else:
        changes += drops

    today = datetime.now(UTC).date().isoformat()
    for path, device, new, text in changes:
        print(text)
        pending = pending_history(ref, path) if ref else []
        update(device["support"]["stock"], new, today, pending)
        path.write_text(
            json.dumps(device, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
