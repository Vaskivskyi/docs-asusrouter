# Clients

`asusrouter.modules.clients`

Devices known to the router: online clients with their current connection, and offline clients from the router's client database. The router itself, AiMesh nodes and the AI board are not listed.

## Sources

| Source | Parameters | Returns |
|---|---|---|
| `ARClientsSourceUniversal` | | `dict[MacAddress, ARClient]` |
| `ARClientsCountSourceUniversal` | | `ARClientsCount` |
| `ARClientsCountSource` | `target`: MAC address of one device | `ARClientsCount`, one node |
| `ARClientsWirelessCountSourceUniversal` | | `ARClientsCount` |
| `ARClientsWirelessCountSource` | `target`: MAC address of one device | `ARClientsCount`, one node |

## Data

### `ARClient`

| Field | Type | Description |
|---|---|---|
| `mac` | `MacAddress` | MAC address |
| `online` | `bool` | Client online |
| `reported` | `bool` | Client is in the current list of the router. `False` when only kept from an earlier read |
| `name` | `str | None` | Name set on the router, otherwise the name the client reports |
| `vendor` | `str | None` | Vendor |
| `vendor_class` | `str | None` | DHCP vendor class |
| `device_type` | `ARDeviceType` | Device type, as detected by the router |
| `os_type` | `int | None` | OS type code, as reported by the router |
| `bound_node` | `MacAddress | None` | AiMesh node the client is bound to |
| `internet_mode` | `ARInternetMode` | `ALLOW`, `BLOCK` or `TIME` |
| `parental_control` | `ARParentalControlType | None` | Parental control rule of the client. `None` without a rule |
| `connection` | `ARClientConnection | None` | Current connection. `None` when offline |

`internet_mode` is the effective mode: while parental control is turned off on the router, every client reports `ALLOW` whatever its rule.

A client that disappears from the router's list is kept as offline, with `connection` set to `None` and `reported` set to `False`, for as long as the instance runs.

### `ARClientConnection`

| Field | Type | Description |
|---|---|---|
| `type` | `ARConnectionType` | `WIRED` or `WIRELESS` |
| `ip` | `IpAddress | None` | IP address |
| `ip_method` | `ARIPMethod` | `DHCP` or `MANUAL` |
| `internet_access` | `bool | None` | Client has internet access |
| `node` | `MacAddress | None` | Router or AiMesh node the client is connected to |
| `ssid` | `Ssid | None` | Network name |
| `security` | `ARWiFiAuth | None` | WiFi authentication method |
| `guest` | `bool` | Connected to a guest network |
| `sdn` | `ARNetworkType | None` | Network type the client is connected to |
| `mlo` | `bool` | Multi-link connection |
| `connected_since` | `datetime | None` | Start of the wireless connection, UTC, derived from `duration`. Kept until the duration starts over. `None` for a wired client |
| `duration` | `timedelta | None` | Duration of the wireless connection as the device counts it. It can stand still while the client is connected. `None` for a wired client |
| `links` | `list[ARClientLink]` | Wireless links. One per radio for multi-link clients, also when the router does not flag the client as `mlo`, the main one first, in the order of the router web panel. Empty for wired clients |

### `ARClientLink`

| Field | Type | Description |
|---|---|---|
| `frequency` | `ARWiFiFrequency` | Frequency |
| `band` | `ARWiFiBand | None` | Band, when the router reports it |
| `mac` | `MacAddress | None` | MAC address of the client on this link |
| `rssi` | `int | None` | Signal strength, dBm. `None` when the router reports 0 |
| `rx_speed` | `float | None` | Receive rate, bits/s |
| `tx_speed` | `float | None` | Transmit rate, bits/s |
| `connected_since` | `datetime | None` | Start of the link, UTC |

### `ARClientsCount`

| Field | Type | Description |
|---|---|---|
| `nodes` | `dict[MacAddress, int]` | Online clients of each node |
| `total` | `int | None` | Sum of all nodes. `None` when no node is reported |

`ARClientsCountSource` counts the online clients of each node from the client list, as the router web panel does. Every requested node is reported, a node without clients with `0`.

`ARClientsWirelessCountSource` reads the clients on the WiFi radios of each node from the router's diagnostics. A node the diagnostics do not report is left out. When the `DIAGNOSTICS` support flag is `False`, the source returns no nodes.

## Actions

### `ARClientsRescanAction`

No arguments.

```python
from asusrouter.modules.clients import ARClientsRescanAction

await router.async_run_action(ARClientsRescanAction())
```

The router rescans its network in the background and replies with an empty body. The result is only a failure when the request does not reach the device. Read the clients again after a while to see the new results.

## Helpers

| Function | Returns | Description |
|---|---|---|
| `active_link(connection)` | `ARClientLink | None` | Main wireless link, the first one of `links` |
| `summarize_clients(clients)` | `ARClientsSummary` | `guest`: number of online guest clients. `latest`: most recently connected client |
| `summarize_client_group(clients, macs)` | `ARClientGroupState` | One state for several MAC addresses of the same device |
| `read_link_rate(state, linked, ports)` | `ARClientLinkRate` | Link rate of the active client of a group |

`summarize_client_group` picks the active client of the group: wired before wireless, then the most recent connection. Its `parental_control` is the rule shared by all clients of the group, `None` when none has a rule, and `UNKNOWN` when they differ.

`read_link_rate` takes the group state, the `ARClientPort` items the device is plugged into and the data of [`ARPortsSourceUniversal`](ports.md). The router does not report the port of a wired client, so the ports are given by the caller: `ARClientPort(node, name)`, with the MAC address of the AiMesh device and the native name of the port. The result has `rate` in bits/s and `port`, the port of the rate. A wireless client has the transmit rate of its link and no `port`, a wired one the rate of its fastest port on the node it is connected to.

```python
from asusrouter.modules.clients import ARClientsSourceUniversal

data = await router.async_fetch_data(ARClientsSourceUniversal)
online = [client for client in data[ARClientsSourceUniversal].values() if client.online]
```
