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
| Latest connected | `sensor` | Router | No | Diagnostic | When the latest connected client connected, timestamp |
| Clean up clients | `button` | Router | Yes | Config | Removes clients no longer reported |
| Rescan clients | `button` | Router | No | Config | Asks the router to rescan its network for clients |
| New client | `event` | Router | Yes | — | A client not in the previous read appeared online |
| Client connected | `event` | Router | No | — | A client came online |
| Client disconnected | `event` | Router | No | — | A client went offline or is no longer reported |

¹ Also on AiMesh nodes added as their own entry.

### Device tracker

- One tracker per client the router reports, created as the client appears
- Each tracker gets a client device, connected via the router device and named after the client, or after its MAC when the client has no name
- The tracker is named after its device
- A client missing from a read stays with the state `not_home`. The tracker is unavailable only while the clients cannot be read
- The tracker of a MAC that belongs to a monitored client moves to the device of the monitored client and is named after its MAC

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
| `connected_since` | When the client connected |

A `disconnected` event carries the last data known of the client.

## Actions

### Clean up clients

Removes the entities of every client the router no longer reports, and removes the entry from the client device. A device shared with another integration stays for it. Kept:

- Clients the router still reports
- Clients with at least one enabled entity
- MACs of a monitored client

The button fails before the clients are read for the first time, and while the last read failed or was empty.

### Rescan clients

The router rescans its network in the background. New results arrive with the next polls. The press only fails when the router does not answer.

### Deleting a client device

A client device can be deleted from the device page when none of its MACs is reported by the router any more. The device of a monitored client is removed with the monitored client only.

## Requirements

- Any operation mode except AiMesh node
- Connected devices: `AIMESH` support flag. Without AiMesh, only Total connected devices is created
