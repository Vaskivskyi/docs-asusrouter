# Modules

Each module under `asusrouter.modules` covers one domain of the device. A module provides sources to fetch data, see [Fetching data](../guides/data.md), and actions to change the device, see [Running actions](../guides/actions.md).

## Device

| Module | Description |
|---|---|
| [Device](device.md) | Identity: model, firmware, MAC address, operation mode |
| [Support](support.md) | Features the device supports |
| [Firmware](firmware.md) | Installed firmware, available updates and their installation |
| [Clock](clock.md) | Time on the device |
| [Credentials](credentials.md) | Change the login of the router |

## System

| Module | Description |
|---|---|
| [System status](system-status.md) | CPU and RAM usage |
| [Sysinfo](sysinfo.md) | Memory, load average, connections and wireless clients. Merlin only |
| [Temperature](temperature.md) | Temperature sensors |
| [Log](log.md) | System log, parsed into entries and events |
| [Service](service.md) | Run services of the device directly |

## Network

| Module | Description |
|---|---|
| [AiMesh](aimesh.md) | AiMesh nodes and topology |
| [Clients](clients.md) | Online and offline clients |
| [WAN](wan.md) | WAN connections, dual WAN and WAN aggregation |
| [DSL](dsl.md) | DSL line rates |
| [WiFi](wifi.md) | Radios, one per band |
| [Network](network.md) | WiFi networks: main, guest and SDN profiles |
| [Ports](ports.md) | Ethernet and USB ports, cable diagnostics, USB devices |
| [Traffic](traffic.md) | Traffic of WAN, wired, WiFi and backhaul links |

## Services

| Module | Description |
|---|---|
| [VPN](vpn.md) | VPN servers and VPN client profiles |
| [DDNS](ddns.md) | Dynamic DNS |
| [Firewall](firewall.md) | Firewall on or off |
| [Port forwarding](port-forwarding.md) | Port forwarding rules |
| [Parental control](parental-control.md) | Time scheduling rules and internet block for all devices |
| [Ping](ping.md) | Ping of configured targets |
| [SpeedTest](speedtest.md) | Internet speed test |

## Hardware

| Module | Description |
|---|---|
| [LED](led.md) | LEDs of the device |
| [Aura](aura.md) | RGB lighting |

## Raw access

| Module | Description |
|---|---|
| [NVRAM](nvram.md) | NVRAM values, as stored on the device |
