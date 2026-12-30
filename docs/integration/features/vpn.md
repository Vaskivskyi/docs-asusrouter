# VPN

OpenVPN and WireGuard clients and servers of the router, with the peers of the servers. Library module: [VPN](../../library/modules/vpn.md).

## Entities

### Clients

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| `OpenVPN client {name}` | `switch` | Router | No | Config | Turns the OpenVPN client on and off |
| `OpenVPN client {name} state` | `sensor` | Router | No | Diagnostic | State of the OpenVPN client |
| `WireGuard client {name}` | `switch` | Router | No | Config | Turns the WireGuard client on and off |
| `WireGuard client {name} state` | `sensor` | Router | No | Diagnostic | State of the WireGuard client |

NordVPN and Surfshark profiles of VPN Fusion are WireGuard clients, CyberGhost profiles are OpenVPN clients.

One switch and one state sensor per client unit. `{name}` is the profile name, the unit number until the name is read.

### Servers

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| `{unit}` | `switch` | OpenVPN server | No | Config | Turns the OpenVPN server unit on and off |
| `{unit} state` | `sensor` | OpenVPN server | No | Diagnostic | State of the OpenVPN server unit |
| — | `switch` | WireGuard server | No | Config | Turns the WireGuard server on and off |

The server entities sit on the "OpenVPN server" and "WireGuard server" service devices, linked to the router, and named by them: for example `OpenVPN server 1`, `OpenVPN server 1 state` and `WireGuard server`. One entity per server unit the router reports. A WireGuard server has no state sensor: it reports only the state of its peers.

### Peers

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| `{name}` | `binary_sensor` | OpenVPN server, WireGuard server | No | — | Peer connected |
| `{name} address` | `sensor` | OpenVPN server, WireGuard server | No | Diagnostic | First VPN address of the peer |
| `{name} remote address` | `sensor` | OpenVPN server | No | Diagnostic | Public address of the peer |
| `{name} download` | `sensor` | WireGuard server | No | — | Data the peer downloaded, total |
| `{name} upload` | `sensor` | WireGuard server | No | — | Data the peer uploaded, total |
| `{name} latest handshake` | `sensor` | WireGuard server | No | Diagnostic | When the latest handshake of the peer happened, timestamp |

One set per peer, on the device of its server. `{name}` is the peer name, the peer slot (WireGuard) or the account username (OpenVPN) until the name is read.

A client, server unit or peer the router stops reporting removes its entities.

## Attributes

### OpenVPN client {name} state

| Attribute | Description |
|---|---|
| `address` | Local IP of the client in the VPN, as on the VPN status page of the router |
| `connected_since` | Start of the connection |
| `state_reason` | Reason of the `error` state |

### WireGuard client {name} state

| Attribute | Description |
|---|---|
| `address` | Address of the client in the VPN, may carry a prefix |
| `state_reason` | Reason of the `error` state |

### Server {unit} state

| Attribute | Description |
|---|---|
| `errno` | Error code |

## States

Client and server state sensors: `connected`, `connecting`, `disconnected`, `error`.

A server shows them as Running, Starting, Stopped and Error: `connected` means the server runs, not that a client is connected.

## Actions

The switches turn a client profile or server unit on and off. Turning on a client profile fails when the limits of the router web panel are reached: one active NordVPN and one active Surfshark profile, and the maximum of active VPN Fusion profiles of the device.

## Requirements

- Device in router operation mode
