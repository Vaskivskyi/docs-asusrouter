---
title: Merlin and Gnuton firmware
description: "ASUSWRT-Merlin and Gnuton firmware releases for Asus routers and when each device was last updated"
hide:
  - navigation
  - toc
---

# Merlin and Gnuton firmware

[ASUSWRT-Merlin](https://www.asuswrt-merlin.net/) is a third-party firmware for some Asus routers, based on the stock firmware. [Gnuton](https://gnuton.asuswrt-merlin.net/) builds it for more devices. Both are checked several times a day. See also the [stock firmware](firmware.md).

<p class="ar-device-links" markdown>[Full history](firmware-merlin-history.md){ .md-button } [RSS feed](https://asusrouter.vaskivskyi.com/merlin.xml){ .md-button }</p>

<div class="ar-firmware-columns" markdown>
<div markdown>

## Latest releases

An alpha (`α`) or beta (`β`) is only listed while it is the newest release of a device. Gnuton versions are shortened, hover to see the full name. A Merlin version links to its announcement on SNBForums, a Gnuton version to its release on GitHub.

{{ merlin_timeline }}

</div>
<div markdown>

## Is my device still updated?

All devices by the date of their latest stable Merlin or Gnuton firmware. `EOL` marks devices no longer supported.

{{ merlin_devices }}

</div>
</div>

## Data

All known releases are available as a file for your own projects: [merlin.json](https://asusrouter.vaskivskyi.com/merlin.json)

| Field | Description |
|---|---|
| `name`, `slug` | Device name and its page under `device_page_base` |
| `releases` | Known releases of the device with `version`, `date`, `project` and `stage`, newest first. `stage` is `stable`, `beta` or `alpha` |

Old Merlin betas are missing, Merlin removes them after the stable release.
