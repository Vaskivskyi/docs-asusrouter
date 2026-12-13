# Port forwarding

`asusrouter.modules.port_forwarding`

Port forwarding rules of the router.

## Sources

| Source | Returns |
|---|---|
| `ARPortForwardingSourceUniversal` | `dict[ARPortForwardingField, Any]` |

## Data

| Field | Type | Description |
|---|---|---|
| `STATE` | `bool` | Port forwarding on |
| `RULES` | `dict[ARPortForwardingRuleKey, ARPortForwardingRule]` | Rules, keyed by rule ID |

The rule ID is built from the fields the device keeps unique. `rule_key(rule)` returns it. Two rules with the same ID forward the same port, so only the first one is kept.

`ARPortForwardingRuleKey` is a frozen dataclass:

| Field | Type | Description |
|---|---|---|
| `wan_unit` | `int` | WAN unit |
| `protocol` | `ARPortForwardingProtocol` | Protocol |
| `external` | `str` | External port or port range. Protocol number for `OTHER` |
| `source` | `str | None` | Source IP or network. `None` means any |

`str(key)` renders the ID as text, such as `0_TCP_8080_10.0.0.0/24`.

`ARPortForwardingRule` is a `dict[ARPortForwardingField, Any]`:

| Field | Type | Description |
|---|---|---|
| `NAME` | `str` | Name of the rule |
| `PROTOCOL` | `ARPortForwardingProtocol` | `TCP`, `UDP`, `BOTH` or `OTHER` |
| `EXTERNAL_PORT` | `str` | External port or port range. Not for `OTHER` |
| `PROTOCOL_NUMBER` | `int` | IP protocol number. `OTHER` only |
| `INTERNAL_IP` | `IpAddress` | Target device |
| `INTERNAL_PORT` | `str` | Internal port or port range |
| `SOURCE_IP` | `IpInterface` | Allowed source address or network. Absent means any |
| `WAN_UNIT` | `int` | `0` primary, `1` secondary WAN. Default `0` |

Fields without a value are absent.

## Actions

### `ARPortForwardingAction`

All arguments are keyword-only.

| Argument | Type | Description |
|---|---|---|
| `command` | `ARPortForwardingCommand` | `STATE`, `ADD`, `REMOVE` or `SET` |
| `state` | `bool | None` | `STATE`: turn port forwarding on or off |
| `rules` | `list[ARPortForwardingRule]` | Rules or rule specs for the command |

| Command | Description |
|---|---|
| `STATE` | Turn port forwarding on or off |
| `ADD` | Add rules |
| `SET` | Replace all rules |
| `REMOVE` | Remove every rule that matches a spec on all the fields the spec sets. `{INTERNAL_IP: ...}` removes all rules of one device |

`ADD` and `SET` need `PROTOCOL`, `INTERNAL_IP` and `EXTERNAL_PORT` (`PROTOCOL_NUMBER` for `OTHER`) in every rule. Duplicate rules are dropped, keeping the first one: `ADD` ignores a rule with the ID of an existing one.

```python
from asusrouter.modules.port_forwarding import (
    ARPortForwardingAction,
    ARPortForwardingCommand,
    ARPortForwardingField,
    ARPortForwardingProtocol,
)

await router.async_run_action(
    ARPortForwardingAction(
        command=ARPortForwardingCommand.ADD,
        rules=[
            {
                ARPortForwardingField.NAME: "Web",
                ARPortForwardingField.PROTOCOL: ARPortForwardingProtocol.TCP,
                ARPortForwardingField.EXTERNAL_PORT: "8080",
                ARPortForwardingField.INTERNAL_IP: "192.168.1.10",
                ARPortForwardingField.INTERNAL_PORT: "80",
            }
        ],
    )
)
```
