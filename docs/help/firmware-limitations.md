---
title: Firmware limitations
hide:
  - navigation
  - toc
---

<div class="ar-hero" markdown>

<div class="ar-hero-logo ar-hero-icon" markdown>

:fontawesome-solid-microchip:

</div>

<div class="ar-hero-text" markdown>

# Firmware limitations

Behaviour that comes from the router firmware
{ .ar-hero-headline }

The library and the integration cannot change it, so issues about it are closed with a link to this page. For anything else, see [Help](README.md)
{ .ar-hero-tagline }

</div>

</div>

<div class="ar-section" markdown>

## Traffic {#traffic}

### Traffic totals start over at 4 GB

Older devices count traffic in 32-bit counters, which start over from 0 after 4 GB. Every device also starts its counters over after a reboot. The library reports the values as the device does and gives a speed of 0 for the interval in which a counter starts over.

In Home Assistant, the traffic totals are `total_increasing` sensors: long-term statistics count a drop to a lower value as a reset and keep adding up. To see the traffic of a period, use a [utility meter](https://www.home-assistant.io/integrations/utility_meter/) or the statistics of the sensor.

</div>

<div class="ar-section" markdown>

## WiFi {#wifi}

### Turning one band on or off reconnects clients on the other bands

The firmware has no service to switch a single band. A radio is switched by saving its setting and restarting the wireless service, which restarts every band, so clients on the other bands reconnect too. The radio switch of the web panel does the same.

The [library](../library/modules/wifi.md) and the [integration](../integration/features/wifi.md) switch a radio the same way as the web panel.

</div>
