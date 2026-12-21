# Fetching data

Read data from the device with sources and `async_fetch_data`.

## Sources

A source describes one data domain of the device. Each module exports its source class, and most modules a ready-made instance with the `Universal` suffix:

```python
from asusrouter.modules.wan import ARWanSourceUniversal

data = await router.async_fetch_data(ARWanSourceUniversal)
wan = data[ARWanSourceUniversal]
```

Sources are compared by type and parameters, so `ARWanSource()` and `ARWanSourceUniversal` are the same source and share one cache entry.

Some sources take parameters:

| Source | Parameters |
|---|---|
| `ARSystemStatusSource`, `ARClientsCountSource`, `ARClientsWirelessCountSource` | `target`: MAC address of one device. Without it, the router and all AiMesh nodes are reported |
| `ARTrafficSource`, `ARTrafficAiMeshSource` | `link`, `target`: one link or one device |
| `ARSpeedTestSource` | `server_id`, `iface` |
| `ARNvramIndexSource` | `kind`, `index` |

```python
from asusrouter.modules.system_status import ARSystemStatusSource

node = ARSystemStatusSource(target="AA:BB:CC:DD:EE:FF")
data = await router.async_fetch_data(node)
```

The [Modules](../modules/README.md) section lists the sources of each module.

## Fetching one or several sources

```python
async_fetch_data(source, force: bool = False) -> dict | None
```

`source` is one source or a list of sources. The result is a dictionary keyed by the requested sources:

```python
from asusrouter.modules.led import ARLedSourceUniversal
from asusrouter.modules.wan import ARWanSourceUniversal

data = await router.async_fetch_data(
    [ARWanSourceUniversal, ARLedSourceUniversal]
)
wan = data[ARWanSourceUniversal]
led = data[ARLedSourceUniversal]
```

Sources of one call are fetched concurrently. Requests to the device are still sent one by one unless `MAX_CONCURRENT_REQUESTS` allows more, see [Connection configuration](../core/connection.md#connection-configuration).

If nothing could be fetched, the result is `None`. A source missing from the result had no fresh data. If fetching a source raises an error, the error is raised from `async_fetch_data`.

## Output shapes

Each source returns one of three shapes:

| Shape | Used for | Empty value |
|---|---|---|
| `dict` | Fields keyed by the module's field enum, or items keyed by an identifier such as `MacAddress` | `{}` |
| Model object | One structured object, such as `ARWan` or `ARAiMeshTopology` | Default instance |
| `list` of models | Ordered collections without a natural key, such as ping targets or speedtest history | `[]` |

Keys are enums or identifier types, never plain strings. Identifier values such as `MacAddress` and `IpAddress` are typed objects; `str()` gives their usual text form. See [Security](../core/security.md#sensitive-data).

## Caching

Fetched data is kept for 2 seconds. A request for the same source within that time returns the cached data without contacting the device. Pass `force=True` to skip the cache:

```python
data = await router.async_fetch_data(ARWanSourceUniversal, force=True)
```

If the same source is already being fetched by another call, the second call waits for that fetch instead of sending its own request.

Actions mark the data they change as outdated, so the next fetch after an action reads the device again.

## Support flags

Some features exist only on some devices: AiMesh, DSL, speedtest and others. When the identity of the device reports a feature as not supported, its source returns the empty value without contacting the device. The flags are available as `router.support`, see [Support](../modules/support.md).

Endpoints that do not exist on the device are remembered for the connection and not requested again.

## Reboots

After a reboot action, for example `ARService.REBOOT`, the library holds all requests until the device is back: a 30 s grace period, then up to 5 minutes of reconnect attempts. The identity of the device is then read again, since a firmware upgrade changes the firmware version and the supported features.

A reboot detected in fetched data, from the uptime, does not hold requests. The identity of the device is read again.
