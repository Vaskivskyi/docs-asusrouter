# Firmware

`asusrouter.modules.firmware`

Installed firmware, available updates and their installation.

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
| `release_note_lines` | `tuple[ARFirmwareNoteLine, ...]` | Release note split into lines, see [`ARFirmwareNoteLine`](#arfirmwarenoteline). Property |
| `fetch` | `ARFirmwareWebFetch` | Update check: `ACTIVE`, `INACTIVE` |
| `upgrade` | `ARFirmwareWebUpgrade` | Upgrade: `INACTIVE`, `DOWNLOADING`, `ACTIVE`, `FINISHED` |
| `error` | `ARFirmwareWebError` | `NONE`, `DOWNLOAD_ERROR`, `SPACE_ERROR`, `FW_ERROR` |
| `notify` | `ARFirmwareWebNotify` | Update signal of the device: `DONT`, `AVAILABLE`, `FORCE` |
| `level` | `int | None` | Update level, as reported by the device |

### `ARFirmwareNoteLine`

| Field | Type | Description |
|---|---|---|
| `type` | `ARFirmwareNoteType` | `HEADING`, `ITEM` or `TEXT` |
| `text` | `str` | Text of the line, without its list marker |

### `ARFirmwareSignature`

| Field | Type | Description |
|---|---|---|
| `version` | `str | None` | Signature version |
| `update`, `upgrade`, `error`, `flag` | `int | None` | Signature update state, as reported by the device |

### `ARFirmwareSync`

| Field | Type | Description |
|---|---|---|
| `check`, `upgrade` | `ARFirmwareSyncState` | AiMesh firmware check and upgrade state |

`ARFirmwareSyncState`: `NONE`, `STARTED`, `CHECKING`, `CHECKED`, `UP_TO_DATE`, `DOWNLOADING`, `DOWNLOADED`, `UPGRADING`, `RETRIEVE_ERROR`, `DOWNLOAD_ERROR`, `FW_ERROR`.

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

## Actions

The actions are imported from `asusrouter.modules.firmware.action`. All arguments are keyword-only.

!!! warning
    An installation restarts every device it updates.

### `ARFirmwareAction`

| Argument | Type | Description |
|---|---|---|
| `command` | `ARFirmwareCommand` | `CHECK`, `INSTALL` or `INSTALL_ALL` |

| `ARFirmwareCommand` | Description |
|---|---|
| `CHECK` | Look for updates and wait for the result, about a minute at most. On a device with the `SYNC` capability, the whole AiMesh group is checked |
| `INSTALL` | Install the available stable firmware on this device only |
| `INSTALL_ALL` | Install the available updates on the router and its AiMesh nodes |

An installation is started only when an update is offered and none is running. `success=True` means that the device started it, not that it is finished.

```python
from asusrouter.modules.firmware import ARFirmwareCommand
from asusrouter.modules.firmware.action import ARFirmwareAction

await router.async_run_action(
    ARFirmwareAction(command=ARFirmwareCommand.INSTALL)
)
```

### `ARFirmwareNodeInstallAction`

| Argument | Type | Description |
|---|---|---|
| `node` | `MacAddress` | AiMesh node to update |

The device can only update the whole group at once, so the node must be the only device with an update: [`is_only_update`](aimesh.md#araimeshtopology). Otherwise the action returns `success=False`.

### `ARFirmwareNoteAction`

| Argument | Type | Description |
|---|---|---|
| `node` | `MacAddress` | AiMesh node with an available update |

The router downloads the release note of the update offered to the node. Returns `ARFirmwareNoteResult`: the result of an action with `lines`, a tuple of `ARFirmwareNoteLine`. `success=False` when no update is offered to the node or the note cannot be downloaded.

## Support

`asusrouter.modules.firmware.support` checks what a device identity supports:

| Function | Description |
|---|---|
| `firmware_check_supported(identity)` | `CHECK` |
| `firmware_install_supported(identity)` | `INSTALL`. Stock firmware only: ASUSWRT-Merlin and Gnuton builds are installed by a manual upload |
| `firmware_install_all_supported(identity)` | `INSTALL_ALL` and `ARFirmwareNodeInstallAction`. Main router of an AiMesh with the `SYNC` capability |
| `firmware_node_note_supported(identity)` | `ARFirmwareNoteAction`. Main router of an AiMesh |
| `firmware_sync_supported(identity)` | The device updates its firmware as an AiMesh group |

An action the device does not support returns `success=False`.
