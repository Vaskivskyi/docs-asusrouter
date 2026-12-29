# Connection

How the library connects to the device: HTTPS, the HTTP session, connection settings and the response callback.

## HTTPS and certificates

With `use_ssl=True` the library connects over HTTPS. Certificates are not verified by default, since most devices use a self-signed certificate. To verify them, set `VERIFY_SSL`; the issuer of the certificate must then be trusted on your system.

If verification fails, `AsusRouterAccessError` is raised, with `AsusRouterSSLCertificateError` as its cause. With `ALLOW_FALLBACK` set and `STRICT_SSL` not set, the library switches to HTTP on the default port instead.

### Fallback

With `ALLOW_FALLBACK` set, the library tries other protocol and port combinations when the device cannot be reached:

| Current | Next | Condition |
|---|---|---|
| HTTPS on a custom port | HTTPS on `8443` | |
| HTTPS on `8443` | HTTP on `80` | `STRICT_SSL` not set |
| HTTP on a custom port | HTTP on `80` | |
| HTTP on `80` | HTTPS on `8443` | `ALLOW_UPGRADE_HTTP_TO_HTTPS` set (default) |

Once a combination works, it is kept: `ALLOW_FALLBACK` is switched off unless `ALLOW_MULTIPLE_FALLBACKS` is set. HTTPS is never tried again after it failed on the default port or with a certificate error. When no option is left, `AsusRouterFallbackError` or one of its subclasses is raised.

## Session

By default the library creates its own `aiohttp.ClientSession` with a total timeout of 15 seconds, and closes it in `async_close()`.

If you pass your own session, the library uses it as is and never closes it. The timeout of your session applies, except for opening a connection: 5 seconds in every session.

```python
session = aiohttp.ClientSession()
router = AsusRouter(
    hostname="192.168.1.1",
    username="admin",
    password="password",
    session=session,
)
```

## Repeated requests

- A request that cannot open a connection in time is repeated up to two times
- A request that only reads data is repeated once when the device drops the connection

A request that changes the device is not repeated after a dropped connection: the device may have run it already.

## Connection configuration

Pass `connection_config` as a dictionary keyed by `ARConnectionConfigKey` from `asusrouter.config.connection`:

```python
from asusrouter.config.connection import ARConnectionConfigKey

router = AsusRouter(
    hostname="192.168.1.1",
    username="admin",
    password="password",
    use_ssl=True,
    connection_config={
        ARConnectionConfigKey.ALLOW_FALLBACK: True,
        ARConnectionConfigKey.STRICT_SSL: True,
    },
)
```

| Key | Default | Description |
|---|---|---|
| `ALLOW_FALLBACK` | `False` | Try other protocol and port combinations, see [Fallback](#fallback) |
| `ALLOW_MULTIPLE_FALLBACKS` | `False` | Keep fallback enabled after a working combination was found |
| `ALLOW_UPGRADE_HTTP_TO_HTTPS` | `True` | Allow fallback from HTTP to HTTPS |
| `FORCE_LEGACY_SYSTEM_STATUS` | `False` | Always read CPU and RAM usage from the legacy endpoint |
| `MAX_CONCURRENT_REQUESTS` | `1` | Maximum number of parallel HTTP requests. Read once, when the instance is created |
| `PORT` | from `port` | Port of the web panel |
| `STRICT_SSL` | `False` | Never fall back from HTTPS to HTTP |
| `USE_SSL` | from `use_ssl` | Connect over HTTPS |
| `VERIFY_SSL` | `False` | Verify the HTTPS certificate |

Values in `connection_config` take precedence over the `port` and `use_ssl` arguments.

## Response callback

`response_callback` is awaited after every HTTP response with the endpoint, the request payload, the status, the headers and the raw content:

```python
async def on_response(endpoint, payload, status, headers, content) -> None:
    print(endpoint, status)


router = AsusRouter(
    hostname="192.168.1.1",
    username="admin",
    password="password",
    response_callback=on_response,
)
```

## Errors

Connection errors and access error codes are listed in [Errors](errors.md).
