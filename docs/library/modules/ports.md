# Ports

`asusrouter.modules.ports`

Ethernet and USB ports of the router and its AiMesh nodes: link state, rates, cable diagnostics and connected USB devices.

## Sources

| Source | Returns |
|---|---|
| `ARPortsSourceUniversal` | `dict[MacAddress, ARPortsData]` |

One entry per device, keyed by its MAC address. Current firmware reports every device with full details. Older firmware reports the router only, with the link state and rate of each port.

## Data

### `ARPortsData`

| Field | Type | Description |
|---|---|---|
| `info` | `dict[ARPortsInfo, Any]` | Device-level values |
| `ports` | `list[dict[ARPortProperty, Any]]` | Ports |

| `ARPortsInfo` | Description |
|---|---|
| `CD_GOOD_TO_GO` | Cable diagnostics available |
| `POWER_LIMIT`, `PER_PORT_POWER_LIMIT`, `POWER_REMAIN` | PoE power budget, as reported by the device |

### Port

| `ARPortProperty` | Type | Description |
|---|---|---|
| `NATIVE_NAME` | `str` | Port label, such as `W0`, `L1`, `U1` |
| `KIND` | `ARPortType` | `ETHERNET` or `USB` |
| `ROLE` | `ARPortType` | `WAN`, `LAN`, `USB`, `SFPP`, `MOCA` or `AI`, `UNKNOWN` when not recognised. Absent when `EXTENDED` is `False` |
| `STATE` | `bool` | Link up |
| `LINK_RATE` | `ARPortSpeed | ARUSBSpeed` | Current rate, Mbit/s |
| `MAX_RATE` | `ARPortSpeed | ARUSBSpeed` | Maximum supported rate, Mbit/s |
| `CAPABILITIES` | `list[ARPortCapability]` | Roles the port can take, such as `WAN`, `LAN`, `GAME`, `WANLAN`, `IPTV_STB` |
| `CABLE` | `dict[ARPortCablePair, ARPortCableState]` | Cable diagnostics per pair: `status` (`ARPortCableStatus`) and `length` |
| `DEVICES` | `list[ARUSBDevice]` | Connected USB devices. USB ports only |
| `FLAG` | `list[ARPortFlag]` | `BYPASS_CABLE_DIAG` (no cable diagnostics on the port), `CANNOT_USE_AS_WAN` |
| `EXTENDED` | `bool` | Full details reported. `False` on older firmware |
| `IFNAME`, `UI_DISPLAY`, `SEQ_NO`, `PHY_PORT_ID`, `EXT_PORT_ID`, `TIMEOUT`, `LINK_RECOVER` | | Raw port values, as reported by the device |

`ARPortSpeed`: `DOWN`, `MBPS_10`, `MBPS_100`, `MBPS_1000`, `MBPS_2500`, `MBPS_5000`, `MBPS_10000`. `ARUSBSpeed`: `DOWN`, `USB2`, `USB3`, `USB3_1`, `USB3_2`.

`ARPortCableStatus`: `RUNNING` (diagnostics in progress), `INVALID`, `OK`, `OPEN`, `INTRA_SHORT` (short within the pair), `INTER_SHORT` (short to another pair), `ENABLED`, `DISABLED`, `NOT_SUPPORTED`.

### `ARUSBDevice`

`asusrouter.modules.usb`

| Field | Type | Description |
|---|---|---|
| `type` | `ARUSBDeviceType` | `STORAGE`, `MODEM` or `PRINTER` |
| `name`, `product` | `str | None` | Name and product |
| `manufacturer_raw` | `str | None` | Manufacturer |
| `serial` | `str | None` | Serial number |
| `speed` | `ARUSBSpeed` | Negotiated speed |
| `position` | `str | None` | Position on the port |
| `size`, `used` | `int | None` | Capacity and used space, bytes |

Two `ARUSBDevice` objects are equal when serial and manufacturer match.

```python
from asusrouter.modules.ports import ARPortProperty, ARPortsSourceUniversal

data = await router.async_fetch_data(ARPortsSourceUniversal)
for mac, device in data[ARPortsSourceUniversal].items():
    for port in device.ports:
        print(mac, port[ARPortProperty.NATIVE_NAME], port[ARPortProperty.LINK_RATE])
```
