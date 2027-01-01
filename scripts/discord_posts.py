"""Post new firmware and device changes to Discord.

Compares ``devices/``, ``firmware/`` and ``merlin/`` between two commits. Prints
the messages, with ``--send`` posts them to the webhooks in the environment:
``DISCORD_FIRMWARE_WEBHOOK`` and ``DISCORD_DEVICES_WEBHOOK``.

Run: ``PYTHONPATH=extensions uv run python scripts/discord_posts.py OLD NEW``
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import quote

from devices_check import git
from devices_list import PAGE_BASE

from devices import model_label

# An older release is history found later, not news
MAX_AGE = timedelta(days=14)
# Discord allows 4096 characters in an embed
MAX_TEXT = 4000
# Keeps a line shorter than an embed
MAX_LINE_DEVICES = 20
BLUE = 0x1A82FF
RED = 0xD9534F
EOL_TEXT = {
    "eu": "is now end of life in the EU",
    "global": "is now end of life",
}

Groups = dict[tuple[str, bool], list[str]]


def changed(old: str, new: str, folder: str) -> dict[str, tuple[Any, Any]]:
    """Old and new content of the changed files by device, none when missing."""
    names = git("diff", "--name-only", "--no-renames", old, new, "--", folder)
    return {
        PurePosixPath(name).stem: (load(old, name), load(new, name))
        for name in sorted(names.splitlines())
    }


def load(commit: str, name: str) -> Any:
    """Content of a file in a commit, none when it does not exist."""
    if not git("ls-tree", "--name-only", commit, "--", name):
        return None
    return json.loads(git("show", f"{commit}:{name}"))


def link(slug: str, device: dict[str, Any]) -> str:
    """Name of a device, linked to its page."""
    return f"[{model_label(device)}]({PAGE_BASE}{quote(slug)}/)"


def embeds(title: str, lines: list[str], color: int = BLUE) -> list[dict[str, Any]]:
    """Embeds with the lines, split at the limit of Discord."""
    texts: list[str] = []
    for line in lines:
        if texts and len(texts[-1]) + len(line) < MAX_TEXT:
            texts[-1] += f"\n{line}"
        else:
            texts.append(line)
    return [{"title": title, "description": text, "color": color} for text in texts]


def version_lines(groups: Groups) -> list[str]:
    """One line for each version with its devices."""
    lines = []
    for (version, beta), names in sorted(groups.items()):
        label = f"**{version}**{' 🧪 beta' if beta else ''}"
        for start in range(0, len(names), MAX_LINE_DEVICES):
            part = ", ".join(names[start : start + MAX_LINE_DEVICES])
            lines.append(f"{label}: {part}")
    return lines


def firmware_posts(old: str, new: str) -> list[dict[str, Any]]:
    """New releases and those Asus removed."""
    oldest = date.fromisoformat(git("show", "-s", "--format=%cs", new).strip())
    oldest -= MAX_AGE
    added: dict[str, Groups] = defaultdict(lambda: defaultdict(list))
    removed: Groups = defaultdict(list)
    for folder in ("firmware", "merlin"):
        for slug, (before, after) in changed(old, new, folder).items():
            device = load(new, f"devices/{slug}.json")
            # A new device brings its whole history
            if not device or not load(old, f"devices/{slug}.json"):
                continue
            name = link(slug, device)
            known = {(i["version"], i.get("beta", False)): i for i in before or []}
            versions = {version for version, _ in known}
            releases = {i["version"] for i in after or [] if not i.get("beta")}
            for item in after or []:
                version, beta = key = item["version"], item.get("beta", False)
                if item.get("removed"):
                    # A beta that became a release is in the list of new ones
                    if not known.get(key, {}).get("removed") and not (
                        beta and version in releases
                    ):
                        removed[key].append(name)
                    continue
                # Only a stock beta can have the version of a release
                if key in known or (folder == "merlin" and version in versions):
                    continue
                if date.fromisoformat(item["date"]) >= oldest:
                    fork = "Gnuton" if item.get("gnuton") else "Merlin"
                    source = "ASUS" if folder == "firmware" else fork
                    added[source][key].append(name)
    posts = []
    for source, icon in (("ASUS", "🆕"), ("Merlin", "🧩"), ("Gnuton", "🧩")):
        posts += embeds(f"{icon} New {source} firmware", version_lines(added[source]))
    return posts + embeds("🗑️ Removed by ASUS", version_lines(removed), RED)


def device_posts(old: str, new: str) -> list[dict[str, Any]]:
    """New and confirmed devices and those at their end of life."""
    lines = []
    for slug, (before, after) in changed(old, new, "devices").items():
        if not after:
            continue
        name = f"**{link(slug, after)}**"
        confirmed = after.get("status") == "confirmed"
        if not before:
            state = ", confirmed to work with AsusRouter" if confirmed else ""
            lines.append(f"🆕 {name} is now in the device list{state}")
            continue
        if confirmed and before.get("status") != "confirmed":
            lines.append(f"✅ {name} is now confirmed to work with AsusRouter")
        was, now = (i["support"]["stock"].get("eol") for i in (before, after))
        if now and was is not None and was != now:
            lines.append(f"⚠️ {name} {EOL_TEXT[now]}")
    return embeds("Device news", lines)


def send(webhook: str, post: dict[str, Any]) -> None:
    """Post one message without pings."""
    request = urllib.request.Request(
        webhook,
        json.dumps({"embeds": [post], "allowed_mentions": {"parse": []}}).encode(),
        # Discord refuses the default agent of Python
        {"Content-Type": "application/json", "User-Agent": "docs-bot/1.0"},
    )
    with urllib.request.urlopen(request, timeout=30):
        pass


def main() -> None:
    """Print or send the messages."""
    parser = argparse.ArgumentParser(description="Discord posts of a data update")
    parser.add_argument("old", help="commit before the update")
    parser.add_argument("new", help="commit with the update")
    parser.add_argument("--send", action="store_true", help="post the messages")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    for variable, posts in (
        ("DISCORD_FIRMWARE_WEBHOOK", firmware_posts(args.old, args.new)),
        ("DISCORD_DEVICES_WEBHOOK", device_posts(args.old, args.new)),
    ):
        webhook = os.environ.get(variable, "").strip()
        for post in posts:
            print(f"{post['title']}\n{post['description']}\n")
            if args.send and webhook:
                send(webhook, post)
        if posts and args.send and not webhook:
            print(f"::warning::{variable} is not set, nothing sent")


if __name__ == "__main__":
    main()
