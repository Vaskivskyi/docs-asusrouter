# Monitored clients

A monitored client is one device followed under every MAC it connects with. Each monitored client is a subentry of the router entry and gets its own device. See the library [Clients](../../library/modules/clients.md) module.

## Adding a monitored client

On the router entry, use **Add monitored client**:

| Field | Description |
|---|---|
| Clients | MACs of the device: pick reported clients or type MAC addresses. At least one |
| Physical ports | Ports of the router or its nodes the device is plugged into, for its link rate when wired. Optional. Shown when the device reports its ports |
| Name | Name of the monitored client. Empty: the name the router reports for the alphabetically first MAC, otherwise that MAC |
| Add another client | Saves this client and opens an empty form for the next one. Only when adding |

- A MAC belongs to one monitored client only
- The list of reported clients is empty while the entry is not loaded: type the MACs instead
- The router does not report the port of a wired client, so the ports are chosen by hand. A port can be used by several monitored clients. Behind a switch, the link rate is the one of the switch
- When adding several clients, each is saved at once. To finish without adding one more, leave the clients empty and Add another client off
- **Reconfigure** on the subentry changes the MACs, the ports and the name
- Deleting the subentry removes the monitored client and its device. The client trackers of its MACs come back on their own client devices

### Device

- One device per monitored client, named after the monitored client and connected via the router or the AiMesh node the active MAC is on. It holds every MAC of the monitored client
- The manufacturer is the vendor of the first MAC the router reports one for
- A MAC added to a monitored client moves its client device and entities to the monitored client device. A MAC removed from it gets its own client device back
- The device can only be removed by deleting the monitored client

### Active MAC

The entities follow the active MAC: an online MAC of the monitored client, a wired connection first, then the latest connected one. On a tie, the first MAC in alphabetical order wins. With every MAC offline, the tracker is `not_home` and the connection entities have no value.

### Adopting parental control rules

On the router, every client with a parental control rule on the device becomes a monitored client, named after the rule or after its MAC. The first read adopts every existing rule, later reads adopt new rules only. A deleted monitored client is not adopted again, unless its rule is removed on the device and created again.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| {monitored client} | `device_tracker` | Monitored client | Yes | — | `home` while any MAC is connected |
| Connection | `sensor` | Monitored client | Yes | — | Wired, or the wireless band of the active MAC |
| Node | `sensor` | Monitored client | Yes | — | Name of the AiMesh device the active MAC connects to |
| Internet access | `sensor` | Monitored client | Yes | Diagnostic | Parental control access of the active MAC |
| IP address | `sensor` | Monitored client | No | Diagnostic | IP address of the active MAC |
| Connected since | `sensor` | Monitored client | No | Diagnostic | When the active MAC connected, timestamp. Wireless only |
| Network | `sensor` | Monitored client | No | Diagnostic | SSID the active MAC connects to |
| Signal | `sensor` | Monitored client | No | Diagnostic | Signal strength of the active wireless link, dBm |
| Link rate | `sensor` | Monitored client | Yes | Diagnostic | Link rate of the active MAC, wired or wireless, shown in Mbit/s |
| Link rate download | `sensor` | Monitored client | No | Diagnostic | Receive rate of the active wireless link, shown in Mbit/s |
| Link rate upload | `sensor` | Monitored client | No | Diagnostic | Transmit rate of the active wireless link, shown in Mbit/s |
| Parental control | `select` | Monitored client | Yes | Config | Parental control rule of every MAC |

The tracker is named after the monitored client device. The per-MAC [client trackers](clients.md#device-tracker) of its MACs move to the same device, each named after its MAC.

Signal, Link rate download and Link rate upload have no value while the active MAC is wired.

For an MLO client, the signal and the link rates are those of its main link, the same one the router web panel shows, e.g. 6 GHz on most routers.

Link rate is the transmit rate of the wireless link, or the rate of the physical port when wired. With several ports, the fastest one on the AiMesh device the client is on counts. A wired client without physical ports has no value.

## Attributes

### Device tracker

| Attribute | Description |
|---|---|
| `active_mac` | The active MAC. No value while every MAC is offline |
| `ip` | IP address of the active MAC |
| `host_name` | Name the router reports for the active MAC |
| `source_type` | `router` |

### Link rate

| Attribute | Description |
|---|---|
| `port` | Physical port of the link rate. No value when wireless |

### Network

| Attribute | Description |
|---|---|
| `guest` | Guest network |
| `sdn` | Network type: the lowercase [`ARNetworkType`](../../library/modules/network.md#arnetworktype) name (`mainfh`, `guest`, `iot` …) |

## States

### Connection

| State | Description |
|---|---|
| `mlo` | MLO, several WiFi bands at once |
| `wired` | Wired |
| `wireless_2g1` | Wireless 2.4 GHz |
| `wireless_2g2` | Wireless 2.4 GHz-2 |
| `wireless_5g1` | Wireless 5 GHz |
| `wireless_5g2` | Wireless 5 GHz-2 |
| `wireless_6g1` | Wireless 6 GHz |
| `wireless_6g2` | Wireless 6 GHz-2 |

### Internet access

| State | Description |
|---|---|
| `allow` | Allowed |
| `block` | Blocked |
| `schedule` | Follows the parental control schedule |

### Parental control

See [Parental control](parental-control.md#parental-control-select).

## Requirements

- Any operation mode except AiMesh node
- Node: `AIMESH` support flag
- Parental control select and rule adoption: router operation mode
