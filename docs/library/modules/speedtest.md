# SpeedTest

`asusrouter.modules.speedtest`

Internet speed test of the router, run by its built-in Ookla client.

## Sources

| Source | Parameters | Returns |
|---|---|---|
| `ARSpeedTestSourceUniversal` | | `ARSpeedTestResult` |
| `ARSpeedTestSource` | `server_id`: server to test against. `iface`: interface to test on. Keyword-only | `ARSpeedTestResult` |
| `ARSpeedTestQuotaSourceUniversal` | | `ARSpeedTestQuota` |
| `ARSpeedTestHistorySourceUniversal` | | `list[ARSpeedTestResult]` |
| `ARSpeedTestServersSourceUniversal` | | `list[ARSpeedTestServer]` |

The result source returns the last result. To run a new test first, fetch with `refresh=True`. With `save=True`, the new result is also added to the history of the device:

```python
from asusrouter.modules.speedtest import ARSpeedTestSourceUniversal

data = await router.async_fetch_data(
    ARSpeedTestSourceUniversal, force=True, refresh=True, save=True
)
result = data[ARSpeedTestSourceUniversal]
```

The fetch waits until the device reports a new result, up to 3 minutes. A test that fails returns a result with `error` only, a test that does not finish returns an empty one. Without quota, no test is started and `error` is `QUOTA_EXCEEDED`.

The server source returns the servers the device offers. With `refresh=True`, the device is asked for a new list.

## Data

### `ARSpeedTestResult`

| Field | Type | Description |
|---|---|---|
| `result_id` | `str | None` | ID of the result |
| `timestamp` | `str | None` | Time of the test, as reported by the device |
| `server` | `ARSpeedTestServer | None` | Server tested against |
| `metrics` | `dict[ARMetricType, float | int]` | Results |
| `error` | `ARSpeedTestError | None` | Reason of a failed test: `QUOTA_EXCEEDED`, or `UNKNOWN` for any other error |

| `ARMetricType` | Description |
|---|---|
| `DOWNLOAD_SPEED`, `UPLOAD_SPEED` | Rates, bits/s |
| `LATENCY`, `LATENCY_MIN`, `LATENCY_MAX` | Latency, ms |
| `JITTER` | Jitter, ms |
| `PACKET_LOSS` | Packet loss, % |

### `ARSpeedTestQuota`

| Field | Type | Description |
|---|---|---|
| `remaining` | `int | None` | Tests left. `None` when the device reports no quota |
| `reset_in` | `int | None` | Time until the quota resets, seconds. `None` without a planned reset |
| `exceeded` | `bool` | The device refuses a new test until the reset. Property |

### `ARSpeedTestServer`

| Field | Type | Description |
|---|---|---|
| `id` | `int | None` | Server ID |
| `name` | `str | None` | Name |
| `location`, `country` | `str | None` | Location |
| `host` | `str | None` | Host |
| `port` | `int | None` | Port |

## Actions

### `ARSpeedTestAction`

Start a test without waiting for the result. All arguments are keyword-only.

| Argument | Type | Description |
|---|---|---|
| `server_id` | `int | str | None` | Server to test against |
| `iface` | `str | None` | Interface to test on |

### `ARSpeedTestHistoryAction`

Save a result to the test history of the device. A result already in the history, by its ID, is not added again. Keyword-only.

| Argument | Type | Description |
|---|---|---|
| `result` | `dict[str, Any]` | Result as the device reports it |

Returns `success=False` when the result has no ID, the history of the device cannot be read, or the device has no SpeedTest support.

## Support

The sources require the `SPEEDTEST` support flag. On other devices they return an empty result. The flag is `False` once the SpeedTest service of the device has ended.
