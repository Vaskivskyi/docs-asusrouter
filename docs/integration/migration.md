# Migrating from 0.x

Version 1.0 is a rebuild of the integration on version 2 of the [AsusRouter library](../library/README.md). Entity IDs are kept where an entity still exists, so history, dashboards and automations using them keep working. Many attributes, options and events changed or were removed. Read this page before updating.

## Before you update

- Home Assistant `2026.11.0` or newer is required
- The core [ASUSWRT](https://www.home-assistant.io/integrations/asuswrt/) integration works in the same Home Assistant only when both need the same library version: see [Integration compatibility](../compatibility/integration.md)
- Back up Home Assistant
- Note automations that use AsusRouter events, device triggers or entity attributes: these are the parts most likely to change
- The update keeps every entry with its address, credentials, port and SSL setting. All other 0.x options are removed

## General changes

- **Options removed.** The integration has no options any more: no interface selection, no client tracking options, no event options, no intervals. Every entity is created from what the device reports. See [Configuration](configuration.md)
- **Polling.** Every value is read every 30 seconds, firmware every 5 minutes
- **Device names.** Devices are named by their model and alias, for example `GT-AX11000 Pro (Office)`. Entity IDs are not renamed, but friendly names follow the new device name
- **Device model.** The model of a device is its friendly model name, the model ID is the product ID the device reports
- **Entity names.** Entity names use sentence case, for example `WAN download speed`. Entity IDs are not renamed
- **AiMesh nodes are devices.** Every node is its own device, connected to the router, including offline nodes. See [AiMesh](features/aimesh.md)
- **Removed entities stay.** An entity that 1.0 no longer creates stays in the entity registry as not provided. Delete it from **Settings** > **Entities**
- **Failing reads.** A failing read makes only its own entities unavailable; the setup no longer fails

## Events

The events fired on the event bus are replaced by event entities. Automations on these events must use the **Event** trigger of the new entities.

| 0.x event | 1.0 event entity | Event type |
|---|---|---|
| `asusrouter_device_connected` | New client | `new` |
| `asusrouter_device_disconnected` | Client disconnected | `disconnected` |
| `asusrouter_device_reconnected` | Client connected | `connected` |
| `asusrouter_node_connected` | New AiMesh node | `new` |
| `asusrouter_node_disconnected` | AiMesh node disconnected | `disconnected` |
| `asusrouter_node_reconnected` | AiMesh node connected | `connected` |

**Client connected** and **Client disconnected** are disabled by default: enable them before moving automations. AiMesh node events are no longer fired for every node at each Home Assistant start. Event data changed too: the IP address is `ip_address`. See [Clients](features/clients.md) and [AiMesh](features/aimesh.md).

## Services

| 0.x service | 1.0 |
|---|---|
| `asusrouter.remove_trackers` | **Clean up clients** button, or **Delete device** on the page of a client |
| `asusrouter.device_internet_access` | **Parental control** select of a [monitored client](features/monitored-clients.md) |

## Buttons

- **Reboot AiMesh** is replaced by **Reboot all nodes** and a **Reboot** button on each node, see [AiMesh](features/aimesh.md)
- **Refresh clients** is replaced by **Rescan clients**, see [Clients](features/clients.md)
- Removed: **Rebuild AiMesh**. The other buttons are kept, see [Service](features/service.md)

## Entities by feature

### AiMesh

- Devices of nodes that left the mesh are removed automatically. A node joining or leaving reloads the integration
- AiMesh sensor: attribute `list` removed. The state counts online devices, including the router; attribute `total` counts all devices
- New per node: Connected, Backhaul, Backhaul RSSI, Backhaul link rate, IP address

### Clients

- Device trackers keep their entity IDs and are disabled by default. Every client gets a device. Tracker attributes other than IP address, MAC address and hostname are removed
- Connected devices: renamed **Total connected devices**, attribute `devices` removed. New **Connected devices** per router and AiMesh node
- Connected GuestNetwork Devices: renamed **Connected guest devices**, disabled by default
- Latest Connected: renamed **Latest connected**. The state is the time the latest client connected, not its name. Attributes removed. Disabled by default

### System status

- CPU: attributes `core_1` to `core_8` removed
- RAM: attributes `free`, `total` and `used` removed. On some firmware the usage now excludes buffers and cache, matching the web panel

### Temperature

- Renamed: Temperature CPU to **CPU temperature**, Temperature 2.4 GHz to **2.4 GHz temperature**, and so on for every radio
- New: 2.4 GHz-2 temperature, 6 GHz-2 temperature. Sensors are created only for temperatures the device reports
- AiMesh nodes served by the router have no temperature sensors

### Ports

- Port Status (LAN), Port Status (USB), Port Status (WAN): removed
- New per port: **Port {label}**, state = link rate. See [Ports](features/ports.md)

### WAN

- WAN IP: always the IP address of the first WAN, no longer the active WAN. Attributes `ip_type`, `private_subnet`, `xdns`, `xgateway`, `xip`, `xip_type`, `xmask`, `expires` and `lease` removed
- WAN IP sensors lost the connectivity device class
- WAN, Secondary WAN, Internet: unavailable when the device does not report the status
- Dual WAN and WAN aggregation: created only when the device reports them
- Dual WAN: attribute `mode` is `failover`, `fallback` or `load_balance` (was `fo`, `fb`, `lb`)
- WAN, Secondary WAN: new attribute `protocol`

### Traffic

- The interface selection is removed: every link the device reports gets sensors. Only the WAN sensors of the router are enabled by default
- WiFi links are named by their band. A radio named by its position in 0.x, such as a 6 GHz radio named `5 GHz-2`, gets new entities
- New: LACP total, backhaul, average and PHY rates, AiMesh node links
- Download and upload are seen from the clients, as in the router web panel. On wired, bridge, link aggregation and WiFi links the values are swapped compared to 0.x, so their long-term statistics jump once

### WiFi

- Wireless switches are named by the actual band of the radio. On devices where the third radio is 6 GHz, the 6 GHz switch has a new entity ID; the old `5 GHz-2` switch is no longer provided
- Radio attributes are `channel`, `channel_bandwidth`, `chanspec` and `country_code`. SSID, password and security attributes are removed
- All **Guest {band} {n}** switches are removed. Every network the device reports gets a **Network {name}** switch, one per network, not per band, disabled by default. Passwords are never exposed. See [Network](features/network.md)
- New: **Backhaul network** binary sensor

### Aura

- New: **Aura night mode** switch

### DDNS

- Attributes `return_code` and `status_hint` removed. Attribute `status` is the code the device reports, for example `200` or `auth_fail`

### Firmware

- Firmware and Firmware (beta) are read-only: installing an update and the check button are removed
- AiMesh nodes have their own Firmware entity

### VPN

- VPN switches have no attributes. Settings and credentials are no longer exposed. Live state moves to new state sensors
- Switches are named by type and profile, for example `OpenVPN client Proton`
- Server switches move to new **WireGuard server** and **OpenVPN server** devices and are named by them, for example `OpenVPN server 1`. Device triggers on them must be recreated
- Connected peers are new entities on the server devices instead of a `clients` attribute

### Port forwarding

- The switch moves to a new **Port forwarding** device. Device triggers on it must be recreated
- Attribute `list` removed. Every rule gets a sensor instead

### Parental control

- The switch has no attributes. It is enabled by default
- The per-client **Block internet** switches are removed. Use the **Parental control** select of the monitored client instead
- Every parental control rule becomes a [monitored client](features/monitored-clients.md) on the first start, with a **Parental control** select
