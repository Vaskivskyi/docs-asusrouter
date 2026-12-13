# Temperature

`asusrouter.modules.temperature`

Temperatures of the router's CPU and radios.

## Sources

| Source | Returns |
|---|---|
| `ARTemperatureSourceUniversal` | `dict[ARTemperatureType, float]` |

## Data

Temperatures of the router in °C, keyed by sensor:

| `ARTemperatureType` | Description |
|---|---|
| `CPU` | CPU |
| `RADIO_2G1`, `RADIO_2G2` | 2.4 GHz radios |
| `RADIO_5G1`, `RADIO_5G2` | 5 GHz radios |
| `RADIO_6G1`, `RADIO_6G2` | 6 GHz radios |

Only sensors the device reports are present. Disabled radios are left out.

Some devices report values in a wrong order of magnitude. The `OPTIMISTIC_TEMPERATURE` [configuration](../core/configuration.md#options) key scales them into the 10-150 °C range.

```python
from asusrouter.modules.temperature import (
    ARTemperatureSourceUniversal,
    ARTemperatureType,
)

data = await router.async_fetch_data(ARTemperatureSourceUniversal)
print(data[ARTemperatureSourceUniversal].get(ARTemperatureType.CPU))
```
