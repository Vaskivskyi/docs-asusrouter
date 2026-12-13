# Clock

Boot time and uptime of the device. See the library [Clock](../../library/modules/clock.md) module.

## Entities

| Entity | Platform | Device | Enabled | Category | Description |
|---|---|---|---|---|---|
| Boot time | `sensor` | Router | No | Diagnostic | Boot time of the device, timestamp |
| Uptime | `sensor` | Router | No | Diagnostic | Time since boot, s |

Boot time stays stable between reads and changes only after a reboot.

## Requirements

- Any operation mode. An AiMesh node added as its own entry gets the entities as well
