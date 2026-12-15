# Firmware

`asusrouter.modules.firmware`

Installed firmware and available updates.

## Sources

| Source | Returns |
|---|---|
| `ARFirmwareSourceUniversal` | `ARFirmwareState` |

A stable update is available only when the device offers it, as in the web panel: `notify` is `AVAILABLE` or `FORCE` and the reported firmware is newer than the installed one. Its release note is fetched too.

## Data

### `ARFirmwareState`

| Field | Type | Description |
|---|---|---|
| `current` | `ARFirmware | None` | Installed firmware |
| `latest` | `ARFirmware | None` | Latest stable firmware: the available one, otherwise the installed one |
| `latest_beta` | `ARFirmware | None` | Latest beta firmware: the available one, otherwise the installed one |
| `web` | `ARFirmwareWeb` | Update state |
| `signature` | `ARFirmwareSignature` | Security signature update state |
| `sync` | `ARFirmwareSync` | AiMesh firmware sync state |

### `ARFirmwareWeb`

| Field | Type | Description |
|---|---|---|
| `state` | `bool` | Newer stable firmware offered by the device |
| `state_beta` | `bool` | Newer beta firmware available |
| `available` | `ARFirmware | None` | Available stable firmware. `None` unless offered by the device and newer than the installed one |
| `available_beta` | `ARFirmware | None` | Available beta firmware. `None` unless newer than the installed one |
| `required` | `ARFirmware | None` | Firmware required by the device |
| `release_note` | `str | None` | Release note of the available stable firmware |
| `fetch` | `ARFirmwareWebFetch` | Update check: `ACTIVE`, `INACTIVE` |
| `upgrade` | `ARFirmwareWebUpgrade` | Upgrade: `INACTIVE`, `DOWNLOADING`, `ACTIVE`, `FINISHED` |
| `error` | `ARFirmwareWebError` | `NONE`, `DOWNLOAD_ERROR`, `SPACE_ERROR`, `FW_ERROR` |
| `notify` | `ARFirmwareWebNotify` | Update signal of the device: `DONT`, `AVAILABLE`, `FORCE` |
| `level` | `int | None` | Update level, as reported by the device |

### `ARFirmwareSignature`

| Field | Type | Description |
|---|---|---|
| `version` | `str | None` | Signature version |
| `update`, `upgrade`, `error`, `flag` | `int | None` | Signature update state, as reported by the device |

### `ARFirmwareSync`

| Field | Type | Description |
|---|---|---|
| `check`, `upgrade` | `int | None` | AiMesh firmware check and upgrade state, as reported by the device |

### `ARFirmware`

A firmware version, such as `3.0.0.4.388.24198`.

| Property | Type | Description |
|---|---|---|
| `major` | `tuple[int, int, int, int] | None` | Major version, such as `(3, 0, 0, 4)` |
| `minor` | `int | None` | Minor version, such as `388` |
| `build` | `int | None` | Build, such as `24198` |
| `revision` | `int | str | None` | Revision |
| `rog` | `bool` | ROG firmware |
| `firmware_type` | `ARFirmwareType` | `STOCK`, `MERLIN` or `GNUTON` |

`str()` returns the version string. Versions can be compared with `<`, `>` and `==`. Comparison is only valid between versions of the same firmware type.

`is_newer(current, available)` returns `True` when `available` is newer than `current`. It is never `True` when either version is unknown.

```python
from asusrouter.modules.firmware import ARFirmwareSourceUniversal

data = await router.async_fetch_data(ARFirmwareSourceUniversal)
state = data[ARFirmwareSourceUniversal]
if state.web.state:
    print(f"{state.current} -> {state.web.available}")
```
