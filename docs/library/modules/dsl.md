# DSL

`asusrouter.modules.dsl`

Line rates of DSL routers.

## Sources

| Source | Returns |
|---|---|
| `ARDSLSourceUniversal` | `dict[ARMetricType, float]` |

## Data

| `ARMetricType` | Description |
|---|---|
| `DOWNLOAD_SPEED` | Download line rate, bits/s |
| `UPLOAD_SPEED` | Upload line rate, bits/s |

```python
from asusrouter.modules.common.metrics import ARMetricType
from asusrouter.modules.dsl import ARDSLSourceUniversal

data = await router.async_fetch_data(ARDSLSourceUniversal)
print(data[ARDSLSourceUniversal][ARMetricType.DOWNLOAD_SPEED])
```

## Support

The source requires the `DSL` support flag. On other devices it returns `{}`.
