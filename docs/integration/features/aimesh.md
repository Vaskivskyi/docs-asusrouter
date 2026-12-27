# AiMesh

AiMesh nodes of the router: node devices, their backhaul and node events. See the library [AiMesh](../../library/modules/aimesh.md) module.

## Devices

Every AiMesh node gets a device, connected via the router device. The device is named `{model} ({alias})`, or `{model}` when the node has no alias set or the alias equals the model.

- A node joining or leaving the AiMesh reloads the entry. On setup, the devices of nodes no longer in the AiMesh are removed
- The device of a node no longer in the AiMesh can also be deleted from the device page
- A node added as its own entry keeps its device and its entities, now served by its own entry. The router entry still names the device and provides the entities marked in the table below. Removing the node entry hands the node back to the router entry

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| AiMesh | `sensor` | Router | Yes | Diagnostic | Number of online AiMesh devices, the router included |
| Connected | `binary_sensor` | AiMesh nodes ¹ | Yes | — | Node online |
| Backhaul | `sensor` | AiMesh nodes ¹ | Yes | Diagnostic | Backhaul of the node |
| Backhaul link rate | `sensor` | AiMesh nodes ¹ | No | Diagnostic | Link rate of a wired backhaul, Mbit/s |
| Backhaul RSSI | `sensor` | AiMesh nodes ¹ | No | Diagnostic | Signal strength of a wireless backhaul, dBm |
| IP address | `sensor` | Router, AiMesh nodes ¹ | No | Diagnostic | IP address of the device |
| Firmware | `update` | AiMesh nodes | Yes | — | Installed and latest firmware of the node, see [Firmware](firmware.md) |
| Reboot | `button` | AiMesh nodes | No | Config | Reboot the node |
| Reconnect | `button` | AiMesh nodes | Yes | Config | Reconnect the node to the AiMesh |
| Reboot all nodes | `button` | Router | No | Config | Reboot every node, never the router |
| Reconnect all nodes | `button` | Router | Yes | Config | Reconnect every node to the AiMesh |
| New AiMesh node | `event` | Router | Yes | — | A node appeared online |
| AiMesh node connected | `event` | Router | Yes | — | A node came online |
| AiMesh node disconnected | `event` | Router | Yes | — | A node went offline or left the AiMesh |

¹ Also on nodes added as their own entry.

The number of connected clients of each node is on the [Clients](clients.md) page.

Unavailable:

- Backhaul: while the node is offline
- Backhaul link rate: while the node is offline or its backhaul reports no link rate
- Backhaul RSSI: while the node is offline or its backhaul is not wireless
- Reboot, Reconnect: while the node is offline

### Node buttons

A node gets the Reboot and Reconnect buttons only when it reports it supports them. The router buttons are created while at least one node supports the command, and run it on every online node that supports it. Reconnect makes a node leave the AiMesh and connect again, choosing its backhaul again.

The buttons never reboot the router: it has its own Reboot button, see [Service](service.md).

A node can stay online during a reboot, see [Firmware limitations](../../help/firmware-limitations.md#aimesh).

Events compare two reads: nothing fires for the state at startup, a failed read fires nothing.

## Attributes

### AiMesh

| Attribute | Description |
|---|---|
| `total` | Number of AiMesh devices, online or not, the router included |

### Backhaul

| Attribute | Description |
|---|---|
| `parent` | MAC address of the device the node connects to |

### Backhaul link rate

| Attribute | Description |
|---|---|
| `port` | Port of the wired backhaul |

### New AiMesh node, AiMesh node connected, AiMesh node disconnected

| Attribute | Description |
|---|---|
| `event_type` | `new`, `connected` or `disconnected` |
| `mac` | MAC address of the node |
| `ip_address` | IP address of the node |
| `name` | Alias of the node. No value when no alias is set |
| `model` | Model of the node |

## States

### Backhaul

| State | Description |
|---|---|
| `wired` | Wired |
| `wireless_2g1` | Wireless 2.4 GHz |
| `wireless_2g2` | Wireless 2.4 GHz-2 |
| `wireless_5g1` | Wireless 5 GHz |
| `wireless_5g2` | Wireless 5 GHz-2 |
| `wireless_6g1` | Wireless 6 GHz |
| `wireless_6g2` | Wireless 6 GHz-2 |
| `mlo` | MLO |
| `moca` | MoCA |
| `plc` | Powerline |

## Requirements

- `AIMESH` support flag
- Any operation mode except AiMesh node. A node added as its own entry gets no AiMesh entities from its own entry
