# AsusRouter integration

AsusRouter is a custom integration for Home Assistant. It monitors and controls devices running ASUSWRT through the [AsusRouter library](../library/README.md), over the web panel API of the device, the same way the ASUS Router mobile app does. Everything is read locally; no cloud account is used.

## Features

- System status: CPU, RAM, temperatures, uptime, load average
- Clients: device trackers, client counts, connection events, monitored clients with combined trackers
- AiMesh: every node as its own device, backhaul, node firmware, node events
- WAN and internet status, including dual WAN and WAN aggregation
- Traffic and speed of every link the device reports
- WiFi radios and networks, including guest and SDN networks
- VPN clients and servers, WireGuard and OpenVPN peers
- Ports, port forwarding, parental control, DDNS
- Internet speed test
- LED, Aura RGB, firmware updates, reboot and service restarts

The full list is in [Features](features/README.md). What is created depends on the device and its firmware: entities exist only for what the device reports.

## Requirements

- A device running ASUSWRT: stock firmware or ASUSWRT-Merlin, including Gnuton builds
- Home Assistant `2026.12.0` or newer
- A user of the web panel of the device

Tested devices are listed in [Devices](../devices/README.md).

## Next steps

- [Installation](installation.md)
- [Configuration](configuration.md)
- [Security](security.md)
- [Migrating from 0.x](migration.md)
- [FAQ](faq.md)
