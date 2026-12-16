# Device

`asusrouter.modules.device`

Identity of the connected device: model, firmware, MAC address, operation mode and supported features.

## Sources

| Source | Returns |
|---|---|
| `ARDeviceSourceUniversal` | `ARDeviceIdentity` |

The identity is read on connect and rebuilt after a reboot. It is available as `router.description`, so the source rarely needs to be fetched directly.

## Data

### `ARDeviceIdentity`

`asusrouter.modules.device.identity`

| Property | Type | Description |
|---|---|---|
| `brand` | `str` | Brand |
| `model` | `str | None` | Model |
| `model_original` | `str | None` | Original model name |
| `serial` | `Serial | None` | Serial number |
| `mac` | `MacAddress | None` | MAC address |
| `firmware` | `ARFirmware` | Installed firmware, see [Firmware](firmware.md#arfirmware) |
| `operation_mode` | `AROperationMode` | Active operation mode |
| `wifi` | `dict[ARWiFiBand, int]` | Wireless unit index of each band |
| `wifi_by_unit` | `dict[int, ARWiFiBand]` | Band of each wireless unit index |
| `support` | `dict[ARSupportType, Any]` | Supported features, see [Support](support.md) |
| `aimesh` | `ARAiMeshTopology` | Last AiMesh topology, see [AiMesh](aimesh.md) |
| `username` | `Username | None` | Login name used to connect |
| `api_level` | `int | None` | API level reported at login |
| `httpd_version` | `int | None` | HTTPD version reported at login |
| `boottime` | `datetime | None` | Boot time, see [Clock](clock.md) |
| `uptime` | `int | None` | Uptime, seconds |
| `device_time` | `datetime | None` | Device time as of the last read |

`aimesh`, `boottime`, `uptime` and `device_time` are updated every time the [AiMesh](aimesh.md) or [Clock](clock.md) source is fetched. They are first filled on connect.

### `AROperationMode`

`asusrouter.modules.common.device`

`ROUTER`, `REPEATER`, `ACCESS_POINT`, `MEDIA_BRIDGE`, `AIMESH_NODE`.

```python
identity = router.description
print(identity.model, identity.firmware, identity.operation_mode)
```
