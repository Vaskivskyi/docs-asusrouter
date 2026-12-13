# Parental control

`asusrouter.modules.parental_control`

Time scheduling rules for clients, and the switch that blocks internet for all devices.

## Sources

| Source | Returns |
|---|---|
| `ARParentalControlSourceUniversal` | `dict[ARParentalControlField, Any]` |
| `ARBlockAllSourceUniversal` | `dict[ARParentalControlField, bool]` |

## Data

### Rules

| Field | Type | Description |
|---|---|---|
| `STATE` | `bool` | Time scheduling on. While off, no rule applies |
| `RULES` | `dict[MacAddress, ARParentalControlRule]` | Rules, keyed by client MAC. A saved duplicate MAC keeps the first rule, a row without a valid MAC is dropped |

`ARParentalControlRule` is a `dict[ARParentalControlField, Any]`:

| Field | Type | Description |
|---|---|---|
| `MAC` | `MacAddress` | Client |
| `NAME` | `str` | Name of the rule |
| `TYPE` | `ARParentalControlType` | `DISABLE`, `TIME` (follow the schedule) or `BLOCK` (always blocked) |
| `MODE` | `ARParentalControlScheduleMode` | `OFFLINE`: blocked during the windows. `ONLINE`: allowed only during the windows |
| `SCHEDULE` | `list[ARScheduleEntry]` | Schedule windows |
| `TIMEMAP` | `str` | Schedule as stored on the device |

The type of each client is also available as `parental_control` in [Clients](clients.md).

### Block all

| Field | Type | Description |
|---|---|---|
| `BLOCK_ALL` | `bool` | Internet blocked for all devices. Works whether time scheduling is on or off |

### `ARScheduleEntry`

`asusrouter.modules.parental_control.schedule.timemap`

| Field | Type | Description |
|---|---|---|
| `days` | `frozenset[ARWeekday]` | Days of the window |
| `start_hour`, `start_minute` | `int` | Start |
| `end_hour`, `end_minute` | `int` | End. `end_hour` can be `24` |
| `enable` | `bool` | Window active |

A window that ends before it starts, such as 21:00 to 07:00, runs over midnight. `DAILY`, `WEEKDAYS` and `WEEKEND` are ready-made sets of days.

## Actions

### `ARParentalControlAction`

All arguments are keyword-only.

| Argument | Type | Description |
|---|---|---|
| `command` | `ARParentalControlCommand` | `STATE`, `ADD`, `REMOVE`, `SET` or `MODE` |
| `state` | `bool | None` | `STATE`: turn time scheduling on or off |
| `rules` | `list[ARParentalControlRule]` | Rules or rule specs for the command |

| Command | Description |
|---|---|
| `STATE` | Turn time scheduling on or off |
| `ADD` | Add rules. A rule for a client that already has one replaces it |
| `SET` | Replace all rules |
| `REMOVE` | Remove every rule that matches a spec on all the fields the spec sets. `{MAC: ...}` removes the rule of one client |
| `MODE` | Set `TYPE` of the given clients. An existing rule keeps its name and schedule. A client without a rule gets one with the default schedule, unless the type is `DISABLE` |

`ADD` and `SET` need `MAC` and `TYPE` in every rule. `MODE` needs `MAC` and `TYPE` in every spec, and accepts `NAME` for a new rule. A rule without `SCHEDULE` or `TIMEMAP` gets the default schedule. When both are given, `SCHEDULE` is used.

```python
from asusrouter.modules.parental_control import (
    ARParentalControlAction,
    ARParentalControlCommand,
    ARParentalControlField,
    ARParentalControlType,
)

await router.async_run_action(
    ARParentalControlAction(
        command=ARParentalControlCommand.MODE,
        rules=[
            {
                ARParentalControlField.MAC: "AA:BB:CC:DD:EE:FF",
                ARParentalControlField.TYPE: ARParentalControlType.BLOCK,
            }
        ],
    )
)
```

### `ARBlockAllAction`

| Argument | Type | Description |
|---|---|---|
| `state` | `bool` | Block internet for all devices. Keyword-only |

## Support

The device limits the number of rules (`MAX_RULES`, 16 by default) and the number of schedule windows of all rules together (`MAX_ENTRIES`, 128 by default). `ONLINE` mode requires `SCHED_VERSION` 3 or newer. All three come from `PARENTAL_CONTROL_CAPABILITIES`. A change over a limit, or an `ONLINE` rule on a device without it, returns `success=False`.

Block all requires `SCHED_VERSION` 2 or newer (`BLOCK_ALL_MIN_VERSION`). When it is lower or unknown, `ARBlockAllSourceUniversal` returns `{}` and `ARBlockAllAction` returns `success=False`.
