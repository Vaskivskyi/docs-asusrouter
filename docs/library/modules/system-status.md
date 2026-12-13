# System status

`asusrouter.modules.system_status`

CPU and RAM usage of the router and its AiMesh nodes.

## Sources

| Source | Parameters | Returns |
|---|---|---|
| `ARSystemStatusSourceUniversal` | | `dict[MacAddress, dict[ARSystemType, dict[ARMetricType, Any]]]` |
| `ARSystemStatusSource` | `target`: MAC address of one device | same, one entry |

## Data

One entry per device, keyed by its MAC address. Each entry is keyed by `ARSystemType`, then by `ARMetricType` from `asusrouter.modules.common.metrics`:

| `ARSystemType` | `ARMetricType` | Description |
|---|---|---|
| `CPU` | `USAGE` | CPU usage, % |
| `CORE_1` … `CORE_8` | `USAGE` | Usage of each core, % |
| `RAM` | `USAGE` | RAM usage, % |
| `RAM` | `TOTAL`, `USED`, `FREE` | RAM size, bytes |

```python
from asusrouter.modules.common.metrics import ARMetricType
from asusrouter.modules.system_status import (
    ARSystemStatusSourceUniversal,
    ARSystemType,
)

data = await router.async_fetch_data(ARSystemStatusSourceUniversal)
for mac, status in data[ARSystemStatusSourceUniversal].items():
    print(mac, status[ARSystemType.CPU][ARMetricType.USAGE])
```

### Firmware differences

Current firmware reports CPU and RAM usage of every device in the mesh. On older firmware the library falls back to the legacy data of the router only. The legacy data adds per-core usage and RAM sizes, and the CPU usage appears from the second read, since it is calculated from the change between two reads.

The `FORCE_LEGACY_SYSTEM_STATUS` [connection configuration](../core/connection.md#connection-configuration) key always uses the legacy data.
