# NVRAM

`asusrouter.modules.nvram`

Direct access to NVRAM values of the device. Modules read what they need through this module. Use it for values no module covers.

## Sources

Each NVRAM key is its own source:

| Source | Parameters | Returns |
|---|---|---|
| `ARNvramType` member | | Value of the key |
| `ARNvramIndexSource` | `kind`: `ARNvramIndexType` member. `index`: unit, band or slot | Value of the key |

`ARNvramType` holds keys without an index, such as `ARNvramType.MODEL`. `ARNvramIndexType` holds keys that repeat per unit, band or slot: `ARNvramIndexSource(ARNvramIndexType.WL_RADIO, 0)` reads the radio state of wireless unit `0`. The `key` property gives the resulting key.

Several keys requested in one call are read in one request.

## Data

Values of known keys are converted, such as MAC addresses, IP addresses, flags and numbers. Other values are returned as the device stores them, as strings.

!!! warning
    Values are returned as stored, without the protection of [Security](../core/security.md). Keys holding credentials return them in clear text.

```python
from asusrouter.modules.nvram import (
    ARNvramIndexSource,
    ARNvramIndexType,
    ARNvramType,
)

radio = ARNvramIndexSource(ARNvramIndexType.WL_RADIO, 0)
data = await router.async_fetch_data([ARNvramType.MODEL, radio])
print(data[ARNvramType.MODEL], data[radio])
```
