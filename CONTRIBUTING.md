# Contributing to the AsusRouter documentation

This document describes the basics of contributing to the documentation of the **AsusRouter** project.

## Small fixes

Every page is a Markdown file in `docs/`. For a typo or an outdated line, edit the file directly on GitHub and open a pull request to `main`.

If AI helped to write a pull request, say so in the AI use field.

## Local preview

The site is built with [Zensical](https://zensical.org/). The project uses [uv](https://github.com/astral-sh/uv) and [prek](https://github.com/j178/prek).

```sh
uv sync
PYTHONPATH=extensions uv run zensical serve
```

On Windows PowerShell, set the path first: `$env:PYTHONPATH = "extensions"`.

Before opening a pull request, check that the site builds without issues and run the checks:

```sh
PYTHONPATH=extensions uv run zensical build --strict
prek run --all-files
```

## Device pages

Each device has its data in `devices/<slug>.json` and pictures in `docs/devices/<slug>/` (`main.png`, `ports-NNN.png`, numbered `NNN.png`). The page `docs/devices/<slug>.md` holds `{{ device <slug> }}` and the device list holds `{{ device_list }}`: `extensions/devices.py` renders both at build time.

After adding a device, rebuild the device menu `docs/devices/.nav.yml` (WiFi generation, then ROG / TUF / ZenWiFi / ExpertWiFi / Other):

```sh
PYTHONPATH=extensions uv run python scripts/devices_nav.py
```

A bot updates the firmware data every day. To do it by hand:

```sh
# Latest stock firmware from the Asus support pages
uv run python scripts/firmware_update.py
# Merlin and Gnuton support from asuswrt-merlin.net and the Gnuton firmware page
uv run python scripts/merlin_update.py
```

## Generated files

Do not edit `compatibility.yml` by hand, `scripts/compatibility_update.py` writes it. `merlin-threads.yml` is the opposite: add the SNBForums thread of each new Merlin release by hand, the bot lists the missing ones in its pull requests.
