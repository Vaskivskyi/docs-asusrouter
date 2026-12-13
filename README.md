# AsusRouter Documentation

This repository contains the documentation for the [AsusRouter library](https://github.com/Vaskivskyi/asusrouter) and the [AsusRouter Home Assistant integration](https://github.com/Vaskivskyi/ha-asusrouter), and all needed for building and deploying [asusrouter.vaskivskyi.com](https://asusrouter.vaskivskyi.com).

The site is built with [Zensical](https://zensical.org/).

## Local preview

```
uv sync
PYTHONPATH=extensions uv run zensical serve
```

On Windows PowerShell, set the path first: `$env:PYTHONPATH = "extensions"`.

## Device pages

Each device has its data in `devices/<slug>.json` and pictures in `docs/devices/<slug>/` (`main.png`, `ports-NNN.png`, numbered `NNN.png`). The page `docs/devices/<slug>.md` holds `{{ device <slug> }}` and the device list holds `{{ device_list }}`: `extensions/devices.py` renders both at build time.

After adding a device, rebuild the device menu `docs/devices/.nav.yml` (WiFi generation, then ROG / TUF / ZenWiFi / Other):

```
PYTHONPATH=extensions uv run python scripts/devices_nav.py
```

To update the latest stock firmware of all devices from the Asus support pages:

```
uv run python scripts/firmware_update.py
```

To update Merlin and Gnuton support of all devices from asuswrt-merlin.net and the Gnuton firmware page:

```
uv run python scripts/merlin_update.py
```
