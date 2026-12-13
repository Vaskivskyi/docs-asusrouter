# AsusRouter class

`AsusRouter` from `asusrouter` is the entry point of the library. One instance handles one device, including its AiMesh nodes.

## Constructor

```python
AsusRouter(
    hostname: str,
    username: str,
    password: str,
    *,
    port: int | None = None,
    use_ssl: bool = False,
    session: aiohttp.ClientSession | None = None,
    response_callback: Callable[..., Awaitable[None]] | None = None,
    config: dict[ARConfigKey, Any] | None = None,
    connection_config: dict[ARConnectionConfigKey, Any] | None = None,
)
```

| Argument | Description |
|---|---|
| `hostname` | IP address or hostname of the device |
| `username` | Web panel username |
| `password` | Web panel password |
| `port` | Port of the web panel. Defaults to `8443` with `use_ssl=True`, `80` otherwise |
| `use_ssl` | Connect over HTTPS |
| `session` | Your own `aiohttp.ClientSession`, see [Session](connection.md#session) |
| `response_callback` | Coroutine awaited after every response, see [Response callback](connection.md#response-callback) |
| `config` | Instance configuration, see [Configuration](configuration.md) |
| `connection_config` | Connection configuration, see [Connection configuration](connection.md#connection-configuration) |

## Properties

| Property | Type | Description |
|---|---|---|
| `config` | `ARInstanceConfig` | Instance configuration, see [Configuration](configuration.md) |
| `connected` | `bool` | Whether the instance is logged in to the device |
| `connection_config` | `ARConnectionConfig` | Connection configuration, see [Connection configuration](connection.md#connection-configuration) |
| `description` | `ARDeviceIdentity` | Identity of the device: model, firmware, AiMesh topology and more, see [Device](../modules/device.md). Filled in on connect |
| `support` | `dict[ARSupportType, Any]` | Features supported by the device, see [Support](../modules/support.md) |
| `webpanel` | `str` | URL of the web panel, for example `https://192.168.1.1:8443` |

## Methods

### Connection

| Method | Returns | Description |
|---|---|---|
| `async_connect()` | `bool` | Log in and read the identity of the device |
| `async_disconnect()` | `bool` | Log out |
| `async_close()` | `None` | Log out and close the HTTP session, if the library created it |

`async with router:` calls `async_connect()` on entry and `async_close()` on exit. Requests connect automatically, so calling `async_connect()` is optional.

### Data and actions

```python
async_fetch_data(source, force: bool = False) -> dict | None
async_run_action(action: ARAction) -> ARServiceResult | None
```

`async_fetch_data` reads one source or a list of sources and returns a dictionary keyed by source, or `None` if nothing could be read. With `force=True` the cache is skipped. See [Fetching data](../guides/data.md).

`async_run_action` runs an action on the device. See [Running actions](../guides/actions.md).

### Diagnostics

```python
async_dump_data(source, path: str | Path = "dumps") -> list[Path]
async_dump_all(path: str | Path = "dumps") -> list[Path]
async_probe_data(source, *, path: str | Path | None = "probes", level: ARSecurityLevel = ARSecurityLevel.SANITIZED) -> ARProbeReport | None
```

`async_dump_data` and `async_dump_all` save the raw replies of the device for one source, a list of sources or all sources, and return the written scenario directories, one per source. `async_probe_data` reads a source and reports what it produced, rendered at `level`; with `path=None` no file is written. See [Diagnostics](../guides/diagnostics.md).

!!! warning
    Dump files contain raw device replies with MAC and IP addresses, SSIDs, serial numbers and credentials. Sanitize them before sharing.
