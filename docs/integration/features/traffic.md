# Traffic

Traffic counters and speeds per link. Library module: [Traffic](../../library/modules/traffic.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| WAN download | `sensor` | Router | Yes | — | Received data, total |
| WAN upload | `sensor` | Router | Yes | — | Sent data, total |
| WAN download speed | `sensor` | Router | Yes | — | Receive speed |
| WAN upload speed | `sensor` | Router | Yes | — | Send speed |
| `{link} download` | `sensor` | Router | No | — | Received data, total |
| `{link} upload` | `sensor` | Router | No | — | Sent data, total |
| `{link} download speed` | `sensor` | Router, AiMesh nodes | No | — | Receive speed |
| `{link} upload speed` | `sensor` | Router, AiMesh nodes | No | — | Send speed |
| `{link} average download speed` | `sensor` | Router, AiMesh nodes | No | — | Average receive speed |
| `{link} average upload speed` | `sensor` | Router, AiMesh nodes | No | — | Average send speed |
| `{link} PHY download rate` | `sensor` | Router, AiMesh nodes | No | — | PHY receive rate |
| `{link} PHY upload rate` | `sensor` | Router, AiMesh nodes | No | — | PHY send rate |

`{link}` is one of `Wired`, `Bridge`, `USB`, `LACP`, `LACP1`, `LACP2`, `Backhaul`, `2.4 GHz`, `2.4 GHz-2`, `5 GHz`, `5 GHz-2`, `6 GHz`, `6 GHz-2`.

The sensors come from two reads:

| Read | Device | Links | Sensors |
|---|---|---|---|
| Interfaces | Router | `WAN`, `Wired`, `Bridge`, `USB`, `LACP`, `LACP1`, `LACP2`, bands | download, upload, download speed, upload speed |
| AiMesh | Router, AiMesh nodes | `Wired`, `Backhaul`, bands | download speed, upload speed, average download speed, average upload speed, PHY download rate, PHY upload rate |

A sensor is created only for a link the device reports at setup: the interfaces of the router, the bands of each AiMesh device, and `Backhaul` for a device with a backhaul. AiMesh reads need a router serving AiMesh. Where both reads report a speed, the AiMesh value is used.

Totals are in bytes, shown in GB. Speeds and rates are in bit/s, shown in Mbit/s.

Traffic is read only while at least one traffic sensor is enabled.
