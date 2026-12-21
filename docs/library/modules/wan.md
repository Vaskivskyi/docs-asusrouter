# WAN

`asusrouter.modules.wan`

WAN connections of the router: state, addresses, configuration, dual WAN and WAN aggregation.

## Sources

| Source | Returns |
|---|---|
| `ARWanSourceUniversal` | `ARWan` |

## Data

### `ARWan`

| Field | Type | Description |
|---|---|---|
| `active_unit` | `int | None` | Index of the WAN unit in use, as in the router web panel: with load balance the first connected unit, else the primary unit |
| `active` | `ARWanUnit | None` | The active WAN unit |
| `units` | `dict[int, ARWanUnit]` | WAN units `0` and `1` |
| `internet` | `bool | None` | Router has internet access. `None` when unknown |
| `internet_status` | `ARConnectionStatus` | Internet status: `INITIALIZING` (check not done yet), `DISCONNECTED` or `CONNECTED` |
| `autodetect_state` | `ARWanAutoDetectState` | WAN auto-detection: `INITIALIZING`, `CHECKING`, `FINISHED_OK`, `FINISHED_FAIL`, `FINISHED_NO_LINK`, `FINISHED_NO_DHCP`, `FINISHED_WITH_PPPOE` |
| `dualwan` | `ARDualWan | None` | Dual WAN configuration. `None` when not reported |
| `aggregation` | `ARWanAggregation | None` | WAN aggregation. `None` when not reported |
| `watchdog` | `ARWanWatchdog | None` | Failover watchdog. `None` when not reported |

`internet` is `True` only when the active unit is connected and the device reports internet access.

### `ARWanUnit`

| Field | Type | Description |
|---|---|---|
| `index` | `int` | Unit index |
| `enable` | `bool` | Unit enabled |
| `primary` | `bool` | Primary unit |
| `protocol` | `ARConnectionMethod` | `DHCP`, `STATIC`, `PPPOE`, `PPTP`, `L2TP`, `DSLITE`, `LW4O6`, `MAP_E`, `OCNVC`, `V6OPT`, `V6PLUS` |
| `connected` | `bool | None` | Unit connected. `None` when the state is unknown |
| `state` | `ARWanState` | `INITIALIZING`, `CONNECTING`, `CONNECTED`, `DISCONNECTED`, `STOPPED`, `DISABLED`, `STOPPING` |
| `stop_reason` | `ARWanStopReason` | Reason the connection stopped, `NONE` when running |
| `aux_state` | `ARWanAuxState` | `NONE`, `NO_PHY` (no cable), `NO_INTERNET_ACTIVITY` |
| `link` | `bool` | Physical link up |
| `real_ip` | `IpAddress | None` | Public IP address, as seen from the internet |
| `real_ip_state` | `ARWanRealIpState` | Public IP check: `INITIALIZING`, `FAILED` or `SUCCESS` |
| `private_address` | `bool | None` | `main.ip` is in a private range, CGNAT `100.64.0.0/10` included. `None` when there is no IPv4 address |
| `main` | `ARWanAddress` | Address of the unit |
| `extra` | `ARWanAddress` | Secondary address set, as reported by the device |
| `mtu` | `int | None` | MTU |
| `nat` | `bool` | NAT on |
| `dhcp_enable` | `bool` | Address obtained by DHCP |
| `dns_auto` | `bool` | DNS servers obtained automatically |
| `dns_servers` | `list[IpAddress]` | Configured DNS servers |
| `hostname` | `str | None` | Hostname sent to the ISP |
| `client_id`, `vendor_id` | `str | None` | DHCP client and vendor identifiers |
| `mac_clone` | `MacAddress | None` | Cloned MAC address |
| `vlan` | `ARWanVlan` | `tagged`, `vid` |
| `ppp` | `ARWanPPP` | PPP and PPPoE settings |
| `softwire` | `ARWanSoftwire` | DS-Lite and MAP-E settings |
| `routing_isp`, `routing_isp_enable` | `str | None`, `bool` | ISP routing setting, as reported by the device |
| `isp_country`, `isp_list`, `isp_num` | `str | None` | ISP profile, as reported by the device |

