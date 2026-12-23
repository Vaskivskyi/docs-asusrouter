"""Update Merlin and Gnuton firmware support of all devices in the registry.

Asuswrt-Merlin: the release table on https://asuswrt-merlin.net/ (stable,
beta, "No longer supported"). Gnuton: the release data embedded in
https://gnuton.asuswrt-merlin.net/firmware/ (one latest build per model, with
its date). Writes ``support.merlin`` of every device: models on neither page
are set to not supported, ``plan`` is kept. Stdlib only.

Run: ``uv run python scripts/merlin_update.py``
"""

from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "devices"
MERLIN_URL = "https://asuswrt-merlin.net/"
GNUTON_URL = "https://gnuton.asuswrt-merlin.net/firmware/"
# The Merlin page fails now and then; delay in seconds
ATTEMPTS = 3
RETRY_DELAY = 20

# Names on the Merlin / Gnuton pages that differ from the registry slug
ALIASES = {
    "GT-AX11000_PRO": "GT-AX11000Pro",
    "RT-AX86U_PRO": "RT-AX86UPro",
    "RT-AX88U_PRO": "RT-AX88UPro",
    "GT-BE98_PRO": "GT-BE98Pro",
    "RT-BE58_GO": "RT-BE58Go",
    "ZenWiFi Pro XT12": "ZenWiFiProXT12",
    "RT-BE58M": "RT-BE58U",  # Gnuton: also sold as RT-BE58U v1
    "RT-BE82M": "RT-BE82U",
    "RT-AX82U v1": "RT-AX82U",
    "TUF-AX5400 v1": "TUF-AX5400",
    "TUF-AX3000 v1": "TUF-AX3000",
    "TUF-AX3000 v2": "TUF-AX3000V2",
    "RT-AX58U v2": "RT-AX58UV2",
    "RT-AX82U v2": "RT-AX82UV2",
    "ZenWiFi XT8": "ZenWiFiAX(XT8)",
    "ZenWiFi ET8": "ZenWiFiET8",
}
# Release prefix: 3004.388.13_2 -> 388.13_2
PREFIX = re.compile(r"^30\d\d\.")
GNUTON_RELEASE = re.compile(
    r'"model":"(?P<model>[^"]+)","branch":"[^"]*","version":"(?P<version>[^"]+)",'
    r'"released":"[^"]*","publishedAt":"(?P<date>\d{4}-\d\d-\d\d)[^"]*",'
    r'"prerelease":(?P<pre>true|false)'
)


def get(url: str) -> tuple[int, str]:
    """Status and text of a page, also of an error page."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read().decode("utf-8")
    except HTTPError as error:
        return error.code, error.read().decode("utf-8", errors="replace")


def summary(page: str) -> str:
    """Start of the visible text of a page."""
    text = re.sub(r"<(script|style)\b.*?</\1>|<[^>]+>", " ", page, flags=re.DOTALL)
    return " ".join(html.unescape(text).replace("`", "'").split())[:300]


def releases(url: str, parse: Callable[[str], dict[str, dict]]) -> dict[str, dict]:
    """Releases of a page, empty when every attempt failed."""
    for attempt in range(1, ATTEMPTS + 1):
        if attempt > 1:
            time.sleep(RETRY_DELAY)
        try:
            status, page = get(url)
        except (HTTPException, OSError, UnicodeDecodeError) as error:
            result = f"{type(error).__name__}: {error}"
        else:
            if status == 200 and (found := parse(page)):
                return found
            result = f"status {status}, {len(page)} characters: {summary(page)}"
        print(f"{url} attempt {attempt} of {ATTEMPTS}: no releases, {result}")
    return {}


def version(text: str) -> str:
    return PREFIX.sub("", text.strip())


def branch(text: str) -> int:
    return int(re.match(r"\d+", text).group())


def merlin(page: str) -> dict[str, dict]:
    """Merlin support by page name: stable, beta or the last version (EOL)."""
    found: dict[str, dict] = {}
    retired = False
    for row in re.findall(r"<tr>(.*?)</tr>", page, flags=re.DOTALL):
        cells = [
            html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
            for c in re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.DOTALL)
        ]
        cells += [""] * (3 - len(cells))
        model, stable, beta = cells[:3]
        if model.startswith("No longer supported"):
            retired = True
        elif model and re.match(r"\d", stable):
            if retired:
                found[model] = {"latest": version(stable), "eol": True}
            else:
                found[model] = {
                    "latest": version(stable),
                    "beta": version(beta) if beta else "",
                }
    return found


def gnuton(page: str) -> dict[str, dict]:
    """Gnuton latest build by page name, with its date."""
    found: dict[str, dict] = {}
    for m in GNUTON_RELEASE.finditer(page):
        pre = m["pre"] == "true"
        found[m["model"]] = {
            "latest": "" if pre else version(m["version"]),
            "beta": version(m["version"]) if pre else "",
            "date": "" if pre else m["date"],
        }
    return found


def main() -> int:
    slugs = {p.stem for p in REGISTRY.glob("*.json")}
    support: dict[str, dict] = {}
    unknown = []
    for source, gnuton_build in (
        (releases(MERLIN_URL, merlin), False),
        (releases(GNUTON_URL, gnuton), True),
    ):
        if not source:
            print(
                f"no releases found on the {'Gnuton' if gnuton_build else 'Merlin'} page"
            )
            return 1
        # Aliased names first, so a build under the model's own name wins
        for name, data in sorted(
            source.items(), key=lambda item: item[0] not in ALIASES
        ):
            slug = ALIASES.get(name, name)
            if slug not in slugs:
                unknown.append(name)
                continue
            support[slug] = {**data, "gnuton": gnuton_build}
    today = datetime.now(UTC).date().isoformat()
    for path in sorted(REGISTRY.glob("*.json")):
        device = json.loads(path.read_text(encoding="utf-8"))
        old = device["support"]["merlin"]
        data = support.get(path.stem, {})
        latest, beta = data.get("latest", ""), data.get("beta", "")
        new = {
            "eol": data.get("eol", False),
            # First day on the list, only for models without support
            **({"eol_date": old.get("eol_date", today)} if data.get("eol") else {}),
            "latest": latest,
            "latest_date": data.get("date", ""),
            "latest_beta": beta,
            "stable": [branch(latest)] if latest else [],
            "beta": [branch(beta)] if beta else [],
            "alpha": [],
            # A planned build keeps its fork until it is released
            "gnuton": data.get(
                "gnuton", old.get("plan", False) and old.get("gnuton", False)
            ),
            "plan": old.get("plan", False),
        }
        if new != old:
            device["support"]["merlin"] = new
            path.write_text(
                json.dumps(device, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
                newline="\n",
            )
            before = old.get("latest") or old.get("latest_beta") or "-"
            if before != (latest or beta or "-"):
                print(f"{path.stem}: {before} -> {latest or beta or '-'}")
    if unknown:
        print("not in the registry: " + ", ".join(sorted(unknown)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
