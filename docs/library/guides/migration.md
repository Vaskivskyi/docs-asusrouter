# Migrating from v1

Changes from library v1 (last release `1.21.4`) to v2. The v1 documentation is kept in [Library v1](../v1/README.md).

## Overview

| v1 | v2 |
|---|---|
| `AsusData` members | Sources of each module, see [Fetching data](data.md) |
| `async_get_data(AsusData.X)` returns the content | `async_fetch_data(source)` returns `{source: content}` |
| `AsusState` members and `async_set_state(state, **kwargs)` | Action objects and `async_run_action(action)`, see [Running actions](actions.md) |
| `async_set_state` returns `bool` | `async_run_action` returns `ARServiceResult`, truthy on success |
| Data keyed by strings | Data keyed by enums or identifier types, see [Output shapes](data.md#output-shapes) |
| `async_get_identity()` | `router.description`, filled on connect, see [Device](../modules/device.md) |

## Connecting

```python
from asusrouter import AsusRouter

router = AsusRouter(
    "192.168.1.1",
    "admin",
    "password",
    use_ssl=True,
)
```

| v1 | v2 |
|---|---|
| `port`, `use_ssl` and later arguments positional | Keyword-only after `password` |
| `cache_time` | Removed. Data is cached for 2 s, see [Caching](data.md#caching) |
| `dumpback` | `response_callback`, same arguments, see [Response callback](../core/connection.md#response-callback) |
| `ARConnectionConfigKey` from `asusrouter.connection_config` | `ARConnectionConfigKey` from `asusrouter.config.connection` |
| `ARConfigKey.DEBUG_PAYLOAD`, `OPTIMISTIC_DATA`, `ROBUST_BOOTTIME` | Removed. See [Configuration](../core/configuration.md#options) for the v2 keys |
| `async_init_connection()`, `async_del_connection()`, `async_cleanup()` | `async_connect()`, `async_close()` or `async with router:`, see [AsusRouter class](../core/router.md#connection) |

Requests connect automatically. On connect, the identity of the device is read into `router.description` and its supported features into `router.support`.

## Fetching data

v1:

```python
from asusrouter import AsusData

wan = await router.async_get_data(AsusData.WAN)
```

v2:

```python
from asusrouter.modules.wan import ARWanSourceUniversal

data = await router.async_fetch_data(ARWanSourceUniversal)
wan = data[ARWanSourceUniversal]
```

`async_fetch_data` takes one source or a list of sources and returns a dictionary keyed by source, or `None` if nothing could be read. `force=True` skips the cache, as in v1.

### Data kinds

| `AsusData` | v2 source | Module |
|---|---|---|
| `AIMESH` | `ARAiMeshSourceUniversal` | [AiMesh](../modules/aimesh.md) |
| `AURA` | `ARAuraSourceUniversal` | [Aura](../modules/aura.md) |
| `BOOTTIME` | `ARClockSourceUniversal` | [Clock](../modules/clock.md) |
| `CLIENTS` | `ARClientsSourceUniversal` | [Clients](../modules/clients.md) |
| `CPU`, `RAM` | `ARSystemStatusSourceUniversal` | [System status](../modules/system-status.md) |
| `DDNS` | `ARDdnsSourceUniversal` | [DDNS](../modules/ddns.md) |
| `DSL` | `ARDSLSourceUniversal` | [DSL](../modules/dsl.md) |
| `FIRMWARE`, `FIRMWARE_NOTE` | `ARFirmwareSourceUniversal`. The release note is `release_note` | [Firmware](../modules/firmware.md) |
| `GWLAN` | `ARNetworkSourceUniversal`, type `GUEST` | [Network](../modules/network.md) |
| `LED` | `ARLedSourceUniversal` | [LED](../modules/led.md) |
| `NETWORK` | `ARTrafficSource` | [Traffic](../modules/traffic.md) |
| `NODE_INFO` | `ARPortsSourceUniversal`, field `info` of each node | [Ports](../modules/ports.md) |
| `OPENVPN` | `ARVpnClientSourceUniversal`, `ARVpnServerSourceUniversal` | [VPN](../modules/vpn.md) |
| `OPENVPN_CLIENT`, `VPNC`, `VPNC_CLIENTLIST`, `WIREGUARD_CLIENT` | `ARVpnClientSourceUniversal` | [VPN](../modules/vpn.md) |
| `OPENVPN_SERVER`, `WIREGUARD`, `WIREGUARD_SERVER` | `ARVpnServerSourceUniversal` | [VPN](../modules/vpn.md) |
| `PARENTAL_CONTROL` | `ARParentalControlSourceUniversal`, `ARBlockAllSourceUniversal` | [Parental control](../modules/parental-control.md) |
| `PING` | `ARPingSourceUniversal` | [Ping](../modules/ping.md) |
| `PORT_FORWARDING` | `ARPortForwardingSourceUniversal` | [Port forwarding](../modules/port-forwarding.md) |
| `PORTS` | `ARPortsSourceUniversal` | [Ports](../modules/ports.md) |
| `SPEEDTEST`, `SPEEDTEST_RESULT` | `ARSpeedTestSourceUniversal` | [SpeedTest](../modules/speedtest.md) |
| `SYSINFO` | `ARSysInfoSourceUniversal` | [Sysinfo](../modules/sysinfo.md) |
| `TEMPERATURE` | `ARTemperatureSourceUniversal` | [Temperature](../modules/temperature.md) |
| `WAN` | `ARWanSourceUniversal` | [WAN](../modules/wan.md) |
| `WLAN` | `ARWiFiSourceUniversal` for radios, `ARNetworkSourceUniversal` type `MAINFH` for networks | [WiFi](../modules/wifi.md), [Network](../modules/network.md) |

`DEVICEMAP` is removed: its values are read by the modules that use them, such as [Clock](../modules/clock.md), [WAN](../modules/wan.md) and [VPN](../modules/vpn.md). `FLAGS` and `SYSTEM` were internal and have no v2 counterpart.

The content of each source differs from v1. See the module pages for the fields.

## Running actions

v1:

```python
from asusrouter.modules.led import AsusLED

result = await router.async_set_state(AsusLED.OFF)
```

v2:

```python
from asusrouter.modules.led import ARLedAction

result = await router.async_run_action(ARLedAction(state=False))
```

| v1 | v2 |
|---|---|
| `AsusAura` | `ARAuraAction` |
| `AsusBlockAll` | `ARBlockAllAction` |
| `AsusLED` | `ARLedAction` |
| `AsusOVPNClient`, `AsusWireGuardClient`, `AsusVPNC` | `ARVpnClientAction` |
| `AsusOVPNServer`, `AsusWireGuardServer` | `ARVpnServerAction` |
| `AsusParentalControl` | `ARParentalControlAction`, command `STATE` |
| `ParentalControlRule` | `ARParentalControlAction`, commands `ADD`, `REMOVE`, `SET`, `MODE` |
| `AsusPortForwarding` | `ARPortForwardingAction`, command `STATE` |
| `AsusSystem` | `ARServiceAction` with `ARService`, see [Service](../modules/service.md) |
| `AsusWLAN` on a radio | `ARWiFiAction` |
| `AsusWLAN` on a guest network | `ARNetworkAction` |
| `async_run_service(service, arguments)` | `ARServiceAction(service, arguments=...)` |
| `async_apply_port_forwarding_rules(rules)` | `ARPortForwardingAction`, command `SET` |
| `async_set_port_forwarding_rules(rules)` | `ARPortForwardingAction`, command `ADD` |
| `async_remove_port_forwarding_rules(ips=...)` | `ARPortForwardingAction`, command `REMOVE` with `{INTERNAL_IP: ...}` specs |

Values passed to `async_set_state` as keyword arguments, such as `id`, are arguments of the action. Parental control and port forwarding rules are dictionaries keyed by `ARParentalControlField` and `ARPortForwardingField` instead of `ParentalControlRule` and `PortForwardingRule` objects.

## Errors

All errors subclass `AsusRouterError` from `asusrouter.error`, as in v1. Removed: `AsusRouterDataError`, `AsusRouterIdentityError`, `AsusRouterNotImplementedError`, `AsusRouterServiceError`, `AsusRouterSessionError`. An action the device did not accept returns `success=False`. See [Errors](../core/errors.md).

## Removed APIs

| v1 | v2 |
|---|---|
| `AsusData`, exported from `asusrouter` | Sources of each module |
| `AsusState` and the state enums of each module | Actions of each module |
| `Endpoint`, exported from `asusrouter` | Not exported |
| `AsusRouterDump`, exported from `asusrouter` | `async_dump_data`, `async_dump_all`, see [Diagnostics](diagnostics.md) |
| `async_get_data`, `async_get_data_v2`, `async_get_data_state` | `async_fetch_data` |
| `async_set_state` | `async_run_action` |
| `async_get_identity()` | `router.description` |
| `asusrouter.modules.homeassistant`, the `convert_to_ha_*` helpers | Removed. Sources return typed values, see [Output shapes](data.md#output-shapes) |
| `async_api_query`, `async_api_load`, `async_api_hook`, `async_api_command` | Sources and actions. Raw NVRAM values through [NVRAM](../modules/nvram.md), services through [Service](../modules/service.md) |
