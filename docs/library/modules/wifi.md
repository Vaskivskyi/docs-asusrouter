# WiFi

`asusrouter.modules.wifi`

Radios of the router, one per band. Networks running on the radios are described in [Network](network.md).

## Sources

| Source | Returns |
|---|---|
| `ARWiFiSourceUniversal` | `dict[ARWiFiBand, dict[ARWiFiField, Any]]` |

### `ARWiFiBand`

`BAND_2G1`, `BAND_2G2`, `BAND_5G1`, `BAND_5G2`, `BAND_6G1`, `BAND_6G2`. The bands of the device are listed in `router.description.wifi`.

## Data

| Field | Type | Description |
|---|---|---|
| `STATE` | `bool` | Radio on |
| `CHANNEL` | `int` | Control channel |
| `CHANNEL_SPEC` | `str` | Channel specification, as reported by the device |
| `SIDE_BAND` | `str` | Control side band, as reported by the device |
| `BANDWIDTH` | `ARWiFiBandwidth` | `AUTO`, `WIDTH_20`, `WIDTH_40`, `WIDTH_80`, `WIDTH_160`, `WIDTH_240`, `WIDTH_320` |
| `ENABLE_160MHZ` | `bool` | 160 MHz allowed |
| `ENABLE_240MHZ` | `bool` | 240 MHz allowed |
| `WIRELESS_MODE` | `int` | Wireless mode, as reported by the device |
| `WIFI7` | `bool` | WiFi 7 on |
| `COUNTRY` | `str` | Country code |
| `DRIVER` | `str` | Driver version |
| `MAC` | `MacAddress` | MAC address of the radio |
| `SMART_CONNECT` | `ARWiFiSmartConnect` | Smart Connect: `OFF`, `ON` or `BAND_5G_ONLY`. Router-wide, the same on every band |

Fields the device does not report are absent.

## Actions

### `ARWiFiAction`

| Argument | Type | Description |
|---|---|---|
| `band` | `ARWiFiBand` | Band of the radio |
| `state` | `bool` | Turn the radio on or off |

```python
from asusrouter.modules.wifi import ARWiFiAction, ARWiFiBand

await router.async_run_action(ARWiFiAction(ARWiFiBand.BAND_5G1, state=False))
```

The wireless service is restarted to apply the change. The action returns `success=False` for a band the device does not have.
