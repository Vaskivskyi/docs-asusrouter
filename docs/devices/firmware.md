---
title: Stock firmware
description: "Latest stock firmware releases for Asus routers and when each device was last updated"
hide:
  - navigation
  - toc
---

# Stock firmware

The stock firmware Asus released for its devices, checked several times a day. Click a version for its release notes. Downloads are on the support page of each device. See also the [Merlin and Gnuton firmware](firmware-merlin.md).

<p class="ar-device-links" markdown>[Full history](firmware-history.md){ .md-button } [RSS feed](https://asusrouter.vaskivskyi.com/firmware.xml){ .md-button }</p>

<div class="ar-firmware-columns" markdown>
<div markdown>

## Latest releases

`EOL` and `EOL EU` mark devices which were already on the [end of life](end-of-life.md) list of Asus when the firmware was released. This is known for releases since 2026-12-13.

`Removed` marks a release which is no longer on the support page of Asus while older ones still are.

<span class="ar-security ar-security--text"></span> marks releases where Asus mentions security changes in the notes, from small improvements to fixed vulnerabilities.

{{ firmware_timeline }}

</div>
<div markdown>

## Is my device still updated?

All devices by the date of their latest stable firmware. Asus can release firmware for a device after its [end of life](end-of-life.md).

{{ firmware_devices }}

</div>
</div>

## Data

All known releases are available as a file for your own projects: [firmware.json](https://asusrouter.vaskivskyi.com/firmware.json)

| Field | Description |
|---|---|
| `name`, `slug` | Device name and its page under `device_page_base` |
| `releases` | Known releases of the device with `version`, `date`, `beta`, `removed`, `security` and `cve`, newest first. `removed` is the day the release was first missing on the support page. `security` is whether the release notes mention security changes, `cve` the CVE numbers in them. Both are missing when not known |

A release stays in the data after Asus removes it. Releases removed before the first check are missing.
