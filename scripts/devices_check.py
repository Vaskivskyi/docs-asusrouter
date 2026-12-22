"""Check an update of the device registry before it merges by itself.

Compares ``devices/`` in the working tree with the last commit and prints each
change that needs a review. Only a newer version of a known firmware branch
passes; anything else, also a crash of this script, exits with an error.
Stdlib only.

Run: ``uv run python scripts/devices_check.py``
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
# More changed devices than this look like a broken source page
MAX_DEVICES = 40
DEVICE = re.compile(r"devices/[^/]+\.json")
STOCK = re.compile(r"(\d{3})_(\d+)")
# 388.13_2, 102.10-beta3, 102.10_1-gnuton1_beta2
MERLIN = re.compile(r"(\d{3}(?:[._]\d+)+)(?:-gnuton(\d+))?(?:[-_]beta(\d+))?")

Key = tuple[Any, ...]


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=True, encoding="utf-8"
    ).stdout


def flat(data: Any, prefix: str = "") -> dict[str, Any]:
    """Values by dotted path, lists stay whole."""
    if not isinstance(data, dict):
        return {prefix: data}
    found: dict[str, Any] = {}
    for name, value in data.items():
        found |= flat(value, f"{prefix}.{name}" if prefix else name)
    return found


def stock_key(version: str) -> Key | None:
    """Sortable form of a stock version, none for an unknown format."""
    match = STOCK.fullmatch(version)
    return (int(match[1]), int(match[2])) if match else None


def merlin_key(version: str) -> Key | None:
    """Sortable form of a Merlin or Gnuton version, a beta before its release."""
    match = MERLIN.fullmatch(version)
    if not match:
        return None
    numbers = tuple(int(part) for part in re.split(r"[._]", match[1]))
    beta = int(match[3]) if match[3] else float("inf")
    return numbers, int(match[2] or 0), beta


def check_date(old: str, new: str) -> str | None:
    """Reason to review a new release date."""
    if new == old:
        return None
    try:
        released = date.fromisoformat(new)
    except ValueError:
        return "no valid date"
    if old and released < date.fromisoformat(old):
        return "older date"
    # Asus dates can be ahead of UTC
    if released > datetime.now(UTC).date() + timedelta(days=1):
        return "date in the future"
    return None


def check_stock(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """Reasons to review the stock firmware of one device."""
    reasons = []
    before, after = old["latest"], new["latest"]
    if after != before:
        old_key, new_key = stock_key(before), stock_key(after)
        if not old_key or not new_key:
            reasons.append("first version or unknown format")
        elif new_key[0] != old_key[0]:
            reasons.append("new branch")
        elif new_key <= old_key:
            reasons.append("not a newer version")
    if reason := check_date(old["latest_date"], new["latest_date"]):
        reasons.append(reason)
    return [
        f"stock {before or '-'} ({old['latest_date'] or '-'}) -> "
        f"{after or '-'} ({new['latest_date'] or '-'}): {reason}"
        for reason in reasons
    ]


def check_merlin(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """Reasons to review the Merlin or Gnuton firmware of one device."""
    versions = [old["latest"], old["latest_beta"], new["latest"], new["latest_beta"]]
    keys = [merlin_key(version) if version else None for version in versions]
    old_latest, old_beta, new_latest, new_beta = keys
    reasons = []
    if any(version and not key for version, key in zip(versions, keys, strict=True)):
        reasons.append("unknown version format")
    else:
        if old_latest and not new_latest:
            reasons.append("version removed")
        elif old_latest and new_latest and new_latest < old_latest:
            reasons.append("not a newer version")
        if old_beta and not new_beta and not (new_latest and new_latest > old_beta):
            reasons.append("beta removed without its release")
        elif old_beta and new_beta and new_beta < old_beta:
            reasons.append("not a newer beta")
    known = {*old["stable"], *old["beta"]}
    if not {*new["stable"], *new["beta"]} <= known:
        reasons.append("new branch")
    if reason := check_date(old["latest_date"], new["latest_date"]):
        reasons.append(reason)
    shown = [version or "-" for version in versions]
    return [
        f"Merlin {shown[0]} (beta {shown[1]}) -> {shown[2]} (beta {shown[3]}): {reason}"
        for reason in reasons
    ]


CHECKS = {
    "support.stock": (check_stock, {"latest", "latest_date"}),
    "support.merlin": (
        check_merlin,
        {"latest", "latest_date", "latest_beta", "stable", "beta"},
    ),
}
CHECKED = {f"{part}.{name}" for part, (_, names) in CHECKS.items() for name in names}


def check(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """Reasons to review one device."""
    before, after = flat(old), flat(new)
    missing = object()
    changed = {
        name
        for name in before.keys() | after.keys()
        if before.get(name, missing) != after.get(name, missing)
    }
    reasons = [
        f"{name}: {before.get(name)} -> {after.get(name)}"
        for name in sorted(changed - CHECKED)
    ]
    # A field that appears or disappears has no old or new value to compare
    partial = sorted(
        name for name in changed & CHECKED if name not in before or name not in after
    )
    if partial:
        return [*reasons, *(f"{name}: added or removed" for name in partial)]
    for part, (check_part, names) in CHECKS.items():
        if changed & {f"{part}.{name}" for name in names}:
            kind = part.split(".")[1]
            reasons += check_part(old["support"][kind], new["support"][kind])
    return reasons


def main() -> int:
    changes = [
        line.split("\t")
        for line in git(
            "diff", "--name-status", "--no-renames", "HEAD", "--", "devices"
        ).splitlines()
    ]
    changes += [
        ["A", path]
        for path in git(
            "ls-files", "--others", "--exclude-standard", "--", "devices"
        ).splitlines()
    ]
    reasons = []
    if len(changes) > MAX_DEVICES:
        reasons.append(f"{len(changes)} devices changed, more than {MAX_DEVICES}")
    for state, path in changes:
        if state != "M" or not DEVICE.fullmatch(path):
            reasons.append(f"{path}: not a change of a known device ({state})")
            continue
        old = json.loads(git("show", f"HEAD:{path}"))
        new = json.loads((ROOT / path).read_text(encoding="utf-8"))
        reasons += [f"{Path(path).stem}: {reason}" for reason in check(old, new)]
    print("\n".join(reasons) or f"{len(changes)} devices changed, nothing to review")
    return 1 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())