`connected` follows the rule of the web panel: the state is `CONNECTED`, no stop reason is set and the cable is plugged in.

### `ARWanStopReason`

`NONE`, `PPP_NO_RESPONSE`, `PPP_AUTH_FAIL`, `DHCP_DECONFIG`, `INVALID_IP_ADDRESS`, `MANUAL`, `SYSTEM_ERROR`, `IP_GATEWAY_CONFLICT`, `METER_LIMIT`, `PIN_CODE_ERROR`, `PPP_LACK_ACTIVITY`, `DATA_LIMIT`, `USB_SCAN`.

### `ARWanAddress`

| Field | Type | Description |
|---|---|---|
| `ip` | `IpAddress | None` | IP address |
| `gateway` | `IpAddress | None` | Gateway |
| `mask` | `IpAddress | None` | Netmask |
| `dns` | `list[IpAddress]` | DNS servers in use |
| `lease`, `expires` | `int | None` | DHCP lease, as reported by the device |

### `ARDualWan`

| Field | Type | Description |
|---|---|---|
| `state` | `bool` | Dual WAN on |
| `mode` | `ARDualWanMode` | `FAILOVER`, `FALLBACK` or `LOAD_BALANCE` |
| `priority` | `list[str]` | WAN types in order, primary first |
| `capability` | `list[str]` | WAN types the device supports |
| `lan_port` | `int | None` | LAN port used as WAN |
| `lb_ratio` | `tuple[int, int] | None` | Load balance ratio |
| `standby` | `bool` | Secondary WAN kept on standby |
| `routing` | `bool` | Routing rules on |
| `usb_backup` | `bool` | USB as backup |
| `autodetect` | `bool` | WAN autodetection on |
| `extwan` | `bool` | Extra WAN on |

### `ARWanAggregation`

| Field | Type | Description |
|---|---|---|
| `state` | `bool` | Aggregation on |
| `ports` | `list[str]` | Aggregated ports |

### `ARWanWatchdog`

| Field | Type | Description |
|---|---|---|
| `enable` | `bool` | Watchdog on |
| `target` | `str | None` | Host checked |
| `interval` | `int | None` | Check interval |
| `max_fail` | `int | None` | Failed checks before failover |
| `failback_count` | `int | None` | Successful checks before failback |

```python
from asusrouter.modules.wan import ARWanSourceUniversal

data = await router.async_fetch_data(ARWanSourceUniversal)
wan = data[ARWanSourceUniversal]
if wan.active is not None:
    print(wan.internet, wan.active.main.ip)
```

## Actions

### `ARWanAction`

| Argument | Type | Description |
|---|---|---|
| `unit` | `int` | WAN unit: `0` or `1` |
| `command` | `ARWanCommand` | `ENABLE`, `DISABLE` or `RESTART` |

Arguments are keyword-only.

```python
from asusrouter.modules.wan import ARWanAction, ARWanCommand

# Turn the secondary WAN off
await router.async_run_action(
    ARWanAction(unit=1, command=ARWanCommand.DISABLE)
)

# Reconnect the main WAN
await router.async_run_action(
    ARWanAction(unit=0, command=ARWanCommand.RESTART)
)
```

Every command restarts the WAN unit, the same way as the Enable WAN switch of the web panel. `ENABLE` and `DISABLE` also turn the unit on or off, `RESTART` only reconnects it. Any other unit is refused.

### `ARWanRealIpAction`

No arguments.

```python
from asusrouter.modules.wan import ARWanRealIpAction, real_ip_supported

if real_ip_supported(router.description):
    await router.async_run_action(ARWanRealIpAction())
```

Starts the public IP check of the device. The firmware picks the units: the primary WAN, or every connected unit in load balance mode. The check runs in the background, its result appears in `real_ip` and `real_ip_state` of the unit with the next read.

The action requires the `REAL_IP` WAN capability, other devices refuse it.
