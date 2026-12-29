# VPN

`asusrouter.modules.vpn`

VPN servers running on the router, and VPN client profiles of the router.

## Sources

| Source | Returns |
|---|---|
| `ARVpnServerSourceUniversal` | `dict[ARVpnProtocol, dict[int, dict[ARVpnServerField, Any]]]` |
| `ARVpnClientSourceUniversal` | `dict[ARVpnProtocol, dict[int, dict[ARVpnClientField, Any]]]` |

Both are grouped by protocol, then by unit. Servers: WireGuard and OpenVPN. Clients: every protocol of the router's VPN client list, including VPN Fusion profiles.

### `ARVpnProtocol`

`OPENVPN`, `WIREGUARD`, `IPSEC`, `L2TP`, `PPTP`. Provider profiles: `CYBERGHOST` (OpenVPN), `NORDVPN` and `SURFSHARK` (WireGuard).

### `ARVpnState`

`DISCONNECTED`, `CONNECTING`, `CONNECTED`, `ERROR`.

### `ARVpnError`

OpenVPN error: `NONE`, `IP_CONFLICT`, `ROUTE_CONFLICT`, `SSL`, `DH`, `AUTHENTICATION`, `CONFIGURATION`, `NETWORK`.

## Data

### Servers

| Field | Type | Description |
|---|---|---|
| `ENABLED` | `bool` | Server on |
| `STATE` | `ARVpnState` | State |
| `ERRNO` | `ARVpnError` | Error. OpenVPN only |
| `PORT` | `int` | Port |
| `CLIENTS` | `dict[int | Username, dict[ARVpnPeerField, Any]]` | Peers of a WireGuard server keyed by slot, or accounts of an OpenVPN server keyed by username |
| `ADDRESS` | `IpInterface` | Server address. WireGuard only |
| `NETMASK`, `SUBNET` | `IpAddress` | Server network. OpenVPN only |
| `POOL_START`, `POOL_END` | `IpAddress` | Client address pool |
| `LOCAL_ADDRESS`, `REMOTE_ADDRESS` | `IpAddress` | Tunnel endpoints |
| `DHCP` | `bool` | Client addresses taken from the LAN DHCP range |
| `LAN_ACCESS` | `bool` | Clients can reach the LAN |
| `NAT6` | `bool` | IPv6 NAT on |

OpenVPN: `PROTOCOL` (`udp` or `tcp`), `INTERFACE` (`tun` or `tap`), `CIPHER`, `DIGEST`, `HMAC`, `CRYPT`, `COMPRESSION`, `TLS_KEYSIZE`, `RENEG` (seconds), `CLIENT_TO_CLIENT`, `IGNORE_CERTIFICATE`, `PUSH_DNS`, `REDIRECT_GATEWAY`. Settings and accounts are reported for the active server unit only.

WireGuard: `PUBLIC_KEY`, `PRIVATE_KEY` (`Password`), `PSK` (pre-shared keys on), `KEEPALIVE` (seconds), `ALLOW_DNS`.

### Peers

| Field | Type | Description |
|---|---|---|
| `NAME` | `str` | Peer name or account username |
| `ENABLED` | `bool` | Peer on |
| `STATE` | `ARVpnState` | State |
| `ADDRESS` | `list[IpInterface]` | VPN address of the peer |
| `REMOTE_ADDRESS`, `REMOTE_PORT` | `IpAddress`, `int` | Public endpoint of the peer |
| `PASSWORD` | `Password` | Account password. OpenVPN only |
| `LATEST_HANDSHAKE` | `datetime` | Time of the latest handshake, UTC. WireGuard only |
| `RX`, `TX` | `int` | Received from and sent to the peer by the router, bytes. WireGuard only |
| `DOWNLOAD`, `UPLOAD` | `int` | Downloaded and uploaded by the peer, bytes: the same as `TX` and `RX`. WireGuard only |
| `ALLOWED_IPS` | `list[IpInterface]` | Allowed IPs on the server side. WireGuard only |
| `CLIENT_ALLOWED_IPS` | `list[IpInterface]` | Allowed IPs pushed to the peer. WireGuard only |

