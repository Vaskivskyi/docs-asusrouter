# DDNS

Dynamic DNS registration of the router. See the library [DDNS](../../library/modules/ddns.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| DDNS | `binary_sensor` | Router | No | Diagnostic | On when DDNS is on and the last registration succeeded |

The entity is unavailable while the device reports no DDNS data.

## Attributes

### DDNS

| Attribute | Description |
|---|---|
| `enabled` | DDNS turned on in the settings |
| `hostname` | Hostname |
| `ip_address` | Last registered WAN IP address |
| `old_name` | Previously registered hostname |
| `replace_status` | Registered hostname replaced |
| `server` | Provider. A provider unknown to the library is shown as reported by the device |
| `status` | Result of the last registration or update, as the device code (`auth_fail`, `203`, `no_change` …). No value when there is no status yet or the status is unknown |
| `updated` | Update done, as reported by the device |

The status codes are listed in [`ARDdnsStatus`](../../library/modules/ddns.md#arddnsstatus).

## Requirements

- Router operation mode
