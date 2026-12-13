# Log

`asusrouter.modules.log`

System log of the router, parsed into entries, and translated into events on request.

## Sources

| Source | Returns |
|---|---|
| `ARLogSourceUniversal` | `dict[ARLogField, Any]` |

Every read continues the previous one: only new log lines are parsed, and earlier entries are kept up to `LOG_HISTORY_LIMIT`, see [Configuration](../core/configuration.md). A read that returns no log text keeps the previous result.

## Data

| Field | Type | Description |
|---|---|---|
| `ENTRY_LIST` | `list[ARLogEntry]` | Entries, oldest first |
| `ENTRY_COUNT` | `int` | Number of entries returned |
| `TOTAL` | `int` | Number of entries before filtering |
| `LAST_ENTRY` | `datetime | None` | Time of the newest entry |
| `ANCHOR` | `SensitiveText` | End of the last read, used to continue the next one |

Entries keep the order of the device log, which is chronological. They are never sorted by time, because the device clock can jump.

### `ARLogEntry`

| Field | Type | Description |
|---|---|---|
| `timestamp` | `datetime | None` | Time of the entry, timezone-aware |
| `timestamp_str` | `str` | Time as written in the log |
| `program` | `ARLogProgram | None` | `name` and `pid` of the program |
| `program_name` | `str | None` | Name of the program |
| `content` | `SensitiveText` | Message. `.value` gives the text |

The log has no year and no timezone. Both are taken from the device time, read from [Clock](clock.md) before the log when needed. Without it, the year and timezone of the host are used.

## Filtering and events

`filter_log(entries, *, predicate, last, unique, programs)` filters entries and returns the same dict as the source.

| Argument | Description |
|---|---|
| `predicate` | Translate entries into events and keep the matching ones. The result has `EVENT_LIST` instead of `ENTRY_LIST` |
| `last` | Keep only the last N |
| `unique` | Drop entries with the same message |
| `programs` | Add `PROGRAM_LIST`: one `ARLogProgramGroup` per program, with its PIDs and number of entries |

### Predicates

| Predicate | Matches |
|---|---|
| `ARLogEverything()` | All events |
| `ARLogMatch(dimension, value)` | Events with `value` in the `AREventKey` `dimension` |
| `ARLogContains(text)` | Events whose message contains `text`, case-insensitive |
| `ARLogBetween(after, before)` | Events between two times. Either bound can be `None` |
| `ARLogAll(*predicates)` | Events matching all predicates |
| `ARLogAny(*predicates)` | Events matching any predicate |
| `ARLogNot(predicate)` | Events not matching the predicate |

`QUERYABLE` lists the dimensions `ARLogMatch` accepts: `PROGRAM`, `PROGRAM_NAME`, `EVENT_TYPE`, `CLIENT_MAC`, `CLIENT_IP`, `HOSTNAME`, `NODE_MAC`, `LOCAL_IP`, `GATEWAY`, `INTERFACE`, `FREQUENCY`, `WL_ID`, `SERVICE`, `CALLER`, `TARGET`.

### `ARLogEvent`

| Field | Type | Description |
|---|---|---|
| `timestamp` | `datetime | None` | Time of the event |
| `program` | `ARProgram` | Program |
| `program_name` | `str | None` | Name of the program as written in the log |
| `event_type` | `StrEnum` | Event type of the program, such as `AREventDhcpClient` |
| `data` | `dict[AREventKey, Any]` | Values read from the message |
| `raw` | `SensitiveText | str` | Message. `raw_text` returns it as plain text |

Messages of known programs are translated into typed events. A message that is not recognised gets the `UNKNOWN` event type of its program, or `AREventUnknown.UNKNOWN` for a program without a translator, with no data. Programs without a translator: unknown programs, `DNSMASQ`, `HOUR_MONITOR`, `PPPD`, `VPN_CLIENT` and `VPN_SERVER`.

`find(events, predicate)` and `group(events, by)` filter and group events that were already translated.

```python
from asusrouter.modules.log import (
    ARLogField,
    ARLogMatch,
    ARLogSourceUniversal,
    AREventKey,
    ARProgram,
    filter_log,
)

data = await router.async_fetch_data(ARLogSourceUniversal)
leases = filter_log(
    data[ARLogSourceUniversal][ARLogField.ENTRY_LIST],
    predicate=ARLogMatch(AREventKey.PROGRAM, ARProgram.DNSMASQ_DHCP),
    last=20,
)
for event in leases[ARLogField.EVENT_LIST]:
    print(event.timestamp, event.event_type, event.data)
```

## Support

The log has a self-test, see [Diagnostics](../guides/diagnostics.md#probe).
