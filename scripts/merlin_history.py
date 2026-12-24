"""Update the Merlin and Gnuton release history of all devices.

Merlin: the firmware files by model on SourceForge, with the release dates of
its changelogs. Gnuton: the releases on GitHub, with the model in the name of
each file. Every release is kept in ``merlin/<slug>.json``, newest first, also
after its file is gone. The date of a known release never changes, a project
can publish its old releases again.

Run: ``uv run python scripts/merlin_history.py``
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.parse
import urllib.request
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Any

from merlin_update import ALIASES, REGISTRY, version

HISTORY = REGISTRY.parent / "merlin"
SOURCEFORGE = "https://sourceforge.net/projects/asuswrt-merlin"
CHANGELOGS = ("Changelog-3006", "Changelog-NG", "Changelog-386", "Changelog")
GITHUB = "https://api.github.com/repos/Asuswrt-Merlin"
GNUTON = ("asuswrt-merlin.ng-3004.gnuton", "asuswrt-merlin.ng-3006.gnuton")
# The most files SourceForge returns for a folder
FEED_SIZE = 100
# Names of the files that differ from the registry slug and the release pages
FILE_ALIASES = ALIASES | {
    "RT-AX58U_V2": "RT-AX58UV2",
    "RT-AX82U_V2": "RT-AX82UV2",
    "RT-AX95Q": "ZenWiFiAX(XT8)",
    "RT-AXE95Q": "ZenWiFiET8",
    "TUF-AX3000_V2": "TUF-AX3000V2",
    "XT12": "ZenWiFiProXT12",
}
FOLDER = re.compile(r'href="/projects/asuswrt-merlin/files/([^/"]+)/"')
FEED_ITEM = re.compile(
    r"<title><!\[CDATA\[(?P<path>/[^\]]+)\]\]></title>.*?"
    r"<pubDate>(?P<date>[^<]+)</pubDate>",
    re.DOTALL,
)
# RT-AX86U_3004_388.13_2.zip, RT-AX86U_3006_102.10_beta3.zip
MERLIN_FILE = re.compile(
    r"_(?P<version>\d{3}\.\d+(?:_\d+)?(?:_?(?:alpha|beta)\d+)?)\.zip$"
)
# 3006.102.9 (23-Sept-2026)
CHANGELOG_ENTRY = re.compile(
    r"^(?P<version>\d[\d._]*) +\((?P<day>\d+)-(?P<month>[A-Za-z]{3})[a-z]*-(?P<year>\d{4})\)",
    re.MULTILINE,
)
# RT-AX92U_3004_388.13_2-gnuton0_beta1_ubi.w
GNUTON_FILE = re.compile(
    r"^(?P<model>[A-Z][\w-]*?)_(?:\d{4}_)*(?:\d{4}\.)?\d{3}\.\S*\.(?:pkgtb|trx|w)$"
)
PRERELEASE = re.compile(r"alpha|beta")

# Release by version for each slug
Found = dict[str, dict[str, dict[str, Any]]]


def get(url: str) -> str:
    """Text of a page."""
    request = urllib.request.Request(url)
    token = os.environ.get("GH_TOKEN")
    if token and url.startswith(GITHUB):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def add(found: Found, name: str, release: dict[str, Any]) -> None:
    """Add a release of a model, the earliest one if a version is there twice."""
    releases = found.setdefault(FILE_ALIASES.get(name, name), {})
    known = releases.get(release["version"])
    if known is None or release["date"] < known["date"]:
        releases[release["version"]] = release


def changelog_dates() -> dict[str, str]:
    """Release dates by version."""
    dates = {}
    for name in CHANGELOGS:
        text = get(f"{SOURCEFORGE}/files/Documentation/{name}.txt/download")
        for item in CHANGELOG_ENTRY.finditer(text):
            day = datetime.strptime(
                f"{item['day']} {item['month']} {item['year']}", "%d %b %Y"
            )
            dates[version(item["version"])] = day.date().isoformat()
    return dates


def folder_files(folder: str) -> list[tuple[str, str]]:
    """Files of a SourceForge folder with their upload days."""
    path = urllib.parse.quote(f"/{folder}")
    feed = get(f"{SOURCEFORGE}/rss?path={path}&limit={FEED_SIZE}")
    return [
        (item["path"], parsedate_to_datetime(item["date"]).date().isoformat())
        for item in FEED_ITEM.finditer(feed)
    ]


def merlin() -> Found:
    """Merlin releases by model."""
    dates = changelog_dates()
    folders = sorted(set(FOLDER.findall(get(f"{SOURCEFORGE}/files/"))))
    found: Found = {}
    with ThreadPoolExecutor(4) as pool:
        for folder, files in zip(folders, pool.map(folder_files, folders), strict=True):
            for path, uploaded in files:
                item = MERLIN_FILE.search(path)
                if not item:
                    continue
                name = item["version"].removesuffix("_0")
                release = {"version": name, "date": dates.get(name, uploaded)}
                if PRERELEASE.search(name):
                    release["beta"] = True
                add(found, folder, release)
    return found


def github_releases(repository: str) -> Iterator[dict[str, Any]]:
    """All releases of a repository."""
    page = 1
    while items := json.loads(
        get(f"{GITHUB}/{repository}/releases?per_page=100&page={page}")
    ):
        yield from items
        page += 1


def gnuton() -> Found:
    """Gnuton releases by model."""
    found: Found = {}
    for repository in GNUTON:
        for item in github_releases(repository):
            # Test snapshots have no version
            if not item["tag_name"][0].isdigit():
                continue
            release = {
                "version": version(item["tag_name"]),
                "date": item["published_at"][:10],
                "gnuton": True,
            }
            # Name of the release page, most have a prefix
            if item["tag_name"] != release["version"]:
                release["tag"] = item["tag_name"]
            if item["prerelease"] or PRERELEASE.search(item["tag_name"]):
                release["beta"] = True
            files = (GNUTON_FILE.match(asset["name"]) for asset in item["assets"])
            for name in {file["model"] for file in files if file}:
                add(found, name, release)
    return found


def update(slug: str, releases: dict[str, dict[str, Any]]) -> list[str]:
    """Add the releases to the known ones, return the new versions."""
    path = HISTORY / f"{slug}.json"
    known = {}
    if path.exists():
        known = {
            item["version"]: item
            for item in json.loads(path.read_text(encoding="utf-8"))
        }
    new = [name for name in releases if name not in known]
    untagged = [
        name
        for name in releases.keys() & known.keys()
        if "tag" in releases[name] and "tag" not in known[name]
    ]
    for name in untagged:
        known[name]["tag"] = releases[name]["tag"]
    if new or untagged:
        history = sorted(
            (releases | known).values(),
            key=lambda item: (item["date"], item["version"]),
            reverse=True,
        )
        path.parent.mkdir(exist_ok=True)
        path.write_text(
            json.dumps(history, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
    return new


def main() -> int:
    slugs = {path.stem for path in REGISTRY.glob("*.json")}
    unknown = set()
    failed = False
    for name, source in (("Merlin", merlin), ("Gnuton", gnuton)):
        try:
            found = source()
        except (OSError, ValueError) as error:
            print(f"{name}: {type(error).__name__}: {error}")
            found = {}
        if not found:
            print(f"{name}: no releases found")
            failed = True
        for slug, releases in sorted(found.items()):
            if slug not in slugs:
                unknown.add(slug)
            elif new := update(slug, releases):
                print(
                    f"{slug}: {len(new)} new, latest {max(new, key=lambda v: releases[v]['date'])}"
                )
    if unknown:
        print("not in the registry: " + ", ".join(sorted(unknown)))
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
