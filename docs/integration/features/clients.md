# Clients

Clients of the router: device trackers, client counts and client events. See the library [Clients](../../library/modules/clients.md) module.

To follow one device with several MACs, see [Monitored clients](monitored-clients.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| {device name} | `device_tracker` | Client | No | — | `home` while the client is connected |
| Total connected devices | `sensor` | Router | Yes | Diagnostic | Connected clients of the router and every AiMesh node it serves |
| Connected devices | `sensor` | Router, AiMesh nodes ¹ | Yes | Diagnostic | Connected clients of this device only |
| Connected guest devices | `sensor` | Router | No | Diagnostic | Connected clients of guest networks |
| Latest connected | `sensor` | Router | No | Diagnostic | When the latest connected client connected, timestamp. Wireless clients only |
| Clean up clients | `button` | Router | Yes | Config | Removes clients no longer wanted, see [Clean up clients](#clean-up-clients) |
| Rescan clients | `button` | Router | No | Config | Asks the router to rescan its network for clients |
| New client | `event` | Router | Yes | — | A client not in the previous read appeared online |
| Client connected | `event` | Router | No | — | A client came online |
| Client disconnected | `event` | Router | No | — | A client went offline or is no longer reported |

¹ Also on AiMesh nodes added as their own entry.

### Device tracker

- One tracker per client, created once the client is online. With [Add offline clients](../configuration.md#additional-options) enabled, offline clients the router reports get one too
- A client already added keeps its tracker while it is offline
- Each tracker gets a client device, named after the client, or after its MAC when the client has no name. The device belongs to the Other clients sub-entry, see [Client devices](#client-devices)
- The device is connected via the router or the AiMesh node the client is on. An offline client keeps its last node
- The device follows the name of the client on the router. A name set in Home Assistant is kept
- The tracker is named after its device
- A client missing from a read stays with the state `not_home`. The tracker is unavailable only while the clients cannot be read
- The tracker of a MAC that belongs to a monitored client moves to the device of the monitored client and is named after its MAC

### Client devices

The entry has an Other clients sub-entry, created on the first start. Every client device that does not belong to a monitored client is in it, so the router, its AiMesh nodes and its services stay in the top group of the entry page.

- Client devices of an earlier version move to Other clients on the first start
- A client device that becomes a monitored client moves to the sub-entry of the monitored client, and back to Other clients when it is released
- The sub-entry cannot be added by hand. Deleting it deletes its client devices with their entities, and it is created again on the next start

### Events

Events compare two reads: nothing fires for the state at startup, an empty or failed read fires nothing. One event fires per client, several can fire on one read.

## Attributes

### Device tracker

| Attribute | Description |
|---|---|
| `ip` | IP address of the client |
| `mac` | MAC address of the client |
| `host_name` | Name of the client |
| `source_type` | `router` |

#### Optional attributes

None is added by default. The ones enabled in [Additional options](../configuration.md#additional-options) are added to every client device tracker, except the trackers of monitored clients. An attribute without a value is left out.

| Attribute | Description |
|---|---|
| `connected` | When the client connected. Wireless clients only |
| `connection_type` | `wired`, `2ghz`, `2ghz2`, `5ghz`, `5ghz2`, `6ghz`, `6ghz2`, `mlo` or `disconnected` |
| `guest` | Client on a guest network. Wireless clients only |
| `internet` | Client has internet access |
| `internet_mode` | Parental control mode of the client |
| `ip_type` | `dhcp` or `static` |
| `name` | Name of the client |
| `node` | MAC address of the AiMesh device the client connects to |
| `rssi` | Signal strength, dBm |
| `rx_speed`, `tx_speed` | Link rates of the wireless link, Mbit/s |
| `vendor` | Vendor of the client |

These attributes are not recommended: each change adds a record to the database. [Monitored clients](monitored-clients.md) provide the same data as optional sensors. Adjustments and fixes of the attributes have low priority.

### New client, Client connected, Client disconnected

| Attribute | Description |
|---|---|
| `event_type` | `new`, `connected` or `disconnected` |
| `mac` | MAC address of the client |
| `ip_address` | IP address of the client |
| `name` | Name of the client |
| `connection_type` | `wired` or `wireless` |
| `node` | MAC address of the AiMesh device the client connects to |
| `guest` | Client on a guest network |
| `connected_since` | When the client connected. Wireless clients only |

A `disconnected` event carries the last data known of the client.

## Actions

### Clean up clients

Removes the entities and the devices of clients that are no longer wanted. A device shared with another integration stays for it. No reload is needed before the clean up.

| Client | Add offline clients off | Add offline clients on |
|---|---|---|
| Online | Kept | Kept |
| Offline, reported by the router, tracker enabled | Kept | Kept |
| Offline, reported by the router, tracker disabled | Removed | Kept |
| No longer reported by the router | Removed | Removed |
| Part of a monitored client | Kept | Kept |

A removed client is added again once it is online, with its earlier settings. The client list of the router is not changed.

The button fails before the clients are read for the first time, and while the last read failed or was empty.

### Rescan clients

The router rescans its network in the background. New results arrive with the next polls. The press only fails when the router does not answer.

### Deleting a client device

A client device can be deleted from the device page while the client is offline. With Add offline clients enabled, only when the router no longer reports it. The device of a monitored client is removed with the monitored client only.

## Requirements

- Any operation mode except AiMesh node
- Connected devices: `AIMESH` support flag. Without AiMesh, only Total connected devices is created
