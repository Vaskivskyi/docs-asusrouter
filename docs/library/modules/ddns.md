# DDNS

`asusrouter.modules.ddns`

Dynamic DNS of the router: configuration, registration status and actions.

## Sources

| Source | Returns |
|---|---|
| `ARDdnsSourceUniversal` | `dict[ARDdnsField, Any]` |

## Data

| Field | Type | Description |
|---|---|---|
| `STATE` | `bool` | DDNS on |
| `ACTIVE` | `bool` | DDNS on and the last registration succeeded |
| `STATUS` | `ARDdnsStatus` | Result of the last registration or update |
| `SERVER` | `ARDdnsServer | str` | Provider. A provider not in `ARDdnsServer` is returned as the raw string |
| `HOSTNAME` | `Hostname` | Hostname |
| `HOSTNAME_OLD` | `Hostname` | Previously registered hostname |
| `USERNAME` | `Username` | Login of the provider |
| `PASSWORD` | `Password` | Password of the provider |
| `IP_ADDRESS` | `IpAddress` | Last registered WAN IP address |
| `WAN_UNIT` | `int` | WAN used: `-1` automatic, `0` primary, `1` secondary |
| `WILDCARD` | `bool` | Wildcard on |
| `IPV6_UPDATE` | `bool` | IPv6 address updated too |
| `VERIFICATION` | `bool` | Regular check of the WAN IP and hostname |
| `VERIFICATION_PERIOD` | `int` | Check period, minutes. At least `30` |
| `REFRESH_INTERVAL` | `int` | Forced update interval, days. Merlin only |
| `TOKEN_STATE` | `bool` | Hostname bound to an account of the Asus Router app |
| `REPLACE_STATUS` | `bool` | Registered hostname replaced |
| `UPDATED` | `bool` | Update done, as reported by the device |

### `ARDdnsServer`

`ASUS`, `ASUS_CN`, `DNSOMATIC`, `DYNDNS`, `DYNDNS_CUSTOM`, `DYNDNS_STATIC`, `DYNU`, `FREEDNS`, `FREEMYIP`, `GOOGLE`, `HE_NET`, `NO_IP`, `ORAY`, `SELFHOST`, `TUNNELBROKER`, `ZONEEDIT`. Merlin only: `CLOUDFLARE`, `CUSTOM`, `DEDYN`, `NAMECHEAP`, `PUBYUN`.

### `ARDdnsStatus`

| `ARDdnsStatus` | Description |
|---|---|
| `SUCCESS` | Registered |
| `REGISTERED_ORIGINAL`, `REGISTERED_NEW` | Registered, original or new hostname |
| `NO_CHANGE` | Nothing to update |
| `QUERY` | Update in progress |
| `NONE` | No status yet |
| `AUTH_FAILED`, `UNAUTHORIZED`, `PROXY_AUTH_REQUIRED` | Authentication failed |
| `CONNECT_FAILED`, `TIMEOUT`, `SERVER_ERROR` | Provider not reachable |
| `DOMAIN_TAKEN`, `NEW_DOMAIN_TAKEN` | Hostname already taken |
| `INVALID_HOSTNAME`, `INVALID_DOMAIN`, `INVALID_IP` | Invalid value |
| `NOT_REGISTERED` | Hostname not registered |
| `FIRMWARE_UPDATE_REQUIRED` | Firmware update required by the provider |
| `ERROR`, `UNKNOWN_ERROR` | Other errors |

`ACTIVE_STATUSES` holds the statuses the device treats as a successful registration.

## Actions

### `ARDdnsAction`

All arguments are keyword-only.

| Argument | Type | Description |
|---|---|---|
| `command` | `ARDdnsCommand` | `STATE`, `SET`, `UPDATE` or `DEREGISTER` |
| `state` | `bool | None` | `STATE`: turn DDNS on or off. `SET`: optional, applied together with the config |
| `config` | `dict[ARDdnsField, Any]` | `SET`: fields to write |

| Command | Description |
|---|---|
| `STATE` | Turn DDNS on or off |
| `SET` | Write configuration fields. `None` as a value clears the field |
| `UPDATE` | Run a registration update. The device skips it when IP, server and hostname are unchanged |
| `DEREGISTER` | Release the registered Asus DDNS hostname |

`SET` writes `HOSTNAME`, `SERVER`, `USERNAME`, `PASSWORD`, `WAN_UNIT`, `WILDCARD`, `IPV6_UPDATE`, `VERIFICATION`, `VERIFICATION_PERIOD` and `REFRESH_INTERVAL`. Other fields are ignored. A raw provider string is not accepted for `SERVER`. Changing `HOSTNAME` unbinds the previously registered hostname, as the web panel does.

`DEREGISTER` fails when the hostname is bound to an account of the Asus Router app.

```python
from asusrouter.modules.ddns import ARDdnsAction, ARDdnsCommand, ARDdnsField

await router.async_run_action(
    ARDdnsAction(
        command=ARDdnsCommand.SET,
        state=True,
        config={ARDdnsField.HOSTNAME: "example.asuscomm.com"},
    )
)
```
