# Getting started

This page walks through the basic flow: connect to a device, read data from it, change something on it and close the connection.

!!! warning "Version 2 is not released yet"
    This documentation describes AsusRouter 2.0, which is in development. `pip install asusrouter` still installs version 1, documented in [Version 1](v1/README.md). To try version 2, install it from the `dev` branch:

    ```
    pip install git+https://github.com/Vaskivskyi/asusrouter@dev
    ```

AsusRouter requires Python 3.11 or newer. The library is fully asynchronous, so every call below runs inside an `async` function.

## Connect

Create an `AsusRouter` instance with the address of the device and the credentials of its web panel. Only `hostname`, `username` and `password` are required; the other arguments are described in [AsusRouter class](core/router.md#constructor).

```python
import asyncio

from asusrouter import AsusRouter


async def main() -> None:
    router = AsusRouter(
        hostname="192.168.1.1",  # IP address or hostname
        username="admin",
        password="password",
        use_ssl=True,  # optional, HTTP by default
    )

    async with router:
        ...  # work with the device here


asyncio.run(main())
```

The `async with` block connects on entry and closes everything on exit, even if an error is raised inside.

You do not have to connect explicitly: the first request connects automatically if needed. If connecting fails, an `AsusRouterError` subclass is raised, for example `AsusRouterAccessError` for wrong credentials. See [Errors](core/errors.md) for the full list.

## Fetch data

Data on the device is split into domains: system status, clients, network, WiFi and more. Each domain has a **source** object in its module under `asusrouter.modules`. Pass a source to `async_fetch_data`:

```python
from asusrouter.modules.common.metrics import ARMetricType
from asusrouter.modules.system_status import (
    ARSystemStatusSourceUniversal,
    ARSystemType,
)

async with router:
    data = await router.async_fetch_data(ARSystemStatusSourceUniversal)
```

The result is a dictionary keyed by the source you requested, or `None` if no data could be fetched:

```python
status = data[ARSystemStatusSourceUniversal]

# One entry per device: the router and each AiMesh node, keyed by MAC
for mac, components in status.items():
    cpu = components[ARSystemType.CPU][ARMetricType.USAGE]
    ram = components[ARSystemType.RAM][ARMetricType.USAGE]
    print(f"{mac}: CPU {cpu} %, RAM {ram} %")
```

You can request several sources in one call by passing a list. Each source then has its own entry in the result. Fetched data is cached for a short time, so repeated calls do not overload the device. Details are in [Fetching data](guides/data.md).

The [Modules](modules/README.md) section lists every source and the data it returns.

## Run an action

To change something on the device, create an **action** object and pass it to `async_run_action`. For example, to turn the LED off:

```python
from asusrouter.modules.led import ARLedAction

async with router:
    result = await router.async_run_action(ARLedAction(state=False))
    if not result:
        print("The LED could not be switched")
```

Action arguments are keyword-only, except `services` of `ARServiceAction`, `handle` and `state` of `ARNetworkAction`, `band` and `state` of `ARWiFiAction`, and `protocol` and `state` of `ARVpnClientAction` and `ARVpnServerAction`. The result is an `ARServiceResult`, which is truthy when the action succeeded. Details are in [Running actions](guides/actions.md).

## Close the connection

When you leave the `async with` block, the library logs out of the device and closes its HTTP session. Without the context manager, close the connection yourself:

```python
router = AsusRouter(hostname="192.168.1.1", username="admin", password="password")
try:
    data = await router.async_fetch_data(ARSystemStatusSourceUniversal)
finally:
    await router.async_close()
```

!!! tip "Log out when you are done"
    It is recommended to disconnect from the router when you are finished, so that the router cleans up the active sessions faster and releases RAM and available connection slots.

If you pass your own `aiohttp.ClientSession`, the library does not close it: you stay in control of its lifetime. See [Connection](core/connection.md#session).
