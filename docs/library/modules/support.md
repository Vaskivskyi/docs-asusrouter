# Support

`asusrouter.modules.support`

Features the device supports, as it reports them. Sources and actions check these flags before sending a request, see [Fetching data](../guides/data.md#support-flags).

## Sources

| Source | Returns |
|---|---|
| `ARSupportSourceUniversal` | `dict[ARSupportType, Any]` |

The support data is read on connect and available as `router.support`.

## Data

Each `ARSupportType` has one of four kinds of value:

- `bool`: the feature is supported
- `list`: the supported options
- enum: a single value, such as `ARPlatform` for `PLATFORM`
- `dict`: capabilities, each mapped to `True`, a number, an enum or a list. A capability that is not supported is absent

| `ARSupportType` | Type | Values |
|---|---|---|
| `AI` | `bool` | |
| `AI_CAPABILITIES` | `list[ARAICapability]` | `SLM`, `UPGRADE_BETA`, `RESET_BETA` |
| `AIMESH` | `bool` | |
| `AIMESH_CAPABILITIES` | `dict[ARAiMeshCapability, bool | int]` | `GENERATION`: AiMesh version. `NEW_ONBOARDING`, `NODE`, `ROUTER` |
| `AURA` | `bool` | |
| `AURA_CAPABILITIES` | `dict[ARAuraCapability, bool | int]` | `ZONE`: number of zones. `NIGHT_MODE` |
| `CONNECTIONS` | `list[ARConnection]` | `HTTPS`, `SSH` |
| `CREDENTIALS_CAPABILITIES` | `dict[ARCredentialsCapability, bool | int]` | `CHPASS`, `SECURE_DEFAULT`, `USERNAME_MAX_LENGTH`, `PASSWORD_MAX_LENGTH` |
| `DEVICE_MODE` | `list[AROperationMode]` | Operation modes the device can run in |
| `DIAGNOSTICS` | `bool` | Connection diagnostics (`conndiag`) |
| `DSL` | `bool` | |
| `FIRMWARE` | `bool` | |
| `FIRMWARE_CAPABILITIES` | `dict[ARFirmwareCapability, bool]` | `AUTO_UPGRADE`, `BETA`, `LIVE_UPDATE`, `MANUAL_UPLOAD`, `REVERT`, `SYNC` |
| `FTP` | `bool` | |
| `FTP_CAPABILITIES` | `list[ARFTPCapability]` | `SSL` |
| `LAN_CAPABILITIES` | `list[ARLANCapability]` | `AGGREGATION` |
| `PARENTAL_CONTROL` | `bool` | |
| `PARENTAL_CONTROL_CAPABILITIES` | `dict[ARParentalControlCapability, int]` | `MAX_ENTRIES`, `MAX_RULES`, `SCHED_VERSION` |
| `PLATFORM` | `ARPlatform` | `BROADCOM`, `MEDIATEK`, `QUALCOMM`, `LANTIQ` |
| `SDN` | `bool` | |
| `SDN_CAPABILITIES` | `dict[ARSDNCapability, int]` | `MAX_RULES`, `AWV`, `MAIN_FRONTHAUL`, `MWL`, `PRIORITY` |
| `SPEEDTEST` | `bool` | `False` once the SpeedTest service of the device has ended |
| `SPEEDTEST_CAPABILITIES` | `list[ARSpeedTestCapability]` | `SPEED_10G` |
| `USB` | `bool` | |
| `USB_CAPABILITIES` | `dict[ARUSBCapability, Any]` | `GENERATION`: `ARUSBGeneration`. `PORTS_COUNT`: number of ports. `MODEM`, `WAN` |
| `VPN` | `bool` | |
| `VPN_CAPABILITIES` | `dict[ARVpnCapability, bool | int]` | `CLIENT`, `FUSION`, `IPSEC`, `OPENVPN`, `PPTP`, `WIREGUARD`. `FUSION_CONNECTIONS`: number of VPN Fusion connections active at the same time |
| `WAN` | `bool` | |
| `WAN_CAPABILITIES` | `dict[ARWANCapability, bool | int]` | `AGGREGATION`, `DUALWAN`, `REAL_IP`. `LIMIT`: number of WAN connections |
| `WIFI` | `bool` | |
| `WIFI_CAPABILITIES` | `dict[ARWiFiCapability, Any]` | `GENERATION`: `ARWiFiGeneration`. `MULTIBAND`: `ARWiFiMultiBand`. `SMART_CONNECT`: `1` or `2`. `UNITS`: wireless unit indices. `MBO`, `MLO`, `MUMIMO`, `OFDMA`, `OFDMA_DL`, `POWER_CONTROL` |

When the device does not report the WiFi generation or the number of bands, they are taken from the model name and the wireless units.

## Helpers

| Function | Returns | Description |
|---|---|---|
| `support_available(support, key)` | `bool` | The `bool` value of `key` is `True` |
| `support_available_in(support, key, item)` | `bool` | `item` is in the `list` or `dict` value of `key` |
| `support_capability(support, key, capability)` | `Any` | Value of `capability` in the `dict` value of `key`, or `None` |
| `support_value(support, key)` | `Any` | Value of `key`, or `None` |

```python
from asusrouter.modules.aura.enums import ARAuraCapability
from asusrouter.modules.support import (
    ARSupportType,
    support_available,
    support_capability,
)

if support_available(router.support, ARSupportType.AURA):
    zones = support_capability(
        router.support, ARSupportType.AURA_CAPABILITIES, ARAuraCapability.ZONE
    )
```
