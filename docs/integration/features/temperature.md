# Temperature

CPU and radio temperatures. Library module: [Temperature](../../library/modules/temperature.md).

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Temperature CPU | `sensor` | Router | No | Diagnostic | CPU temperature, °C |
| Temperature 2.4 GHz | `sensor` | Router | No | Diagnostic | Temperature of the 2.4 GHz radio, °C |
| Temperature 2.4 GHz-2 | `sensor` | Router | No | Diagnostic | Temperature of the second 2.4 GHz radio, °C |
| Temperature 5 GHz | `sensor` | Router | No | Diagnostic | Temperature of the 5 GHz radio, °C |
| Temperature 5 GHz-2 | `sensor` | Router | No | Diagnostic | Temperature of the second 5 GHz radio, °C |
| Temperature 6 GHz | `sensor` | Router | No | Diagnostic | Temperature of the 6 GHz radio, °C |
| Temperature 6 GHz-2 | `sensor` | Router | No | Diagnostic | Temperature of the second 6 GHz radio, °C |

Each sensor is created only when the device reports its temperature.

## Requirements

- Any operation mode. An AiMesh node added as its own entry gets the entities as well
- Only temperatures the device reports
