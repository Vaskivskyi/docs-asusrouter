"""Fill the processor model of devices from their stock firmware.

For each device, downloads the newest firmware of its hardware version from
the Asus support API and looks for the system chip the image is built for:

- ``soc=bcm4912`` in the U-Boot environment of newer Broadcom images
- the board device tree name, e.g. ``94908.dtb`` for BCM4908
- the Qualcomm (``ipq8074``) or MediaTek (``mt7621``) chip named most often
- the same names in the LZMA kernel, when the image has none in plain text

Only one clear chip is written to ``specs.cpu.model``. Devices without a
firmware download or with an unclear result are listed for a manual check.
Cores and frequency are not touched: the firmware does not state them.

    uv run python scripts/cpu_update.py                # all devices, report only
    uv run python scripts/cpu_update.py GT6 --write    # some devices, write
"""

from __future__ import annotations

import argparse
import collections
import json
import lzma
import re
import shutil
import sys
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from firmware_update import HEADERS, TIMEOUT, names_model, of_hardware

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "devices"
CACHE = ROOT / ".cache" / "firmware"

API = (
    "https://www.asus.com/support/api/product.asmx/GetPDBIOS?website=global&cpu=&model="
)
SUPPORT_NAME = re.compile(r"/supportonly/([^/]+)/")

# U-Boot environment of newer Broadcom images
SOC = re.compile(rb"\bsoc=(bcm\d{4,5})\b")
# Broadcom board device tree: 9 + chip number, e.g. 94908.dtb, 96750.dtb
DTB = re.compile(rb"\b9(\d{4,5})[a-z0-9_]*\.dtb\b")
# MediaTek board device tree: chip and variant, e.g. mt7987a-rt-be59
BOARD = re.compile(rb"\b(mt79\d\d)([a-z])-[a-z0-9_-]+")
# MediaTek variants named apart, others by the chip alone: tri-core MT7988D
VARIANTS = {"MT7988D"}
# System chips only: WiFi chips of the same vendors are named in the images too
NAMED = re.compile(
    rb"\b(ipq\d{4}|mt76(?:21|22|23|28)|mt798[1678]|bcm470[89]|bcm4906|bcm5301x)\b",
    re.IGNORECASE,
)
# Names of a chip family, not of one chip: Qualcomm images name the platform
FAMILY = {
    "BCM5301X": "BCM4708 or BCM4709",
    "IPQ4019": "IPQ4018 or IPQ4019",
    "IPQ5332": "IPQ5312, IPQ5322 or IPQ5332",
    "IPQ6018": "IPQ6000, IPQ6010 or IPQ6018",
    "IPQ8074": "IPQ8072, IPQ8074 or IPQ8078",
}
# Broadcom builds some chips under the id of their platform. Sold names as
# ASUSWRT-Merlin builds and shows them (target.mak, httpd/sysinfo.c) and as
# measured on SNBForums: RT-AX58U BCM6750, RT-AX56U BCM6755, GT6 BCM6753
SOLD = {
    "BCM47622": "BCM6755",
    "BCM63178": "BCM6750",
    "BCM6813": "BCM4916",
    "BCM6855": "BCM6753",
}
# One board file (94908.dtb) for the dual-core BCM4906 and the quad-core BCM4908
BY_CORES = {"BCM4908": {2: "BCM4906", 4: "BCM4908"}}
LZMA_HEADER = re.compile(rb"\x5d\x00\x00[\x00-\x80]\x00")
LZMA_SEARCH = 8_000_000
LZMA_LIMIT = 60_000_000


def fetch_json(url: str) -> Any:
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.load(response)


def names(device: dict[str, Any]) -> list[str]:
    """Names the support API may know the device by."""
    out = [device["model"], device.get("name", ""), *device.get("model_alt", [])]
    match = SUPPORT_NAME.search(device.get("links", {}).get("asus", ""))
    if match:
        out.append(urllib.parse.unquote(match.group(1)))
    return list(dict.fromkeys(name for name in out if name))


def firmware_url(device: dict[str, Any]) -> str:
    """Download link of the newest firmware of the device's hardware version."""
    for name in names(device):
        data = fetch_json(API + urllib.parse.quote(name))
        groups = data.get("Result", {}).get("Obj", []) if data.get("Result") else []
        files = [
            file
            for group in groups
            if group.get("Name") == "Firmware"
            for file in group.get("Files", [])
            if names_model(file.get("Title", ""), [device["model"], name])
        ]
        files = of_hardware(
            files, lambda file: file.get("Title", ""), device.get("hardware", "")
        )
        for file in files:
            url = (file.get("DownloadUrl") or {}).get("Global", "")
            if url.endswith(".zip") or ".zip?" in url:
                return url
    return ""


def download(url: str, slug: str) -> Path:
    """Firmware image of the zip at the url: its largest file."""
    folder = CACHE / slug
    folder.mkdir(parents=True, exist_ok=True)
    archive = folder / "firmware.zip"
    request = urllib.request.Request(url.replace(" ", "%20"), headers=HEADERS)
    with (
        urllib.request.urlopen(request, timeout=TIMEOUT * 10) as response,
        archive.open("wb") as out,
    ):
        shutil.copyfileobj(response, out)
    with zipfile.ZipFile(archive) as zipped:
        member = max(zipped.infolist(), key=lambda info: info.file_size)
        return Path(zipped.extract(member, folder))


