# Security

Values that identify the user or the network, such as MAC addresses, IP addresses, hostnames and credentials, are held in dedicated types. The security level decides how they are written to logs.

## Security levels

`ARSecurityLevel` from `asusrouter.tools.security`, from the most to the least restrictive:

| Level | Value | Meaning |
|---|---|---|
| `STRICT` | `0` | No user-related data is exposed |
| `DEFAULT` | `1` | Only non-sensitive user-related data is exposed |
| `SANITIZED` | `5` | User-related data is replaced with a sanitized form |
| `REASONABLE` | `7` | MAC and IP addresses, hostnames and serial numbers are exposed, secrets are not |
| `UNSAFE` | `9` | All user-related data is exposed |

## Sensitive data

Each sensitive type has the minimum level at which its raw value is shown. Below that level it is either sanitized or replaced with `-=REDACTED=-`:

| Type | `STRICT` | `DEFAULT` | `SANITIZED` | `REASONABLE` | `UNSAFE` |
|---|---|---|---|---|---|
| `MacAddress` | redacted | redacted | sanitized | raw | raw |
| `IpAddress` | redacted | redacted | sanitized | raw | raw |
| `Hostname` | redacted | redacted | sanitized | raw | raw |
| `Serial` | redacted | redacted | sanitized | raw | raw |
| `Ssid` | redacted | raw | raw | raw | raw |
| `Username` | redacted | redacted | redacted | redacted | raw |
| `Password` | redacted | redacted | redacted | redacted | raw |

A sanitized value keeps its format and is stable: the same MAC address always becomes the same sanitized MAC address, so log lines can still be correlated. For example, a MAC address becomes a different valid MAC address and a hostname becomes `host-92e8fa39`.

The string form of `Username` and `Password` is always redacted. The raw value is available only through their `value` property.

## Logging

The library logs through the `asusrouter` logger. Sensitive values in log records are rendered at the `SECURITY_LEVEL_LOG` level, `SANITIZED` by default:

```python
from asusrouter import AsusRouter
from asusrouter.config import ARConfigKey
from asusrouter.tools.security import ARSecurityLevel

router = AsusRouter(
    hostname="192.168.1.1",
    username="admin",
    password="password",
    config={
        ARConfigKey.SECURITY_LEVEL_LOG: ARSecurityLevel.REASONABLE,
    },
)
```

Logging is shared by all instances in the process, so the most restrictive level of the global configuration and all live instances applies.

!!! warning "Sharing logs"
    Logs at `REASONABLE` or `UNSAFE` contain the real addresses and names from your network. Use the default level for logs you share in issues.
