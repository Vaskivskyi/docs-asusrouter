# Clock

`asusrouter.modules.clock`

Time of the device: boot time, device time and uptime.

## Sources

| Source | Returns |
|---|---|
| `ARClockSourceUniversal` | `dict[ARClockField, Any]` |

## Data

| Field | Type | Description |
|---|---|---|
| `BOOTTIME` | `ARBoottime` | Boot time of the device, timezone-aware |
| `DEVICE_TIME` | `datetime` | Clock of the device when it replied |
| `UPTIME` | `int` | Seconds since boot |

`DEVICE_TIME` is present only when the device reports a readable time. `BOOTTIME` then keeps its last known value. `ARBoottime` is a `datetime` subclass. The boot time is kept stable between reads and changes only after a reboot. Pass a known boot time in the `BOOTTIME` [configuration](../core/configuration.md#options) key to keep it stable across restarts of your application.

The boot time is also available on the device identity as `router.description.boottime`.

```python
from asusrouter.modules.clock import ARClockField, ARClockSourceUniversal

data = await router.async_fetch_data(ARClockSourceUniversal)
print(data[ARClockSourceUniversal][ARClockField.UPTIME])
```
