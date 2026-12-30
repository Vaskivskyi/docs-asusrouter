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

## AiMesh {#aimesh}

### A node can stay online during a reboot

The library and the integration show the state of a node as the router reports it. The router does not mark a node offline at once, but only after some time. A node which reboots faster can stay online all the time.

This is expected and depends on the router and the nodes. In Home Assistant, the Connected sensor of the node then stays on, and there are no events for the node disconnecting and connecting again.

</div>

<div class="ar-section" markdown>

## Clients {#clients}

### The signal has no value while a client moves between devices

While a wireless client moves from one AiMesh device to another, the router can report its signal as 0 dBm for a short time. This is not a real measurement, so the library gives no value instead.

In Home Assistant, the Signal sensor of a [monitored client](../integration/features/monitored-clients.md) is then `unknown`. It gets a value again with the next update in which the router reports the signal, usually after 30 seconds.

</div>

<div class="ar-section" markdown>

## Ports {#ports}

### Ports cannot be turned off or restarted one by one

The firmware has no setting or action to turn off, power down or restart a single Ethernet or SFP+ port. The web panel only shows the state of each port. The only service that restarts the ports restarts all of them together with the whole network, and the SFP+ port can only be set to Auto or ON.

The firmware powers ports down only internally, such as while restarting the LAN, and always all of them at once.

</div>

<div class="ar-section" markdown>

## System {#system}

### RAM cannot be cleaned on demand

The firmware has no action to free its RAM: the device frees it by itself when it needs it. High RAM usage is expected, since RAM is there to be used. There is no reason to worry about it, unless the usage stays at 98% or more for a long time.

The usage can grow with active API use, and some older models leak RAM over very long connections, so the usage grows until the device cleans it up. Restarting the HTTP daemon of the device (the [Restart HTTP daemon](../integration/features/service.md) button in Home Assistant) frees some of that RAM, but only for a while.

</div>

<div class="ar-section" markdown>

## Third-party add-ons {#add-ons}

### Add-ons with non-standard data

Add-ons for ASUSWRT-Merlin, such as the ones installed with amtm, can change the router settings and data in a way which is not expected by AsusRouter. The library and the integration may then miss such data or read it in a different way.

The library and the integration expect the data as the firmware itself reports it. If you want AsusRouter to support an add-on of your choice, consider [supporting the project](../support.md) to help get a device for testing it.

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
