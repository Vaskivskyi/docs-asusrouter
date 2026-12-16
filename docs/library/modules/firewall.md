# Firewall

`asusrouter.modules.firewall`

Firewall of the router.

## Sources

| Source | Returns |
|---|---|
| `ARFirewallSourceUniversal` | `dict[ARFirewallField, bool]` |

## Data

| Field | Type | Description |
|---|---|---|
| `STATE` | `bool` | Firewall on |

## Actions

### `ARFirewallAction`

| Argument | Type | Description |
|---|---|---|
| `state` | `bool` | Turn the firewall on or off |

```python
from asusrouter.modules.firewall import ARFirewallAction

await router.async_run_action(ARFirewallAction(state=True))
```

The action restarts the firewall of the device.
