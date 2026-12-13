# Port forwarding

Port forwarding state and rules of the router. Library module: [Port forwarding](../../library/modules/port-forwarding.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| — | `switch` | Port forwarding | No | Config | Turns port forwarding on and off |
| `{name}` | `sensor` | Port forwarding | No | — | Internal IP address of the rule |

The entities sit on the "Port forwarding" service device, linked to the router. The switch is named by the device: `Port forwarding`.

One sensor per rule. `{name}` is the rule name, or `{protocol} {external port}` for a rule without a name. A rule the router stops reporting removes its sensor.

The switch is unavailable while the router reports no port forwarding data.

## Actions

The switch turns port forwarding as a whole on and off. Rules are read only.

## Requirements

- Device in router operation mode
