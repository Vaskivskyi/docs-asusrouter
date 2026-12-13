# WiFi

WiFi radios of the device, one per band. WiFi networks are on [Network](network.md). Library module: [WiFi](../../library/modules/wifi.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Wireless 2.4 GHz | `switch` | Router | Yes | Config | Turns the 2.4 GHz radio on and off |
| Wireless 2.4 GHz-2 | `switch` | Router | Yes | Config | Turns the second 2.4 GHz radio on and off |
| Wireless 5 GHz | `switch` | Router | Yes | Config | Turns the 5 GHz radio on and off |
| Wireless 5 GHz-2 | `switch` | Router | Yes | Config | Turns the second 5 GHz radio on and off |
| Wireless 6 GHz | `switch` | Router | Yes | Config | Turns the 6 GHz radio on and off |
| Wireless 6 GHz-2 | `switch` | Router | Yes | Config | Turns the second 6 GHz radio on and off |

A switch is created only for a band the device has.

## Attributes

### Wireless {band}

| Attribute | Description |
|---|---|
| `channel` | Channel |
| `channel_bandwidth` | Channel bandwidth, MHz, `auto` when the radio selects it |
| `chanspec` | Channel specification |
| `country_code` | Country code |

## Actions

The switches turn a radio on and off.

## Requirements

- Any operation mode. An AiMesh node added as its own entry gets the entities as well
- Only bands the device has
