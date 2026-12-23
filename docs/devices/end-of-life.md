---
title: End of life devices
description: "When Asus routers reached their end of life, everywhere or in the EU only"
hide:
  - navigation
  - toc
---

# End of life devices

Asus publishes a [list of the products](https://www.asus.com/event/network/EOL-product/) it no longer supports, everywhere or only in the EU. The list has no dates, so AsusRouter checks it several times a day and keeps the day a change was first seen. This is not a date announced by Asus.

End of life is about the support from Asus. It does not change how AsusRouter works with a device.

<p class="ar-device-links" markdown>[RSS feed](https://asusrouter.vaskivskyi.com/eol.xml){ .md-button }</p>

<div class="ar-firmware-columns" markdown>
<div markdown>

## Latest changes

`EOL` is end of life everywhere, `EOL EU` only in the EU. Asus changes are known since 2026-12-23.

`Merlin EOL` marks devices no longer supported by [ASUSWRT-Merlin](https://www.asuswrt-merlin.net/).

{{ eol_timeline }}

</div>
<div markdown>

## Is my device on the list?

All devices on the list of Asus. Devices with [Merlin or Gnuton firmware](firmware-merlin.md) can still get updates from there.

{{ eol_devices }}

</div>
</div>

## Data

The data of the Asus list is available as a file for your own projects: [eol.json](https://asusrouter.vaskivskyi.com/eol.json)

| Field | Description |
|---|---|
| `name`, `slug` | Device name and its page under `device_page_base` |
| `state` | `global` is end of life everywhere, `eu` is end of life only in the EU, `none` is removed from the list |
| `date` | The day this state was first seen, `null` when it is not known |
| `history` | Every known state of the device with its `date`, oldest first |