WireGuard reports the endpoint, handshake and traffic of a peer while the server is on and the peer has connected.

### Clients

| Field | Type | Description |
|---|---|---|
| `NAME` | `str` | Profile name |
| `PROTOCOL` | `ARVpnProtocol` | Protocol |
| `ENABLED` | `bool` | Profile on |
| `STATE` | `ARVpnState` | State |
| `STATE_REASON` | `ARVpnError | ARWanStopReason` | Reason of the `ERROR` state. `ARVpnError` for OpenVPN, `ARWanStopReason` for IPsec, L2TP and PPTP on VPN Fusion |
| `UNIT` | `int` | Client unit of the protocol, target of `ARVpnClientAction` |
| `SERVER`, `SERVER_PORT` | `str`, `int` | VPN server |
| `USERNAME`, `PASSWORD` | `Username`, `Password` | Credentials |
| `REGION` | `str` | Provider region |
| `DEFAULT_WAN` | `bool` | Profile is the default route |
| `DEFAULT_WAN_SUPPORT` | `bool` | Profile can be the default route |
| `POSITION`, `VPNC_INDEX` | `int` | Position and ID in the VPN Fusion list |
| `ADDRESS` | `IpAddress`, `IpInterface` | Address of the client in the VPN. `IpAddress` for OpenVPN, the Local IP of the router VPN status page, `IpInterface` for WireGuard |
| `CONNECTED_SINCE` | `datetime` | Start of the connection, timezone-aware |
| `REMOTE_ADDRESS`, `REMOTE_PORT` | `IpAddress`, `int` | Server endpoint reached |
| `RX_BYTES`, `TX_BYTES` | `int` | Tunnel transport traffic, bytes |
| `TUN_TAP_RX_BYTES`, `TUN_TAP_TX_BYTES`, `AUTH_RX_BYTES`, `PRE_COMPRESS_BYTES`, `POST_COMPRESS_BYTES`, `PRE_DECOMPRESS_BYTES`, `POST_DECOMPRESS_BYTES` | `int` | OpenVPN statistics, bytes |
| `PPTP_OPTIONS` | `str` | PPTP options |

WireGuard clients also report `ALLOWED_IPS`, `DNS`, `ENDPOINT_ADDRESS`, `ENDPOINT_PORT`, `KEEPALIVE`, `MTU`, `NAT`, `PRIVATE_KEY`, `PUBLIC_KEY` and `PSK`.

The connection and statistics fields are reported on devices without VPN Fusion only. VPN Fusion is used when `VPN_CAPABILITIES` has `FUSION`; while support is not known yet, when the device reports a VPN Fusion client list. ASUSWRT-Merlin always uses its own VPN clients, also when `VPN_CAPABILITIES` has `FUSION`. Fields the device does not report are absent.

## Actions

### `ARVpnServerAction`

| Argument | Type | Description |
|---|---|---|
| `protocol` | `ARVpnProtocol` | `WIREGUARD` or `OPENVPN` |
| `state` | `bool` | Turn the server on or off |
| `unit` | `int` | Server unit. Keyword-only. Default `1` |

Current firmware runs one server per protocol, so `unit` matters on older firmware only. Other protocols return `success=False`.

### `ARVpnClientAction`

| Argument | Type | Description |
|---|---|---|
| `protocol` | `ARVpnProtocol` | `WIREGUARD` or `OPENVPN` |
| `state` | `bool` | Turn the profile on or off |
| `unit` | `int` | `UNIT` of the profile. Keyword-only. Default `1` |

With VPN Fusion, a profile is not turned on over the limits of the web panel: one active `NORDVPN` and one active `SURFSHARK` profile, and the maximum of active profiles of the device. The action returns `success=False` then.

On devices without VPN Fusion, other protocols return `success=False`. There the action does what the web panel does: it sets the enable flag of the profile and reapplies its routing rules. An OpenVPN profile is not changed when the list of enabled profiles cannot be read: `success=False`.

```python
from asusrouter.modules.vpn import ARVpnClientAction, ARVpnProtocol

await router.async_run_action(
    ARVpnClientAction(ARVpnProtocol.WIREGUARD, state=True, unit=2)
)
```
