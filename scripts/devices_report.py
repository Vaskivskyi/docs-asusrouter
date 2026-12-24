"""Write the text of the bot pull requests from the changed device files.

Compares ``devices/``, ``firmware/``, ``merlin/`` and ``notes/`` in the working
tree with the last commit and prints Markdown: a table for each kind of change, failed
sources with their errors and the collapsed output of the scripts. The output
is in ``logs/<source>.log``.

Run: ``PYTHONPATH=extensions uv run python scripts/devices_report.py``
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any
from urllib.parse import quote

from devices_check import ROOT, flat, git
from devices_list import PAGE_BASE
from firmware_history import THREADS, load_threads, thread_version

from devices import model_label

LOGS = ROOT / "logs"
SOURCES = {
    "eol": "End of life",
    "stock": "Stock firmware",
    "merlin": "Merlin and Gnuton",
    "merlin_history": "Merlin and Gnuton history",
}
EOL_LABELS = {"eu": "EOL EU", "global": "EOL"}
# Rows of a table for releases found later, a new device brings its whole history
MAX_HISTORY = 20
# GitHub allows 65536 characters in a pull request
MAX_LOG = 20000
MAX_ERROR = 300
MAX_REASONS = 20
# Reasons of the check which only follow from another one
DERIVED = (".eol_history: ", ".eol_date: ")
# Fields shown in a table or following from one that is
COVERED = {
    "support.merlin.beta",
    "support.merlin.eol",
    "support.merlin.eol_date",
    "support.merlin.latest",
    "support.merlin.latest_beta",
    "support.merlin.latest_date",
    "support.merlin.stable",
    "support.stock.eol",
    "support.stock.eol_history",
    "support.stock.latest",
    "support.stock.latest_date",
}
CONFIRM = """\
More devices than usual lost their state on the \
[Asus EOL list](https://www.asus.com/event/network/EOL-product/)

- The change is real: merge this pull request
- The page is broken: do nothing, this pull request closes when the devices are back
"""


def changed(folder: str) -> dict[str, tuple[Any, Any]]:
    """Old and new content of the changed files by device, none when missing."""
    paths = git("diff", "--name-only", "--no-renames", "HEAD", "--", folder)
    paths += git("ls-files", "--others", "--exclude-standard", "--", folder)
    known = set(git("ls-tree", "-r", "--name-only", "HEAD", folder).splitlines())
    found = {}
    for name in sorted(paths.splitlines()):
        path = ROOT / name
        old = json.loads(git("show", f"HEAD:{name}")) if name in known else None
        new = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
        if old != new:
            found[path.stem] = old, new
    return found


def link(slug: str) -> str:
    """Name of a device, linked to its page."""
    path = ROOT / "devices" / f"{slug}.json"
    if not path.exists():
        return slug
    name = model_label(json.loads(path.read_text(encoding="utf-8")))
    return f"[{name}]({PAGE_BASE}{quote(slug)}/)"


def code(text: Any) -> str:
    """Inline code, a dash for nothing."""
    return f"`{str(text).replace('`', '')}`" if text else "-"


def table(title: str, header: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    """Section with a table, empty without rows."""
    if not rows:
        return ""
    lines = [header, tuple("---" for _ in header), *rows]
    return f"### {title}\n\n" + "".join(f"| {' | '.join(row)} |\n" for row in lines)


def release_date(folder: str, slug: str, version: str) -> str:
    """Release date of a version from the history, a dash when not known."""
    path = ROOT / folder / f"{slug}.json"
    items = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    dates = [item["date"] for item in items if item["version"] == version]
    return dates[0] if dates else "-"


def eol_state(state: Any) -> str:
    """End of life state for a table."""
    return EOL_LABELS[state] if state else "Supported"


def device_tables(devices: dict[str, tuple[Any, Any]]) -> list[str]:
    """Tables of the changes in ``devices/``."""
    stock, forks, eol, other = [], [], [], []
    for slug, (old, new) in devices.items():
        name = link(slug)
        if not old or not new:
            other.append((name, "device", "-", "added" if new else "removed"))
            continue
        before, after = flat(old), flat(new)
        fields = [
            field
            for field in sorted(before.keys() | after.keys())
            if before.get(field) != after.get(field)
        ]
        a, b = old["support"]["stock"], new["support"]["stock"]
        if (a["latest"], a["latest_date"]) != (b["latest"], b["latest_date"]):
            stock.append(
                (name, code(a["latest"]), code(b["latest"]), b["latest_date"] or "-")
            )
        if a.get("eol") != b.get("eol"):
            eol.append((name, "Asus", eol_state(a.get("eol")), eol_state(b.get("eol"))))
        a, b = old["support"]["merlin"], new["support"]["merlin"]
        fork = "Gnuton" if b["gnuton"] or a["gnuton"] else "Merlin"
        if (a["latest"], a["latest_date"]) != (b["latest"], b["latest_date"]):
            released = b["latest_date"] or release_date("merlin", slug, b["latest"])
            forks.append((name, fork, code(a["latest"]), code(b["latest"]), released))
        old_beta, new_beta = a.get("latest_beta", ""), b.get("latest_beta", "")
        if old_beta != new_beta:
            released = release_date("merlin", slug, new_beta)
            versions = code(old_beta), code(new_beta)
            forks.append((name, f"{fork} beta", *versions, released))
        if a["eol"] != b["eol"]:
            states = eol_state(a["eol"] and "global"), eol_state(b["eol"] and "global")
            eol.append((name, "Merlin", *states))
        other += [
            (name, code(field), code(before.get(field)), code(after.get(field)))
            for field in fields
            if field not in COVERED
        ]
    return [
        table("Stock firmware", ("Device", "Before", "Now", "Released"), stock),
        table(
            "Merlin and Gnuton",
            ("Device", "Firmware", "Before", "Now", "Released"),
            forks,
        ),
        table("End of life", ("Device", "Support by", "Before", "Now"), eol),
        table("Other changes", ("Device", "Field", "Before", "Now"), other),
    ]


def history_tables(
    folder: str, title: str, devices: dict[str, tuple[Any, Any]]
) -> list[str]:
    """Tables of the changed releases the tables of the devices do not show."""
    removed, added, dates = [], [], []
    for slug, (old, new) in changed(folder).items():
        name = link(slug)
        known = {(i["version"], i.get("beta", False)): i for i in old or []}
        after = (devices.get(slug) or (None, None))[1]
        support = (
            after["support"]["stock" if folder == "firmware" else "merlin"]
            if after
            else {}
        )
        shown = {support.get("latest"), support.get("latest_beta")}
        for item in new or []:
            beta = item.get("beta", False)
            before = known.get((item["version"], beta))
            row = name, code(item["version"]) + (" beta" if beta else "")
            if not before:
                # A stock beta can have the version of a release
                if item["version"] not in shown or (beta and folder == "firmware"):
                    added.append((*row, item["date"]))
                continue
            if before["date"] != item["date"]:
                dates.append((*row, before["date"], item["date"]))
            if bool(before.get("removed")) != bool(item.get("removed")):
                state = "Removed" if item.get("removed") else "Listed again"
                removed.append((*row, item["date"], state))
    rest = len(added) - MAX_HISTORY
    if rest > 0:
        added = [*added[:MAX_HISTORY], (f"and {rest} more", "", "")]
    return [
        table(
            f"{title}: removed releases",
            ("Device", "Version", "Released", "State"),
            removed,
        ),
        table(f"{title}: more releases", ("Device", "Version", "Released"), added),
        table(f"{title}: dates", ("Device", "Version", "Before", "Now"), dates),
    ]


def notes_table() -> str:
    """Table of the releases whose notes Asus changed."""
    rows = []
    for slug, (old, new) in changed("notes").items():
        before = {(i["version"], i.get("beta", False)): i["notes"] for i in old or []}
        versions = [
            code(item["version"]) + (" beta" if item.get("beta") else "")
            for item in new or []
            if before.get((item["version"], item.get("beta", False)), item["notes"])
            != item["notes"]
        ]
        if versions:
            rows.append((link(slug), ", ".join(versions)))
    return table("Changed release notes", ("Device", "Versions"), rows)


def threads_table() -> str:
    """Table of the Merlin versions without a link to their announcement."""
    known = load_threads()
    missing = {
        thread_version(item["version"]): item["date"]
        for path in (ROOT / "merlin").glob("*.json")
        for item in json.loads(path.read_text(encoding="utf-8"))
        if not item.get("gnuton") and thread_version(item["version"]) not in known
    }
    rows = [
        (code(version), day)
        for version, day in sorted(missing.items(), key=lambda row: row[1])
    ]
    return table(f"Add to `{THREADS.name}`", ("Merlin", "Released"), rows)


def log(source: str) -> list[str]:
    """Output of a script without the devices that did not change."""
    path = LOGS / f"{source}.log"
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return [line for line in lines if line.strip() and ": up to date: " not in line]


def failures(failed: list[str]) -> str:
    """Warning with the errors of the failed sources."""
    if not failed:
        return ""
    lines = [
        "> [!WARNING]",
        "> Some sources had errors, what failed keeps its last known data",
        ">",
    ]
    for source in failed:
        output = log(source)
        errors = [line for line in output if ": failed: " in line] or output[-1:]
        lines += [
            f"> - {SOURCES[source]}: {code(error[:MAX_ERROR])}"
            for error in errors or [""]
        ]
    return "\n".join(lines) + "\n"


def logs() -> str:
    """Collapsed output of all scripts."""
    lines = []
    for source, title in SOURCES.items():
        if output := log(source):
            lines += [f"{title}:", *output, ""]
    if not lines:
        return ""
    text = "\n".join(lines).rstrip().replace("```", "'''")
    if len(text) > MAX_LOG:
        text = f"{text[:MAX_LOG]}\n(cut, see the workflow run)"
    return (
        "<details>\n<summary>Full log</summary>\n\n"
        f"```text\n{text}\n```\n\n</details>\n"
    )


def headline(count: int, reviewed: str) -> str:
    """Whether the pull request merges by itself, with the reasons if not."""
    devices = f"{count} device{'' if count == 1 else 's'} changed"
    if reviewed == "success":
        return f"**Merges by itself:** {devices}\n"
    reasons = [
        code(line[:MAX_ERROR])
        for line in log("check")
        if not any(field in line for field in DERIVED)
    ] or ["The check did not run"]
    rest = len(reasons) - MAX_REASONS
    if rest > 0:
        reasons = [*reasons[:MAX_REASONS], f"and {rest} more, see the workflow run"]
    return f"**Needs your review:** {devices}\n\n" + "".join(
        f"- {reason}\n" for reason in reasons
    )


def main() -> None:
    """Print the text of the pull request."""
    parser = argparse.ArgumentParser(description="Text of a bot pull request")
    parser.add_argument("--check", default="", help="outcome of devices_check.py")
    parser.add_argument(
        "--failed", nargs="*", default=[], choices=SOURCES, help="failed sources"
    )
    parser.add_argument(
        "--confirm", action="store_true", help="devices removed from the EOL list"
    )
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    devices = changed("devices")
    if args.confirm:
        parts = [CONFIRM, *device_tables(devices)]
    else:
        slugs = {*devices, *changed("firmware"), *changed("merlin"), *changed("notes")}
        parts = [
            headline(len(slugs), args.check),
            failures(args.failed),
            *device_tables(devices),
            *history_tables("firmware", "Stock firmware", devices),
            *history_tables("merlin", "Merlin and Gnuton", devices),
            notes_table(),
            threads_table(),
            logs(),
        ]
    print("\n".join(part for part in parts if part), end="")


if __name__ == "__main__":
    main()
