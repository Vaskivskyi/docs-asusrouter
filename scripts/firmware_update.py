"""Update the latest stock firmware of devices from the Asus support API.

For each device with an Asus product page in ``links.asus``, reads the
firmware list of the page's support tab and writes the newest release to
``support.stock.latest`` and ``support.stock.latest_date``:

- ROG pages (rog.asus.com, rog.asus.com.cn): the support API of the same
  site; the product group id it needs is read once from the product page and
  kept as ``links.asus_id``
- Asus pages (www.asus.com, www.asus.com.cn): the support page itself, from
  the page data rendered on the server

Only firmware of the device's hardware version counts: ``hardware`` (e.g.
``V2``) must match the version in the firmware title, none for the first.
When no title names a version, all hardware versions share the firmware.

Beta versions start with 9.0.0. and never count as the latest firmware.
Every listed release is kept in ``firmware/<slug>.json``, newest first, also
after Asus removes it from the page. A release missing between listed ones has
the day it was first missing as ``removed``, until Asus lists it again. The
release notes of Asus are kept the same way in ``notes/<slug>.json``.

    uv run python scripts/firmware_update.py           # all devices
    uv run python scripts/firmware_update.py GT6       # some devices
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "devices"
HISTORY = ROOT / "firmware"
NOTES = ROOT / "notes"


class Release(NamedTuple):
    """One firmware release Asus lists."""

    version: str
    date: str
    beta: bool
    notes: str


ROG_API = "https://{host}/support/webapi/ProductV2/GetPDBIOS"
# Website code of the ROG support API per site
ROG_SITES = {"rog.asus.com": "global", "rog.asus.com.cn": "cn"}
ASUS_SITES = {"www.asus.com", "www.asus.com.cn"}
GROUP_ID = re.compile(r'"productGroupID":(\d+)')
# Page data of a www.asus.com support page: a flat JSON array, values by index
PAGE_DATA = re.compile(r"<script[^>]*data-nuxt-data[^>]*>(.*?)</script>", re.DOTALL)
# Hardware version in a firmware title, e.g. "ASUS RT-BE58U V2 Firmware version ..."
HARDWARE = re.compile(r"\bV(\d+)\b")


class NoFirmwareError(ValueError):
    """Asus lists no firmware for the device."""


def hardware_of(title: str) -> str:
    """Hardware version named in a firmware title, empty for the first one."""
    match = HARDWARE.search(title)
    return f"V{match.group(1)}" if match else ""


# Firmware versions start with 3.0.0.4. (up to WiFi 6E) or 3.0.0.6. (WiFi 7),
# betas with 9.0.0. Asus also writes 30.0.4., 3.00.4. and 3.0.0.4_
VERSION_PREFIX = re.compile(r"^(?:3\.0\.0|30\.0|3\.00|9\.0\.0)\.\d+[._]")
BETA_PREFIX = "9.0.0."
# Some old releases write the build with a dot: 386.51312
DOTTED_BUILD = re.compile(r"^(\d{3})\.(\d{4,})$")
BREAK = re.compile(r"<br\s*/?>|</p>", re.IGNORECASE)
TAG = re.compile(r"</?[a-z][^>]*>", re.IGNORECASE)


def version_of(full: str) -> str:
    """Version without the 3.0.0.x. prefix, build joined with an underscore."""
    return DOTTED_BUILD.sub(r"\1_\2", VERSION_PREFIX.sub("", full))


def is_firmware(version: str, release: str) -> bool:
    """Whether a listed file is a firmware release or a beta."""
    # Asus marks most betas as not released, but not all
    return bool(VERSION_PREFIX.match(version)) and (
        release == "1" or version.startswith(BETA_PREFIX)
    )


def plain(notes: str) -> str:
    """Release notes as plain text, Asus writes them in HTML."""
    text = html.unescape(TAG.sub("", BREAK.sub("\n", notes))).replace("\xa0", " ")
    lines = "\n".join(line.strip() for line in text.splitlines())
    return re.sub(r"\n{3,}", "\n\n", lines).strip()


def release_of(version: str, date: str, notes: str | None) -> Release:
    """Release from the version, date and notes Asus shows."""
    return Release(
        version_of(version),
        date.replace("/", "-"),
        version.startswith(BETA_PREFIX),
        plain(notes or ""),
    )


def compact(text: str) -> str:
    """Lower case letters and digits only, to compare model names."""
    return re.sub(r"[^a-z0-9]", "", text.lower())


def model_code(model: str) -> str:
    """Model code in a model name: its longest word with a digit (XT8 of ZenWiFi XT8)."""
    words = [word for word in model.split() if re.search(r"\d", word)]
    return compact(max(words, key=len) if words else model)


def names_model(title: str, models: list[str]) -> bool:
    """Whether a firmware title names one of the models."""
    return any(model_code(model) in compact(title) for model in models)


HEADERS = {"User-Agent": "Mozilla/5.0"}
TIMEOUT = 30


def fetch(url: str) -> str:
    """Body of a GET request."""
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read().decode("utf-8")


def rog_model(page: str) -> str:
    """API model name from a ROG product page URL."""
    path = urllib.parse.urlparse(page).path.strip("/")
    return path.split("/")[-1].removesuffix("-model")


def group_id(page: str) -> int:
    """Product group id from the product page."""
    match = GROUP_ID.search(fetch(page))
    if not match:
        raise ValueError(f"no productGroupID on {page}")
    return int(match.group(1))


def of_hardware(items: list[Any], title: Any, hardware: str) -> list[Any]:
    """Items whose title names the hardware version, empty title for the first one.

    Without a version in any title, all hardware versions share the firmware.
    """
    if not any(hardware_of(title(item)) for item in items):
        return items
    return [item for item in items if hardware_of(title(item)) == hardware]


def releases_rog(page: str, asus_id: int, hardware: str) -> list[Release]:
    """Firmware releases from the ROG support API."""
    host = urllib.parse.urlparse(page).netloc
    model = rog_model(page)
    query = urllib.parse.urlencode(
        {
            "website": ROG_SITES[host],
            "model": model,
            "pdid": 0,
            "m1id": asus_id,
            "cpu": "",
            "systemCode": "rog",
        }
    )
    data = json.loads(fetch(f"{ROG_API.format(host=host)}?{query}"))
    if data.get("Status") != "SUCCESS":
        raise ValueError(f"API answered {data.get('Message')}")
    files = of_hardware(
        [
            file
            for group in data["Result"]["Obj"]
            for file in group.get("Files", [])
            if is_firmware(file["Version"], file.get("IsRelease", ""))
        ],
        lambda file: file.get("Title", ""),
        hardware,
    )
    if not files:
        raise NoFirmwareError("no firmware in the answer")
    return [
        release_of(file["Version"], file["ReleaseDate"], file.get("Description"))
        for file in files
    ]


def page_releases(page: str) -> list[tuple[str, str, str, str | None]]:
    """Title, version, date and notes of each release on a support page."""
    # Asus redirects to the page with its own model name (e.g. ASUS-RT-BE92U)
    match = PAGE_DATA.search(fetch(f"{page.rstrip('/')}/helpdesk_bios/"))
    if not match:
        raise ValueError("no page data on the support page")
    values = json.loads(match.group(1))
    return [
        (
            values[item["Title"]],
            values[item["Version"]],
            values[item["ReleaseDate"]],
            values[item["Description"]] if "Description" in item else None,
        )
        for item in values
        if isinstance(item, dict)
        and {"Title", "Version", "ReleaseDate", "IsRelease"} <= item.keys()
        and is_firmware(str(values[item["Version"]]), values[item["IsRelease"]])
    ]


def releases_asus(page: str, hardware: str, models: list[str]) -> list[Release]:
    """Firmware releases from a www.asus.com support page."""
    releases = of_hardware(page_releases(page), lambda release: release[0], hardware)
    # Models sharing a page (RT-AX86U and RT-AX86S): only titles naming the model,
    # unless no title names it
    named = [release for release in releases if names_model(release[0], models)]
    releases = named or releases
    if not releases:
        raise NoFirmwareError("no firmware on the support page")
    return [release_of(*release[1:]) for release in releases]


def update_history(slug: str, releases: list[Release]) -> None:
    """Add the listed releases to the known ones, mark those Asus removed."""
    path = HISTORY / f"{slug}.json"
    known: dict[tuple[str, bool], dict[str, Any]] = {}
    if path.exists():
        for item in json.loads(path.read_text(encoding="utf-8")):
            known[item["version"], item.get("beta", False)] = item
    listed: dict[tuple[str, bool], dict[str, Any]] = {}
    for version, date, beta, _ in releases:
        # A version listed twice keeps its first date
        first = listed.get((version, beta), {"date": date})["date"]
        listed[version, beta] = {"version": version, "date": min(date, first)} | (
            {"beta": True} if beta else {}
        )
    # Asus drops the oldest releases over time, only a gap in the list is a removal
    oldest = min(item["date"] for item in listed.values())
    today = datetime.now(UTC).date().isoformat()
    for key, item in known.items():
        if key not in listed and item["date"] > oldest:
            item.setdefault("removed", today)
    history = sorted(
        (known | listed).values(),
        key=lambda item: (item["date"], item["version"]),
        reverse=True,
    )
    path.parent.mkdir(exist_ok=True)
    path.write_text(
        json.dumps(history, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


def update_notes(slug: str, releases: list[Release]) -> None:
    """Keep the notes of the listed releases, in the order of the history."""
    path = NOTES / f"{slug}.json"
    notes: dict[tuple[str, bool], str] = {}
    if path.exists():
        for item in json.loads(path.read_text(encoding="utf-8")):
            notes[item["version"], item.get("beta", False)] = item["notes"]
    # The first one wins for a version listed twice
    notes |= {(r.version, r.beta): r.notes for r in reversed(releases) if r.notes}
    history = json.loads((HISTORY / f"{slug}.json").read_text(encoding="utf-8"))
    kept = [
        {"version": item["version"]}
        | ({"beta": True} if item.get("beta") else {})
        | {"notes": notes[item["version"], item.get("beta", False)]}
        for item in history
        if (item["version"], item.get("beta", False)) in notes
    ]
    if kept:
        path.parent.mkdir(exist_ok=True)
        path.write_text(
            json.dumps(kept, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )


def update(path: Path) -> str:
    """Update one device file, return a status line."""
    device: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    links = device.get("links", {})
    page = links.get("asus", "")
    if not page:
        return "skipped: no Asus page"
    host = urllib.parse.urlparse(page).netloc
    # Asus sells hardware versions under one page, each with its own firmware
    hardware = device.get("hardware", "")
    if host in ROG_SITES:
        if not links.get("asus_id"):
            links["asus_id"] = group_id(page)
        releases = releases_rog(page, links["asus_id"], hardware)
    elif host in ASUS_SITES:
        models = [device.get("model", ""), *device.get("model_alt", [])]
        releases = releases_asus(page, hardware, [m for m in models if m])
    else:
        return f"skipped: unknown host {host}"
    update_history(path.stem, releases)
    update_notes(path.stem, releases)
    stable = [release for release in releases if not release.beta]
    if not stable:
        raise NoFirmwareError("only beta firmware")
    version, date, *_ = max(stable, key=lambda release: release.date)
    stock = device.setdefault("support", {}).setdefault("stock", {})
    old = (stock.get("latest"), stock.get("latest_date"))
    stock["latest"], stock["latest_date"] = version, date
    path.write_text(
        json.dumps(device, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    if old == (version, date):
        return f"up to date: {version} ({date})"
    return f"updated: {old[0] or '-'} -> {version} ({date})"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("slugs", nargs="*", help="device slugs, default all")
    args = parser.parse_args()
    paths = (
        [REGISTRY / f"{slug}.json" for slug in args.slugs]
        if args.slugs
        else sorted(REGISTRY.glob("*.json"))
    )
    failed = False
    for path in paths:
        try:
            status = update(path)
        except NoFirmwareError as error:
            # New devices are listed before their first firmware, and Asus can
            # remove the files at the end of life: the last known version stays
            stock = json.loads(path.read_text(encoding="utf-8"))["support"]["stock"]
            expected = not stock.get("latest") or stock.get("eol") == "global"
            status = f"{'skipped' if expected else 'failed'}: {error}"
            failed = failed or not expected
        except (OSError, ValueError, KeyError) as error:
            status, failed = f"failed: {error}", True
        print(f"{path.stem}: {status}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
