# AsusRouter library

`asusrouter` is an asynchronous Python library for routers running ASUSWRT. It talks to the web panel of the device over HTTP or HTTPS, the same way the ASUS Router mobile app does.

## Features

- Monitoring: system status, clients, WAN, WiFi, ports, traffic, VPN, log and more, see [Modules](modules/README.md)
- Control: LEDs, WiFi networks, VPN, port forwarding, parental control, DDNS, reboot and more, see [Running actions](guides/actions.md)
- AiMesh: data of the router and its nodes from one instance
- Security levels for sensitive data, see [Security](core/security.md)
- Diagnostics: raw dumps and self-test reports, see [Diagnostics](guides/diagnostics.md)

## Supported firmware

- Stock ASUSWRT
- ASUSWRT-Merlin, including Gnuton builds for DSL devices

Features available depend on the device and its firmware, see [Support](modules/support.md). Tested devices are listed in [Devices](../devices/README.md).

## Installation

Python 3.11 or newer.

```
pip install asusrouter
```

!!! warning "Version 2 is not released yet"
    `pip install asusrouter` installs version 1, documented in [Version 1](v1/README.md). To try version 2, install it from the `dev` branch:

    ```
    pip install git+https://github.com/Vaskivskyi/asusrouter@dev
    ```

## Next steps

- [Getting started](getting-started.md): connect, fetch data, run an action
- [AsusRouter class](core/router.md): constructor, properties, methods
- [Fetching data](guides/data.md) and [Running actions](guides/actions.md)
- [Migration from version 1](guides/migration.md)
