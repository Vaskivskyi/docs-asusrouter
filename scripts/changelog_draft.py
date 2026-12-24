"""Draft changelog files from GitHub release notes.

Writes ``changelog/<product>/<version>.md`` for each release, keeping only the
sections users need: Updating from 0.x, Breaking changes, New modules, Features, Updated, Bug fixes,
Under the hood and Translations.
Everything else (dependencies, testing, GitHub, refactoring, documentation) is
dropped. Entries follow the changelog style:

- a past-tense verb first, no full stop at the end
- issues as ``#123``, issues of the other repository as ``asusrouter#123``;
  pull requests are not referenced, a contributor keeps ``thanks @user``
- forum reports as ``[forum](url)``
- sublists indented by 2 spaces
- entries starting with "Fixed" under Bug fixes

For the integration, ``library`` holds the library version of the release,
read from ``manifest.json`` at the release tag.

Input is JSON lines with ``tag``, ``name``, ``date`` and ``body`` per release,
as from ``gh api repos/<repo>/releases``. GitHub is queried with ``gh`` to tell
issues from pull requests:

    uv run python scripts/changelog_draft.py library releases.jsonl

Existing files are kept unless ``--force`` is given. The draft is meant to be
reviewed: titles, wording and entries without meaning for users.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG_DIR = ROOT / "changelog"

OWNER = "Vaskivskyi"
REPOSITORIES = {"library": "asusrouter", "integration": "ha-asusrouter"}
MANIFEST = "custom_components/asusrouter/manifest.json"

SECTIONS = (
    "Updating from 0.x",
    "Breaking changes",
    "New modules",
    "Features",
    "Updated",
    "Bug fixes",
    "Under the hood",
    "Translations",
)

# Heading text (lowercase, without emoji) to section; None drops the content
HEADING_MAP: dict[str, str | None] = {
    "breaking": "Breaking changes",
    "breaking changes": "Breaking changes",
    "compatibility": "Breaking changes",
    "deprecation": "Breaking changes",
    "deprecation warning": "Breaking changes",
    "requirements": "Breaking changes",
    "features": "Features",
    "features and fixes": "Features",
    "new features": "Features",
    "new modules": "New modules",
    "performance": "Features",
    "performance and under the hood": "Under the hood",
    "updated features": "Updated",
    "updated modules": "Updated",
    "bug fixes": "Bug fixes",
    "fixes": "Bug fixes",
    "translation": "Translations",
    "translations": "Translations",
    "updating from 0.x": "Updating from 0.x",
}

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
SHORTCODE = re.compile(r":[a-z0-9_+-]+:")
LEADING_SYMBOLS = re.compile(r"^[^\w`]+")
# Release version, with an optional pre-release part as in ``2.0.0b0``
VERSION = re.compile(r"\d+\.\d+\.\d+(?:(?:a|b|rc)\d+)?")
# Final patch release: its requirements are those of the minor release
PATCH = re.compile(r"\d+\.\d+\.[1-9]\d*")

# Imperative first words of entries, to the past tense used everywhere
PAST_TENSE = {
    "Add": "Added",
    "Allow": "Allowed",
    "Change": "Changed",
    "Check": "Checked",
    "Fix": "Fixed",
    "Get": "Got",
    "Handle": "Handled",
    "Ignore": "Ignored",
    "Improve": "Improved",
    "Migrate": "Migrated",
    "Move": "Moved",
    "Optimize": "Optimized",
    "Pass": "Passed",
    "Raise": "Raised",
    "Recover": "Recovered",
    "Remove": "Removed",
    "Replace": "Replaced",
    "Require": "Required",
    "Retry": "Retried",
    "Return": "Returned",
    "Select": "Selected",
    "Separate": "Separated",
    "Sort": "Sorted",
    "Support": "Supported",
    "Switch": "Switched",
    "Update": "Updated",
    "Upgrade": "Upgraded",
    "Use": "Used",
}

ENTRY = re.compile(r"^(\s*)[*+-]\s+(.*)$")
# The author's own mention adds nothing to an entry
SELF_MENTION = re.compile(rf"\s+@{OWNER}\b")
# A group of references and credits in parentheses, as in "(#12, thanks @user)"
GROUP = re.compile(r" ?\(([^()]*)\)")
GROUP_ITEM = re.compile(r"^(?:([\w-]+)#)?#?(\d+)$")
REFERENCE = re.compile(r"(?<![\w/&\[-])(?:(asusrouter|ha-asusrouter)#|#)(\d+)\b")


def clean_heading(text: str) -> str:
    """Heading text without emoji, shortcodes and trailing colon."""
    text = SHORTCODE.sub("", text)
    text = LEADING_SYMBOLS.sub("", text)
    return text.strip().rstrip(":").strip().lower()


def classify(text: str) -> str | None:
    """Section for a heading, None to drop it."""
    key = clean_heading(text)
    if key in HEADING_MAP:
        return HEADING_MAP[key]
    if key.startswith("this release has the same breaking changes"):
        return "Breaking changes"
    return None


def title_from_name(name: str, version: str) -> str:
    """Release title without emoji and version."""
    text = SHORTCODE.sub("", name or "")
    text = text.replace(version, " ")
    text = LEADING_SYMBOLS.sub("", text)
    return re.sub(r"\s+", " ", text).strip(" -–—:")


def split_sections(body: str, *, patch: bool = False) -> dict[str, list[str]]:
    """Lines of the kept sections of a release body."""
    sections: dict[str, list[str]] = {name: [] for name in SECTIONS}
    current: str | None = None
    level = 0
    for raw in (body or "").replace("\r\n", "\n").split("\n"):
        match = HEADING.match(raw)
        if match:
            depth = len(match.group(1))
            section = classify(match.group(2))
            if patch and clean_heading(match.group(2)) == "requirements":
                section = None
            if section is not None:
                current, level = section, depth
                continue
            if current is not None and depth > level:
                # Sub-heading inside a kept section: its entries stay
                continue
            current = None
            continue
        if current is not None:
            sections[current].append(raw.rstrip())
    return sections


def plain_references(text: str, own: str) -> str:
    """GitHub and forum links as plain references, credits as ``thanks``."""
    other = next(name for name in REPOSITORIES.values() if name != own)
    base = f"https://github.com/{OWNER}"
    text = re.sub(
        rf"\[[^\]]*?(\d+)\]\({base}/{own}/(?:issues|pull)/\d+/?\)", r"#\1", text
    )
    text = re.sub(
        rf"\[[^\]]*?(\d+)\]\({base}/{other}/(?:issues|pull)/\d+/?\)",
        rf"{other}#\1",
        text,
    )
    text = re.sub(rf"{base}/{own}/(?:issues|pull)/(\d+)/?", r"#\1", text)
    # Full ``owner/repository#123`` references, as GitHub writes them
    text = re.sub(rf"\b{OWNER}/{own}#(\d+)", r"#\1", text)
    text = re.sub(rf"\b{OWNER}/{other}#(\d+)", rf"{other}#\1", text)
    text = re.sub(rf"{base}/{other}/(?:issues|pull)/(\d+)/?", rf"{other}#\1", text)
    text = re.sub(
        r"\[#?C?\d+\]\((https://community\.home-assistant\.io/[^)?]*)(\?[^)]*)?\)",
        r"[forum](\1)",
        text,
    )
    text = re.sub(r"\((?:via|reports?) ", "(", text)
    text = re.sub(r" via ((?:asusrouter|ha-asusrouter)?#\d+)", r" (\1)", text)
    text = re.sub(r"\(by @([\w-]+)\)", r"(thanks @\1)", text)
    text = re.sub(r"\((#[\d, #]+)\) @([\w-]+)$", r"(\1, thanks @\2)", text)
    return re.sub(r"(?<=[^(\s]) @([\w-]+)$", r" (thanks @\1)", text)


def normalize(line: str, own: str) -> str:
    """One list style, past tense, plain references, no full stop."""
    match = ENTRY.match(line)
    if not match:
        return line
    indent, text = match.groups()
    text = SELF_MENTION.sub("", text).strip()
    first, _, rest = text.partition(" ")
    if first in PAST_TENSE:
        text = f"{PAST_TENSE[first]} {rest}".rstrip()
    text = re.sub(r"(?<!\.)\.$", "", plain_references(text, own))
    return f"{indent}- {text}"


def indent_by_two(lines: list[str]) -> list[str]:
    """Sublists indented by 2 spaces per level."""
    indents = {len(line) - len(line.lstrip()) for line in lines if line[:1] == " "}
    if not indents or min(indents) == 2:
        return lines
    unit = min(indents)
    return [
        " " * ((len(line) - len(line.lstrip())) // unit * 2) + line.lstrip()
        if line[:1] == " "
        else line
        for line in lines
    ]


def tidy(lines: list[str], seen: set[str], own: str) -> list[str]:
    """Normalize entries, drop duplicates, blank lines and loose text."""
    out: list[str] = []
    for line in indent_by_two([normalize(line, own) for line in lines]):
        if not line.strip() or not line.lstrip().startswith("- "):
            continue
        if line.startswith("- "):
            if line in seen:
                continue
            seen.add(line)
        out.append(line)
    return out


def fixes_to_bug_fixes(sections: dict[str, list[str]]) -> None:
    """Move entries starting with "Fixed", with their sublists, to Bug fixes."""
    keep: list[str] = []
    fixes: list[str] = []
    is_fix = False
    for line in sections["Features"]:
        if line.startswith("- "):
            is_fix = line.startswith("- Fixed ")
        (fixes if is_fix else keep).append(line)
    sections["Features"] = keep
    sections["Bug fixes"] = fixes + sections["Bug fixes"]


def render(meta: dict[str, str], sections: dict[str, list[str]]) -> str:
    """Changelog file content."""
    parts = ["---", *(f"{key}: {value}" for key, value in meta.items()), "---", ""]
    for name in SECTIONS:
        if sections[name]:
            parts += [f"### {name}", "", *sections[name], ""]
    return "\n".join(parts)


def gh(*args: str) -> str:
    """Output of a ``gh`` command."""
    return subprocess.run(
        ["gh", *args], capture_output=True, text=True, check=True
    ).stdout


def pull_requests(repository: str, numbers: set[int]) -> set[int]:
    """Numbers among ``numbers`` that are pull requests."""
    found: set[int] = set()
    ordered = sorted(numbers)
    for start in range(0, len(ordered), 100):
        fields = " ".join(
            f"n{n}: issueOrPullRequest(number: {n}) {{ __typename }}"
            for n in ordered[start : start + 100]
        )
        query = (
            f'query {{ repository(owner: "{OWNER}", name: "{repository}") '
            f"{{ {fields} }} }}"
        )
        data = json.loads(gh("api", "graphql", "-f", f"query={query}"))
        for key, value in data["data"]["repository"].items():
            if value and value["__typename"] == "PullRequest":
                found.add(int(key[1:]))
    return found


def references(text: str, own: str) -> set[tuple[str, int]]:
    """Repository and number of every reference outside inline code."""
    found: set[tuple[str, int]] = set()
    for part in text.split("`")[::2]:
        for match in REFERENCE.finditer(part):
            found.add((match.group(1) or own, int(match.group(2))))
    return found


def drop_pull_requests(line: str, own: str, pulls: set[tuple[str, int]]) -> str:
    """Remove pull request references, keep issues and credits."""

    def group(match: re.Match[str]) -> str:
        items = [item.strip() for item in match.group(1).split(",")]
        if not all(
            GROUP_ITEM.match(item) or item.startswith(("thanks @", "[forum]"))
            for item in items
        ):
            return match.group(0)
        kept = []
        for item in items:
            reference = GROUP_ITEM.match(item)
            if reference:
                key = (reference.group(1) or own, int(reference.group(2)))
                if key in pulls:
                    continue
            kept.append(item)
        return f" ({', '.join(kept)})" if kept else ""

    parts = line.split("`")
    parts[::2] = [GROUP.sub(group, part) for part in parts[::2]]
    return "`".join(parts)


def library_version(tag: str) -> str:
    """Library version an integration release requires."""
    content = gh(
        "api",
        f"repos/{OWNER}/{REPOSITORIES['integration']}/contents/{MANIFEST}?ref={tag}",
        "--jq",
        ".content",
    )
    manifest = json.loads(base64.b64decode(content))
    for requirement in manifest.get("requirements", []):
        if requirement.lower().startswith("asusrouter"):
            match = VERSION.search(requirement)
            if match:
                return match.group(0)
    return ""


def main() -> None:
    """Write one draft per release."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("product", choices=tuple(REPOSITORIES))
    parser.add_argument("releases", type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    own = REPOSITORIES[args.product]

    out_dir = CHANGELOG_DIR / args.product
    out_dir.mkdir(parents=True, exist_ok=True)
    drafts: dict[Path, tuple[dict[str, str], dict[str, list[str]]]] = {}
    skipped = 0
    for line in args.releases.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        release = json.loads(line)
        match = VERSION.search(release["tag"])
        if match is None:
            continue
        version = match.group(0)
        target = out_dir / f"{version}.md"
        if target.exists() and not args.force:
            skipped += 1
            continue
        raw = split_sections(
            release.get("body") or "", patch=PATCH.fullmatch(version) is not None
        )
        # An entry listed in two sections is kept in the first only
        seen: set[str] = set()
        sections = {name: tidy(raw[name], seen, own) for name in SECTIONS}
        fixes_to_bug_fixes(sections)
        meta = {
            "version": version,
            # Date only, also from a full ISO timestamp
            "date": release["date"][:10],
            "title": title_from_name(release.get("name") or "", version),
        }
        if args.product == "integration":
            meta["library"] = library_version(release["tag"])
        meta["milestone"] = "false"
        drafts[target] = (meta, sections)

    found: set[tuple[str, int]] = set()
    for _, sections in drafts.values():
        for lines in sections.values():
            found |= references("\n".join(lines), own)
    pulls = {
        (repository, number)
        for repository in REPOSITORIES.values()
        for number in pull_requests(
            repository, {n for name, n in found if name == repository}
        )
    }
    for target, (meta, sections) in drafts.items():
        for name, lines in sections.items():
            sections[name] = [drop_pull_requests(line, own, pulls) for line in lines]
        target.write_text(render(meta, sections), encoding="utf-8", newline="\n")
    print(f"Wrote {len(drafts)}, kept {skipped} existing")


if __name__ == "__main__":
    main()