def named(data: bytes) -> collections.Counter[str]:
    return collections.Counter(match.decode().upper() for match in NAMED.findall(data))


def kernel_names(data: bytes) -> collections.Counter[str]:
    """Chip names in the first LZMA stream that unpacks to a kernel."""
    for match in LZMA_HEADER.finditer(data, 0, LZMA_SEARCH):
        try:
            kernel = lzma.LZMADecompressor(lzma.FORMAT_ALONE).decompress(
                data[match.start() :], max_length=LZMA_LIMIT
            )
        except lzma.LZMAError:
            continue
        if len(kernel) > 1_000_000:
            return named(kernel)
    return collections.Counter()


def dominant(counts: collections.Counter[str]) -> set[str]:
    """The chip named most often, or all of them when none clearly leads."""
    if not counts:
        return set()
    top, count = counts.most_common(1)[0]
    return {top} if count >= 3 * (counts.total() - count) else set(counts)


def chip(image: Path) -> tuple[str, str]:
    """System chip of a firmware image and how it was found, empty if unclear.

    All sources must agree: one image can hold builds for several hardware
    versions (the RT-AC68U image has a BCM4708 and a BCM4908 build)
    """
    data = image.read_bytes()
    found: dict[str, set[str]] = collections.defaultdict(set)
    for match in SOC.findall(data):
        found[match.decode().upper()].add("soc=")
    for match in DTB.findall(data):
        found[f"BCM{match.decode()}"].add("dtb")
    for base, variant in BOARD.findall(data):
        name = (base + variant).decode().upper()
        found[name if name in VARIANTS else base.decode().upper()].add("dtb")
    # MediaTek images name the chips of the whole SDK, the board file tells
    if not found:
        for name in dominant(named(data)):
            found[name].add("named")
    for name in dominant(kernel_names(data)):
        found[name].add("kernel")
    how = ", ".join(
        f"{name} ({'+'.join(sorted(ways))})" for name, ways in sorted(found.items())
    )
    if len(found) != 1:
        return "", f"unclear: {how}" if found else "no chip name"
    name = next(iter(found))
    if name in FAMILY:
        return "", f"family {FAMILY[name]}"
    return name, how


def sold_name(found: str, device: dict[str, Any]) -> tuple[str, str]:
    """Name the chip is sold under, empty with a reason when the cores do not tell."""
    name = SOLD.get(found, found)
    if name not in BY_CORES:
        return name, ""
    cores = device.get("specs", {}).get("cpu", {}).get("cores", 0)
    if cores in BY_CORES[name]:
        return BY_CORES[name][cores], ""
    choices = " or ".join(BY_CORES[name].values())
    return "", f"{choices}, cores unknown ({cores})"


def scan(path: Path, keep: bool) -> dict[str, str]:
    device = json.loads(path.read_text(encoding="utf-8"))
    slug = device["slug"]
    result = {
        "slug": slug,
        "current": device.get("specs", {}).get("cpu", {}).get("model", ""),
    }
    try:
        url = firmware_url(device)
        if not url:
            return result | {"chip": "", "how": "no firmware download"}
        image = download(url, slug)
        found, how = chip(image)
        if found:
            found, why = sold_name(found, device)
            how = why or how
        return result | {"chip": found, "how": how, "image": image.name}
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        return result | {"chip": "", "how": f"error {error}"}
    finally:
        if not keep:
            shutil.rmtree(CACHE / slug, ignore_errors=True)


def write(path: Path, model: str) -> None:
    """Write the chip, adding the processor block after the WiFi specs if missing."""
    device = json.loads(path.read_text(encoding="utf-8"))
    specs = device.setdefault("specs", {})
    if "cpu" not in specs:
        cpu = {"cores": 0, "frequency": "", "frequency_units": "GHz", "model": ""}
        items = list(specs.items())
        at = next(
            (i + 1 for i, (key, _) in enumerate(items) if key == "wifi"), len(items)
        )
        specs = dict([*items[:at], ("cpu", cpu), *items[at:]])
        device["specs"] = specs
    specs["cpu"]["model"] = model
    path.write_text(
        json.dumps(device, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("slugs", nargs="*", help="devices to scan, all when none")
    parser.add_argument("--write", action="store_true", help="write the chips found")
    parser.add_argument(
        "--keep", action="store_true", help="keep the downloaded images"
    )
    parser.add_argument("--jobs", type=int, default=4, help="parallel downloads")
    parser.add_argument("--report", type=Path, help="write the results as JSON")
    args = parser.parse_args()

    paths = sorted(REGISTRY.glob("*.json"))
    if args.slugs:
        paths = [REGISTRY / f"{slug}.json" for slug in args.slugs]
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda path: scan(path, args.keep), paths))

    for result in results:
        print(f"{result['slug']:<28} {result['chip'] or '-':<10} {result['how']}")
        if args.write and result["chip"] and not result["current"]:
            write(REGISTRY / f"{result['slug']}.json", result["chip"])
    if args.report:
        args.report.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    found = sum(1 for result in results if result["chip"])
    print(f"{found} of {len(results)} devices with a chip")
    return 0


if __name__ == "__main__":
    sys.exit(main())
