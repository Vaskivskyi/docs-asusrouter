# Network

WiFi networks of the router: guest networks and, on devices with SDN, every network profile. See the library [Network](../../library/modules/network.md) module. Radios are on the [WiFi](wifi.md) page.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Network {name} | `switch` | Router | No | Config | Turns the network on and off |
| Network {name} hidden | `switch` | Router | No | Config | Hides the SSID of the network |
| Backhaul network | `binary_sensor` | Router | No | Diagnostic | On while the dedicated backhaul network is on |

### Network switches

- One switch per network the device reports, created as the network appears and removed when the device no longer reports it
- With SDN: every network profile except the dedicated backhaul network
- Without SDN: every guest network. The main networks are switched by their radio, see [WiFi](wifi.md)
- `{name}` is the SSID. Until the SSID is read, `{name}` is `SDN {index}` with SDN, or `{unit}.{slot}` without SDN

### Network hidden switches

- One switch per network, as for the network switches
- Without SDN, also one per band of the main network, since each band hides its SSID on its own. Until the SSID is read, `{name}` is `{unit}`

The backhaul network has no switches: changing it breaks the AiMesh. Backhaul network is created even when the device reports no backhaul network, and stays unavailable then.

## Attributes

### Network {name}, Backhaul network

| Attribute | Description |
|---|---|
| `type` | Network type, as the device reports it (`MAINFH`, `guest`, `IoT` …), see [`ARNetworkType`](../../library/modules/network.md#arnetworktype) |
| `bands` | Bands the network runs on (`2g1`, `5g1` …) |
| `hidden` | SSID hidden |
| `ap_isolate` | Clients cannot reach each other |
| `lan_access` | Clients can reach the LAN. Without SDN only |
| `wifi7` | WiFi 7 on. SDN only |
| `mac_filter_mode` | `allow`, `deny` or `disabled` |
| `schedule_mode` | `disabled`, `scheduled` or `one_time`. SDN only |

An attribute the device does not report has no value.

## Requirements

- Any operation mode except AiMesh node
