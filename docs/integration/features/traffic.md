# Traffic

Traffic counters and speeds per link. Library module: [Traffic](../../library/modules/traffic.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| WAN download | `sensor` | Router | Yes | — | Downloaded data, total |
| WAN upload | `sensor` | Router | Yes | — | Uploaded data, total |
| WAN download speed | `sensor` | Router | Yes | — | Download speed |
| WAN upload speed | `sensor` | Router | Yes | — | Upload speed |
| `{link} download` | `sensor` | Router | No | — | Downloaded data, total |
| `{link} upload` | `sensor` | Router | No | — | Uploaded data, total |
| `{link} download speed` | `sensor` | Router, AiMesh nodes | No | — | Download speed |
| `{link} upload speed` | `sensor` | Router, AiMesh nodes | No | — | Upload speed |
| `{link} average download speed` | `sensor` | Router, AiMesh nodes | No | — | Average download speed |
| `{link} average upload speed` | `sensor` | Router, AiMesh nodes | No | — | Average upload speed |
| `{link} PHY download rate` | `sensor` | Router, AiMesh nodes | No | — | PHY download rate |
| `{link} PHY upload rate` | `sensor` | Router, AiMesh nodes | No | — | PHY upload rate |

`{link}` is one of `Wired`, `Bridge`, `USB`, `LACP`, `LACP1`, `LACP2`, `Backhaul`, `2.4 GHz`, `2.4 GHz-2`, `5 GHz`, `5 GHz-2`, `6 GHz`, `6 GHz-2`.

The sensors come from two reads:

| Read | Device | Links | Sensors |
|---|---|---|---|
| Interfaces | Router | `WAN`, `Wired`, `Bridge`, `USB`, `LACP`, `LACP1`, `LACP2`, bands | download, upload, download speed, upload speed |
| AiMesh | Router, AiMesh nodes | `Wired`, `Backhaul`, bands | download speed, upload speed, average download speed, average upload speed, PHY download rate, PHY upload rate |

A sensor is created only for a link the device reports at setup: the interfaces of the router, the bands of each AiMesh device, and `Backhaul` for a device with a backhaul. AiMesh reads need a router serving AiMesh. Where both reads report a speed, the AiMesh value is used.

Totals are in bytes, shown in GB. Speeds and rates are in bit/s, shown in Mbit/s.

Download and upload are seen from the clients, as in the router web panel: download on `WAN` and `USB` is what the router receives, on `Wired`, `Bridge`, `LACP*` and the bands it is what the router sends to the clients. On `Backhaul`, download is what the node receives from its parent. See [Traffic](../../library/modules/traffic.md) of the library.

The router counts only the LAN ports with a link, so its own total falls when a port disconnects. `Wired download` and `Wired upload` keep the data of a disconnected port, also after a restart of Home Assistant.

Traffic is read only while at least one traffic sensor is enabled.
