# Network

`asusrouter.modules.network`

WiFi networks of the router: the main network, guest networks and, on devices with SDN, all other network profiles.

## Sources

| Source | Returns |
|---|---|
| `ARNetworkSourceUniversal` | `dict[ARNetworkType, dict[ARNetworkKey, dict[ARNetworkField, Any]]]` |

Networks are grouped by type and keyed by `ARNetworkKey`. Devices with the `SDN` support flag report every network profile. Other devices report `MAINFH` and `GUEST` only: bands with the same SSID are joined into one network. Guest slots of a band come from the device, up to 3.

`ARNetworkKey` is a frozen dataclass, also available as `HANDLE.key`:

| Field | Type | Description |
|---|---|---|
| `backend` | `ARNetworkBackend` | `SDN` or `LEGACY` |
| `index` | `int | None` | SDN index, or WiFi unit of the first band without SDN |
| `slot` | `int | None` | Guest slot without SDN. `None` for the main network |

### `ARNetworkType`

| `ARNetworkType` | Description |
|---|---|
| `MAINFH` | Main network |
| `MAINBH` | Dedicated backhaul network |
| `GUEST` | Guest network |
| `MLO` | Multi-link network |
| `CUSTOMIZED` | Custom network profile |
| `DEFAULT` | Default profile |
| `EMPLOYEE` | SDN profile `Employee` |
| `GAMING` | SDN profile `Gaming` |
| `IOT` | SDN profile `IoT` |
| `KIDS` | SDN profile `Kids` |
| `LEGACY` | Legacy profile |
| `PORTAL` | SDN profile `Portal` |
| `SCHED` | SDN profile `Sched` |
| `VPN` | SDN profile `VPN` |

## Data

| Field | Type | Description |
|---|---|---|
| `ENABLED` | `bool` | Network on |
| `SSID` | `Ssid` | Network name |
| `PASSWORD` | `Password` | Network password |
| `HIDDEN` | `bool` | SSID hidden |
| `BANDS` | `list[ARWiFiBand]` | Bands the network runs on |
| `SECURITY` | `dict[ARWiFiBand, dict[ARNetworkField, Any]]` | `AUTH` (`ARWiFiAuthMode`) and `CIPHER` (`str`) of each band |
| `AP_ISOLATE` | `bool` | Clients cannot reach each other |
| `LAN_ACCESS` | `bool` | Clients can reach the LAN. Without SDN only |
| `WIFI7` | `bool` | WiFi 7 on. SDN only |
| `MLO` | `int` | Multi-link setting, as reported by the device. SDN only |
| `MAC_FILTER_MODE` | `ARWiFiMacFilterMode` | `ALLOW`, `DENY` or `DISABLED` |
| `MAC_FILTER_LIST` | `list[MacAddress]` | Filtered MAC addresses |
| `BANDWIDTH_LIMIT_DOWNLOAD` | `int` | Download limit, bits/s. Present only when the limit is on |
| `BANDWIDTH_LIMIT_UPLOAD` | `int` | Upload limit, bits/s. Present only when the limit is on |
| `SCHEDULE_MODE` | `ARNetworkSchedule` | `SCHEDULED` or `ONE_TIME`. Present only when a schedule is set. SDN only |
| `SCHEDULE` | `str` | Weekly schedule, as reported by the device. SDN only |
| `EXPIRY` | `str` | Start and end of a one-time schedule, as reported by the device. SDN only |
| `EXPIRE` | `int` | Time limit of a guest network, seconds. Without SDN only |
| `EXPIRE_REMAINING` | `int` | Time left of a guest network, seconds. Without SDN only |
| `HANDLE` | `ARNetworkHandle` | Target for `ARNetworkAction` |

Fields the device does not report are absent.

## Actions

### `ARNetworkAction`

| Argument | Type | Description |
|---|---|---|
| `handle` | `ARNetworkHandle` | `HANDLE` of the network |
| `state` | `bool | None` | Turn the network on or off |
| `hidden` | `bool | None` | Hide or show the SSID |

All arguments are keyword-only. Every setting given is applied, all in one request; an action without any setting is refused.

Turning off a `MAINFH` network on a device without SDN turns off the radios of its bands.

```python
from asusrouter.modules.network import (
    ARNetworkAction,
    ARNetworkField,
    ARNetworkSourceUniversal,
    ARNetworkType,
)

data = await router.async_fetch_data(ARNetworkSourceUniversal)
networks = data[ARNetworkSourceUniversal]
guest = next(iter(networks[ARNetworkType.GUEST].values()))
await router.async_run_action(
    ARNetworkAction(handle=guest[ARNetworkField.HANDLE], state=False)
)
# Turn the network on and hide its SSID at once
await router.async_run_action(
    ARNetworkAction(
        handle=guest[ARNetworkField.HANDLE], state=True, hidden=True
    )
)
```

## Support

The source and the action work on all devices. The `SDN` support flag selects how networks are read and changed.
