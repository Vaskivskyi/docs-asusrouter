# Sysinfo

`asusrouter.modules.sysinfo`

Extra system values reported by Merlin firmware: memory, load average, connections and wireless clients.

## Sources

| Source | Returns |
|---|---|
| `ARSysInfoSourceUniversal` | `dict[ARSysInfoType, Any]` |

## Data

| `ARSysInfoType` | Type | Description |
|---|---|---|
| `MEMORY` | `dict[ARMemoryType, int]` | Memory, bytes |
| `LOAD_AVERAGE` | `dict[int, float]` | Load average over `1`, `5` and `15` minutes |
| `CONNECTIONS` | `dict[ARMetricType, int]` | `TOTAL` and `ACTIVE` connections |
| `WLAN` | `dict[ARWiFiBand, dict[ARWlanClientCount, int]]` | `ASSOCIATED`, `AUTHORIZED` and `AUTHENTICATED` clients of each band |

`ARMemoryType`: `TOTAL`, `FREE`, `USED`, `AVAILABLE`, `BUFFERS`, `CACHE`, `SWAP_TOTAL`, `SWAP_USED`, `NVRAM`, `JFFS_TOTAL`, `JFFS_USED`, `JFFS_FREE`. `USED` and `AVAILABLE` are reported from Merlin 388.7.

Categories the device does not report are absent.

```python
from asusrouter.modules.sysinfo import (
    ARMemoryType,
    ARSysInfoSourceUniversal,
    ARSysInfoType,
)

data = await router.async_fetch_data(ARSysInfoSourceUniversal)
memory = data[ARSysInfoSourceUniversal][ARSysInfoType.MEMORY]
print(memory[ARMemoryType.USED])
```

## Support

Merlin firmware only. Other firmware returns `{}`.
