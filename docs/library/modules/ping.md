# Ping

`asusrouter.modules.ping`

Ping of the targets configured on the router, as used by its network diagnostics.

## Sources

| Source | Returns |
|---|---|
| `ARPingSourceUniversal` | `dict[IpAddress, ARPingResult]` |
| `ARPingTargetsSourceUniversal` | `list[ARPingTarget]` |

The ping source returns the results of the last run. To run a new ping first, fetch with `refresh=True`:

```python
from asusrouter.modules.ping import ARPingSourceUniversal

data = await router.async_fetch_data(
    ARPingSourceUniversal, force=True, refresh=True
)
results = data[ARPingSourceUniversal]
```

Results are read only after the run finishes. If it does not finish within 15 s, the source returns `{}`.

## Data

### `ARPingResult`

| Field | Type | Description |
|---|---|---|
| `alias` | `str | None` | Name of the target |
| `valid` | `bool | None` | Result valid |
| `timestamp` | `int | None` | Time of the run, as reported by the device |
| `metrics` | `dict[ARMetricType, float | int]` | Results |

| `ARMetricType` | Description |
|---|---|
| `LATENCY_MIN`, `LATENCY_AVG`, `LATENCY_MAX` | Round trip time, ms |
| `PACKETS_SENT`, `PACKETS_RECEIVED` | Packets |
| `PACKET_LOSS` | Packet loss, % |

### `ARPingTarget`

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Name |
| `ip` | `IpAddress` | Address |

## Actions

### `ARPingAction`

Start a ping run. No arguments.

### `ARPingTargetsAction`

All arguments are keyword-only.

| Argument | Type | Description |
|---|---|---|
| `op` | `ARActionType` | `ADD`, `REMOVE` or `CLEAN` |
| `targets` | `ARPingTarget | IpAddress | str | list | None` | One target or a list. Not needed for `CLEAN` |

| Operation | Description |
|---|---|
| `ADD` | Add targets. An existing IP address gets the new name |
| `REMOVE` | Remove targets by IP address |
| `CLEAN` | Remove all targets |

An IP address without a name is added as `target`. A name containing `<` or `>` is replaced with `target`.

```python
from asusrouter.modules.action import ARActionType
from asusrouter.modules.ping import ARPingTarget, ARPingTargetsAction

await router.async_run_action(
    ARPingTargetsAction(
        op=ARActionType.ADD,
        targets=ARPingTarget(name="dns", ip="1.1.1.1"),
    )
)
```
